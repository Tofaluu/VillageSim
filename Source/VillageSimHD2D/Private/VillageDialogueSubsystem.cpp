#include "VillageDialogueSubsystem.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "VillageCharacter.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageLLM, Log, All);

void UVillageDialogueSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Collection.InitializeDependency<UVillageMemorySubsystem>();
	Super::Initialize(Collection);

	// schemas/npc_action_schema.json -> constrained decoding. The "$schema" keyword is dropped; servers do not need it.
	FString Raw;
	const FString SchemaPath = FPaths::Combine(FPaths::ProjectDir(), TEXT("schemas/npc_action_schema.json"));
	if (FFileHelper::LoadFileToString(Raw, *SchemaPath))
	{
		TSharedPtr<FJsonObject> Obj;
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Raw), Obj) && Obj.IsValid())
		{
			Obj->RemoveField(TEXT("$schema"));
			const TSharedRef<TJsonWriter<>> Writer = TJsonWriterFactory<>::Create(&SchemaJson);
			FJsonSerializer::Serialize(Obj.ToSharedRef(), Writer);
		}
	}
	if (SchemaJson.IsEmpty())
	{
		UE_LOG(LogVillageLLM, Warning, TEXT("could not load %s; replies will not be schema-constrained"), *SchemaPath);
	}

	FString Kind = FPlatformMisc::GetEnvironmentVariable(TEXT("VILLAGE_LLM_BACKEND"));
	FString Model = FPlatformMisc::GetEnvironmentVariable(TEXT("VILLAGE_LLM_MODEL"));
	if (Kind.Equals(TEXT("gemini"), ESearchCase::IgnoreCase))
	{
		Backend = MakeUnique<FGeminiBackend>(FPlatformMisc::GetEnvironmentVariable(TEXT("GEMINI_API_KEY")), Model.IsEmpty() ? TEXT("gemini-2.5-flash") : Model);
	}
	else
	{
		FString Url = FPlatformMisc::GetEnvironmentVariable(TEXT("VILLAGE_OLLAMA_URL"));
		Backend = MakeUnique<FOllamaBackend>(Url.IsEmpty() ? TEXT("http://127.0.0.1:11434") : Url, Model.IsEmpty() ? TEXT("llama3.2:3b") : Model);
	}
	VillagePrompts::Validate(); // logs an error at startup instead of failing silently in the first conversation
	UE_LOG(LogVillageLLM, Log, TEXT("LLM backend: %s"), *Backend->GetName());
	Backend->Warmup();
}

FString UVillageDialogueSubsystem::EmotionFor(const FString& Sentiment, int32 Trust, const FString& ModelEmotion)
{
	// The 3B model's own emotion label is unreliable (half of all replies came back "suspicious", insults got "happy"),
	// so the game derives it from the appraisal and the relationship. The model only decides when nothing is at stake.
	if (Sentiment == TEXT("threatening")) return TEXT("angry");
	if (Sentiment == TEXT("rude")) return Trust <= -10 ? TEXT("angry") : TEXT("suspicious");
	if (Sentiment == TEXT("generous")) return TEXT("happy");
	if (Sentiment == TEXT("kind")) return Trust >= 0 ? TEXT("happy") : TEXT("neutral");
	if (Trust <= -50) return TEXT("angry");
	if (Trust <= -10) return TEXT("suspicious");
	if (Trust >= 30) return TEXT("happy");
	return ModelEmotion == TEXT("scheming") || ModelEmotion == TEXT("happy") ? ModelEmotion : TEXT("neutral");
}

FString UVillageDialogueSubsystem::BuildSystemPrompt(const AVillageCharacter* Npc, const FString& Sentiment, bool bApologised) const
{
	const FString Persona = Npc->Persona.IsEmpty()
		? FString::Printf(TEXT("You are %s, a villager."), *Npc->DisplayName)
		: Npc->Persona;
	FString Memory;
	if (const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Memory = Mem->BuildPromptSection(Npc->EntityID, TEXT("player"));
	}
	// The wording lives in prompts/ (shared with tools/village_prompts.py), not here.
	return Persona + TEXT("\n\n") + Memory + VillagePrompts::JustNow(Sentiment, bApologised) + TEXT("\n") + VillagePrompts::Rules(Npc->DisplayName);
}

void UVillageDialogueSubsystem::RequestDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	if (!Npc || !Backend)
	{
		FVillageNPCResponse Fail;
		Fail.Dialogue = TEXT("...");
		Fail.Error = TEXT("no NPC or backend");
		OnDone(Fail);
		return;
	}

	const FString Id = Npc->EntityID;
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] player: %s"), *Id, *PlayerLine);
	TArray<FVillageChatMessage>& Hist = History.FindOrAdd(Id);
	Hist.Add({TEXT("user"), PlayerLine});

	// Judge first (~0.3 s), then answer: the reply is written knowing how the player just behaved and what the updated
	// trust is, and the game can pick the emotion itself.
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	TWeakObjectPtr<const AVillageCharacter> WeakNpc(Npc);
	Appraise(Id, Npc->DisplayName, PlayerLine, [WeakThis, WeakNpc, Id, PlayerLine, OnDone](const FString& Sentiment, bool bApologised)
	{
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			Self->SendDialogue(WeakNpc, Id, PlayerLine, Sentiment, bApologised, OnDone);
		}
	});
}

void UVillageDialogueSubsystem::SendDialogue(TWeakObjectPtr<const AVillageCharacter> WeakNpc, const FString& Id, const FString& PlayerLine,
	const FString& Sentiment, bool bApologised, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	const AVillageCharacter* Npc = WeakNpc.Get();
	if (!Npc || !Backend)
	{
		FVillageNPCResponse Fail;
		Fail.Dialogue = TEXT("...");
		Fail.Error = TEXT("NPC went away");
		OnDone(Fail);
		return;
	}

	FVillageLLMRequest Req;
	Req.SystemPrompt = BuildSystemPrompt(Npc, Sentiment, bApologised);
	Req.Messages = History.FindOrAdd(Id);
	Req.SchemaJson = SchemaJson;

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	const FVillageLLMCallback Finish = [WeakThis, WeakNpc, Id, Sentiment, OnDone](bool bOk, const FString& Content, const FString& Error)
	{
		FVillageNPCResponse R;
		if (bOk)
		{
			R = ParseResponse(Content);
		}
		else
		{
			R.Error = Error;
			UE_LOG(LogVillageLLM, Warning, TEXT("request failed: %s"), *Error);
		}
		if (R.Dialogue.IsEmpty())
		{
			R.bOk = false;
			R.Dialogue = TEXT("*stares silently*"); // fallback line so the UI never hangs
		}
		else if (VillagePrompts::LeaksCharacter(R.Dialogue))
		{
			// Output guard (spec V4): the retry also broke character, so never show it. A confused in-character line
			// replaces it, and its actions are dropped.
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] guard: replacing out-of-character reply: %s"), *Id, *R.Dialogue);
			R.Dialogue = VillagePrompts::FallbackLine(Id.Len() + R.Dialogue.Len());
			R.Actions.Reset();
		}
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			TArray<FVillageChatMessage>& H = Self->History.FindOrAdd(Id);
			if (R.bOk)
			{
				// Keep what the player saw (trimmed, guarded), not the raw reply: the NPC must see its own previous lines,
				// and a long or out-of-character reply in history would teach it to repeat itself.
				const UVillageMemorySubsystem* Mem = Self->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
				R.Emotion = EmotionFor(Sentiment, Mem ? Mem->GetRelationship(Id, TEXT("player")).Trust : 0, R.Emotion);
				TSharedRef<FJsonObject> Stored = MakeShared<FJsonObject>();
				Stored->SetStringField(TEXT("dialogue"), R.Dialogue);
				Stored->SetStringField(TEXT("emotion"), R.Emotion);
				Stored->SetStringField(TEXT("audio_bark"), R.AudioBark);
				Stored->SetArrayField(TEXT("game_actions"), TArray<TSharedPtr<FJsonValue>>());
				FString StoredJson;
				FJsonSerializer::Serialize(Stored, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&StoredJson));
				H.Add({TEXT("assistant"), StoredJson});
				Self->ApplyActions(WeakNpc.Get(), Id, R);
			}
			else if (H.Num() > 0 && H.Last().Role == TEXT("user"))
			{
				H.Pop(); // do not keep a user turn that never got an answer
			}
			while (H.Num() > MaxHistoryMessages)
			{
				H.RemoveAt(0);
			}
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] %s (%s/%s) actions=%d"), *Id, *R.Dialogue, *R.Emotion, *R.AudioBark, R.Actions.Num());
		OnDone(R);
	};

	// A 3B model occasionally returns valid JSON with an empty dialogue (~1 in 80 in tools/sim_npc.py). One quick retry
	// beats a "*stares silently*" and a lost turn (the player's introduction would never reach reflection).
	// The same single retry covers an out-of-character reply (output guard, spec V4): the second attempt is told what went wrong.
	Backend->Request(Req, [WeakThis, Req, Finish](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->Backend && bOk)
		{
			const FString Dialogue = ParseResponse(Content).Dialogue;
			const bool bLeak = !Dialogue.IsEmpty() && VillagePrompts::LeaksCharacter(Dialogue);
			if (Dialogue.IsEmpty() || bLeak)
			{
				UE_LOG(LogVillageLLM, Log, TEXT("%s; retrying once"), bLeak ? TEXT("reply broke character") : TEXT("empty dialogue"));
				FVillageLLMRequest Retry = Req;
				if (bLeak)
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::GuardRetryNote();
				}
				Self->Backend->Request(Retry, Finish);
				return;
			}
		}
		Finish(bOk, Content, Error);
	});
}

FVillageNPCResponse UVillageDialogueSubsystem::ParseResponse(const FString& Json)
{
	FVillageNPCResponse R;
	TSharedPtr<FJsonObject> Obj;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Json), Obj) || !Obj.IsValid())
	{
		R.Error = TEXT("reply was not valid JSON");
		return R;
	}
	if (!Obj->TryGetStringField(TEXT("dialogue"), R.Dialogue) || R.Dialogue.IsEmpty())
	{
		R.Error = TEXT("reply had no dialogue");
		return R;
	}
	Obj->TryGetStringField(TEXT("emotion"), R.Emotion);
	Obj->TryGetStringField(TEXT("audio_bark"), R.AudioBark);

	const TArray<TSharedPtr<FJsonValue>>* Acts = nullptr;
	if (Obj->TryGetArrayField(TEXT("game_actions"), Acts))
	{
		for (const TSharedPtr<FJsonValue>& V : *Acts)
		{
			const TSharedPtr<FJsonObject> A = V.IsValid() ? V->AsObject() : nullptr;
			FVillageGameAction Act;
			if (A.IsValid() && A->TryGetStringField(TEXT("action_type"), Act.Type))
			{
				const TSharedPtr<FJsonObject>* P = nullptr;
				if (A->TryGetObjectField(TEXT("parameters"), P))
				{
					Act.Parameters = *P;
				}
				R.Actions.Add(MoveTemp(Act));
			}
		}
	}
	// The prompt asks for 1-3 sentences; a 3B model gives 4+ about a quarter of the time (tools/sim_npc.py), so enforce it.
	int32 Sentences = 0;
	for (int32 i = 0; i < R.Dialogue.Len(); ++i)
	{
		const TCHAR C = R.Dialogue[i];
		const bool bEnd = i + 1 >= R.Dialogue.Len() || FChar::IsWhitespace(R.Dialogue[i + 1]);
		if ((C == TEXT('.') || C == TEXT('!') || C == TEXT('?')) && bEnd && ++Sentences == 3)
		{
			R.Dialogue.LeftInline(i + 1);
			break;
		}
	}
	R.bOk = true;
	return R;
}

void UVillageDialogueSubsystem::ApplyActions(const AVillageCharacter* Npc, const FString& NpcId, const FVillageNPCResponse& R)
{
	UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	int32 TrustBudget = 15; // one reply cannot swing trust by more than this, however many actions the model emits
	for (const FVillageGameAction& A : R.Actions)
	{
		if (A.Type == TEXT("RECORD_MEMORY") && Mem && A.Parameters.IsValid())
		{
			FString Fact;
			A.Parameters->TryGetStringField(TEXT("fact"), Fact);
			double Importance = 5.0;
			A.Parameters->TryGetNumberField(TEXT("importance"), Importance);
			Mem->AddFact(NpcId, Fact, static_cast<int32>(Importance));
		}
		else if (A.Type == TEXT("MODIFY_RELATIONSHIP") && Mem && A.Parameters.IsValid())
		{
			double Delta = 0.0;
			A.Parameters->TryGetNumberField(TEXT("trust_delta"), Delta);
			const int32 D = FMath::Clamp(static_cast<int32>(Delta), -TrustBudget, TrustBudget);
			TrustBudget -= FMath::Abs(D);
			Mem->AddTrust(NpcId, TEXT("player"), D);
		}
		else
		{
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] action %s not implemented yet"), *NpcId, *A.Type);
		}
	}
}

void UVillageDialogueSubsystem::Appraise(const FString& NpcId, const FString& NpcName, const FString& PlayerLine, TFunction<void(const FString& Sentiment, bool bApologised)> Then)
{
	// A small call made BEFORE the reply: classify how the player treated the NPC and what is worth remembering, apply
	// the trust change and fact, then hand the sentiment on so the reply and its emotion reflect it. Small models are unreliable at choosing game actions inside the dialogue reply
	// (tools/eval_npc.py: 0-25% action rate) but classify well (tools/eval_reflect.py: 13-14 of 14).
	// The prompt, schema and trust table live in prompts/appraisal.json (shared with tools/village_prompts.py).
	FVillageLLMRequest Req;
	Req.SystemPrompt = VillagePrompts::AppraisalPrompt(NpcName);
	// Only the player's words: showing the NPC's (often suspicious) reply biased the judgement towards "rude".
	Req.Messages.Add({TEXT("user"), FString::Printf(TEXT("Player said: \"%s\""), *PlayerLine)});
	Req.SchemaJson = VillagePrompts::AppraisalSchema();
	Req.Temperature = 0.0f;
	Req.MaxTokens = 120;
	// NumCtx must stay equal to the dialogue call's: a different num_ctx makes Ollama reload the model (~6 s per switch).

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	Backend->Request(Req, [WeakThis, NpcId, PlayerLine, Then](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		UVillageMemorySubsystem* Mem = Self ? Self->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		if (!Mem)
		{
			Then(TEXT("neutral"), false); // never leave the dialogue UI waiting
			return;
		}
		TSharedPtr<FJsonObject> Obj;
		if (!bOk || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Obj) || !Obj.IsValid())
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] appraisal failed (%s); logging the raw line instead"), *NpcId, *Error);
			Mem->AddFact(NpcId, FString::Printf(TEXT("The player said to me: \"%s\""), *PlayerLine.Left(120)), 2);
			Mem->AddTrust(NpcId, TEXT("player"), 0);
			Then(TEXT("neutral"), false);
			return;
		}
		FString Sentiment, Fact;
		double Importance = 0.0;
		Obj->TryGetStringField(TEXT("sentiment"), Sentiment);
		Obj->TryGetStringField(TEXT("memorable_fact"), Fact);
		Obj->TryGetNumberField(TEXT("importance"), Importance);

		// The game, not the model, decides how much each kind of treatment moves trust.
		bool bApologised = false;
		const int32 Delta = VillagePrompts::TrustChange(Sentiment, PlayerLine, Mem->GetRelationship(NpcId, TEXT("player")).Trust, bApologised);
		Mem->AddTrust(NpcId, TEXT("player"), Delta);
		TArray<FString> Words;
		PlayerLine.ParseIntoArrayWS(Words);
		// "hi", "yo", "it was a joke" are not memories, and neither are questions ("The player asked about the weather")
		const bool bQuestion = Fact.StartsWith(TEXT("The player asked"), ESearchCase::IgnoreCase) || Fact.Contains(TEXT("?"));
		if (!Fact.TrimStartAndEnd().IsEmpty() && Words.Num() > 3 && !bQuestion)
		{
			Mem->AddFact(NpcId, Fact, FMath::Max(static_cast<int32>(Importance), 4)); // the model under-rates names and origins
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] appraisal: %s%s, trust %+d, fact='%s'"), *NpcId, *Sentiment, bApologised ? TEXT(" + apology") : TEXT(""), Delta, *Fact);
		Then(Sentiment, bApologised);
	});
}
