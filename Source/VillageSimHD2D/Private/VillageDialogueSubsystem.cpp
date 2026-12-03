#include "VillageDialogueSubsystem.h"
#include "VillageCommissionSubsystem.h"
#include "VillageDialogueLog.h"
#include "VillageData.h"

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

DEFINE_LOG_CATEGORY(LogVillageLLM);

// UVillageDialogueSubsystem, part 1 of 4: a player's line from judge to reply (appraisal, game rules, reply prompt, output
// guards, buttons). The queue, the background lines and the console commands are in VillageDialogue{Queue,Background,Commands}.cpp.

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
	// the dialogue bridge: the player's talk goes to the conversation system in Python (VillageDialogueBridge.cpp)
	BridgeUrl = FPlatformMisc::GetEnvironmentVariable(TEXT("VILLAGE_DIALOGUE_BRIDGE")).TrimStartAndEnd();
	BridgeUrl.RemoveFromEnd(TEXT("/"));
	if (IsBridged())
	{
		UE_LOG(LogVillageLLM, Log, TEXT("dialogue bridge: %s (the player's talk is answered there)"), *BridgeUrl);
	}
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

FString UVillageDialogueSubsystem::BuildBrief(const AVillageCharacter* Npc) const
{
	if (!Npc)
	{
		return FString();
	}
	const FString File = TEXT("prompts/brief.json");
	const TSharedPtr<FJsonObject> B = VillageData::Json(File);
	if (!B.IsValid())
	{
		return FString();
	}
	auto Str = [&B, &File](const TCHAR* K) { return VillageData::Str(B, K, File); };
	const UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr;
	const UVillageQuestSubsystem* Quests = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
	const UVillageCommissionSubsystem* Commissions = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;

	auto DisplayNameOf = [Npc](const FString& EntityId) -> FString
	{
		if (EntityId.IsEmpty() || !Npc->GetWorld())
		{
			return EntityId;
		}
		for (TActorIterator<AVillageCharacter> It(Npc->GetWorld()); It; ++It)
		{
			if (!It->IsPlayerControlled() && It->EntityID == EntityId && !It->DisplayName.IsEmpty())
			{
				return It->DisplayName;
			}
		}
		return EntityId;
	};

	const int32 Day = Mem ? Mem->GetDay() : 1;
	const float Hour = Mem ? Mem->GetHour() : 8.0f;
	const FVillageAcquaintance Acq = Mem ? Mem->GetAcquaintance(Npc->EntityID, TEXT("player")) : FVillageAcquaintance();
	const FVillageRelationship Rel = Mem ? Mem->GetRelationship(Npc->EntityID, TEXT("player")) : FVillageRelationship();
	const FString Who = Acq.Name.IsKnown() ? Acq.Name.Value : FString(TEXT("the traveller"));

	TArray<FString> Lines;
	Lines.Add(Str(TEXT("header")));

	FString SelfPlace, SelfDoing;
	if (Life)
	{
		Life->BriefPlaceAndDoing(Npc->EntityID, SelfPlace, SelfDoing);
	}
	if (SelfPlace.IsEmpty())
	{
		SelfPlace = TEXT("in the village");
	}
	Lines.Add(Str(TEXT("now")).Replace(TEXT("{day}"), *FString::FromInt(Day))
		.Replace(TEXT("{period}"), *VillagePrompts::PeriodName(Hour))
		.Replace(TEXT("{place}"), *SelfPlace)
		.Replace(TEXT("{doing}"), *SelfDoing));

	if (Acq.Conversations <= 0)
	{
		Lines.Add(Str(TEXT("player_first")));
	}
	else
	{
		const FString FirstWhen = VillagePrompts::When(Acq.FirstMetDay > 0 ? Acq.FirstMetDay : Day, Day, false);
		const FString LastWhen = VillagePrompts::When(Acq.LastMetDay > 0 ? Acq.LastMetDay : Day, Day, false);
		Lines.Add(Str(TEXT("player_met"))
			.Replace(TEXT("{player}"), *Who)
			.Replace(TEXT("{first_when}"), *FirstWhen)
			.Replace(TEXT("{count}"), *FString::FromInt(Acq.Conversations + 1))
			.Replace(TEXT("{last_when}"), *LastWhen));
	}

	if (!Acq.Name.IsKnown())
	{
		Lines.Add(Str(TEXT("name_unknown")));
	}
	else if (Acq.Name.IsTold())
	{
		Lines.Add(Str(TEXT("name_told"))
			.Replace(TEXT("{name}"), *Acq.Name.Value)
			.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Name) : TEXT("earlier today"))));
	}
	else
	{
		Lines.Add(Str(TEXT("name_heard"))
			.Replace(TEXT("{name}"), *Acq.Name.Value)
			.Replace(TEXT("{teller}"), *DisplayNameOf(Acq.Name.Source))
			.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Name) : TEXT("earlier today"))));
	}

	if (!Acq.Origin.IsKnown() && !Acq.Purpose.IsKnown())
	{
		Lines.Add(Str(TEXT("both_unknown")));
	}
	else
	{
		if (Acq.Origin.IsTold())
		{
			Lines.Add(Str(TEXT("origin_told"))
				.Replace(TEXT("{origin}"), *Acq.Origin.Value)
				.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Origin) : TEXT("earlier today"))));
		}
		else if (Acq.Origin.IsHeard())
		{
			Lines.Add(Str(TEXT("origin_heard"))
				.Replace(TEXT("{origin}"), *Acq.Origin.Value)
				.Replace(TEXT("{teller}"), *DisplayNameOf(Acq.Origin.Source))
				.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Origin) : TEXT("earlier today"))));
		}
		if (Acq.Purpose.IsTold())
		{
			Lines.Add(Str(TEXT("purpose_told"))
				.Replace(TEXT("{purpose}"), *Acq.Purpose.Value)
				.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Purpose) : TEXT("earlier today"))));
		}
		else if (Acq.Purpose.IsHeard())
		{
			Lines.Add(Str(TEXT("purpose_heard"))
				.Replace(TEXT("{purpose}"), *Acq.Purpose.Value)
				.Replace(TEXT("{teller}"), *DisplayNameOf(Acq.Purpose.Source))
				.Replace(TEXT("{when}"), *(Mem ? Mem->FieldWhen(Npc->EntityID, Acq.Purpose) : TEXT("earlier today"))));
		}
	}

	bool bHasHeard = Acq.Name.IsHeard() || Acq.Origin.IsHeard() || Acq.Purpose.IsHeard();
	TArray<FString> Between;
	if (Quests)
	{
		const FString Job = Quests->BriefJobLine(Npc->EntityID);
		if (!Job.IsEmpty())
		{
			Between.Add(Job);
		}
	}
	if (Commissions)
	{
		if (const auto Word = Commissions->IncomingWord(Npc->EntityID); Word.IsSet())
		{
			Between.Add(Str(TEXT("between_message")).Replace(TEXT("{sender}"), *Commissions->DisplayName(Word->From)));
		}
		const FString CWork = Commissions->WorkSection(Npc->EntityID).TrimStartAndEnd();
		if (!CWork.IsEmpty())
		{
			Between.Add(CWork);
		}
	}
	if (Life)
	{
		const FString TPromise = Life->BriefTogetherPromise(Npc->EntityID);
		if (!TPromise.IsEmpty())
		{
			Between.Add(TPromise);
		}
	}
	if (Mem)
	{
		if (const TArray<FVillageMemoryFact>* Facts = Mem->GetFacts(Npc->EntityID))
		{
			for (const FVillageMemoryFact& F : *Facts)
			{
				if (!F.To.IsEmpty())
				{
					Between.Add(F.Fact);
				}
				else if (F.Hops > 0 || !F.Source.IsEmpty() || F.Kind == TEXT("heard") || !VillagePrompts::HeardParts(F.Fact).Key.IsEmpty())
				{
					bHasHeard = true;
				}
			}
		}
	}

	Lines.Add(Str(bHasHeard ? TEXT("heard_some") : TEXT("heard_none")).Replace(TEXT("{player}"), *Who));

	if (Between.Num() == 0)
	{
		Lines.Add(Str(TEXT("between_none")));
	}
	else
	{
		const FString ItemT = Str(TEXT("between_item"));
		for (const FString& W : Between)
		{
			Lines.Add(ItemT.Replace(TEXT("{what}"), *W));
		}
	}

	if (const FConversationHook* Hook = EnsureConversationHook(Npc); Hook && Hook->bActiveForBrief && !Hook->Sentence.IsEmpty())
	{
		const FString MindT = Str(TEXT("on_your_mind"));
		if (!MindT.IsEmpty())
		{
			Lines.Add(MindT.Replace(TEXT("{hook}"), *Hook->Sentence));
		}
	}

	if (Life)
	{
		const FString Neigh = Life->BriefNeighboursLines(Npc->EntityID);
		if (!Neigh.IsEmpty())
		{
			Lines.Add(Neigh);
		}
	}

	FString Out = FString::Join(Lines, TEXT("\n")) + TEXT("\n");
	// What the villager sells and buys, with stock and the game's prices (moved into the brief, T-050).
	if (Quests)
	{
		Out += Quests->GoodsSection(Npc->EntityID, Rel.Trust);
	}
	if (Mem)
	{
		Out += Mem->BuildFactsOnlySection(Npc->EntityID);
	}
	return Out;
}

void UVillageDialogueSubsystem::RecordVariety(const FString& EntityID, bool bOpener, bool bFarewell, const FString& Dialogue)
{
	if (EntityID.IsEmpty() || Dialogue.TrimStartAndEnd().IsEmpty())
	{
		return;
	}
	auto PushRecent = [](TArray<FString>& List, const FString& Line)
	{
		List.Add(Line);
		while (List.Num() > MaxRecentVariety)
		{
			List.RemoveAt(0);
		}
	};
	if (bOpener)
	{
		PushRecent(RecentOpeners.FindOrAdd(EntityID), Dialogue);
	}
	if (bFarewell)
	{
		PushRecent(RecentFarewells.FindOrAdd(EntityID), Dialogue);
	}
}

namespace
{
	FString CapSentence(FString Text)
	{
		Text = Text.TrimStartAndEnd();
		if (Text.IsEmpty())
		{
			return Text;
		}
		Text = Text.Left(1).ToUpper() + Text.Mid(1);
		if (!Text.EndsWith(TEXT(".")) && !Text.EndsWith(TEXT("!")) && !Text.EndsWith(TEXT("?")) && !Text.EndsWith(TEXT("\"")))
		{
			Text += TEXT(".");
		}
		return Text;
	}

	TArray<FString> ExtractHookKeywords(const FString& Sentence, const FString& SkipNameA, const FString& SkipNameB)
	{
		static const TSet<FString> Stop = {
			TEXT("about"), TEXT("after"), TEXT("agreed"), TEXT("also"), TEXT("and"), TEXT("any"), TEXT("are"), TEXT("around"),
			TEXT("ask"), TEXT("asked"), TEXT("because"), TEXT("been"), TEXT("before"), TEXT("being"), TEXT("between"), TEXT("bring"),
			TEXT("brings"), TEXT("brought"), TEXT("came"), TEXT("come"), TEXT("could"), TEXT("day"), TEXT("days"), TEXT("did"), TEXT("does"), TEXT("done"),
			TEXT("earlier"), TEXT("else"), TEXT("ever"), TEXT("everything"), TEXT("first"), TEXT("for"), TEXT("from"), TEXT("gave"),
			TEXT("give"), TEXT("good"), TEXT("got"), TEXT("had"), TEXT("has"), TEXT("have"), TEXT("having"), TEXT("heard"),
			TEXT("here"), TEXT("her"), TEXT("him"), TEXT("his"), TEXT("how"), TEXT("into"), TEXT("its"), TEXT("just"),
			TEXT("last"), TEXT("late"), TEXT("left"), TEXT("like"), TEXT("look"), TEXT("looking"), TEXT("made"), TEXT("make"),
			TEXT("many"), TEXT("meet"), TEXT("met"), TEXT("more"), TEXT("morning"), TEXT("most"), TEXT("must"), TEXT("never"),
			TEXT("new"), TEXT("night"), TEXT("none"), TEXT("not"), TEXT("nothing"), TEXT("now"), TEXT("other"), TEXT("our"),
			TEXT("out"), TEXT("over"), TEXT("own"), TEXT("people"), TEXT("person"), TEXT("player"), TEXT("please"), TEXT("promised"),
			TEXT("remember"), TEXT("said"), TEXT("say"), TEXT("says"), TEXT("she"), TEXT("some"), TEXT("someone"), TEXT("something"),
			TEXT("still"), TEXT("such"), TEXT("talk"), TEXT("talked"), TEXT("tell"), TEXT("told"), TEXT("than"), TEXT("thank"),
			TEXT("that"), TEXT("the"), TEXT("their"), TEXT("them"), TEXT("then"), TEXT("there"), TEXT("these"), TEXT("they"),
			TEXT("this"), TEXT("those"), TEXT("through"), TEXT("time"), TEXT("today"), TEXT("together"), TEXT("tomorrow"), TEXT("too"),
			TEXT("took"), TEXT("traveller"), TEXT("traveler"), TEXT("very"), TEXT("want"), TEXT("wanted"), TEXT("was"), TEXT("way"),
			TEXT("well"), TEXT("went"), TEXT("were"), TEXT("what"), TEXT("when"), TEXT("where"), TEXT("which"), TEXT("while"),
			TEXT("who"), TEXT("why"), TEXT("will"), TEXT("with"), TEXT("word"), TEXT("would"), TEXT("yesterday"), TEXT("yet"),
			TEXT("you"), TEXT("your"), TEXT("yourself")
		};
		TSet<FString> Skip;
		auto AddSkip = [&Skip](const FString& Name)
		{
			TArray<FString> Parts;
			Name.ToLower().ParseIntoArrayWS(Parts);
			for (const FString& P : Parts) { Skip.Add(P); }
		};
		AddSkip(SkipNameA);
		AddSkip(SkipNameB);

		TArray<FString> Tokens, Out;
		FString Clean;
		for (const TCHAR C : Sentence.ToLower())
		{
			Clean.AppendChar(FChar::IsAlnum(C) ? C : TEXT(' '));
		}
		Clean.ParseIntoArrayWS(Tokens);
		for (const FString& T : Tokens)
		{
			if (T.Len() < 3 || Stop.Contains(T) || Skip.Contains(T))
			{
				continue;
			}
			// Keep 3-letter content nouns (e.g. ore, ale) and >= 4-char words.
			if (T.Len() >= 4 || T == TEXT("ore") || T == TEXT("ale") || T == TEXT("axe") || T == TEXT("job"))
			{
				Out.AddUnique(T);
			}
		}
		return Out;
	}

	bool ReplyRaisesHook(const FString& Dialogue, const TArray<FString>& Keywords)
	{
		if (Dialogue.IsEmpty() || Keywords.Num() == 0)
		{
			return false;
		}
		FString Clean;
		for (const TCHAR C : Dialogue.ToLower())
		{
			Clean.AppendChar(FChar::IsAlnum(C) ? C : TEXT(' '));
		}
		TArray<FString> Words;
		Clean.ParseIntoArrayWS(Words);
		for (const FString& W : Words)
		{
			for (const FString& K : Keywords)
			{
				if (W == K || (W.Len() >= 4 && K.Len() >= 4 && (W.StartsWith(K) || K.StartsWith(W)) && FMath::Abs(W.Len() - K.Len()) <= 2))
				{
					return true;
				}
			}
		}
		return false;
	}
}

const UVillageDialogueSubsystem::FConversationHook* UVillageDialogueSubsystem::EnsureConversationHook(const AVillageCharacter* Npc) const
{
	if (!Npc || Npc->EntityID.IsEmpty())
	{
		return nullptr;
	}
	const FString& Id = Npc->EntityID;
	const UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const int32 CurConvId = Mem ? Mem->CurrentConversationId(Id) : 0;
	if (CurConvId <= 0)
	{
		return nullptr;
	}
	if (const FConversationHook* Existing = ConversationHooks.Find(Id))
	{
		if (Existing->ConversationId == CurConvId)
		{
			return Existing;
		}
	}

	const UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr;
	const UVillageQuestSubsystem* Quests = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
	const UVillageCommissionSubsystem* Commissions = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;
	const int32 Day = Mem ? Mem->GetDay() : 1;
	const FVillageAcquaintance Acq = Mem ? Mem->GetAcquaintance(Id, TEXT("player")) : FVillageAcquaintance();
	const FString Who = Acq.Name.IsKnown() ? Acq.Name.Value : FString(TEXT("the traveller"));
	const FString WhoCap = Who.Left(1).ToUpper() + Who.Mid(1);

	TMap<FString, double> Traits, Values;
	FString MoodLabel = TEXT("content");
	if (Life)
	{
		Life->TraitsAndMood(Id, Traits, Values, MoodLabel);
	}

	struct FCandidate
	{
		FString Type;
		FString Key;
		FString Sentence;
		double Salience = 0.0;
		bool bPriorDay = false;
		bool bStrong = false;
	};
	TArray<FCandidate> Candidates;

	// 1. Open promise or job between them.
	if (Quests && Quests->HasActiveTask(Id))
	{
		const FString Job = CapSentence(Quests->BriefJobLine(Id));
		if (!Job.IsEmpty())
		{
			Candidates.Add({TEXT("open_work"), TEXT("hook:job:") + Job.Left(40), Job, 0.08, Acq.LastMetDay > 0 && Acq.LastMetDay < Day, true});
		}
	}
	if (Life)
	{
		const FString Tog = CapSentence(Life->BriefTogetherPromise(Id));
		if (!Tog.IsEmpty())
		{
			Candidates.Add({TEXT("open_work"), TEXT("hook:together:") + Tog.Left(40), Tog, 0.06, false, false});
		}
	}
	if (Commissions)
	{
		if (const auto Word = Commissions->IncomingWord(Id); Word.IsSet())
		{
			const FString Msg = FString::Printf(TEXT("%s asked %s to bring you word, and it has not reached you yet."),
				*Commissions->DisplayName(Word->From), *Who);
			Candidates.Add({TEXT("open_work"), TEXT("hook:comm_in:") + Word->From, Msg, 0.05, false, false});
		}
	}
	if (Mem)
	{
		for (const TPair<int32, FString>& PM : Mem->PendingMessages(Id))
		{
			const FString Msg = FString::Printf(TEXT("You promised %s to pass their word along, and have not done so yet."), *Who);
			Candidates.Add({TEXT("open_work"), TEXT("hook:promise:") + FString::FromInt(PM.Key), Msg, 0.06, false, false});
			break;
		}
	}

	// 2. Something the player told or gave last time (prior conversations only).
	if (Mem && Acq.Conversations > 0)
	{
		if (Acq.Purpose.IsTold() && (Acq.Purpose.Day < Day || Acq.LastMetDay >= Acq.Purpose.Day))
		{
			const FString When = Mem->FieldWhen(Id, Acq.Purpose);
			const FString Line = FString::Printf(TEXT("%s told you %s that they are here %s."), *WhoCap, *When, *Acq.Purpose.Value);
			Candidates.Add({TEXT("told_player"), TEXT("hook:acq:purpose"), Line, 0.14, Acq.Purpose.Day < Day, true});
		}
		if (Acq.Origin.IsTold() && (Acq.Origin.Day < Day || Acq.LastMetDay >= Acq.Origin.Day))
		{
			const FString When = Mem->FieldWhen(Id, Acq.Origin);
			const FString Line = FString::Printf(TEXT("%s told you %s that they come from %s."), *WhoCap, *When, *Acq.Origin.Value);
			Candidates.Add({TEXT("told_player"), TEXT("hook:acq:origin"), Line, 0.08, Acq.Origin.Day < Day, false});
		}
		if (const TArray<FVillageMemoryFact>* Facts = Mem->GetFacts(Id))
		{
			for (const FVillageMemoryFact& F : *Facts)
			{
				const bool bPriorConvo = CurConvId <= 0 ? (F.Day < Day || F.ConversationId > 0) : (F.ConversationId != CurConvId);
				if (!bPriorConvo || !F.To.IsEmpty() || !F.Source.IsEmpty() || F.Hops > 0)
				{
					continue;
				}
				if (F.Kind != TEXT("said") && F.Kind != TEXT("did") && F.Kind != TEXT("legacy"))
				{
					continue;
				}
				if (F.Kind == TEXT("said") && VillagePrompts::LeaksCharacter(F.Quote))
				{
					continue;
				}
				if (F.Kind == TEXT("did") && Quests && Quests->HasActiveTask(Id) && F.Event.Contains(TEXT("agreed")))
				{
					continue;
				}
				FString Body = Mem->RenderRecord(Id, F, false);
				if (F.Kind == TEXT("said") && !F.Quote.IsEmpty())
				{
					const TArray<FString> QuoteSents = VillagePrompts::Sentences(F.Quote);
					if (QuoteSents.Num() >= 2)
					{
						TArray<FString> FirstWords;
						QuoteSents[0].ParseIntoArrayWS(FirstWords);
						if (FirstWords.Num() <= 6)
						{
							FString Rest;
							for (int32 qi = 1; qi < QuoteSents.Num(); ++qi)
							{
								Rest += (Rest.IsEmpty() ? TEXT("") : TEXT(" ")) + QuoteSents[qi].TrimStartAndEnd();
							}
							if (!Rest.IsEmpty())
							{
								Body = FString::Printf(TEXT("%s told you: \"%s\""), *WhoCap, *Rest);
							}
						}
					}
				}
				if (Body.IsEmpty())
				{
					continue;
				}
				const FString When = VillagePrompts::When(F.Day, Day, false);
				const FString WhenCap = When.IsEmpty() ? FString(TEXT("Earlier")) : (When.Left(1).ToUpper() + When.Mid(1));
				const FString Line = CapSentence(WhenCap + TEXT(", ") + Body);
				TArray<FString> QuoteWords;
				F.Quote.ParseIntoArrayWS(QuoteWords);
				const double Sal = FMath::Clamp(F.Importance * 0.015 + (F.Kind == TEXT("did") ? 0.05 : 0.0) + (QuoteWords.Num() >= 10 ? 0.05 : 0.0), 0.0, 0.18);
				const bool bStrong = (F.Valence != 0 || F.Importance >= 6);
				Candidates.Add({TEXT("told_player"), FString::Printf(TEXT("hook:rec:%s:%d:%s"), *F.Kind, F.Day, *Body.Left(28)), Line, Sal, F.Day < Day, bStrong});
			}
		}
	}

	// 3. Real gossip it holds about the player.
	if (Mem)
	{
		bool bHadGossipFact = false;
		if (const TArray<FVillageMemoryFact>* Facts = Mem->GetFacts(Id))
		{
			for (const FVillageMemoryFact& F : *Facts)
			{
				if (F.Kind != TEXT("heard") && F.Source.IsEmpty() && F.Hops == 0)
				{
					continue;
				}
				const FString Body = Mem->RenderRecord(Id, F, false);
				if (Body.IsEmpty())
				{
					continue;
				}
				bHadGossipFact = true;
				const FString When = VillagePrompts::When(F.Day, Day, false);
				const FString WhenCap = When.IsEmpty() ? FString(TEXT("Earlier")) : (When.Left(1).ToUpper() + When.Mid(1));
				const FString Line = CapSentence(WhenCap + TEXT(", ") + Body);
				const bool bStrong = (FMath::Abs(F.Valence) >= 5 || F.Importance >= 6);
				Candidates.Add({TEXT("gossip"), FString::Printf(TEXT("hook:gossip:%s:%s"), *F.Source, *Body.Left(28)), Line, 0.08, F.Day < Day, bStrong});
			}
		}
		if (!bHadGossipFact)
		{
			if (Acq.Name.IsHeard())
			{
				const FString Teller = Mem->DisplayNameForRecord(Id, Acq.Name.Source);
				const FString When = Mem->FieldWhen(Id, Acq.Name);
				const FString Line = FString::Printf(TEXT("%s told you %s that this traveller's name is %s."), *Teller, *When, *Acq.Name.Value);
				Candidates.Add({TEXT("gossip"), TEXT("hook:gossip:name"), Line, 0.04, Acq.Name.Day < Day, false});
			}
			else if (Acq.Origin.IsHeard())
			{
				const FString Teller = Mem->DisplayNameForRecord(Id, Acq.Origin.Source);
				const FString When = Mem->FieldWhen(Id, Acq.Origin);
				const FString Line = FString::Printf(TEXT("%s told you %s that this traveller comes from %s."), *Teller, *When, *Acq.Origin.Value);
				Candidates.Add({TEXT("gossip"), TEXT("hook:gossip:origin"), Line, 0.04, Acq.Origin.Day < Day, false});
			}
		}
	}

	// 4. A real event from its day (life log).
	if (Life)
	{
		for (const UVillageLifeSubsystem::FHookDayEvent& Ev : Life->DayEvents(Id))
		{
			Candidates.Add({TEXT("day_event"), Ev.Key, CapSentence(Ev.Sentence), Ev.Salience, false, false});
		}
	}

	// Score candidates via data/hooks.json (traits + current mood; never a fixed type order).
	const TSharedPtr<FJsonObject> HookCfg = VillageData::Json(TEXT("data/hooks.json"));
	const double MinScore = HookCfg.IsValid() && HookCfg->HasField(TEXT("min_score")) ? HookCfg->GetNumberField(TEXT("min_score")) : 0.35;
	const double RepeatPenalty = HookCfg.IsValid() && HookCfg->HasField(TEXT("repeat_penalty")) ? HookCfg->GetNumberField(TEXT("repeat_penalty")) : 0.45;
	const double JitterRange = HookCfg.IsValid() && HookCfg->HasField(TEXT("jitter_range")) ? HookCfg->GetNumberField(TEXT("jitter_range")) : 0.06;
	const TSharedPtr<FJsonObject>* TypesObj = nullptr;
	if (HookCfg.IsValid())
	{
		HookCfg->TryGetObjectField(TEXT("types"), TypesObj);
	}
	const TSet<FString>* AlreadyRaised = RaisedHookKeys.Find(Id);

	double BestScore = MinScore - 1e-6;
	const FCandidate* Best = nullptr;
	for (const FCandidate& C : Candidates)
	{
		const TSharedPtr<FJsonObject>* TypeCfg = nullptr;
		double Score = C.Salience;
		if (TypesObj && (*TypesObj)->TryGetObjectField(C.Type, TypeCfg) && TypeCfg->IsValid())
		{
			double Base = 0.0;
			if ((*TypeCfg)->TryGetNumberField(TEXT("base"), Base))
			{
				Score += Base;
			}
			const TSharedPtr<FJsonObject>* TW = nullptr;
			if ((*TypeCfg)->TryGetObjectField(TEXT("trait_weights"), TW))
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*TW)->Values)
				{
					const double* TVal = Traits.Find(P.Key);
					Score += (TVal ? *TVal : 0.5) * P.Value->AsNumber();
				}
			}
			const TSharedPtr<FJsonObject>* MB = nullptr;
			if ((*TypeCfg)->TryGetObjectField(TEXT("mood_boosts"), MB))
			{
				double Boost = 0.0;
				if ((*MB)->TryGetNumberField(MoodLabel, Boost))
				{
					Score += Boost;
				}
			}
			double Extra = 0.0;
			if (C.bPriorDay && ((*TypeCfg)->TryGetNumberField(TEXT("stale_day_bonus"), Extra) || (*TypeCfg)->TryGetNumberField(TEXT("prior_day_bonus"), Extra)))
			{
				Score += Extra;
			}
			if (C.bStrong && ((*TypeCfg)->TryGetNumberField(TEXT("salience_bonus"), Extra) || (*TypeCfg)->TryGetNumberField(TEXT("strong_bonus"), Extra)))
			{
				Score += Extra;
			}
			if (C.Type == TEXT("gossip") && MoodLabel != TEXT("uneasy") && MoodLabel != TEXT("irritable") && MoodLabel != TEXT("scared"))
			{
				double SecPen = 0.0;
				if ((*TypeCfg)->TryGetNumberField(TEXT("secret_penalty"), SecPen))
				{
					const double* SVal = Values.Find(TEXT("secrets"));
					Score -= SecPen * (SVal ? *SVal : 0.0);
				}
			}
			if (C.Type == TEXT("day_event") && Acq.Conversations <= 0)
			{
				double FirstPen = 0.0;
				if ((*TypeCfg)->TryGetNumberField(TEXT("first_meeting_penalty"), FirstPen))
				{
					Score -= FirstPen;
				}
			}
		}
		if (AlreadyRaised && AlreadyRaised->Contains(C.Key))
		{
			Score -= RepeatPenalty;
		}
		const FString SeedStr = FString::Printf(TEXT("%s|%s|%d|%d|%s"), *Id, *Who, Day, Acq.Conversations, *C.Key);
		const uint32 Hash = FCrc::StrCrc32(*SeedStr);
		const double Unit = (static_cast<double>(Hash % 10001u) / 5000.0) - 1.0;
		Score += Unit * JitterRange;

		if (Score >= MinScore && (!Best || Score > BestScore))
		{
			BestScore = Score;
			Best = &C;
		}
	}

	FConversationHook Chosen;
	Chosen.ConversationId = CurConvId;
	if (Best)
	{
		Chosen.Key = Best->Key;
		Chosen.Kind = Best->Type;
		Chosen.Sentence = Best->Sentence;
		Chosen.Keywords = ExtractHookKeywords(Best->Sentence, Who, Npc->DisplayName);
		Chosen.bActiveForBrief = true;
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] conversation hook (%s, %.2f, mood=%s): %s"),
			*Id, *Chosen.Kind, BestScore, *MoodLabel, *Chosen.Sentence);
	}
	if (CurConvId > 0)
	{
		return &ConversationHooks.Add(Id, MoveTemp(Chosen));
	}
	return Best ? &ConversationHooks.Add(Id, MoveTemp(Chosen)) : nullptr;
}

void UVillageDialogueSubsystem::AdvanceHookForNewTurn(const FString& EntityID)
{
	if (FConversationHook* Hook = ConversationHooks.Find(EntityID))
	{
		if (Hook->PromptedReplies >= 1 && (Hook->bRaised || Hook->PromptedReplies >= 2))
		{
			Hook->bActiveForBrief = false;
		}
	}
}

void UVillageDialogueSubsystem::ObserveHookReply(const FString& EntityID, const FString& Dialogue)
{
	if (FConversationHook* Hook = ConversationHooks.Find(EntityID))
	{
		++Hook->PromptedReplies;
		if (!Hook->bRaised && Hook->bActiveForBrief && ReplyRaisesHook(Dialogue, Hook->Keywords))
		{
			Hook->bRaised = true;
			if (!Hook->Key.IsEmpty())
			{
				RaisedHookKeys.FindOrAdd(EntityID).Add(Hook->Key);
			}
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] hook raised in reply %d (%s)"), *EntityID, Hook->PromptedReplies, *Hook->Key);
		}
	}
}

FString UVillageDialogueSubsystem::BuildSystemPrompt(const AVillageCharacter* Npc, const FVillageAppraisal& Appraisal) const
{
	FString Persona = Npc->Persona.IsEmpty()
		? FString::Printf(TEXT("You are %s, a villager."), *Npc->DisplayName)
		: Npc->Persona;
	if (!Npc->EntityID.IsEmpty())
	{
		const UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		const FVillageAcquaintance Acq = Mem ? Mem->GetAcquaintance(Npc->EntityID, TEXT("player")) : FVillageAcquaintance();
		TSet<FString> KnownAcq;
		if (Acq.Name.IsKnown()) { KnownAcq.Add(TEXT("name")); }
		if (Acq.Origin.IsKnown()) { KnownAcq.Add(TEXT("origin")); }
		if (Acq.Purpose.IsKnown()) { KnownAcq.Add(TEXT("purpose")); }
		FConversationVoice& VoiceState = ConversationVoices.FindOrAdd(Npc->EntityID);
		const FString Voice = VillagePrompts::VoiceBlock(Npc->EntityID, Acq.Conversations <= 0, !Appraisal.bEnds, KnownAcq, VoiceState.SampleIndices, VoiceState.PartingIndex, VoiceState.CuriousKey);
		if (!Voice.IsEmpty())
		{
			Persona += TEXT("\n") + Voice;
		}
	}
	const FString Brief = BuildBrief(Npc);
	FString Work;
	if (const UVillageQuestSubsystem* Q = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>())
	{
		Work = Q->WorkSection(Npc->EntityID); // the work it really has for the player (spec T12)
	}
	if (const auto* Commissions = Npc->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>())
	{
		Work += Commissions->WorkSection(Npc->EntityID);
	}
	// how the villager feels right now, from its life (spec LG4): empty when content
	FString Mood;
	if (const UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		Mood = Life->MoodLine(Npc->EntityID) + Life->BeliefLine(Npc->EntityID); // and what it thinks of the player, and why (spec TH4)
	}
	FString HookCue;
	if (!Appraisal.bEnds)
	{
		if (const FConversationHook* Hook = EnsureConversationHook(Npc); Hook && Hook->bActiveForBrief && !Hook->Sentence.IsEmpty())
		{
			const FString File = TEXT("prompts/brief.json");
			if (const TSharedPtr<FJsonObject> B = VillageData::Json(File); B.IsValid())
			{
				const FString CueT = VillageData::Str(B, TEXT("on_your_mind_cue"), File);
				if (!CueT.IsEmpty())
				{
					HookCue = TEXT("\n") + CueT.Replace(TEXT("{hook}"), *Hook->Sentence).TrimEnd();
				}
			}
		}
	}
	// The reply prompt starts with the brief (T-050, design §3), replacing the separate never_met/met_before, neighbours, goods and NOW lines it duplicates.
	return Brief + TEXT("\n") + Persona + TEXT("\n\n") + Work + VillageCapabilities::AbilitiesLine() + Mood + VillagePrompts::JustNow(Appraisal.Sentiment, Appraisal.bApologised)
		+ Appraisal.Notes + TEXT("\n") + VillagePrompts::Rules(Npc->DisplayName) + HookCue;
}

VillagePrompts::FClaimCheckInput UVillageDialogueSubsystem::BuildClaimCheckInput(const AVillageCharacter* Npc, const FString& PlayerLine, const FString& ExtraContext) const
{
	VillagePrompts::FClaimCheckInput In;
	if (!Npc)
	{
		return In;
	}
	In.SpeakerEntityId = Npc->EntityID;
	In.SpeakerName = Npc->DisplayName;
	In.People = PeopleOf(Npc->GetWorld());
	In.Brief = BuildBrief(Npc);
	FString StatsSource = ExtraContext.IsEmpty() ? In.Brief : (In.Brief + TEXT("\n") + ExtraContext);
	if (const UVillageQuestSubsystem* Quests = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr)
	{
		const FString Work = Quests->WorkSection(Npc->EntityID);
		TArray<FString> WorkLines;
		Work.ParseIntoArrayLines(WorkLines, true);
		for (const FString& WL : WorkLines)
		{
			if (WL.StartsWith(TEXT("YOUR WORK FOR THE PLAYER:")))
			{
				StatsSource += TEXT("\n") + WL;
			}
		}
	}

	const UVillageMemorySubsystem* Mem = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr;
	if (Mem)
	{
		const FVillageAcquaintance Acq = Mem->GetAcquaintance(Npc->EntityID, TEXT("player"));
		In.PlayerKnownName = Acq.Name.Value;
		In.bHasHeard = Acq.Name.IsHeard() || Acq.Origin.IsHeard() || Acq.Purpose.IsHeard();
		TArray<FString> SaidQuotes;
		if (const TArray<FVillageMemoryFact>* Facts = Mem->GetFacts(Npc->EntityID))
		{
			for (const FVillageMemoryFact& F : *Facts)
			{
				const bool bHeard = F.Kind == TEXT("heard") || !F.Source.IsEmpty() || F.Hops > 0 || !VillagePrompts::HeardParts(F.Fact).Key.IsEmpty();
				if (bHeard)
				{
					In.bHasHeard = true;
				}
				if (!F.Quote.IsEmpty())
				{
					SaidQuotes.Add(F.Quote);
				}
			}
		}
		In.AllPlayerSaidText = FString::Join(SaidQuotes, TEXT(" "));
	}

	if (const TArray<FVillageChatMessage>* H = History.Find(Npc->EntityID))
	{
		for (const FVillageChatMessage& M : *H)
		{
			if (M.Role == TEXT("user") && !M.Content.StartsWith(TEXT("(")))
			{
				In.CurrentConvPlayerLines.Add(M.Content);
			}
		}
	}
	if (!PlayerLine.IsEmpty())
	{
		In.CurrentConvPlayerLines.AddUnique(PlayerLine);
	}
	for (const FString& L : In.CurrentConvPlayerLines)
	{
		In.AllPlayerSaidText += TEXT(" ") + L;
	}
	if (!ExtraContext.IsEmpty())
	{
		In.AllPlayerSaidText += TEXT(" ") + ExtraContext;
	}

	if (Npc->GetWorld())
	{
		TSet<FString> SpeakerHere;
		if (Life && Life->Find(Npc->EntityID))
		{
			SpeakerHere = Life->PlacesHereOf(Npc->EntityID);
		}
		for (TActorIterator<AVillageCharacter> It(Npc->GetWorld()); It; ++It)
		{
			if (It->IsPlayerControlled() || It->EntityID == Npc->EntityID || It->DisplayName.IsEmpty())
			{
				continue;
			}
			bool bSamePlace = false;
			if (Life && SpeakerHere.Num() > 0 && Life->Find(It->EntityID))
			{
				for (const FString& P : Life->PlacesHereOf(It->EntityID))
				{
					if (SpeakerHere.Contains(P))
					{
						bSamePlace = true;
						break;
					}
				}
			}
			if (!bSamePlace)
			{
				In.AbsentPeople.AddUnique(It->DisplayName);
				TArray<FString> Parts;
				It->DisplayName.ParseIntoArrayWS(Parts);
				if (Parts.Num() > 1 && Parts.Last().Len() >= 3)
				{
					In.AbsentPeople.AddUnique(Parts.Last());
				}
			}
		}
	}

	if (const TSharedPtr<FJsonObject> ItemsDoc = VillageData::Json(TEXT("data/items.json")))
	{
		const TSharedPtr<FJsonObject>* ItemsObj = nullptr;
		if (ItemsDoc->TryGetObjectField(TEXT("items"), ItemsObj) && ItemsObj->IsValid())
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& Pair : (*ItemsObj)->Values)
			{
				const TSharedPtr<FJsonObject> Def = Pair.Value.IsValid() ? Pair.Value->AsObject() : nullptr;
				if (!Def.IsValid()) { continue; }
				TArray<FString> Aliases;
				Def->TryGetStringArrayField(TEXT("aliases"), Aliases);
				for (const FString& Al : Aliases)
				{
					In.ItemAliases.Add({Al.ToLower(), Pair.Key});
				}
			}
			In.ItemAliases.Sort([](const TPair<FString, FString>& A, const TPair<FString, FString>& B) { return A.Key.Len() > B.Key.Len(); });
		}
	}
	VillagePrompts::PopulateBriefItemStats(StatsSource, In.ItemAliases, In.BriefOutOfStockItems, In.BriefItemNumbers);
	return In;
}

void UVillageDialogueSubsystem::RequestDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	if (Npc && IsBridged())
	{
		if (UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
		{
			Life->ConversationStarted(Npc->EntityID); // the villager stops to talk, as with the game's own dialogue
		}
		BridgeSay(Npc, PlayerLine, FString(), MoveTemp(OnDone));
		return;
	}
	if (!Npc || !Backend)
	{
		FVillageNPCResponse Fail;
		Fail.Dialogue = TEXT("...");
		Fail.Error = TEXT("no NPC or backend");
		OnDone(Fail);
		return;
	}

	const FString Id = Npc->EntityID;
	if (UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Mem->NoteConversationLine(Id, PlayerLine);
	}
	if (UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		Life->ConversationStarted(Id);
	}
	if (auto* Commissions = Npc->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>())
	{
		Commissions->PlayerMeets(Id);
		if (const auto Word = Commissions->IncomingWord(Id); Word.IsSet())
		{
			const FString File = TEXT("prompts/relay.json");
			const auto Prompt = VillageData::Json(File);
			FVillageLLMRequest Req;
			Req.SystemPrompt = VillageData::Str(Prompt, TEXT("system"), File);
			FJsonSerializer::Serialize(VillageData::Obj(Prompt, TEXT("schema"), File).ToSharedRef(),
				TJsonWriterFactory<>::Create(&Req.SchemaJson));
			const FString Sender = Commissions->DisplayName(Word->From);
			Req.Messages.Add({TEXT("user"), FString::Printf(TEXT("Sender: %s\nRecipient: %s\nOriginal message: %s\nCourier's line: %s"),
				*Sender, *Npc->DisplayName, *Word->Text, *PlayerLine)});
			Req.Tag = Id;
			Req.Temperature = 0.0f;
			Req.MaxTokens = 192;
			Submit(Req, [Self = TWeakObjectPtr<UVillageDialogueSubsystem>(this), Target = TWeakObjectPtr<const AVillageCharacter>(Npc),
				Id, Cid = Word->Id, PlayerLine, OnDone](bool bOk, const FString& Content, const FString&)
			{
				const AVillageCharacter* N = Target.Get();
				if (!Self.IsValid() || !N || !N->GetWorld())
				{
					OnDone(FVillageNPCResponse());
					return;
				}
				FString Notes, OwnWords = PlayerLine;
				TSharedPtr<FJsonObject> Read;
				FString Relay;
				if (bOk && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Read) && Read
					&& Read->TryGetStringField(TEXT("relay"), Relay) && Relay != TEXT("none"))
				{
					static const TMap<FString, FVillageCommissions::ERelay> Classes = {
						{TEXT("faithful"), FVillageCommissions::ERelay::Faithful}, {TEXT("softened"), FVillageCommissions::ERelay::Softened},
						{TEXT("embellished"), FVillageCommissions::ERelay::Embellished}, {TEXT("twisted"), FVillageCommissions::ERelay::Twisted}};
					FVillageCommissions::FReading Reading;
					FString Heard;
					auto* C = N->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>();
					if (const auto* Class = Classes.Find(Relay); Class && C && Read->TryGetStringField(TEXT("heard"), Heard)
						&& Read->TryGetStringField(TEXT("sentiment"), Reading.Sentiment) && Read->TryGetStringField(TEXT("act"), Reading.Act)
						&& Read->TryGetStringField(TEXT("about"), Reading.About) && Read->TryGetStringField(TEXT("judgement"), Reading.Judgement))
					{
						Notes = C->DeliverWord(Id, Cid, *Class, Heard.TrimStartAndEnd().Replace(TEXT("\n"), TEXT(" ")), Reading);
						OwnWords.Reset();
						FString Aside;
						if (Read->TryGetStringField(TEXT("player_aside"), Aside) && Aside != PlayerLine
							&& PlayerLine.Contains(Aside, ESearchCase::CaseSensitive)) { OwnWords = Aside; }
					}
				}
				Self->ContinueDialogue(N, PlayerLine, OwnWords, Notes, OnDone);
			});
			return;
		}
	}
	ContinueDialogue(Npc, PlayerLine, PlayerLine, FString(), MoveTemp(OnDone));
}

void UVillageDialogueSubsystem::ContinueDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, const FString& OwnWords,
	const FString& Notes, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	const FString Id = Npc->EntityID;
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] player: %s"), *Id, *PlayerLine);
	TArray<FVillageChatMessage>& Hist = History.FindOrAdd(Id);
	Hist.Add({TEXT("user"), PlayerLine});

	// Judge first (~0.3 s), then answer: the reply is written knowing how the player just behaved and what the updated
	// trust is, and the game can pick the emotion itself.
	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	TWeakObjectPtr<const AVillageCharacter> WeakNpc(Npc);
	if (OwnWords.IsEmpty())
	{
		FVillageAppraisal Read;
		Read.Notes = Notes;
		SendDialogue(WeakNpc, Id, PlayerLine, Read, MoveTemp(OnDone));
		return;
	}
	Appraise(Id, Npc->DisplayName, OwnWords, [WeakThis, WeakNpc, Id, PlayerLine, OwnWords, Notes, OnDone](const FVillageAppraisal& Appraisal)
	{
		// what the player said is an event in the villager's life: a threat frightens or angers it, kindness cheers it (spec LG3)
		if (const AVillageCharacter* N = WeakNpc.Get())
		{
			if (UVillageLifeSubsystem* Life = N->GetWorld() ? N->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
			{
				const double Moved = Life->PlayerLine(Id, Appraisal.Sentiment, Appraisal.Act, Appraisal.About, Appraisal.Judgement);
				// spec M10 (E71): how memorable the line is follows how much it moved this villager, never less than the judge said
				const int32 Imp = FVillageLife::MemoryImportance(Appraisal.FactImportance, Moved);
				UVillageMemorySubsystem* Mem = N->GetGameInstance() ? N->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
				if (Mem && !Appraisal.Fact.IsEmpty() && Imp > Appraisal.FactImportance)
				{
					UE_LOG(LogVillageLLM, Log, TEXT("[%s] the line moved %s (%.2f): remembered at %d, not %d"), *Id, *Id, Moved, Imp, Appraisal.FactImportance);
					Mem->AddFact(Id, Appraisal.Fact, Imp, Appraisal.FactValence);
				}
			}
		}
		if (UVillageDialogueSubsystem* Self = WeakThis.Get())
		{
			FVillageAppraisal Read = Appraisal;
			Read.Notes += Notes;
			Self->AfterJudged(WeakNpc.Get(), Id, OwnWords, Read);
			Self->AdvanceHookForNewTurn(Id);
			Self->SendDialogue(WeakNpc, Id, PlayerLine, Read, OnDone);
		}
	});
}

void UVillageDialogueSubsystem::AfterJudged(const AVillageCharacter* Npc, const FString& Id, const FString& PlayerLine, FVillageAppraisal& Read)
{
	// asked to do something with the player (spec A5): the villager's life decides, before anything is said; agreeing is a promise
	if (UVillageLifeSubsystem* Life = Npc && Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		bool bSetsOff = false;
		if (!Read.Asked.Cap.IsEmpty() && !Read.Asked.IsQuests()) // the trade and job rules ran in ApplyRules
		{
			VillageCapabilities::FHandlerArgs Args;
			Args.World = Npc->GetWorld();
			Args.NpcId = Id;
			Args.Line = PlayerLine;
			Args.About = Read.About;
			Args.Asked = Read.Asked;
			const VillageCapabilities::FHandlerResult R = VillageCapabilities::Dispatch(Args); // its system decides (spec A6)
			Read.Notes += R.Note;
			Read.bAgreed = R.bAccepted;
			bSetsOff = R.bSetsOff;
		}
		if (bSetsOff)
		{
			Read.bEnds = true;
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] agreed to do something with the player: the conversation ends after this reply"), *Id);
		}
	}
	// the player taking leave (spec C6): words in data, not the model; the reply is a farewell and the box closes after it
	if (const UVillageQuestSubsystem* Q = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>(); Q && Q->IsFarewell(PlayerLine))
	{
		Read.Notes += Q->FarewellNote();
		Read.bEnds = true;
		UE_LOG(LogVillageLLM, Log, TEXT("[%s] the player says goodbye: the conversation ends after this reply"), *Id);
	}
}

void UVillageDialogueSubsystem::SendDialogue(TWeakObjectPtr<const AVillageCharacter> WeakNpc, const FString& Id, const FString& PlayerLine,
	const FVillageAppraisal& Appraisal, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	const FString Sentiment = Appraisal.Sentiment;
	const bool bEnds = Appraisal.bEnds;
	const AVillageCharacter* Npc = WeakNpc.Get();
	if (!Npc || !Backend)
	{
		FVillageNPCResponse Fail;
		Fail.Dialogue = TEXT("...");
		Fail.Error = TEXT("NPC went away");
		OnDone(Fail);
		return;
	}

	if (FConversationHook* Hook = ConversationHooks.Find(Id); Hook && bEnds)
	{
		Hook->bActiveForBrief = false;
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
	const TArray<VillagePrompts::FPersonRole> People = PeopleOf(Npc->GetWorld());
	const FString Speaker = Npc->DisplayName;
	TSet<FString> Here; // where it may truly say it is (spec V14)
	const bool bKnowsWhere = Npc->GetWorld() && Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() && Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>()->Find(Id);
	if (bKnowsWhere)
	{
		Here = Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>()->PlacesHereOf(Id);
	}
	const TArray<TPair<FString, FString>> PlaceForms = FVillageLife::PlaceForms();
	TArray<FString> Facts; // what it remembers, for the 'you told me' check (spec G7)
	if (MemNow)
	{
		if (const TArray<FVillageMemoryFact>* Fs = MemNow->GetFacts(Id))
		{
			for (const FVillageMemoryFact& F : *Fs)
			{
				if (!F.Source.IsEmpty() && F.Kind == TEXT("heard"))
				{
					const FString Teller = MemNow->DisplayNameForRecord(Id, F.Source);
					const FString Body = !F.Quote.IsEmpty() && F.Event.IsEmpty() ? F.Quote : F.Event;
					Facts.Add(FString::Printf(TEXT("I heard from %s: %s"), *Teller, *Body));
				}
				else
				{
					Facts.Add(F.Fact);
				}
			}
		}
	}
	// what the game holds it to now (spec V12): agreed this turn, a shared activity under way, a quote or job offer waiting, a job
	// taken, a message not yet passed on. A promise in the reply must be one of these.
	TSet<FString> Backed;
	if (Appraisal.bAgreed && !Appraisal.Asked.Cap.IsEmpty())
	{
		Backed.Add(Appraisal.Asked.Cap);
	}
	if (const UVillageLifeSubsystem* LifeNow = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		if (const FVillageLife::FVillager* V = LifeNow->Find(Id); V && V->bHasTogether)
		{
			Backed.Add(VillageCapabilities::CapOf(TEXT("life.") + V->Together.Kind));
		}
	}
	if (Quests)
	{
		const FString Pend = Quests->PendingKind(Id);
		const FString Ev = Appraisal.QuestEvent;
		if (Pend == TEXT("buy") || Ev == TEXT("quoted") || Ev == TEXT("traded"))
		{
			Backed.Add(VillageCapabilities::CapOf(TEXT("quests.buy")));
		}
		if (Pend == TEXT("sell") || Ev == TEXT("quoted") || Ev == TEXT("traded"))
		{
			Backed.Add(VillageCapabilities::CapOf(TEXT("quests.sell")));
		}
		if (Pend == TEXT("task") || Quests->HasActiveTask(Id) || Ev == TEXT("offered") || Ev == TEXT("accepted") || Ev == TEXT("completed") || Ev == TEXT("delivered"))
		{
			Backed.Add(VillageCapabilities::CapOf(TEXT("quests.ask_work")));
		}
	}
	if (MemNow && MemNow->PendingMessages(Id).Num() > 0)
	{
		Backed.Add(VillageCapabilities::CapOf(TEXT("gossip.pass_message")));
	}
	Backed.Remove(FString());
	// a where-question the game answered: the reply may not add places, ways or creatures the answer does not have (spec K1)
	const FString WhereKnown = Appraisal.Asked.Kind == TEXT("where") ? Appraisal.Notes + TEXT(" ") + PlayerLine : FString();
	const FString QuestEventNow = Appraisal.QuestEvent; // a job offered this turn must be stated (spec T17)
	const bool bFirstMeeting = !MemNow || MemNow->GetAcquaintance(Id, TEXT("player")).Conversations <= 0;
	const bool bIsOpener = !Req.Messages.ContainsByPredicate([](const FVillageChatMessage& M) { return M.Role == TEXT("assistant"); });
	const bool bIsFarewell = bEnds;
	TArray<FString> AvoidRepeatLines;
	if (bIsOpener)
	{
		if (const TArray<FString>* PrevOpeners = RecentOpeners.Find(Id))
		{
			AvoidRepeatLines.Append(*PrevOpeners);
		}
	}
	if (bIsFarewell)
	{
		if (const TArray<FString>* PrevFarewells = RecentFarewells.Find(Id))
		{
			AvoidRepeatLines.Append(*PrevFarewells);
		}
	}
	const VillagePrompts::FClaimCheckInput ClaimIn = BuildClaimCheckInput(Npc, PlayerLine, Notes);
	auto MadeUp = [WeakQuests, Id, TrustNow, Notes, Asked, People, Speaker, Here, bKnowsWhere, PlaceForms, Facts, Backed, WhereKnown, QuestEventNow, bFirstMeeting, ClaimIn](const FString& Text, const FString& Ctx)
	{
		TArray<FString> Made = VillageCapabilities::PromiseMismatches(Text, Backed); // a promise the game does not back (spec V12)
		if (bFirstMeeting)
		{
			Made.Append(VillagePrompts::FirstMeetingMismatches(Text)); // familiarity in a first meeting (spec CV1)
		}
		Made.Append(VillagePrompts::PlayerMentions(Text)); // 'the player' for the person it talks to (spec V15)
		if (!WhereKnown.IsEmpty())
		{
			Made.Append(VillagePrompts::WhereMismatches(Text, WhereKnown));
		}
		Made.Append(VillagePrompts::Ungrounded(Text, Ctx));
		Made.Append(VillagePrompts::RoleMismatches(Text, People, Speaker)); // a known person in a role not theirs (spec V13)
		Made.Append(VillagePrompts::ToldByMismatches(Text, Facts)); // the player 'told' it what another villager did (spec G7)
		if (bKnowsWhere)
		{
			for (const FString& P : VillagePrompts::WrongPlaces(Text, Here, PlaceForms)) // somewhere it is not (spec V14)
			{
				Made.Add(FString::Printf(TEXT("being at %s (you are not there)"), *FVillageLife::PlaceDisplay(P)));
			}
		}
		if (const UVillageQuestSubsystem* Q = WeakQuests.Get())
		{
			Made.Append(Q->PriceMismatches(Text, Id, TrustNow, Notes, Asked));
			Made.Append(Q->JobMismatches(Text, Id, Notes));
			Made.Append(Q->OfferOmissions(Text, Id, QuestEventNow));
		}
		Made.Append(VillagePrompts::ClaimMismatches(ClaimIn, Text));
		return Made;
	};
	const FString PlayerSaidCtx = ClaimIn.AllPlayerSaidText;
	FString Context = Req.SystemPrompt;
	for (const FVillageChatMessage& M : Req.Messages)
	{
		Context += TEXT(" ") + M.Content;
	}

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	const FVillageLLMCallback FinishFinal = [WeakThis, WeakNpc, Id, Sentiment, bEnds, bIsOpener, bIsFarewell, OnDone, Context, MadeUp, bFirstMeeting, PlayerSaidCtx](bool bOk, const FString& Content, const FString& Error)
	{
		FVillageNPCResponse R;
		R.bEndsConversation = bEnds;
		if (bOk)
		{
			R = ParseResponse(Content);
			R.bEndsConversation = bEnds;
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
		else if (VillagePrompts::LeaksCharacter(R.Dialogue, PlayerSaidCtx))
		{
			// Output guard (spec V4): the retry also broke character, so never show it. The villager's own unsure line
			// replaces it, and its actions are dropped.
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] guard: replacing out-of-character reply: %s"), *Id, *R.Dialogue);
			R.Dialogue = VillagePrompts::UnsureLineFor(Id, Id.Len() + R.Dialogue.Len());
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
			if (Kept.IsEmpty() && bFirstMeeting)
			{
				const FString Scrubbed = VillagePrompts::ScrubFirstMeeting(R.Dialogue);
				if (MadeUp(Scrubbed, Context).Num() == 0)
				{
					Kept = Scrubbed;
				}
			}
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] guard: removed made-up numbers, names, prices, jobs or promises from: %s"), *Id, *R.Dialogue);
			R.Dialogue = Kept.IsEmpty() ? VillagePrompts::UnsureLineFor(Id, Id.Len() + R.Dialogue.Len()) : Kept;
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
				Self->RecordVariety(Id, bIsOpener, bIsFarewell, R.Dialogue);
				Self->ObserveHookReply(Id, R.Dialogue);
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
		if (R.bEndsConversation)
		{
			if (UVillageDialogueSubsystem* Self = WeakThis.Get())
			{
				if (UVillageMemorySubsystem* MemMut = Self->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
				{
					MemMut->MarkConversationEnding(Id);
				}
			}
		}
	};

	// spec V16: when every sentence of the retried reply made something up, removing them would leave nothing that fits the moment
	// (after a gift: "I'd rather not put a number on it"): one more try, told to say it plainly, before the unsure line
	const FVillageLLMCallback Finish = [WeakThis, Req, FinishFinal, Context, MadeUp, Id, PlayerSaidCtx](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->Backend && bOk)
		{
			const FString D = ParseResponse(Content).Dialogue;
			const TArray<FString> Made = D.IsEmpty() || VillagePrompts::LeaksCharacter(D, PlayerSaidCtx) ? TArray<FString>() : MadeUp(D, Context);
			bool bAllBad = Made.Num() > 0;
			for (const FString& S : VillagePrompts::Sentences(D))
			{
				bAllBad = bAllBad && MadeUp(S, Context).Num() > 0;
			}
			if (bAllBad)
			{
				UE_LOG(LogVillageLLM, Log, TEXT("[%s] every sentence of the retried reply made something up; asking once more to say it plainly"), *Id);
				FVillageLLMRequest Rescue = Req;
				Rescue.SystemPrompt += TEXT("\n") + VillagePrompts::UngroundedNote(Made) + TEXT("\n") + VillagePrompts::RescueNote();
				Self->Submit(Rescue, FinishFinal);
				return;
			}
		}
		FinishFinal(bOk, Content, Error);
	};

	// A 3B model occasionally returns valid JSON with an empty dialogue (~1 in 80 in tools/sim_npc.py). One quick retry
	// beats a "*stares silently*" and a lost turn (the player's introduction would never reach reflection).
	// The same single retry covers an out-of-character reply (output guard, spec V4): the second attempt is told what went wrong.
	Submit(Req, [WeakThis, Req, Finish, FinishFinal, Context, MadeUp, AvoidRepeatLines, PlayerSaidCtx](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		if (Self && Self->Backend && bOk)
		{
			const FString Dialogue = ParseResponse(Content).Dialogue;
			const bool bLeak = !Dialogue.IsEmpty() && VillagePrompts::LeaksCharacter(Dialogue, PlayerSaidCtx);
			const TArray<FString> Made = Dialogue.IsEmpty() || bLeak ? TArray<FString>() : MadeUp(Dialogue, Context);
			const FString Repeat = !Dialogue.IsEmpty() ? VillagePrompts::RepeatMismatch(Dialogue, AvoidRepeatLines) : FString();
			if (Dialogue.IsEmpty() || bLeak || Made.Num() > 0 || !Repeat.IsEmpty())
			{
				UE_LOG(LogVillageLLM, Log, TEXT("%s; retrying once"),
					bLeak ? TEXT("reply broke character")
					: (Made.Num() > 0 ? TEXT("reply made up numbers, names, prices, jobs or promises")
					: (!Repeat.IsEmpty() ? TEXT("reply repeated a recent opener or farewell") : TEXT("empty dialogue"))));
				FVillageLLMRequest Retry = Req;
				if (bLeak)
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::GuardRetryNote();
				}
				else if (Made.Num() > 0)
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::UngroundedNote(Made);
				}
				if (!Repeat.IsEmpty())
				{
					Retry.SystemPrompt += TEXT("\n") + VillagePrompts::RepeatNote(Repeat);
				}
				Self->Submit(Retry, Finish);
				return;
			}
		}
		FinishFinal(bOk, Content, Error); // a first reply that needed no retry
	});
}

// --- request queue ------------------------------------------------------------------------------------------------------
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

TArray<VillagePrompts::FPersonRole> UVillageDialogueSubsystem::PeopleOf(UWorld* World)
{
	TArray<VillagePrompts::FPersonRole> Out;
	for (TActorIterator<AVillageCharacter> It(World); It; ++It)
	{
		if (!It->IsPlayerControlled() && !It->DisplayName.IsEmpty() && !Out.ContainsByPredicate([&It](const VillagePrompts::FPersonRole& P) { return P.Name == It->DisplayName; }))
		{
			Out.Add(VillagePrompts::PersonRole(It->EntityID, It->DisplayName));
		}
	}
	return Out;
}

static FAutoConsoleCommandWithWorldAndArgs GRolesCmd(TEXT("village.Roles"), TEXT("village.Roles <speaker entity> <text>: log what the role check (spec V13) finds in a text"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		if (Args.Num() < 2)
		{
			return;
		}
		FString Speaker;
		for (TActorIterator<AVillageCharacter> It(World); It; ++It)
		{
			Speaker = It->EntityID == Args[0] && !It->IsPlayerControlled() ? It->DisplayName : Speaker;
		}
		TArray<FString> Words(Args);
		Words.RemoveAt(0);
		const FString Text = FString::Join(Words, TEXT(" "));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Roles] %s | %s => %s"), *Args[0], *Text,
			*FString::Join(VillagePrompts::RoleMismatches(Text, UVillageDialogueSubsystem::PeopleOf(World), Speaker), TEXT("; ")));
	}));

static FAutoConsoleCommandWithWorldAndArgs GShareCmd(TEXT("village.Share"), TEXT("village.Share <teller> <listener> <importance> <valence> <about> <hops>: log whether the teller wants to tell it (spec G6)"),
	FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
	{
		const UVillageLifeSubsystem* L = World ? World->GetSubsystem<UVillageLifeSubsystem>() : nullptr;
		if (!L || Args.Num() < 6)
		{
			return;
		}
		const FVillageLife::FShare S = L->ShareChoice(Args[0], Args[1], FCString::Atoi(*Args[2]), FCString::Atoi(*Args[3]), Args[4], FCString::Atoi(*Args[5]));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Share] %s %s %.4f %s | %s"), *Args[0], *Args[1], S.Score, S.bShare ? TEXT("yes") : TEXT("no"), *S.Why);
	}));

static FAutoConsoleCommand GToldCmd(TEXT("village.Told"), TEXT("village.Told <fact>|<fact>|...||<text>: log what the 'you told me' check (spec G7) finds"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		FString All = FString::Join(Args, TEXT(" ")), FactsPart, Text;
		if (!All.Split(TEXT("||"), &FactsPart, &Text))
		{
			return;
		}
		TArray<FString> Facts;
		FactsPart.ParseIntoArray(Facts, TEXT("|"));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Told] %s => %s"), *Text.TrimStartAndEnd(), *FString::Join(VillagePrompts::ToldByMismatches(Text.TrimStartAndEnd(), Facts), TEXT("; ")));
	}));

static FAutoConsoleCommand GPlacesCmd(TEXT("village.Places"), TEXT("village.Places <x> <y> <text>: log the place claims (spec V14) a villager standing at x,y would be caught making"),
	FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
	{
		if (Args.Num() < 3)
		{
			return;
		}
		const double Pos[2] = {FCString::Atod(*Args[0]), FCString::Atod(*Args[1])};
		TArray<FString> Words(Args);
		Words.RemoveAt(0, 2);
		const FString Text = FString::Join(Words, TEXT(" "));
		UE_LOG(LogVillageLLM, Log, TEXT("[village.Places] %s | %s => %s"), *Args[0], *Text,
			*FString::Join(VillagePrompts::WrongPlaces(Text, FVillageLife::PlacesHere(Pos), FVillageLife::PlaceForms()), TEXT(",")));
	}));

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
	TSet<FString> Excluded;
	const UWorld* World = GetGameInstance()->GetWorld();
	const auto* Commissions = World ? World->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;
	if (!Commissions || !Commissions->OfferedBy(NpcId)) { Excluded.Add(TEXT("carry")); }
	Req.SystemPrompt = VillagePrompts::AppraisalPrompt(NpcName, Excluded);
	// Only the player's words: showing the NPC's (often suspicious) reply biased the judgement towards "rude".
	Req.Messages.Add({TEXT("user"), FString::Printf(TEXT("Player said: \"%s\""), *PlayerLine)});
	Req.SchemaJson = VillagePrompts::AppraisalSchema(Excluded);
	Req.Temperature = 0.0f;
	Req.MaxTokens = 160; // the reading includes request and target (spec A7)
	Req.Tag = NpcId;
	// NumCtx must stay equal to the dialogue call's: a different num_ctx makes Ollama reload the model (~6 s per switch).

	TWeakObjectPtr<UVillageDialogueSubsystem> WeakThis(this);
	Submit(Req, [WeakThis, NpcId, NpcName, PlayerLine, Then](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageDialogueSubsystem* Self = WeakThis.Get();
		UVillageMemorySubsystem* Mem = Self ? Self->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
		if (!Mem)
		{
			Then(FVillageAppraisal()); // never leave the dialogue UI waiting
			return;
		}

		TSharedPtr<FJsonObject> Obj;
		const bool bJudged = bOk && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Obj) && Obj.IsValid()
			&& Obj->HasField(TEXT("act"));
		FString RawAct, RawAddressee, RawTellsField = TEXT("none"), RawTellsValue;
		FString About = TEXT("nothing"), Request = TEXT("none"), Target;
		if (bJudged)
		{
			Obj->TryGetStringField(TEXT("act"), RawAct);
			Obj->TryGetStringField(TEXT("addressee"), RawAddressee);
			const TSharedPtr<FJsonObject>* TellsObj = nullptr;
			if (Obj->TryGetObjectField(TEXT("tells"), TellsObj) && TellsObj && (*TellsObj).IsValid())
			{
				(*TellsObj)->TryGetStringField(TEXT("field"), RawTellsField);
				(*TellsObj)->TryGetStringField(TEXT("value"), RawTellsValue);
			}
			Obj->TryGetStringField(TEXT("about"), About);
			Obj->TryGetStringField(TEXT("request"), Request);
			Obj->TryGetStringField(TEXT("target"), Target);
		}
		else
		{
			UE_LOG(LogVillageLLM, Warning, TEXT("[%s] appraisal failed (%s); logging the raw line instead"), *NpcId, *Error);
			Mem->AddFact(NpcId, FString::Printf(TEXT("The player said to me: \"%s\""), *PlayerLine.Left(120)), 2);
		}
		const VillagePrompts::FAppraisalOutcome Outcome = bJudged
			? VillagePrompts::ResolveAppraisal(NpcName, PlayerLine, RawAct, RawAddressee, RawTellsField, RawTellsValue)
			: VillagePrompts::FAppraisalOutcome();

		// what the player asks it to do (spec A7): the judge's reading resolved against real places and items; the phrase lists
		// when the judge reads none or failed; a waiting trade offer keeps its follow-ups (T15)
		const UVillageQuestSubsystem* QuestsNow = Self->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>();
		const VillageCapabilities::FResolved Asked = VillageCapabilities::Resolve(Request, Target, PlayerLine,
			QuestsNow && !QuestsNow->PendingKind(NpcId).IsEmpty(), Self->GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>(), QuestsNow,
			VillageCapabilities::People(Self->GetGameInstance()->GetWorld(), NpcId));
		if (!Asked.Source.IsEmpty() || Request != TEXT("none"))
		{
			TArray<FString> ItemsSaid;
			for (const TPair<FString, int32>& It : Asked.Items)
			{
				ItemsSaid.Add(FString::Printf(TEXT("%s x%d"), *It.Key, It.Value));
			}
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] asked: judge %s/'%s' -> %s (%s) place=%s items=%s person=%s said=%s trade_line=%s"), *NpcId, *Request, *Target,
				Asked.Cap.IsEmpty() ? TEXT("nothing") : *Asked.Cap, *Asked.Source, *Asked.Place, *FString::Join(ItemsSaid, TEXT(",")), *Asked.Person, *Asked.Said,
				Asked.TradeLine.IsEmpty() ? TEXT("(as said)") : *Asked.TradeLine);
		}
		FVillageAppraisal Read = Self->ApplyRules(NpcId, PlayerLine, Outcome, bJudged, nullptr, &Asked);
		Read.Asked = Asked;
		if (bJudged)
		{
			Read.Act = Outcome.Act;
			Read.Addressee = Outcome.Addressee;
			Read.Tells.Field = Outcome.TellsField;
			Read.Tells.Value = Outcome.TellsValue;
			Read.About = About;
			if (!Read.Fact.IsEmpty())
			{
				Mem->AddFact(NpcId, Read.Fact, Read.FactImportance, Read.FactValence, 0, FString(), FString(), About); // what it is about (spec G6)
			}
			Read.Judgement = Outcome.Judgement;
			UE_LOG(LogVillageLLM, Log, TEXT("[%s] read: act=%s addressee=%s tells=%s:'%s' about=%s judgement=%s"),
				*NpcId, *Read.Act, *Read.Addressee, *Read.Tells.Field, *Read.Tells.Value, *Read.About, *Read.Judgement);
		}
		Then(Read);
	});
}

FVillageAppraisal UVillageDialogueSubsystem::ApplyRules(const FString& NpcId, const FString& PlayerLine, const VillagePrompts::FAppraisalOutcome& Reading, bool bJudged, const FVillagePlayerAction* Action,
	const VillageCapabilities::FResolved* Asked)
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
	FString PendingVerbatimQuote;
	FString PendingSummary;
	int32 PendingImp = 0;
	bool bStoreVerbalRecord = false;
	if (bVerified)
	{
		for (const TPair<FString, int32>& It : Gift.Items)
		{
			Inv->Transfer(Player, NpcId, It.Key, It.Value);
		}
		A.Sentiment = TEXT("generous");
		Delta = Inv->GiftTrust(Gift.Value); // deeds are not capped
		A.Notes = Inv->GiftNote(true, Gift.Items);
		FString GiftEvent = TEXT("gave you ") + Inv->Describe(Gift.Items);
		if (Gift.Items.Num() == 1)
		{
			const int32 Qty = Gift.Items[0].Value;
			FString Label = Inv->ItemName(Gift.Items[0].Key, Qty);
			const FString Prefix = FString::FromInt(Qty) + TEXT(" ");
			if (Qty > 1 && Label.StartsWith(Prefix)) { Label = Label.Mid(Prefix.Len()); }
			GiftEvent = UVillageMemorySubsystem::RecordEventText(TEXT("gave"), {{TEXT("qty"), FString::FromInt(Qty)}, {TEXT("item"), Label}});
		}
		Mem->AddRecord(NpcId, TEXT("did"), Player, NpcId, FString(), GiftEvent, Inv->GiftFact(Gift.Items), Inv->GiftFactImportance(), Delta);
	}
	else
	{
		if (bJudged && !Action && Reading.TellsField != TEXT("none") && !Reading.TellsValue.IsEmpty())
		{
			Mem->RecordTells(NpcId, Reading.TellsField, Reading.TellsValue, Player);
		}
		if (Inv && Gift.Items.Num() > 0)
		{
			A.Notes = Inv->GiftNote(false, Gift.Items); // a claimed handover that never happened
		}
		A.Sentiment = Reading.Sentiment == TEXT("generous") ? TEXT("kind") : Reading.Sentiment; // generosity needs a verified handover
		Delta = Mem->AddWordTrust(NpcId, Player, Reading.TrustDelta, VillagePrompts::WordTrustDailyCap());

		TArray<FString> Words;
		PlayerLine.ParseIntoArrayWS(Words);
		// Memorable by meaning (spec M3, M6, T-051, T-052): driven by data/appraisal.json store flag;
		// bare questions, contentless chat and pure short acquaintance intros store nothing, while multi-part intros keep their verbatim words.
		const bool bHasRequest = Asked && !Asked->Cap.IsEmpty();
		const bool bHasTells = !Reading.TellsField.IsEmpty() && Reading.TellsField != TEXT("none");
		const bool bPureShortTells = bHasTells && Words.Num() <= 6 && Reading.TrustDelta == 0 && !Reading.bApology && !bHasRequest;
		const bool bLongTells = bHasTells && Words.Num() > 6 && Reading.Act != TEXT("question");
		if (bJudged && Gift.Items.Num() == 0 && !bPureShortTells && (Reading.bStore || bLongTells))
		{
			PendingVerbatimQuote = UVillageMemorySubsystem::ClipQuote(PlayerLine, FString(), 120);
			PendingSummary = PendingVerbatimQuote;
			PendingImp = FMath::Max(Reading.Importance, 4);
			bStoreVerbalRecord = true;
		}
	}
	// tasks and trade: the game detects the intent and decides the outcome (VillageQuestSubsystem)
	FString QuestEvent;
	if (UVillageQuestSubsystem* Quests = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>())
	{
		// a job or trade the judge read (spec A7) goes to the same rules as the buttons; otherwise the phrase rules read the line
		const bool bAskedQuest = !Action && Asked && Asked->IsQuests();
		const FVillageQuestResult Q = Action ? Quests->HandleAction(NpcId, Action->Kind, TrustBefore, Gift, Action->Items)
			: (bAskedQuest ? Quests->HandleAction(NpcId, Asked->Kind, TrustBefore, Gift, Asked->Items)
				: Quests->Handle(NpcId, Asked && !Asked->TradeLine.IsEmpty() ? Asked->TradeLine : PlayerLine, TrustBefore, Gift));
		UWorld* World = GetGameInstance()->GetWorld();
		auto* C = World ? World->GetSubsystem<UVillageCommissionSubsystem>() : nullptr;
		if (const FString Offer = Q.Event == TEXT("no_work") && C ? C->OfferTopic(NpcId) : FString(); !Offer.IsEmpty())
		{
			A.Notes += TEXT("\nJUST NOW: You offered the player this errand. State the recipient, message and fee: ") + Offer;
		}
		else
		{
			A.Notes += Q.Notes;
		}
		if (bAskedQuest && Asked->Items.Num() == 0 && !Asked->Said.IsEmpty()) // asked to trade something that does not exist (spec A8)
		{
			A.Notes += VillageCapabilities::Note(TEXT("no_item")).Replace(TEXT("{said}"), *Asked->Said);
		}
		if (Q.Facts.Num() > 0 || Q.Event == TEXT("traded"))
		{
			bStoreVerbalRecord = false; // structured deed record supersedes plain quote
		}
		for (const TPair<FString, int32>& F : Q.Facts)
		{
			FString DeedEvent = F.Key;
			if (Q.Event == TEXT("accepted"))
			{
				const int32 At = Q.Notes.Find(TEXT("to bring you "));
				FString What;
				if (At != INDEX_NONE && Q.Notes.Mid(At + 13).Split(TEXT("."), &What, nullptr))
				{
					DeedEvent = TEXT("agreed to bring you ") + What;
				}
			}
			else if (Q.Event == TEXT("completed"))
			{
				FString What, Pay, Ign;
				if (Q.Notes.Split(TEXT("handed over "), &Ign, &What) && What.Split(TEXT(", and you have already paid them "), &What, &Pay) && Pay.Split(TEXT(":"), &Pay, &Ign))
				{
					DeedEvent = UVillageMemorySubsystem::RecordEventText(TEXT("finished_job"), {{TEXT("qty"), TEXT("")}, {TEXT("item"), What}, {TEXT("reward"), Pay}}).Replace(TEXT("  "), TEXT(" "));
				}
			}
			else if (Q.Event == TEXT("delivered"))
			{
				FString What, Ign;
				if (Q.Notes.Split(TEXT("handed over "), &Ign, &What) && What.Split(TEXT(" toward your job"), &What, &Ign))
				{
					DeedEvent = TEXT("brought ") + What + TEXT(" toward your job");
				}
			}
			Mem->AddRecord(NpcId, TEXT("did"), Player, NpcId, FString(), DeedEvent, F.Key, F.Value, Q.bTrustOverride ? Q.TrustDelta : 0);
		}
		if (Q.Event == TEXT("traded"))
		{
			FString Body, Ign;
			if (Q.Notes.Split(TEXT("trade is done: "), &Ign, &Body) && Body.Split(TEXT("."), &Body, &Ign))
			{
				FString TradeEv;
				if (Body.StartsWith(TEXT("sold ")))
				{
					FString Rest = Body.Mid(5);
					FString What, Price;
					if (Rest.Split(TEXT(" for "), &What, &Price))
					{
						TradeEv = FString::Printf(TEXT("bought %s from you for %s"), *What, *Price);
					}
				}
				else if (Body.StartsWith(TEXT("bought ")))
				{
					FString Rest = Body.Mid(7);
					FString What, Price;
					if (Rest.Split(TEXT(" for "), &What, &Price))
					{
						TradeEv = FString::Printf(TEXT("sold you %s for %s"), *What, *Price);
					}
				}
				if (!TradeEv.IsEmpty())
				{
					Mem->AddRecord(NpcId, TEXT("did"), Player, NpcId, FString(), TradeEv, Body, 4, 0);
				}
			}
		}
		if (Q.bTrustOverride)
		{
			Delta = Q.TrustDelta; // a completed task replaces the plain gift trust
		}
		QuestEvent = Q.Event;
		A.QuestEvent = Q.Event;
	}
	if (bStoreVerbalRecord && !PendingVerbatimQuote.IsEmpty())
	{
		Mem->AddRecord(NpcId, TEXT("said"), Player, NpcId, PendingVerbatimQuote, FString(), PendingSummary, PendingImp, Delta);
		A.Fact = PendingSummary;
		A.FactImportance = PendingImp;
		A.FactValence = Delta;
	}
	if (bVerified)
	{
		Mem->AddTrust(NpcId, Player, Delta);
	}
	if ((Reading.bApology || (bVerified && VillagePrompts::HasApologyWords(PlayerLine))) && TrustBefore < 0)
	{
		A.bApologised = true;
		const int32 Bonus = FMath::Min(VillagePrompts::ApologyAmount(), -TrustBefore);
		if (Bonus > 0)
		{
			Mem->AddTrust(NpcId, Player, Bonus);
			Delta += Bonus;
		}
	}
	const FString Source = Action ? FString::Printf(TEXT("action %s"), *Action->Kind) : FString::Printf(TEXT("act %s/%s"), *Reading.Act, *Reading.Addressee);
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] appraisal: %s -> %s%s%s, trust %+d, event=%s, quote='%s'"), *NpcId, *Source, *A.Sentiment,
		A.bApologised ? TEXT(" + apology") : TEXT(""), bVerified ? TEXT(" + verified gift") : TEXT(""), Delta, *QuestEvent, *PendingVerbatimQuote);
	return A;
}

FString UVillageDialogueSubsystem::ActionLine(const FVillagePlayerAction& Action) const
{
	const UVillageQuestSubsystem* Q = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>();
	return Q ? Q->ActionLine(Action.Kind, Action.Items) : Action.Kind;
}

void UVillageDialogueSubsystem::RequestAction(const AVillageCharacter* Npc, const FVillagePlayerAction& Action, TFunction<void(const FVillageNPCResponse&)> OnDone)
{
	if (Npc && IsBridged())
	{
		// trading is the menu's, with a linear script (owner, 12-03): Buy / Sell, and Accept / Decline of a menu quote
		const UVillageQuestSubsystem* Q = GetGameInstance() ? GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
		const FString TradePending = Q ? Q->PendingKind(Npc->EntityID) : FString();
		if (Action.Kind == TEXT("buy") || Action.Kind == TEXT("sell")
			|| ((Action.Kind == TEXT("accept") || Action.Kind == TEXT("decline")) && (TradePending == TEXT("buy") || TradePending == TEXT("sell"))))
		{
			ScriptedTrade(Npc, Action, MoveTemp(OnDone));
			return;
		}
		// Accept / Decline / Give are the bridge's buttons; any other button is said as its line ("Got any work?")
		const bool bButton = Action.Kind == TEXT("accept") || Action.Kind == TEXT("decline") || Action.Kind == TEXT("give");
		if (UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
		{
			Life->ConversationStarted(Npc->EntityID);
		}
		BridgeSay(Npc, bButton ? FString() : ActionLine(Action), bButton ? Action.Kind : FString(), MoveTemp(OnDone));
		return;
	}
	if (auto* Commissions = Npc && Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageCommissionSubsystem>() : nullptr)
	{
		const FString& Id = Npc->EntityID;
		Commissions->PlayerMeets(Id);
		const auto* Quests = GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>();
		const bool bQuestPending = Quests && !Quests->PendingKind(Id).IsEmpty();
		FString Result;
		if (Action.Kind == TEXT("pass_on"))
		{
			Result = Commissions->PassOn(Id);
			if (Result.IsEmpty()) { Result = TEXT("You have no message to pass on here."); }
		}
		else if (!bQuestPending)
		{
			if (Action.Kind == TEXT("ask_work")) { Result = Commissions->Offer(Id); }
			if (Action.Kind == TEXT("accept") || Action.Kind == TEXT("decline"))
			{
				Result = Commissions->Respond(Id, Action.Kind == TEXT("accept"));
			}
		}
		if (!Result.IsEmpty())
		{
			FVillageNPCResponse Response;
			Response.Dialogue = MoveTemp(Result);
			OnDone(Response);
			return;
		}
	}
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
	if (UVillageMemorySubsystem* Mem = GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		Mem->NoteConversationLine(Id, Line);
	}
	if (UVillageLifeSubsystem* Life = Npc->GetWorld() ? Npc->GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
	{
		Life->ConversationStarted(Id);
	}
	UE_LOG(LogVillageLLM, Log, TEXT("[%s] player (button %s): %s"), *Id, *Action.Kind, *Line);
	History.FindOrAdd(Id).Add({TEXT("user"), Line});

	// No judge call: the button already says what the player did, so the game goes straight to its rules and the model only
	// has to phrase the NPC's reaction (half the model calls of a typed line).
	const VillagePrompts::FAppraisalOutcome NeutralOutcome;
	const FVillageAppraisal Appraisal = ApplyRules(Id, Line, NeutralOutcome, true, &Action);
	AdvanceHookForNewTurn(Id);
	SendDialogue(TWeakObjectPtr<const AVillageCharacter>(Npc), Id, Line, Appraisal, MoveTemp(OnDone));
}
