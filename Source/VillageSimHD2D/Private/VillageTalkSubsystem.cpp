#include "VillageTalkSubsystem.h"
#include "VillageLifeSubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "TimerManager.h"
#include "VillageCharacter.h"
#include "VillageDialogueSubsystem.h"
#include "VillageGossipSubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillagePrompts.h"
#include "VillageScheduleComponent.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageTalk, Log, All);

namespace
{
	TSharedPtr<FJsonObject> LoadJsonFile(const FString& Rel)
	{
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), Rel)))
		{
			FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root);
		}
		return Root;
	}

	/** Drops *actions* and (asides): an overheard line is only what is said aloud (spec V3 applies here too). */
	FString StripActions(const FString& In)
	{
		FString Out;
		TCHAR Close = 0;
		for (const TCHAR C : In)
		{
			if (Close)
			{
				Close = C == Close ? 0 : Close;
				continue;
			}
			if (C == TEXT('*') || C == TEXT('(') || C == TEXT('['))
			{
				Close = C == TEXT('*') ? TEXT('*') : (C == TEXT('(') ? TEXT(')') : TEXT(']'));
				continue;
			}
			Out.AppendChar(C);
		}
		while (Out.ReplaceInline(TEXT("  "), TEXT(" ")) > 0)
		{
		}
		return Out;
	}

	FString PairKey(const FString& A, const FString& B) { return A < B ? A + TEXT("|") + B : B + TEXT("|") + A; }

	FString FillT(FString S, const TMap<FString, FString>& Values)
	{
		for (const TPair<FString, FString>& V : Values)
		{
			S.ReplaceInline(*(TEXT("{") + V.Key + TEXT("}")), *V.Value);
		}
		return S;
	}

	FAutoConsoleCommandWithWorldAndArgs GTalkChanceCmd(TEXT("village.TalkChance"), TEXT("village.TalkChance <p>: fixed chance per check (tests); -1 = the rule"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageTalkSubsystem* T = World ? World->GetSubsystem<UVillageTalkSubsystem>() : nullptr; T && Args.Num() > 0)
			{
				T->ChanceOverride = FCString::Atof(*Args[0]);
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GTalkCmd(TEXT("village.Talk"), TEXT("village.Talk <a> <b>: make two villagers talk now (tests)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVillageTalkSubsystem* T = World ? World->GetSubsystem<UVillageTalkSubsystem>() : nullptr;
			if (!T || Args.Num() < 2)
			{
				return;
			}
			AVillageCharacter* A = nullptr;
			AVillageCharacter* B = nullptr;
			for (TActorIterator<AVillageCharacter> It(World); It; ++It)
			{
				A = It->EntityID == Args[0] ? *It : A;
				B = It->EntityID == Args[1] ? *It : B;
			}
			if (A && B)
			{
				T->Meet(A, B, true);
			}
		}));
}

bool UVillageTalkSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

void UVillageTalkSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	if (const TSharedPtr<FJsonObject> D = LoadJsonFile(TEXT("data/talk.json")))
	{
		auto Num = [&D](const TCHAR* K, float& Out) { double V; if (D->TryGetNumberField(K, V)) { Out = static_cast<float>(V); } };
		auto Int = [&D](const TCHAR* K, int32& Out) { double V; if (D->TryGetNumberField(K, V)) { Out = static_cast<int32>(V); } };
		Num(TEXT("check_minutes"), CheckMinutes); Num(TEXT("radius"), Radius); Num(TEXT("earshot"), Earshot);
		Num(TEXT("cooldown_minutes"), CooldownMinutes); Num(TEXT("chance_base"), ChanceBase); Num(TEXT("chance_per_regard"), ChancePerRegard);
		Num(TEXT("outcome_compat"), OutcomeCompat); Num(TEXT("outcome_noise"), OutcomeNoise); Num(TEXT("outcome_bias"), OutcomeBias);
		Num(TEXT("bubble_seconds"), BubbleSeconds);
		Int(TEXT("regard_step"), RegardStep); Int(TEXT("lines_min"), LinesMin); Int(TEXT("lines_max"), LinesMax);
	}
	else
	{
		UE_LOG(LogVillageTalk, Error, TEXT("data/talk.json is missing: villagers will not talk to each other"));
	}
	if (const TSharedPtr<FJsonObject> P = LoadJsonFile(TEXT("prompts/talk.json")))
	{
		P->TryGetStringField(TEXT("system"), SystemTemplate);
		P->TryGetStringField(TEXT("news"), NewsTemplate);
		P->TryGetStringField(TEXT("topic_news"), TopicNews);
		P->TryGetStringField(TEXT("topic_small_talk"), TopicSmallTalk);
		const TSharedPtr<FJsonObject>* Schema = nullptr;
		if (P->TryGetObjectField(TEXT("schema"), Schema))
		{
			FJsonSerializer::Serialize(Schema->ToSharedRef(), TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&SchemaJson));
		}
		P->TryGetStringArrayField(TEXT("fallback_news"), FallbackNews);
		P->TryGetStringArrayField(TEXT("fallback_small_talk"), FallbackSmallTalk);
	}
	if (const TSharedPtr<FJsonObject> L = LoadJsonFile(TEXT("data/life.json")))
	{
		const TSharedPtr<FJsonObject>* Vs = nullptr;
		if (L->TryGetObjectField(TEXT("villagers"), Vs))
		{
			for (const TPair<FString, TSharedPtr<FJsonValue>>& V : (*Vs)->Values)
			{
				const TSharedPtr<FJsonObject> O = V.Value->AsObject();
				FVillager& Vi = Villagers.Add(V.Key);
				TArray<FString> Interests;
				O->TryGetStringArrayField(TEXT("interests"), Interests);
				Vi.Interests = TSet<FString>(Interests);
				const TSharedPtr<FJsonObject>* T = nullptr;
				if (O->TryGetObjectField(TEXT("traits"), T))
				{
					Vi.Temper = static_cast<float>((*T)->GetNumberField(TEXT("temper")));
				}
			}
		}
	}
}

bool UVillageTalkSubsystem::IsFree(const AVillageCharacter* C) const
{
	const UVillageScheduleComponent* S = C ? C->FindComponentByClass<UVillageScheduleComponent>() : nullptr;
	const double* Until = TalkingUntil.Find(C ? C->EntityID : FString());
	return C && !C->IsPlayerControlled() && !C->EntityID.IsEmpty() && !C->bInConversation && !C->IsOutOfReach() && S && S->IsAtDestination()
		&& (!Until || FPlatformTime::Seconds() > *Until);
}

float UVillageTalkSubsystem::Compatibility(const FString& A, const FString& B) const
{
	// the same formula as tools/village_life.py (_compat): shared interests, minus a clash of two tempers
	const FVillager* VA = Villagers.Find(A);
	const FVillager* VB = Villagers.Find(B);
	if (!VA || !VB)
	{
		return 0.0f;
	}
	const int32 Union = VA->Interests.Union(VB->Interests).Num();
	const float Shared = Union > 0 ? static_cast<float>(VA->Interests.Intersect(VB->Interests).Num()) / Union : 0.0f;
	return 2.0f * Shared - 0.2f - 0.5f * VA->Temper * VB->Temper;
}

void UVillageTalkSubsystem::Tick(float DeltaTime)
{
	Accum += DeltaTime;
	if (Accum < 1.0f)
	{
		return;
	}
	Accum = 0.0f;
	UWorld* World = GetWorld();
	const UVillageMemorySubsystem* Mem = World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!Mem)
	{
		return;
	}
	const double Now = Mem->GetDay() * 24.0 + Mem->GetHour();
	if (LastCheck >= 0.0 && Now - LastCheck < CheckMinutes / 60.0 && Now >= LastCheck)
	{
		return;
	}
	LastCheck = Now;
	TArray<AVillageCharacter*> Free;
	for (TActorIterator<AVillageCharacter> It(World); It; ++It)
	{
		if (IsFree(*It))
		{
			Free.Add(*It);
		}
	}
	for (int32 i = 0; i < Free.Num(); ++i)
	{
		for (int32 j = i + 1; j < Free.Num(); ++j)
		{
			if (FVector::Dist2D(Free[i]->GetActorLocation(), Free[j]->GetActorLocation()) <= Radius && IsFree(Free[i]) && IsFree(Free[j]))
			{
				Meet(Free[i], Free[j], false);
			}
		}
	}
}

void UVillageTalkSubsystem::Meet(AVillageCharacter* A, AVillageCharacter* B, bool bForced)
{
	UWorld* World = GetWorld();
	UGameInstance* GI = World->GetGameInstance();
	UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!Mem || !A || !B)
	{
		return;
	}
	const double Now = Mem->GetDay() * 24.0 + Mem->GetHour();
	const FString Key = PairKey(A->EntityID, B->EntityID);
	if (!bForced)
	{
		const double* Last = LastTalk.Find(Key);
		if (Last && Now - *Last < CooldownMinutes / 60.0 && Now >= *Last)
		{
			return;
		}
		// how well they get on makes a talk likelier (spec N1, N2): friends talk more
		const float Regard = 0.5f * (Mem->GetRelationship(A->EntityID, B->EntityID).Trust + Mem->GetRelationship(B->EntityID, A->EntityID).Trust);
		const float Chance = ChanceOverride >= 0.0f ? ChanceOverride : FMath::Clamp(ChanceBase + ChancePerRegard * Regard, 0.02f, 0.95f);
		if (FMath::FRand() >= Chance)
		{
			LastTalk.Add(Key, Now - CooldownMinutes / 60.0 + CheckMinutes / 60.0); // try again at the next check, not every second
			return;
		}
	}
	LastTalk.Add(Key, Now);

	// what about: news first (moved under the gossip rules), otherwise an interest they share
	TArray<TPair<AVillageCharacter*, FString>> Told;
	if (UVillageGossipSubsystem* G = World->GetSubsystem<UVillageGossipSubsystem>())
	{
		G->MeetPair(A, B, Mem->GetDay(), false, &Told);
	}
	FString Topic, News, FallbackFact;
	const bool bNews = Told.Num() > 0;
	if (bNews)
	{
		Topic = TopicNews;
		for (const TPair<AVillageCharacter*, FString>& T : Told)
		{
			const AVillageCharacter* Listener = T.Key == A ? B : A;
			News += FillT(NewsTemplate, {{TEXT("teller"), T.Key->DisplayName}, {TEXT("listener"), Listener->DisplayName}, {TEXT("fact"), T.Value},
				{TEXT("trust"), FString::FromInt(Mem->GetRelationship(Listener->EntityID, TEXT("player")).Trust)}});
		}
		if (Told[0].Key == B)
		{
			Swap(A, B); // whoever has news speaks first
		}
		FallbackFact = Told[0].Value;
	}
	else
	{
		const FVillager* VA = Villagers.Find(A->EntityID);
		const FVillager* VB = Villagers.Find(B->EntityID);
		TArray<FString> Shared = VA && VB ? VA->Interests.Intersect(VB->Interests).Array() : TArray<FString>();
		Shared.Sort();
		const FString Interest = Shared.Num() > 0 ? Shared[FMath::RandRange(0, Shared.Num() - 1)] : TEXT("the weather");
		Topic = FillT(TopicSmallTalk, {{TEXT("interest"), Interest}});
	}

	// what comes of it: regard up after a pleasant talk, down after an unpleasant one (spec N2)
	const float Outcome = OutcomeCompat * Compatibility(A->EntityID, B->EntityID) + FMath::FRandRange(-OutcomeNoise, OutcomeNoise) + OutcomeBias;
	const int32 Step = Outcome >= 0.0f ? RegardStep : -RegardStep;
	Mem->AddTrust(A->EntityID, B->EntityID, Step);
	Mem->AddTrust(B->EntityID, A->EntityID, Step);
	if (UVillageLifeSubsystem* Life = World->GetSubsystem<UVillageLifeSubsystem>())
	{
		Life->Talked(A->EntityID, B->EntityID, FMath::Clamp(static_cast<double>(Outcome), -1.0, 1.0)); // company and regard in their lives (spec LG5)
	}

	const APawn* Player = UGameplayStatics::GetPlayerPawn(World, 0);
	const FVector Mid = (A->GetActorLocation() + B->GetActorLocation()) * 0.5f;
	const bool bWatched = Player && FVector::Dist2D(Player->GetActorLocation(), Mid) <= Earshot;
	UE_LOG(LogVillageTalk, Log, TEXT("[talk] %s & %s (%s%s): topic=%s%s outcome=%+.2f regard %+d (now %d)"), *A->EntityID, *B->EntityID,
		bWatched ? TEXT("watched") : TEXT("unwatched"), bForced ? TEXT(", forced") : TEXT(""), *Topic, bNews ? *(TEXT(" | ") + FallbackFact) : TEXT(""), Outcome, Step,
		Mem->GetRelationship(A->EntityID, B->EntityID).Trust);
	if (bWatched)
	{
		Speak(A, B, Topic, News, bNews, FallbackFact);
	}
}

void UVillageTalkSubsystem::Speak(AVillageCharacter* A, AVillageCharacter* B, const FString& Topic, const FString& News, bool bNews, const FString& FallbackFact)
{
	UVillageDialogueSubsystem* D = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	const UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	A->FaceToward(B->GetActorLocation());
	B->FaceToward(A->GetActorLocation());
	const int32 NumLines = FMath::RandRange(LinesMin, LinesMax);
	TalkingUntil.Add(A->EntityID, FPlatformTime::Seconds() + 30.0);
	TalkingUntil.Add(B->EntityID, FPlatformTime::Seconds() + 30.0);

	TArray<TPair<int32, FString>> Fallback;
	const TArray<FString>& FB = bNews ? FallbackNews : FallbackSmallTalk;
	for (int32 i = 0; i < FB.Num(); ++i)
	{
		Fallback.Add({i % 2, FillT(FB[i], {{TEXT("fact"), FallbackFact}})});
	}
	if (!D || SystemTemplate.IsEmpty())
	{
		PlayLines(A, B, Fallback);
		return;
	}
	FString Place;
	if (const UVillageScheduleComponent* S = A->FindComponentByClass<UVillageScheduleComponent>())
	{
		Place = S->GetCurrentPlace().Replace(TEXT("_"), TEXT(" "));
	}
	FVillageLLMRequest Req;
	Req.SystemPrompt = FillT(SystemTemplate, {{TEXT("a"), A->DisplayName}, {TEXT("b"), B->DisplayName}, {TEXT("a_persona"), A->Persona}, {TEXT("b_persona"), B->Persona},
		{TEXT("place"), Place.IsEmpty() ? TEXT("the village") : Place}, {TEXT("period"), VillagePrompts::PeriodName(Mem ? Mem->GetHour() : 12.0f)},
		{TEXT("topic"), Topic}, {TEXT("news"), News}, {TEXT("lines"), FString::FromInt(NumLines)}});
	Req.Messages.Add({TEXT("user"), TEXT("(write the conversation)")});
	Req.SchemaJson = SchemaJson;
	Req.Priority = 2; // background: never ahead of the player (spec Q1, Q2) nor of a line the player is about to see (RS1)
	Req.Tag = TEXT("talk");
	Req.MaxTokens = 260;
	TWeakObjectPtr<UVillageTalkSubsystem> WeakThis(this);
	TWeakObjectPtr<AVillageCharacter> WA(A), WB(B);
	const FString Context = Req.SystemPrompt; // everything the speakers were given (spec V8, V9)
	D->Submit(Req, [WeakThis, WA, WB, Fallback, NumLines, Context](bool bOk, const FString& Content, const FString&)
	{
		UVillageTalkSubsystem* Self = WeakThis.Get();
		if (!Self || !WA.IsValid() || !WB.IsValid())
		{
			return;
		}
		TArray<TPair<int32, FString>> Lines;
		TSharedPtr<FJsonObject> Obj;
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (bOk && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), Obj) && Obj.IsValid() && Obj->TryGetArrayField(TEXT("lines"), Arr))
		{
			for (const TSharedPtr<FJsonValue>& V : *Arr)
			{
				const TSharedPtr<FJsonObject> L = V->AsObject();
				FString Who, Text;
				if (L.IsValid() && L->TryGetStringField(TEXT("speaker"), Who) && L->TryGetStringField(TEXT("text"), Text))
				{
					Text = StripActions(Text).TrimStartAndEnd();
					const TArray<FString> Made = VillagePrompts::Ungrounded(Text, Context);
					if (Made.Num() > 0)
					{
						UE_LOG(LogVillageTalk, Log, TEXT("[talk] dropped a line that made up %s: %s"), *FString::Join(Made, TEXT(", ")), *Text);
						continue;
					}
					if (!Text.IsEmpty() && !VillagePrompts::LeaksCharacter(Text) && Lines.Num() < NumLines + 1)
					{
						Lines.Add({Who == TEXT("B") ? 1 : 0, Text});
					}
				}
			}
		}
		if (Lines.Num() < 2)
		{
			UE_LOG(LogVillageTalk, Warning, TEXT("[talk] no usable lines from the model; using the fallback lines. Raw: %s"), *Content.Left(300));
			Lines = Fallback;
		}
		Self->PlayLines(WA.Get(), WB.Get(), Lines);
	});
}

void UVillageTalkSubsystem::PlayLines(AVillageCharacter* A, AVillageCharacter* B, const TArray<TPair<int32, FString>>& Lines)
{
	const double End = FPlatformTime::Seconds() + Lines.Num() * BubbleSeconds + 0.5;
	TalkingUntil.Add(A->EntityID, End);
	TalkingUntil.Add(B->EntityID, End);
	for (int32 i = 0; i < Lines.Num(); ++i)
	{
		AVillageCharacter* Who = Lines[i].Key == 1 ? B : A;
		TWeakObjectPtr<AVillageCharacter> W(Who);
		const FString Text = Lines[i].Value;
		const float Secs = BubbleSeconds;
		UE_LOG(LogVillageTalk, Log, TEXT("[talk] line %d %s: %s"), i + 1, *Who->EntityID, *Text);
		if (i == 0)
		{
			Who->ShowBubble(Text, Secs);
			continue;
		}
		FTimerHandle H;
		GetWorld()->GetTimerManager().SetTimer(H, FTimerDelegate::CreateLambda([W, Text, Secs]()
		{
			if (AVillageCharacter* C = W.Get())
			{
				C->ShowBubble(Text, Secs);
			}
		}), i * BubbleSeconds, false);
		LineTimers.Add(H);
	}
}
