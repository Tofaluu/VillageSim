#include "VillageDialogueSubsystem.h"

#include "Dom/JsonObject.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "EngineUtils.h"
#include "VillageLifeSubsystem.h"
#include "HAL/IConsoleManager.h"
#include "VillageCharacter.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"
#include "VillageQuestSubsystem.h"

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

FString UVillageDialogueSubsystem::BuildSystemPrompt(const AVillageCharacter* Npc, const FVillageAppraisal& Appraisal) const
{
	const FString Persona = Npc->Persona.IsEmpty()
		? FString::Printf(TEXT("You are %s, a villager."), *Npc->DisplayName)
		: Npc->Persona;
	FString Memory;
	if (const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Memory = Mem->BuildPromptSection(Npc->EntityID, TEXT("player"));
	}
	// What it really trades, from the game (spec T8): the model never has to make up stock or prices.
	FString Goods;
	if (const UVillageQuestSubsystem* Q = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>())
	{
		const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
		Goods = Q->GoodsSection(Npc->EntityID, Mem ? Mem->GetRelationship(Npc->EntityID, TEXT("player")).Trust : 0)
			+ Q->WorkSection(Npc->EntityID); // and the work it really has for the player (spec T12)
	}
	// Who else lives here, from the game's own characters: the NPC may name its neighbours, nobody else (spec V8)
	TArray<FString> Others;
	for (TActorIterator<AVillageCharacter> It(Npc->GetWorld()); It; ++It)
	{
		if (*It != Npc && !It->IsPlayerControlled() && !It->DisplayName.IsEmpty())
		{
			Others.AddUnique(It->DisplayName);
		}
	}
	Others.Sort();
	const FString Neighbours = VillagePrompts::Neighbours(FString::Join(Others, TEXT(", ")));
	// The wording lives in prompts/ (shared with tools/village_prompts.py), not here.
	// how the villager feels right now, from its life (spec LG4): empty when content
	FString Mood;
	if (const UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		Mood = Life->MoodLine(Npc->EntityID);
	}
	return Persona + TEXT("\n\n") + Neighbours + Memory + Goods + Mood + VillagePrompts::JustNow(Appraisal.Sentiment, Appraisal.bApologised) + Appraisal.Notes + TEXT("\n") + VillagePrompts::Rules(Npc->DisplayName);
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
	Appraise(Id, Npc->DisplayName, PlayerLine, [WeakThis, WeakNpc, Id, PlayerLine, OnDone](const FVillageAppraisal& Appraisal)
	{
		// what the player said is an event in the villager's life: a threat frightens or angers it, kindness cheers it (spec LG3)
		if (const AVillageCharacter* N = WeakNpc.Get())
		{
			if (UVillageLifeSubsystem* Life = N->GetWorld() ? N->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
			{
				Life->PlayerLine(Id, Appraisal.Sentiment, Appraisal.Act, Appraisal.About, Appraisal.Judgement);
			}
		}
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			Self->SendDialogue(WeakNpc, Id, PlayerLine, Appraisal, OnDone);
		}
	});
}

void UVillageDialogueSubsystem::SendDialogue(TWeakObjectPtr<const AVillageCharacter> WeakNpc, const FString& Id, const FString& PlayerLine,
	const FVillageAppraisal& Appraisal, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	const FString Sentiment = Appraisal.Sentiment;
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
	Req.SystemPrompt = BuildSystemPrompt(Npc, Appraisal);
	Req.Messages = History.FindOrAdd(Id);
	Req.SchemaJson = SchemaJson;
	Req.Tag = Id;

	// Everything the NPC was given: a number or name in its reply must appear here (spec V8, V9); prices must belong to
	// the item they are said for (T11)
	const UVillageQuestSubsystem* Quests = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>();
	const UVillageMemorySubsystem* MemNow = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	const int32 TrustNow = MemNow ? MemNow->GetRelationship(Id, TEXT("player")).Trust : 0;
	const FString Notes = Appraisal.Notes;
	TArray<FString> Asked; // a price said without naming an item refers to what the player asked about (spec T11)
	if (const UVillageInventorySubsystem* InvNow = GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>())
	{
		for (const TPair<FString, int32>& It : InvNow->MentionedItems(PlayerLine))
		{
			Asked.AddUnique(It.Key);
		}
	}
	TWeakObjectPtr<const UVillageQuestSubsystem> WeakQuests(Quests);
	auto MadeUp = [WeakQuests, Id, TrustNow, Notes, Asked](const FString& Text, const FString& Ctx)
	{
		TArray<FString> Made = VillagePrompts::Ungrounded(Text, Ctx);
		if (const UVillageQuestSubsystem* Q = WeakQuests.Get())
		{
			Made.Append(Q->PriceMismatches(Text, Id, TrustNow, Notes, Asked));
			Made.Append(Q->JobMismatches(Text, Id, Notes));
		}
		return Made;
	};
	FString Context = Req.SystemPrompt;
	for (const FVillageChatMessage& M : Req.Messages)
	{
		Context += TEXT(" ") + M.Content;
	}

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	const FVillageLLMCallback Finish = [WeakThis, WeakNpc, Id, Sentiment, OnDone, Context, MadeUp](bool bOk, const FString& Content, const FString& Error)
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
		else if (MadeUp(R.Dialogue, Context).Num() > 0)
		{
			// the retry still made something up: drop those sentences, never show a made-up price or name (spec V8, V9, T11)
			FString Kept;
			for (const FString& S : VillagePrompts::Sentences(R.Dialogue))
			{
				if (MadeUp(S, Context).Num() == 0)
				{
					Kept += (Kept.IsEmpty() ? TEXT("") : TEXT(" ")) + S;
				}
			}
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] guard: removed made-up numbers, names, prices or jobs from: %s"), *Id, *R.Dialogue);
			R.Dialogue = Kept.IsEmpty() ? VillagePrompts::UnsureLine(Id.Len() + R.Dialogue.Len()) : Kept;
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
	Submit(Req, [WeakThis, Req, Finish, Context, MadeUp](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->Backend && bOk)
		{
			const FString Dialogue = ParseResponse(Content).Dialogue;
			const bool bLeak = !Dialogue.IsEmpty() && VillagePrompts::LeaksCharacter(Dialogue);
			const TArray<FString> Made = Dialogue.IsEmpty() || bLeak ? TArray<FString>() : MadeUp(Dialogue, Context);
			if (Dialogue.IsEmpty() || bLeak || Made.Num() > 0)
			{
				UE_LOG(LogVillageLLM, Log, TEXT("%s; retrying once"), bLeak ? TEXT("reply broke character") : (Made.Num() > 0 ? TEXT("reply made up numbers, names, prices or jobs") : TEXT("empty dialogue")));
				FVillageLLMRequest Retry = Req;
				if (bLeak)
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::GuardRetryNote();
				}
				else if (Made.Num() > 0)
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::UngroundedNote(Made);
				}
				Self->Submit(Retry, Finish);
				return;
			}
		}
		Finish(bOk, Content, Error);
	});
}

// --- request queue ------------------------------------------------------------------------------------------------------
void UVillageDialogueSubsystem::Submit(const FVillageLLMRequest& Req, FVillageLLMCallback Callback)
{
	FQueued Q;
	Q.Req = Req;
	Q.Callback = MoveTemp(Callback);
	Q.Seq = NextSeq++;
	Q.EnqueuedAt = FPlatformTime::Seconds();
	if (Q.Req.Priority > 0)
	{
		Q.Req.TimeoutSeconds = FMath::Min(Q.Req.TimeoutSeconds, 12.0f); // background work must not stall the queue (spec Q2)
	}
	const int32 NewPriority = Q.Req.Priority;
	Queue.Add(MoveTemp(Q));
	// A player is waiting and the GPU is busy with background work: interrupt it; it goes back in the queue (spec Q2)
	if (bBusy && Active.IsValid() && NewPriority < Active->Req.Priority && !bInterrupting && Backend)
	{
		bInterrupting = true;
		UE_LOG(LogVillageLLM, Log, TEXT("llm: interrupting background request tag=%s for a player request"), *Active->Req.Tag);
		Backend->CancelActive();
		return; // the cancelled request's callback requeues it and pumps
	}
	Pump();
}

void UVillageDialogueSubsystem::Pump()
{
	if (bBusy || Queue.Num() == 0 || !Backend)
	{
		return;
	}
	int32 Best = 0;
	for (int32 i = 1; i < Queue.Num(); ++i)
	{
		if (Queue[i].Req.Priority < Queue[Best].Req.Priority || (Queue[i].Req.Priority == Queue[Best].Req.Priority && Queue[i].Seq < Queue[Best].Seq))
		{
			Best = i;
		}
	}
	TSharedPtr<FQueued> Item = MakeShared<FQueued>(MoveTemp(Queue[Best]));
	Queue.RemoveAt(Best);
	bBusy = true;
	Active = Item;

	const double Started = FPlatformTime::Seconds();
	const double Waited = Started - Item->EnqueuedAt;
	const int32 Priority = Item->Req.Priority;
	const FString Tag = Item->Req.Tag;
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	Backend->Request(Item->Req, [WeakThis, Item, Started, Waited, Priority, Tag](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->bInterrupting && !bOk)
		{
			// interrupted for a player request (spec Q2): not a failure, it runs again after the player's turn
			Self->bInterrupting = false;
			UE_LOG(LogVillageLLM, Log, TEXT("llm: background request tag=%s put back in the queue after %.0f ms"), *Tag, (FPlatformTime::Seconds() - Started) * 1000.0);
			Self->Queue.Add(MoveTemp(*Item));
			Self->Active.Reset();
			Self->bBusy = false;
			Self->Pump();
			return;
		}
		UE_LOG(LogVillageLLM, Log, TEXT("llm request done: tag=%s priority=%d waited=%.0f ms ran=%.0f ms ok=%d queued_behind=%d"), *Tag, Priority, Waited * 1000.0,
			(FPlatformTime::Seconds() - Started) * 1000.0, bOk ? 1 : 0, Self ? Self->Queue.Num() : 0);
		if (Self)
		{
			Self->bInterrupting = false; // the request finished before the interruption took effect
			Self->Active.Reset();
		}
		Item->Callback(bOk, Content, Error);
		if (UVillageDialogueSubsystem* Self2 = WeakThis.Get())
		{
			Self2->bBusy = false; // cleared after the callback so anything it enqueues competes by priority
			Self2->Pump();
		}
	});
}

void UVillageDialogueSubsystem::CancelPending(const FString& Tag)
{
	int32 Removed = 0;
	for (int32 i = Queue.Num() - 1; i >= 0; --i)
	{
		if (Queue[i].Req.Tag == Tag)
		{
			Queue.RemoveAt(i);
			++Removed;
		}
	}
	if (Removed > 0)
	{
		// the dropped turn never got an answer: do not leave its user line dangling in the working history
		TArray<FVillageChatMessage>& H = History.FindOrAdd(Tag);
		if (H.Num() > 0 && H.Last().Role == TEXT("user"))
		{
			H.Pop();
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] cancelled %d queued request(s)"), *Tag, Removed);
	}
}

void UVillageDialogueSubsystem::RequestGossipLine(const AVillageCharacter* Speaker, const FString& ListenerName, const FString& Fact, TFunction<void(const FString&)> OnLine)
{
	if (!Speaker || !Backend)
	{
		OnLine(FString());
		return;
	}
	FVillageLLMRequest Req;
	const FString Persona = Speaker->Persona.IsEmpty() ? FString::Printf(TEXT("You are %s, a villager."), *Speaker->DisplayName) : Speaker->Persona;
	Req.SystemPrompt = Persona + TEXT("\n\nIt is evening at the tavern and you are chatting with ") + ListenerName + TEXT(". ")
		+ TEXT("Tell them, in one short sentence in your own voice, this news about the traveller: \"") + Fact + TEXT("\". ")
		+ VillagePrompts::Rules(Speaker->DisplayName);
	Req.Messages.Add({TEXT("user"), TEXT("(go ahead and tell them)")});
	Req.SchemaJson = SchemaJson;
	Req.Priority = 1; // background: a player waiting for an answer always goes first
	Req.Tag = TEXT("gossip");
	Req.MaxTokens = 120;
	Submit(Req, [OnLine](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line;
		if (bOk)
		{
			Line = ParseResponse(Content).Dialogue;
			if (VillagePrompts::LeaksCharacter(Line))
			{
				Line.Reset(); // the caller uses a plain fallback line instead
			}
		}
		OnLine(Line);
	});
}

void UVillageDialogueSubsystem::RequestRemark(const AVillageCharacter* Speaker, const FString& Situation, TFunction<void(const FString&)> OnLine)
{
	if (!Speaker || !Backend)
	{
		OnLine(FString());
		return;
	}
	static TSharedPtr<FJsonObject> P;
	if (!P.IsValid())
	{
		FString Text;
		FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("prompts"), TEXT("life.json")));
		FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), P);
		if (!P.IsValid())
		{
			P = MakeShared<FJsonObject>();
		}
	}
	FString Template;
	P->TryGetStringField(TEXT("remark"), Template);
	FString Memory;
	if (const UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Memory = Mem->BuildPromptSection(Speaker->EntityID, TEXT("player"));
	}
	const FString Persona = Speaker->Persona.IsEmpty() ? FString::Printf(TEXT("You are %s, a villager."), *Speaker->DisplayName) : Speaker->Persona;
	FVillageLLMRequest Req;
	Req.SystemPrompt = Template.Replace(TEXT("{persona}"), *Persona).Replace(TEXT("{memory}"), *Memory).Replace(TEXT("{situation}"), *Situation)
		.Replace(TEXT("{rules}"), *VillagePrompts::Rules(Speaker->DisplayName));
	Req.Messages.Add({TEXT("user"), TEXT("(say it)")});
	Req.SchemaJson = SchemaJson;
	Req.Priority = 1;
	Req.Tag = TEXT("remark");
	Req.MaxTokens = 120;
	const FString Context = Req.SystemPrompt;
	Submit(Req, [OnLine, Context](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line = bOk ? TrimToSentences(ParseResponse(Content).Dialogue, 1) : FString();
		if (VillagePrompts::LeaksCharacter(Line) || VillagePrompts::Ungrounded(Line, Context).Num() > 0)
		{
			Line.Reset(); // nothing is better than an out-of-character or made-up line
		}
		OnLine(Line);
	});
}

namespace
{
	const TSharedPtr<FJsonObject>& LifePromptsD()
	{
		static TSharedPtr<FJsonObject> P;
		if (!P.IsValid())
		{
			FString Text;
			FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("prompts"), TEXT("life.json")));
			FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), P);
			if (!P.IsValid())
			{
				P = MakeShared<FJsonObject>();
			}
		}
		return P;
	}

	FString StoredReply(const FString& Line)
	{
		TSharedRef<FJsonObject> Stored = MakeShared<FJsonObject>();
		Stored->SetStringField(TEXT("dialogue"), Line);
		Stored->SetStringField(TEXT("emotion"), TEXT("neutral"));
		Stored->SetStringField(TEXT("audio_bark"), TEXT("grunt"));
		FString Out;
		FJsonSerializer::Serialize(Stored, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
		return Out;
	}
}

void UVillageDialogueSubsystem::SeedOpening(const FString& EntityId, const FString& Line)
{
	TArray<FVillageChatMessage>& H = History.FindOrAdd(EntityId);
	H.Add({TEXT("user"), TEXT("(you walk up to the player)")});
	H.Add({TEXT("assistant"), StoredReply(Line)});
	while (H.Num() > MaxHistoryMessages)
	{
		H.RemoveAt(0);
	}
}

void UVillageDialogueSubsystem::RequestGoodbye(const AVillageCharacter* Npc, const FString& Why, TFunction<void(const FString&)> OnLine)
{
	const TSharedPtr<FJsonObject>& P = LifePromptsD();
	TArray<FString> Fallback;
	P->TryGetStringArrayField(TEXT("goodbye_fallback"), Fallback);
	const FString Plain = Fallback.Num() > 0 ? Fallback[FMath::RandRange(0, Fallback.Num() - 1)] : FString(TEXT("I must be going."));
	if (!Npc || !Backend)
	{
		OnLine(Plain);
		return;
	}
	FString Words = Why;
	const TSharedPtr<FJsonObject>* Reasons = nullptr;
	if (P->TryGetObjectField(TEXT("leave_reasons"), Reasons))
	{
		(*Reasons)->TryGetStringField(Why, Words);
	}
	if (Why.StartsWith(TEXT("angry at player")))
	{
		P->TryGetStringField(TEXT("leave_reason_angry"), Words);
	}
	FString Note, Cue;
	P->TryGetStringField(TEXT("goodbye"), Note);
	P->TryGetStringField(TEXT("goodbye_cue"), Cue);
	FVillageAppraisal A;
	A.Notes = Note.Replace(TEXT("{why}"), *Words);
	FVillageLLMRequest Req;
	Req.SystemPrompt = BuildSystemPrompt(Npc, A);
	Req.Messages = History.FindOrAdd(Npc->EntityID);
	Req.Messages.Add({TEXT("user"), Cue});
	Req.SchemaJson = SchemaJson;
	Req.Tag = Npc->EntityID;
	FString Context = Req.SystemPrompt;
	for (const FVillageChatMessage& M : Req.Messages)
	{
		Context += TEXT(" ") + M.Content;
	}
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	const FString Id = Npc->EntityID;
	Submit(Req, [WeakThis, Id, Plain, Context, OnLine](bool bOk, const FString& Content, const FString& Error)
	{
		FString Line = bOk ? TrimToSentences(ParseResponse(Content).Dialogue, 2) : FString();
		if (Line.IsEmpty() || VillagePrompts::LeaksCharacter(Line) || VillagePrompts::Ungrounded(Line, Context).Num() > 0)
		{
			Line = Plain; // never a made-up or out-of-character last word
		}
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			TArray<FVillageChatMessage>& H = Self->History.FindOrAdd(Id);
			H.Add({TEXT("assistant"), StoredReply(Line)});
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] goodbye: %s"), *Id, *Line);
		OnLine(Line);
	});
}

void UVillageDialogueSubsystem::QueueBackgroundLoad(int32 Count)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FVillageLLMRequest Req;
		Req.SystemPrompt = TEXT("You are a villager. Answer in one sentence.");
		Req.Messages.Add({TEXT("user"), FString::Printf(TEXT("Tell me a long, rambling story about the village, version %d."), i)});
		Req.Priority = 1;
		Req.Tag = TEXT("background");
		Req.MaxTokens = 200; // ~2 s each, so the queue is visibly busy
		Submit(Req, [](bool, const FString&, const FString&) {});
	}
}

namespace
{
	/** Removes *actions*, (asides) and [notes]: NPCs speak, they do not narrate (spec V3). Mirrored in tools/village_prompts.py. */
	FString StripStageDirections(const FString& Text)
	{
		FString Out;
		int32 Depth = 0;
		bool bStar = false;
		for (const TCHAR C : Text)
		{
			if (C == TEXT('*')) bStar = !bStar;
			else if (C == TEXT('(') || C == TEXT('[')) ++Depth;
			else if (C == TEXT(')') || C == TEXT(']')) Depth = FMath::Max(0, Depth - 1);
			else if (Depth == 0 && !bStar) Out.AppendChar(C);
		}
		TArray<FString> Words;
		Out.ParseIntoArrayWS(Words);
		return FString::Join(Words, TEXT(" "));
	}
}

static FAutoConsoleCommand GTrimCmd(TEXT("village.Trim"), TEXT("village.Trim <text>: log the game's 3-sentence trim of a text (tests, spec V11)"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		const FString Text = FString::Join(Args, TEXT(" "));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Trim] %s => %s"), *Text, *UVillageDialogueSubsystem::TrimToSentences(Text, 3));
	}));

FString UVillageDialogueSubsystem::TrimToSentences(const FString& Text, int32 Max)
{
	auto IsMark = [](TCHAR C) { return C == TEXT('.') || C == TEXT('!') || C == TEXT('?') || C == TCHAR(0x2026); };
	int32 Sentences = 0;
	int32 i = 0;
	while (i < Text.Len())
	{
		if (!IsMark(Text[i]))
		{
			++i;
			continue;
		}
		int32 j = i;
		int32 Dots = 0;
		bool bOther = false;
		bool bEllipsisChar = false;
		while (j < Text.Len() && IsMark(Text[j]))
		{
			Dots += Text[j] == TEXT('.') ? 1 : 0;
			bOther |= Text[j] == TEXT('!') || Text[j] == TEXT('?');
			bEllipsisChar |= Text[j] == TCHAR(0x2026);
			++j;
		}
		const bool bEllipsis = !bOther && (Dots >= 2 || bEllipsisChar);
		const bool bBoundary = j >= Text.Len() || FChar::IsWhitespace(Text[j]);
		if (bBoundary && !bEllipsis && ++Sentences == Max && j < Text.Len())
		{
			return Text.Left(j);
		}
		i = j;
	}
	return Text;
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
	R.Dialogue = StripStageDirections(R.Dialogue);
	if (R.Dialogue.IsEmpty())
	{
		R.Error = TEXT("reply was only stage directions");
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
	// Cut only at a real sentence end: a run of . ! ? followed by a space or the end, but not an ellipsis (.. ... or U+2026),
	// which is a pause, not an end (spec V11: "You've been... rude" must not become "You've been...").
	R.Dialogue = TrimToSentences(R.Dialogue, 3);
	R.bOk = true;
	return R;
}

void UVillageDialogueSubsystem::ApplyActions(const AVillageCharacter* Npc, const FString& NpcId, const FVillageNPCResponse& R)
{
	// The game owns trust, memory, items and tasks (Appraise, UVillageQuestSubsystem). A 3B model emits actions in only
	// 0-25% of replies and sometimes wrongly, so anything it proposes is logged and ignored: it can never bypass the rules
	// (spec S5, S8, S9). A stronger model may be allowed to propose actions later, always validated by the game.
	for (const FVillageGameAction& A : R.Actions)
	{
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] ignored model action %s (the game decides)"), *NpcId, *A.Type);
	}
}

void UVillageDialogueSubsystem::Appraise(const FString& NpcId, const FString& NpcName, const FString& PlayerLine, TFunction<void(const FVillageAppraisal&)> Then)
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
	Req.Tag = NpcId;
	// NumCtx must stay equal to the dialogue call's: a different num_ctx makes Ollama reload the model (~6 s per switch).

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	Submit(Req, [WeakThis, NpcId, PlayerLine, Then](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		UVillageMemorySubsystem* Mem = Self ? Self->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		if (!Mem)
		{
			Then(FVillageAppraisal()); // never leave the dialogue UI waiting
			return;
		}

		FString Sentiment = TEXT("neutral"), Fact;
		double Importance = 0.0;
		TSharedPtr<FJsonObject> Obj;
		const bool bJudged = bOk && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Obj) && Obj.IsValid()
			&& Obj->TryGetStringField(TEXT("sentiment"), Sentiment);
		if (bJudged)
		{
			Obj->TryGetStringField(TEXT("memorable_fact"), Fact);
			Obj->TryGetNumberField(TEXT("importance"), Importance);
		}
		else
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] appraisal failed (%s); logging the raw line instead"), *NpcId, *Error);
			Sentiment = TEXT("neutral");
			Mem->AddFact(NpcId, FString::Printf(TEXT("The player said to me: \"%s\""), *PlayerLine.Left(120)), 2);
		}

		FVillageAppraisal Read = Self->ApplyRules(NpcId, PlayerLine, Sentiment, Fact, Importance, bJudged, nullptr);
		if (bJudged)
		{
			Obj->TryGetStringField(TEXT("act"), Read.Act);
			Obj->TryGetStringField(TEXT("about"), Read.About);
			Obj->TryGetStringField(TEXT("judgement"), Read.Judgement);
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] read: act=%s about=%s judgement=%s"), *NpcId, *Read.Act, *Read.About, *Read.Judgement);
		}
		Then(Read);
	});
}

FVillageAppraisal UVillageDialogueSubsystem::ApplyRules(const FString& NpcId, const FString& PlayerLine, const FString& Sentiment, const FString& Fact, double Importance, bool bJudged, const FVillagePlayerAction* Action)
{
	UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	if (!Mem)
	{
		return FVillageAppraisal();
	}
	// The game, not the model, decides what actually happened (spec S5, S7, S8, S9): items only change hands if the
	// player really holds them, kind words earn a capped amount per day, and an apology only repairs a grudge.
	UVillageInventorySubsystem* Inv = GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>();
	const FString Player = TEXT("player");
	const int32 TrustBefore = Mem->GetRelationship(NpcId, Player).Trust;
	FVillageGift Gift;
	if (Inv)
	{
		Gift = !Action ? Inv->ParseGift(PlayerLine, Player) : (Action->Kind == TEXT("give") ? Inv->MakeGift(Action->Items, Player) : FVillageGift());
	}
	const bool bVerified = Inv && Gift.Items.Num() > 0 && Gift.bVerified;

	FVillageAppraisal A;
	int32 Delta = 0;
	if (bVerified)
	{
		for (const TPair<FString, int32>& It : Gift.Items)
		{
			Inv->Transfer(Player, NpcId, It.Key, It.Value);
		}
		A.Sentiment = TEXT("generous");
		Delta = Inv->GiftTrust(Gift.Value); // deeds are not capped
		A.Notes = Inv->GiftNote(true, Gift.Items);
		Mem->AddFact(NpcId, Inv->GiftFact(Gift.Items), Inv->GiftFactImportance(), Delta);
	}
	else
	{
		if (Inv && Gift.Items.Num() > 0)
		{
			A.Notes = Inv->GiftNote(false, Gift.Items); // a claimed handover that never happened
		}
		A.Sentiment = Sentiment == TEXT("generous") ? TEXT("kind") : Sentiment; // generosity needs a verified handover
		Delta = Mem->AddWordTrust(NpcId, Player, VillagePrompts::SentimentDelta(A.Sentiment), VillagePrompts::WordTrustDailyCap());

		TArray<FString> Words;
		PlayerLine.ParseIntoArrayWS(Words);
		// Memorable by meaning (spec M3, M6): how the player treated the NPC is always remembered, however short the line
		// ("die!"); a neutral line only when it says something substantial (a name, an origin), so "hi" and small talk are
		// not memories, and neither are questions or unverified claims.
		const bool bQuestion = Fact.StartsWith(TEXT("The player asked"), ESearchCase::IgnoreCase) || Fact.Contains(TEXT("?"));
		const bool bTreatment = A.Sentiment != TEXT("neutral");
		if (bJudged && !Fact.TrimStartAndEnd().IsEmpty() && (bTreatment || Words.Num() > 3) && !bQuestion && Gift.Items.Num() == 0)
		{
			Mem->AddFact(NpcId, Fact, FMath::Max(static_cast<int32>(Importance), 4), Delta); // the model under-rates names and origins
		}
	}
	// tasks and trade: the game detects the intent and decides the outcome (VillageQuestSubsystem)
	FString QuestEvent;
	if (UVillageQuestSubsystem* Quests = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>())
	{
		const FVillageQuestResult Q = Action ? Quests->HandleAction(NpcId, Action->Kind, TrustBefore, Gift, Action->Items) : Quests->Handle(NpcId, PlayerLine, TrustBefore, Gift);
		A.Notes += Q.Notes;
		for (const TPair<FString, int32>& F : Q.Facts)
		{
			Mem->AddFact(NpcId, F.Key, F.Value, Q.bTrustOverride ? Q.TrustDelta : 0);
		}
		if (Q.bTrustOverride)
		{
			Delta = Q.TrustDelta; // a completed task replaces the plain gift trust
		}
		QuestEvent = Q.Event;
	}
	if (bVerified)
	{
		Mem->AddTrust(NpcId, Player, Delta);
	}
	const int32 Bonus = VillagePrompts::ApologyBonus(PlayerLine, TrustBefore, A.bApologised);
	if (Bonus != 0)
	{
		Mem->AddTrust(NpcId, Player, Bonus);
		Delta += Bonus;
	}
	const FString Source = Action ? FString::Printf(TEXT("action %s"), *Action->Kind) : FString::Printf(TEXT("judged %s"), *Sentiment);
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] appraisal: %s -> %s%s%s, trust %+d, event=%s, fact='%s'"), *NpcId, *Source, *A.Sentiment,
		A.bApologised ? TEXT(" + apology") : TEXT(""), bVerified ? TEXT(" + verified gift") : TEXT(""), Delta, *QuestEvent, *Fact);
	return A;
}

FString UVillageDialogueSubsystem::ActionLine(const FVillagePlayerAction& Action) const
{
	const UVillageQuestSubsystem* Q = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>();
	return Q ? Q->ActionLine(Action.Kind, Action.Items) : Action.Kind;
}

void UVillageDialogueSubsystem::RequestAction(const AVillageCharacter* Npc, const FVillagePlayerAction& Action, TFunction<void(const FVillageNPCResponse&)> OnDone)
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
	const FString Line = ActionLine(Action);
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] player (button %s): %s"), *Id, *Action.Kind, *Line);
	History.FindOrAdd(Id).Add({TEXT("user"), Line});

	// No judge call: the button already says what the player did, so the game goes straight to its rules and the model only
	// has to phrase the NPC's reaction (half the model calls of a typed line).
	const FVillageAppraisal Appraisal = ApplyRules(Id, Line, TEXT("neutral"), FString(), 0.0, true, &Action);
	SendDialogue(TWeakObjectPtr<const AVillageCharacter>(Npc), Id, Line, Appraisal, MoveTemp(OnDone));
}

// --- in-engine test hook ----------------------------------------------------------------------------------------------
// village.Say <entity> <line...>  runs the real conversation pipeline (judge, rules, reply, guard) against a placed NPC and
// logs the outcome as "[village.Say] ..." so tools/test_in_engine.py can check the C++ against the same expectations as
// tools/sim_npc.py. Only meaningful during PIE.
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"

static FAutoConsoleCommandWithWorldAndArgs GSayCmd(TEXT("village.Say"), TEXT("village.Say <entity> <line...>: talk to an NPC without the UI"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		UVillageDialogueSubsystem* D = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->EntityID == Args[0])
			{
				Target = *It;
			}
		}
		if (!D || !Target)
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[village.Say] no NPC with entity '%s' in this world"), *Args[0]);
			return;
		}
		TArray<FString> Rest(Args);
		Rest.RemoveAt(0);
		const FString Line = FString::Join(Rest, TEXT(" "));
		D->RequestDialogue(Target, Line, [Id = Args[0], Line](const FVillageNPCResponse& R)
		{
			UE_LOG(LogVillageLLM, Log, TEXT("[village.Say] %s | %s | %s | %s"), *Id, *Line, *R.Emotion, *R.Dialogue);
		});
	}));

static FAutoConsoleCommandWithWorldAndArgs GBgLoadCmd(TEXT("village.BgLoad"), TEXT("village.BgLoad <n>: queue n background LLM requests (queue test)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UVillageDialogueSubsystem* D = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		if (D)
		{
			D->QueueBackgroundLoad(Args.Num() > 0 ? FCString::Atoi(*Args[0]) : 5);
		}
	}));

// village.Act <entity> <give|ask_work|accept|decline|buy|sell> [item qty]: press a dialogue button without the UI.
static FAutoConsoleCommandWithWorldAndArgs GActCmd(TEXT("village.Act"), TEXT("village.Act <entity> <kind> [item qty]: press a dialogue button"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (!World || Args.Num() < 2)
		{
			return;
		}
		UVillageDialogueSubsystem* D = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
		AVillageCharacter* Target = nullptr;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			if (It->EntityID == Args[0])
			{
				Target = *It;
			}
		}
		if (!D || !Target)
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[village.Act] no NPC with entity '%s' in this world"), *Args[0]);
			return;
		}
		FVillagePlayerAction Action;
		Action.Kind = Args[1];
		if (Args.Num() >= 3)
		{
			Action.Items.Add({Args[2], Args.Num() >= 4 ? FMath::Max(1, FCString::Atoi(*Args[3])) : 1});
		}
		const FString Line = D->ActionLine(Action);
		D->RequestAction(Target, Action, [Id = Args[0], Kind = Args[1], Line](const FVillageNPCResponse& R)
		{
			UE_LOG(LogVillageLLM, Log, TEXT("[village.Act] %s | %s | %s | %s | %s"), *Id, *Kind, *Line, *R.Emotion, *R.Dialogue);
		});
	}));

// village.List <entity> <give|buy|sell>: what the dialogue's item lists would show.
static FAutoConsoleCommandWithWorldAndArgs GListCmd(TEXT("village.List"), TEXT("village.List <entity> <give|buy|sell>: log the rows behind a dialogue item list"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		UGameInstance* GI = World ? World->GetGameInstance() : nullptr;
		UVillageQuestSubsystem* Q = GI ? GI->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		if (!Q || !Mem || Args.Num() < 2)
		{
			return;
		}
		TArray<FString> Parts;
		for (const FVillageItemRow& Row : Q->ListItems(Args[0], Args[1], Mem->GetRelationship(Args[0], TEXT("player")).Trust))
		{
			Parts.Add(FString::Printf(TEXT("%s x%d"), *Row.Item, Row.Max));
		}
		UE_LOG(LogVillageLLM, Log, TEXT("[village.List] %s %s | %s"), *Args[0], *Args[1], Parts.Num() ? *FString::Join(Parts, TEXT(", ")) : TEXT("(nothing)"));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.List] pending %s | %s"), *Args[0], *Q->PendingKind(Args[0]));
	}));
