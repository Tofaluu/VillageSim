#include "VillageLifeSubsystem.h"
#include "VillageCommissionSubsystem.h"
#include "VillageData.h"

#include "AIController.h"
#include "Components/TextRenderComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "VillageCharacter.h"
#include "VillageClockSubsystem.h"
#include "VillageQuestSubsystem.h"
#include "VillageDialogueSubsystem.h"
#include "VillageGossipSubsystem.h"
#include "VillageDialogueWidget.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageLifeGame, Log, All);

namespace
{
	constexpr double LiveArriveCm = 160.0; // the navmesh stops a little short of the exact spot
	constexpr int64 SkipMinutes = 5;       // a jump larger than this is skipped time: run it at once, then snap
	constexpr int64 SaveEveryMinutes = 30; // game minutes between saves of the lives (and after anything happens)

	FString LifeSavePath() { return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("life.json")); }

	TSharedPtr<FJsonObject> LifePrompts() { return VillageData::Json(TEXT("prompts/life.json")); } // spec X1: re-read when edited

	UVillageLifeSubsystem* LifeOf(UWorld* World) { return World ? World->GetSubsystem<UVillageLifeSubsystem>() : nullptr; }

	TSharedPtr<FJsonObject> ThoughtPrompts() { return VillageData::Json(TEXT("prompts/reflect.json")); } // stage D1, spec TH1

	FString ThoughtSchemaText(const TSharedRef<FJsonObject>& Schema)
	{
		FString Out;
		FJsonSerializer::Serialize(Schema, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
		return Out;
	}

	/** tools/village_life.py reading_prompt: one memory, the one word it shows about the player. */
	FString ThoughtReadPrompt(const FString& Persona, const FString& Memory, FString& OutSchema)
	{
		const TSharedPtr<FJsonObject> P = ThoughtPrompts();
		TArray<FString> Words;
		Words.Add(P->GetStringField(TEXT("nothing")));
		TArray<FString> Claims;
		P->TryGetStringArrayField(TEXT("claims"), Claims);
		Words.Append(Claims);
		TArray<FString> Listed;
		TArray<TSharedPtr<FJsonValue>> Enum;
		for (const FString& W : Words)
		{
			FString Meaning;
			P->GetObjectField(TEXT("meanings"))->TryGetStringField(W, Meaning);
			Listed.Add(FString::Printf(TEXT("%s (%s)"), *W, *Meaning));
			Enum.Add(MakeShared<FJsonValueString>(W));
		}
		TSharedRef<FJsonObject> Shows = MakeShared<FJsonObject>();
		Shows->SetStringField(TEXT("type"), TEXT("string"));
		Shows->SetArrayField(TEXT("enum"), Enum);
		TSharedRef<FJsonObject> Props = MakeShared<FJsonObject>();
		Props->SetObjectField(TEXT("shows"), Shows);
		TSharedRef<FJsonObject> Schema = MakeShared<FJsonObject>();
		Schema->SetStringField(TEXT("type"), TEXT("object"));
		TArray<TSharedPtr<FJsonValue>> Required;
		Required.Add(MakeShared<FJsonValueString>(TEXT("shows")));
		Schema->SetArrayField(TEXT("required"), Required);
		Schema->SetObjectField(TEXT("properties"), Props);
		OutSchema = ThoughtSchemaText(Schema);
		return P->GetStringField(TEXT("read_prompt")).Replace(TEXT("{persona}"), *Persona).Replace(TEXT("{memory}"), *Memory)
			.Replace(TEXT("{words}"), *FString::Join(Listed, TEXT("; ")));
	}

	FAutoConsoleCommandWithWorldAndArgs GThoughtsCmd(TEXT("village.Thoughts"), TEXT("village.Thoughts <npc>: log what it believes about the player and its plan (tests, spec TH4)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World); L && Args.Num() > 0)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Thoughts] %s | %s | %s"), *Args[0], *L->BeliefLine(Args[0]).TrimEnd(), *L->DescribeThoughts(Args[0]));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GReflectCmd(TEXT("village.Reflect"), TEXT("village.Reflect <npc>: think over its memories of the player now, as when falling asleep (tests, spec TH1)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World); L && Args.Num() > 0)
			{
				L->Reflect(Args[0]);
			}
		}));

	/** data/life.json, for the game-side tuning (answer time and radius, topics, ignoring); checked reads, re-read when edited (spec X1). */
	struct FLifeTuning
	{
		double Num(const TCHAR* A, const TCHAR* B) const
		{
			const FString File = TEXT("data/life.json");
			return VillageData::Num(VillageData::Obj(VillageData::Json(File), A, File), B, File);
		}
	};
	const FLifeTuning& LifeTuning()
	{
		static FLifeTuning T;
		return T;
	}

	FAutoConsoleCommandWithWorldAndArgs GLifeCmd(TEXT("village.Life"), TEXT("village.Life: log each villager's mood, needs, activity and reason"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World))
			{
				for (const FString& N : FVillageLife::AllVillagers(true))
				{
					if (L->Manages(N))
					{
						const AVillageCharacter* A = nullptr;
						for (TActorIterator<AVillageCharacter> It(World); It; ++It)
						{
							A = (It->EntityID == N && !It->IsPlayerControlled()) ? *It : A;
						}
						UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Life] %s | %s | speed %.0f"), *N, *L->Describe(N), A ? A->GetCharacterMovement()->MaxWalkSpeed : 0.0f);
					}
				}
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GNowCmd(TEXT("village.Now"), TEXT("village.Now <npc>: log the NOW block its reply prompt gets (tests, spec V14)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World); L && Args.Num() > 0)
			{
				TArray<FString> Here = L->PlacesHereOf(Args[0]).Array();
				Here.Sort();
				UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Now] %s | %s | here=%s"), *Args[0], *L->NowLine(Args[0]).TrimEnd(), *FString::Join(Here, TEXT(",")));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GMoodCmd(TEXT("village.Mood"), TEXT("village.Mood <npc>: log the mood line its reply prompt gets (tests, spec LG4)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World); L && Args.Num() > 0)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Mood] %s | %s"), *Args[0], *L->MoodLine(Args[0]).TrimEnd());
			}
		}));

	bool GMoodInBox = true; // only displayed in village.Debug mode
	FAutoConsoleCommand GMoodInBoxCmd(TEXT("village.MoodInBox"), TEXT("village.MoodInBox <0|1>: show the villager's mood, trust and what pulls it away in the dialogue box (testing)"),
		FConsoleCommandWithArgsDelegate::CreateLambda([](const TArray<FString>& Args)
		{
			GMoodInBox = Args.Num() == 0 || Args[0] != TEXT("0");
			UE_LOG(LogVillageLifeGame, Log, TEXT("[village.MoodInBox] %s"), GMoodInBox ? TEXT("on") : TEXT("off"));
		}));

	FAutoConsoleCommandWithWorldAndArgs GDebugCmd(TEXT("village.Debug"), TEXT("village.Debug <0|1>: show each villager's mood, needs and activity above its head (testing)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World))
			{
				L->SetDebug(Args.Num() == 0 || Args[0] != TEXT("0"));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GTopicCmd(TEXT("village.Topic"), TEXT("village.Topic <npc> <weight 0-1> <text...>: give a villager something to tell the player (tests, spec C1)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVillageLifeSubsystem* L = LifeOf(World);
			if (L && Args.Num() >= 3)
			{
				TArray<FString> Words(Args);
				Words.RemoveAt(0, 2);
				L->SetTopicForTest(Args[0], FCString::Atod(*Args[1]), FString::Join(Words, TEXT(" ")));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GEventCmd(TEXT("village.LifeEvent"), TEXT("village.LifeEvent <source> <target> <desirability> <threat>: an event, from any source (tests)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UVillageLifeSubsystem* L = LifeOf(World);
			if (L && Args.Num() >= 4)
			{
				L->Event(Args[0], Args[1], FCString::Atod(*Args[2]), FCString::Atod(*Args[3]));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GCommissionFeel(TEXT("village.Feel"), TEXT("village.Feel <npc> <emotion> <amount> <source> <about> <cause...>"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (auto* Life = World ? World->GetSubsystem<UVillageLifeSubsystem>() : nullptr; Life && Args.Num() >= 5
				&& Life->FeelForTest(Args[0], Args[1], FCString::Atod(*Args[2]), Args[3], Args[4],
					FString::Join(TArrayView<const FString>(Args).RightChop(5), TEXT(" "))))
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Feel] %s %s"), *Args[0], *Args[1]);
			}
		}));

#if !UE_BUILD_SHIPPING
	FAutoConsoleCommandWithWorldAndArgs GCommissionTrust(TEXT("village.SetTrust"), TEXT("village.SetTrust <npc> <n>: set trust in the player for tests"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (!World || !World->IsGameWorld() || Args.Num() != 2) { return; }
			const auto* Life = World->GetSubsystem<UVillageLifeSubsystem>();
			auto* Memory = World->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
			int32 Trust = 0;
			if (!Life || !Life->Manages(Args[0]) || !Memory || !LexTryParseString(Trust, *Args[1])) { return; }
			Trust = FMath::Clamp(Trust, -100, 100);
			Memory->AddTrust(Args[0], TEXT("player"), Trust - Memory->GetRelationship(Args[0], TEXT("player")).Trust);
			UE_LOG(LogVillageLifeGame, Log, TEXT("[village.SetTrust] %s trust %d"), *Args[0], Trust);
		}));
#endif

	FAutoConsoleCommandWithWorldAndArgs GCommissionRel(TEXT("village.Rel"), TEXT("village.Rel <a> <b>: print their relationship"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (const auto* Life = World ? World->GetSubsystem<UVillageLifeSubsystem>() : nullptr; Life && Args.Num() == 2)
			{
				if (const auto* Vil = Life->Find(Args[0]))
				{
					const auto* R = Vil->FindRel(Args[1]);
					UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Rel] %s %s affection %.6f familiarity %.6f fear %.6f"),
						*Args[0], *Args[1], R ? R->Affection : 0.0, R ? R->Familiarity : 0.0, R ? R->Fear : 0.0);
				}
			}
		}));
}

bool UVillageLifeSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld() && FVillageLife::DataLoaded();
}

int64 UVillageLifeSubsystem::ClockMinute() const
{
	const UVillageClockSubsystem* C = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageClockSubsystem>() : nullptr;
	return C ? static_cast<int64>(C->GetDay() - 1) * 1440 + static_cast<int64>(FMath::FloorToInt(C->GetHour() * 60.0f)) : 8 * 60;
}

AVillageCharacter* UVillageLifeSubsystem::Actor(const FString& EntityId) const
{
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		if (It->EntityID == EntityId && !It->IsPlayerControlled())
		{
			return *It;
		}
	}
	return nullptr;
}

bool UVillageLifeSubsystem::Manages(const FString& EntityId) const
{
	return Sim.IsValid() && Sim->V.Contains(EntityId);
}

const FVillageLife::FVillager* UVillageLifeSubsystem::Find(const FString& EntityId) const
{
	return Sim.IsValid() ? Sim->V.Find(EntityId) : nullptr;
}

bool UVillageLifeSubsystem::Restart(int64 Target)
{
	// the lives start at 04:00 of the day (as in tools/village_life.py) and are run forward to now
	++SimGen;
	Reflecting.Reset();
	const int64 DayStart = (Target / 1440) * 1440 + 4 * 60;
	const int32 StartDay = static_cast<int32>(Target / 1440) + (Target >= DayStart ? 1 : 0);
	TArray<FString> Names;
	for (const FString& N : FVillageLife::AllVillagers(true))
	{
		if (Actor(N))
		{
			Names.Add(N);
		}
	}
	// the first start of a session continues the saved lives (needs, moods, fear, friendships), if they fit this clock
	const bool bFirstStart = !bTriedSave;
	auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>();
	if (bFirstStart)
	{
		bTriedSave = true;
		VillageSave::Recover();
		FString Text;
		if (FFileHelper::LoadFileToString(Text, *LifeSavePath()))
		{
			TUniquePtr<FVillageLife> Loaded = MakeUnique<FVillageLife>(1, Names, 1);
			if (Loaded->LoadState(Text) && Loaded->Minute <= Target && Target - Loaded->Minute <= 3 * 1440)
			{
				Sim = MoveTemp(Loaded);
				Sim->ArriveCm = LiveArriveCm;
				Sim->bLive = true;
				if (Commissions) { Commissions->AttachLife(*Sim, true); }
				UE_LOG(LogVillageLifeGame, Log, TEXT("lives restored from the save (day %d %02lld:%02lld), catching up to day %lld %02lld:%02lld"), Sim->Day(),
					(Sim->Minute % 1440) / 60, Sim->Minute % 60, Target / 1440 + 1, (Target % 1440) / 60, Target % 60);
				return true;
			}
			UE_LOG(LogVillageLifeGame, Log, TEXT("saved lives do not fit this clock or these villagers: starting them afresh"));
		}
	}
	Sim = MakeUnique<FVillageLife>(1, Names, FMath::Max(1, StartDay));
	if (Sim->Minute > Target)
	{
		Sim->Minute = Target; // before 04:00 of day 1: the day's start is still ahead, nothing to catch up
	}
	Sim->ArriveCm = LiveArriveCm;
	Sim->bLive = true;
	if (Commissions) { Commissions->AttachLife(*Sim, bFirstStart); }
	UE_LOG(LogVillageLifeGame, Log, TEXT("lives started for %s (day %d 04:00), catching up to day %lld %02lld:%02lld"), *FString::Join(Names, TEXT(", ")),
		FMath::Max(1, StartDay), Target / 1440 + 1, (Target % 1440) / 60, Target % 60);
	return false;
}

void UVillageLifeSubsystem::StageSave()
{
	if (Sim.IsValid())
	{
		VillageSave::Stage(LifeSavePath(), Sim->SaveState());
	}
}

void UVillageLifeSubsystem::SyncFromActors()
{
	for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
	{
		if (const AVillageCharacter* A = Actor(P.Key))
		{
			P.Value.Pos[0] = A->GetActorLocation().X;
			P.Value.Pos[1] = A->GetActorLocation().Y;
			P.Value.TalkingWith = A->bInConversation ? TEXT("player") : TEXT(""); // spec C7 (= Sim.set_talking)
		}
	}
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APawn* Player = PC ? PC->GetPawn() : nullptr;
	if (Player)
	{
		const double XY[2] = {Player->GetActorLocation().X, Player->GetActorLocation().Y};
		Sim->SetSource(TEXT("player"), XY);
	}
}

void UVillageLifeSubsystem::ApplyToActors(bool bSnap)
{
	for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
	{
		AVillageCharacter* A = Actor(P.Key);
		if (!A)
		{
			continue;
		}
		const FVillageLife::FVillager& Vil = P.Value;
		// fear outranks manners: a villager whose life says flee breaks off a conversation with the player at once, with a word as
		// it goes (its goodbye, told why), and is already on its way while the box shows it (spec LG3)
		if (A->bInConversation && Vil.Activity == TEXT("flee"))
		{
			const APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s breaks off the conversation (%s)"), *P.Key, *Vil.Reason);
				Player->NpcEndsConversation(Vil.Reason);
				A->bInConversation = false; // it does not wait for the box to close: it runs
			}
		}
		// asleep: it lies in its own bed, seen and out of reach until it wakes (spec LG2, PO1: UVillageScheduleComponent puts it there).
		// Nobody is hidden any more (revised 2026-11-17: the owner wants sleeping villagers seen); taking refuge at home is not hidden
		// either: the villager is inside its house, seen through the door or when the player looks in (spec LG3)
		if (A->IsHidden())
		{
			A->SetActorHiddenInGame(false);
			A->SetActorEnableCollision(A->GetPose() != EVillagePose::Lie);
		}
		UCharacterMovementComponent* M = A->GetCharacterMovement();
		double& Base = BaseSpeed.FindOrAdd(P.Key, M->MaxWalkSpeed);
		M->MaxWalkSpeed = static_cast<float>(Base * FVillageLife::MoodSpeed(Vil.MoodLabel)); // mood shows in the gait (spec LG4)
		if (bSnap && !A->bInConversation) // the one the player is talking to stays put
		{
			if (AAIController* AI = Cast<AAIController>(A->GetController()))
			{
				AI->StopMovement();
			}
			A->SetActorLocation(FVector(Vil.Pos[0], Vil.Pos[1], A->GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
		}
	}
}

void UVillageLifeSubsystem::HandleNewLog(int32 From)
{
	const int32 End = Sim->Log.Num();
	for (int32 i = From; i < End; ++i)
	{
		const FVillageLife::FLogEntry& E = Sim->Log[i];
		FString Fields;
		for (const TPair<FString, FString>& F : E.Fields)
		{
			Fields += TEXT(" ") + F.Key + TEXT("=") + F.Value;
		}
		UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %02lld:%02lld %s %s%s"), (E.Minute % 1440) / 60, E.Minute % 60, *E.Who, *E.Kind, *Fields);

		// falling asleep, it thinks over what it remembers about the player (stage D1, spec TH1)
		if (E.Kind == TEXT("asleep"))
		{
			// Cached readings can finish reflection synchronously and append to Log, invalidating E.
			const FString Sleeper = E.Who;
			Reflect(Sleeper, E.Minute);
			continue;
		}
		// spec RS1: going to the player to speak first or to have it out, it gets its line ready as it sets off
		if (E.Kind == TEXT("start") && Sim->bLive)
		{
			FString Activity, Target;
			for (const TPair<FString, FString>& F : E.Fields)
			{
				Activity = F.Key == TEXT("activity") ? F.Value : Activity;
				Target = F.Key == TEXT("target") ? F.Value : Target;
			}
			const FVillageLife::FVillager* Vil = Find(E.Who);
			if (Target == TEXT("player") && (Activity == TEXT("approach") || Activity == TEXT("confront")) && Vil && Vil->Activity == Activity)
			{
				PrepareArrival(E.Who, Activity, ArrivalSituation(Activity, Sim->ApproachTopic(*Vil), Vil->Reason));
			}
			else if (const FArrivalLine* L = Arrival.Find(E.Who); L && !L->bArrived)
			{
				Arrival.Remove(E.Who); // it gave up going: the prepared line is not used. One that has arrived still says its line
				// as it moves on (T-003: a confront followed by 'start work' in the same minute lost its line)
			}
		}
		// speaking first (spec C1, C2): one line about what is on its mind; the player may answer it with E, or walk on
		if (E.Kind == TEXT("approaches") && Sim->bLive)
		{
			TestTopicFor = E.Who == TestTopicFor ? FString() : TestTopicFor;
			AVillageCharacter* A = Actor(E.Who);
			const APlayerController* PC = GetWorld()->GetFirstPlayerController();
			AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr;
			FString Topic;
			for (const TPair<FString, FString>& F : E.Fields)
			{
				Topic = F.Key == TEXT("topic") ? F.Value : Topic;
			}
			if (A && Player && !A->bInConversation && !Player->GetTalkingTo())
			{
				if (UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
				{
					Mem->MarkSpokeWithPlayer(E.Who); // raised now, answered or not
				}
				A->FaceToward(Player->GetActorLocation());
				Arrive(E.Who, TEXT("approach"), ArrivalSituation(TEXT("approach"), Topic, FString()));
			}
			else
			{
				Arrival.Remove(E.Who);
			}
		}
		// a confrontation is seen and heard: the villager says one line to the player's face (background call)
		if (E.Kind == TEXT("confronts") && Sim->bLive)
		{
			AVillageCharacter* A = Actor(E.Who);
			const FVillageLife::FVillager* Vil = Find(E.Who);
			if (A && Vil && !A->bInConversation)
			{
				// the cause it set off with (prepared, spec RS1); one it confronts without having set off for the player is asked now
				const FArrivalLine* L = Arrival.Find(E.Who);
				Arrive(E.Who, TEXT("confront"), L && L->Kind == TEXT("confront") ? L->Situation : ArrivalSituation(TEXT("confront"), FString(), Vil->Reason));
			}
			else
			{
				Arrival.Remove(E.Who);
			}
		}
	}
}

FString UVillageLifeSubsystem::ArrivalSituation(const FString& Kind, const FString& Topic, const FString& Cause) const
{
	FString Situation;
	const FString Key = Kind == TEXT("confront") ? TEXT("confront") : (Topic.IsEmpty() ? TEXT("approach_fond") : TEXT("approach_topic"));
	LifePrompts()->GetObjectField(TEXT("situations"))->TryGetStringField(Key, Situation);
	return Situation.Replace(TEXT("{topic}"), *Topic).Replace(TEXT("{cause}"), *Cause);
}

void UVillageLifeSubsystem::PrepareArrival(const FString& Who, const FString& Kind, const FString& Situation)
{
	UVillageDialogueSubsystem* D = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	AVillageCharacter* A = Actor(Who);
	if (!D || !A)
	{
		return;
	}
	FArrivalLine& L = Arrival.Add(Who);
	L.Kind = Kind;
	L.Situation = Situation;
	L.DecidedAt = FPlatformTime::Seconds();
	L.Id = ++NextArrivalId;
	UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s gets its line ready (%s)"), *Who, *Kind);
	TWeakObjectPtr<UVillageLifeSubsystem> WeakThis(this);
	const uint32 Id = L.Id;
	D->RequestRemark(A, Situation, [WeakThis, Who, Id](const FString& Line)
	{
		UVillageLifeSubsystem* Self = WeakThis.Get();
		FArrivalLine* Got = Self ? Self->Arrival.Find(Who) : nullptr;
		if (!Got || Got->Id != Id)
		{
			return; // it gave up going, or set off again with something else on its mind
		}
		Got->Line = Line;
		Got->bReady = true;
		if (Got->bArrived)
		{
			const FArrivalLine Done = *Got;
			Self->Arrival.Remove(Who);
			Self->ShowArrivalLine(Who, Done);
		}
	});
}

void UVillageLifeSubsystem::Arrive(const FString& Who, const FString& Kind, const FString& Situation)
{
	FArrivalLine* L = Arrival.Find(Who);
	if (!L || L->Kind != Kind || L->Situation != Situation)
	{
		PrepareArrival(Who, Kind, Situation); // nothing ready, or ready about something no longer on its mind: asked now
		L = Arrival.Find(Who);
		if (!L)
		{
			return;
		}
	}
	L->bArrived = true;
	L->ArrivedAt = FPlatformTime::Seconds();
	if (L->bReady)
	{
		const FArrivalLine Done = *L;
		Arrival.Remove(Who);
		ShowArrivalLine(Who, Done);
		return;
	}
	// spec RS1/E83 (owner's option c): it got here before its words did: it turns to the player and reacts at once (a mark, not a
	// line); the line replaces the mark when it is ready
	const TSharedPtr<FJsonObject> R = VillageData::Obj(VillageData::Json(TEXT("data/performance.json")), TEXT("arrival_reaction"), TEXT("data/performance.json"));
	const FString Mark = VillageData::Str(R, Kind, TEXT("data/performance.json"));
	AVillageCharacter* A = Actor(Who);
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	const APawn* Player = PC ? PC->GetPawn() : nullptr;
	if (A && !Mark.IsEmpty())
	{
		if (Player)
		{
			A->FaceToward(Player->GetActorLocation());
		}
		A->ShowBubble(Mark, static_cast<float>(VillageData::Num(R, TEXT("seconds"), TEXT("data/performance.json"), 8.0)));
		L->bReacted = true;
		UE_LOG(LogVillageLifeGame, Log, TEXT("[rs] %s reacts on arriving (%s) while its line is written"), *Who, *Kind);
	}
}

void UVillageLifeSubsystem::ShowArrivalLine(const FString& Who, const FArrivalLine& L)
{
	AVillageCharacter* A = Actor(Who);
	const APlayerController* PC = GetWorld() ? GetWorld()->GetFirstPlayerController() : nullptr;
	AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr;
	const double Now = FPlatformTime::Seconds();
	if (A && L.bReacted && L.Line.IsEmpty())
	{
		A->HideBubble(); // no line came (the model failed or was guarded out): the mark does not linger
	}
	if (!A || L.Line.IsEmpty())
	{
		return;
	}
	if (L.Kind == TEXT("approach"))
	{
		if (!Player || Player->GetTalkingTo() || A->bInConversation)
		{
			return;
		}
		const float Seconds = static_cast<float>(LifeTuning().Num(TEXT("conversation"), TEXT("answer_seconds")));
		UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s speaks first: %s"), *Who, *L.Line);
		A->ShowBubble(L.Line, Seconds);
		Player->OfferConversation(A, L.Line, Seconds);
	}
	else
	{
		UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s says as it confronts: %s"), *Who, *L.Line);
		A->ShowBubble(L.Line, 5.0f);
	}
	// spec RS2: event -> shown, and how long before arriving the line was asked for
	UE_LOG(LogVillageLifeGame, Log, TEXT("[rs] %s %s line shown %.0f ms after arriving (asked %.0f ms before arriving)"), *Who, *L.Kind,
		(Now - L.ArrivedAt) * 1000.0, (L.ArrivedAt - L.DecidedAt) * 1000.0);
}

void UVillageLifeSubsystem::CatchUp()
{
	Arrival.Reset(); // spec RS1: a line got ready before skipped time is not said after it
	const int64 Target = ClockMinute();
	bool bFresh = false, bRestored = false;
	if (!Sim.IsValid() || Target < Sim->Minute - 2)
	{
		bRestored = Restart(Target);
		bFresh = !bRestored; // new lives start at home at 04:00, wherever the actors happen to stand in the level
	}
	if (Target <= Sim->Minute)
	{
		if (bRestored)
		{
			ApplyToActors(true); // put everyone where the saved lives left them
		}
		return;
	}
	if (bFresh || bRestored)
	{
		// positions come from the lives (home, or where the save left them), not from where the actors stand in the level
		TArray<TArray<double>> Keep;
		for (const TPair<FString, FVillageLife::FVillager>& P : Sim->V)
		{
			Keep.Add({P.Value.Pos[0], P.Value.Pos[1]});
		}
		SyncFromActors();
		int32 i = 0;
		for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
		{
			if (bFresh)
			{
				FVillageLife::PlacePos(P.Value.Home, P.Value.Pos[0], P.Value.Pos[1]);
			}
			else
			{
				P.Value.Pos[0] = Keep[i][0];
				P.Value.Pos[1] = Keep[i][1];
			}
			++i;
		}
	}
	else
	{
		SyncFromActors();
	}
	Sim->bLive = false; // nobody walks during skipped time: the rules move them, then they are put there
	Sim->SetSource(TEXT("player"), nullptr); // and the player is not around (asleep, or the clock jumped): nobody to walk up to
	if (const APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		if (AVillageCharacter* P = Cast<AVillageCharacter>(PC->GetPawn()))
		{
			P->OfferConversation(nullptr, FString(), 0.0f); // an offer to talk does not outlast skipped time (it is not "ignored")
		}
	}
	Sim->ArriveCm = 25.0;
	const int32 From = Sim->Log.Num();
	auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>();
	while (Sim->Minute < Target) // the same as Sim->Run, minute by minute, so the work done in skipped time uses its materials (spec J1)
	{
		const int32 BeforeStep = Sim->Log.Num();
		Sim->Step();
		UseNeeds(1.0);
		if (Commissions)
		{
			const int32 End = Sim->Log.Num();
			for (int32 Index = BeforeStep; Index < End; ++Index)
			{
				const auto& E = Sim->Log[Index];
				if (E.Kind != TEXT("talk")) { continue; }
				const auto* Other = E.Fields.FindByPredicate([](const auto& Field) { return Field.Key == TEXT("other"); });
				if (Other)
				{
					const FString A = E.Who, B = Other->Value;
					Commissions->Meet(A, B); // can append to the life log
				}
			}
		}
	}
	if (Commissions) { Commissions->TickLedger(); }
	// spec G8, Z2: every meeting the life rules made in the skipped time is a chance for news, under the same rules as a talk
	TArray<TTuple<int64, FString, FString>> Meetings;
	for (int32 i = From; i < Sim->Log.Num(); ++i)
	{
		const FVillageLife::FLogEntry& E = Sim->Log[i];
		if (E.Kind == TEXT("talk"))
		{
			for (const TPair<FString, FString>& F : E.Fields)
			{
				if (F.Key == TEXT("other"))
				{
					Meetings.Add(MakeTuple(E.Minute, E.Who, F.Value));
				}
			}
		}
	}
	HandleNewLog(From);
	if (UVillageGossipSubsystem* G = GetWorld()->GetSubsystem<UVillageGossipSubsystem>())
	{
		G->MeetInSkippedTime(Meetings);
	}
	Sim->bLive = true;
	Sim->ArriveCm = LiveArriveCm;
	ApplyToActors(true);
	RefreshTopics();
	StageSave();
}

void UVillageLifeSubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!GetWorld() || !GetWorld()->IsGameWorld())
	{
		return;
	}
	const int64 Target = ClockMinute();
	if (!Sim.IsValid() || Target < Sim->Minute - 2 || Target - Sim->Minute > SkipMinutes)
	{
		CatchUp();
	}
	else
	{
		while (Sim->Minute < Target)
		{
			SyncFromActors();
			const int32 From = Sim->Log.Num();
			Sim->Step();
			UseNeeds(1.0); // spec J1: its work uses up what it needs
			HandleNewLog(From);
			ApplyToActors(false);
			if (Sim->Minute % SaveEveryMinutes == 0)
			{
				if (auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>()) { Commissions->TickLedger(); }
				RefreshTopics();
				StageSave();
			}
			CheckConversation();
		}
	}
	// testing aid (spec LG8): the villager the player talks to, in the dialogue box itself
	BoxAccum += DeltaTime;
	if (BoxAccum > 0.25)
	{
		BoxAccum = 0.0;
		const APlayerController* PC = GetWorld()->GetFirstPlayerController();
		AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr;
		UVillageDialogueWidget* W = Player ? Player->GetDialogueWidget() : nullptr;
		if (W && W->IsOpen())
		{
			const AVillageCharacter* Npc = Player->GetTalkingTo();
			const FVillageLife::FVillager* Vil = Npc ? Find(Npc->EntityID) : nullptr;
			FString Info;
			if (bDebug && GMoodInBox && Vil)
			{
				int32 Trust = 0;
				if (const UVillageMemorySubsystem* M = GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
				{
					Trust = M->GetRelationship(Npc->EntityID, TEXT("player")).Trust;
				}
				const FVillageLife::FRel* PR = Vil->FindRel(TEXT("player"));
				Info = FString::Printf(TEXT("%s%s  |  trust %+d, fear of you %.2f  |  %s  |  %d of your lines"), *Vil->MoodLabel,
					Vil->MoodCause.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" (%s)"), *Vil->MoodCause), Trust, PR ? PR->Fear : 0.0,
					*Sim->DescribeStay(*Vil, Player->GetPlayerTurns()), Player->GetPlayerTurns());
					if (Vil->Beliefs.Num() > 0 || Sim->CurIntention(*Vil))
					{
						Info += TEXT("\n") + DescribeThoughts(Npc->EntityID);
					}
			}
			W->SetDebugInfo(Info);
		}
	}
	if (bDebug)
	{
		DebugAccum += DeltaTime;
		if (DebugAccum > 0.25)
		{
			DebugAccum = 0.0;
			for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
			{
				if (AVillageCharacter* A = Actor(P.Key))
				{
					A->SetDebugText(Describe(P.Key).Replace(TEXT(" | "), TEXT("\n")));
				}
			}
		}
	}
}

bool UVillageLifeSubsystem::GetGoal(const AVillageCharacter* Npc, FVector& OutGoal, FString& OutPlace, FString& OutActivity) const
{
	const FVillageLife::FVillager* Vil = Npc ? Find(Npc->EntityID) : nullptr;
	if (!Vil)
	{
		return false;
	}
	OutActivity = Vil->Activity;
	OutPlace = Vil->Place;
	const double Z = Npc->GetActorLocation().Z;
	if (Vil->bWaiting) // leading the player, who has fallen behind: it waits for them (spec A5)
	{
		OutGoal = Npc->GetActorLocation();
		return true;
	}
	if ((Vil->Activity == TEXT("visit") || Vil->Activity == TEXT("confront") || Vil->Activity == TEXT("approach")) && !Vil->TargetAgent.IsEmpty())
	{
		OutPlace = FString();
		if (Vil->TargetAgent == TEXT("player"))
		{
			const APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (const APawn* P = PC ? PC->GetPawn() : nullptr)
			{
				OutGoal = FVector(P->GetActorLocation().X, P->GetActorLocation().Y, Z);
				return true;
			}
		}
		else if (const AVillageCharacter* T = Actor(Vil->TargetAgent))
		{
			OutGoal = FVector(T->GetActorLocation().X, T->GetActorLocation().Y, Z);
			return true;
		}
		OutGoal = Npc->GetActorLocation();
		return true;
	}
	double X = 0.0, Y = 0.0;
	if (Vil->Activity == TEXT("talk") || Vil->Activity == TEXT("await") || Vil->Place.IsEmpty() || !FVillageLife::PlacePos(Vil->Place, X, Y))
	{
		OutGoal = Npc->GetActorLocation(); // talking (or nowhere to go): stay put
		return true;
	}
	OutGoal = FVector(X, Y, Z);
	return true;
}

void UVillageLifeSubsystem::PlayerEvent(const FString& NpcId, const FString& Sentiment)
{
	double Des = 0.0, Threat = 0.0;
	if (!Sim.IsValid() || !Sim->V.Contains(NpcId) || !FVillageLife::JudgeToEvent(Sentiment, Des, Threat) || (Des == 0.0 && Threat == 0.0))
	{
		return;
	}
	Event(TEXT("player"), NpcId, Des, Threat);
}

double UVillageLifeSubsystem::PlayerLine(const FString& NpcId, const FString& Sentiment, const FString& Act, const FString& About, const FString& Judgement)
{
	if (!Sim.IsValid() || !Sim->V.Contains(NpcId))
	{
		return 0.0;
	}
	SyncFromActors();
	const int32 From = Sim->Log.Num();
	const double Moved = Sim->LineEvent(TEXT("player"), NpcId, Sentiment, Act, About, Judgement);
	HandleNewLog(From);
	StageSave(); // a feeling the player caused must survive a quit right after it (spec LG7)
	return Moved;
}

void UVillageLifeSubsystem::ConversationStarted(const FString& NpcId)
{
	if (Sim.IsValid() && Sim->V.Contains(NpcId))
	{
		const int32 From = Sim->Log.Num();
		for (const TPair<FString, FVillageLife::FVillager>& P : Sim->V)
		{
			if (P.Key != NpcId && P.Value.Activity == TEXT("talk") && P.Value.TargetAgent == TEXT("player"))
			{
				Sim->SpokeWithPlayer(P.Key);
			}
		}
		Sim->WakeForTalk(NpcId);
		HandleNewLog(From);
		StageSave();
	}
}

void UVillageLifeSubsystem::ConversationEnded(const FString& NpcId)
{
	if (Sim.IsValid())
	{
		Sim->SpokeWithPlayer(NpcId);
		StageSave();
	}
}

// spec A6: the life rules' capabilities (lead, eat_with, wait) are dispatched through the same registry as any other
static struct FRegisterLifeHandler
{
	FRegisterLifeHandler()
	{
		VillageCapabilities::RegisterHandler(TEXT("life"), [](const VillageCapabilities::FHandlerArgs& A)
		{
			VillageCapabilities::FHandlerResult R;
			if (UVillageLifeSubsystem* L = A.World ? A.World->GetSubsystem<UVillageLifeSubsystem>() : nullptr)
			{
				R.Note = L->RequestKnown(A.NpcId, A.Asked.Kind, A.Asked.Place, A.Asked.Said, R.bSetsOff);
				R.bAccepted = R.bSetsOff; // it agreed (and sets off, or waits)
			}
			return R;
		});
	}
} GRegisterLifeHandler;

void UVillageLifeSubsystem::UseNeeds(double Minutes)
{
	UVillageQuestSubsystem* Q = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageQuestSubsystem>() : nullptr;
	if (!Q || !Sim.IsValid())
	{
		return;
	}
	for (const TPair<FString, FVillageLife::FVillager>& P : Sim->V)
	{
		if (!P.Value.bAsleep)
		{
			Q->Use(P.Key, P.Value.Activity, Minutes);
			Q->Make(P.Key, P.Value.Activity, Minutes);
		}
	}
}

FString UVillageLifeSubsystem::Request(const FString& NpcId, const FString& Line, bool& bOutSetsOff)
{
	FString Kind, Place, Said;
	FVillageLife::RecogniseRequest(Line, Kind, Place, Said);
	return RequestKnown(NpcId, Kind, Place, Said, bOutSetsOff);
}

FString UVillageLifeSubsystem::RequestKnown(const FString& NpcId, const FString& Kind, const FString& Place, const FString& Said, bool& bOutSetsOff)
{
	bOutSetsOff = false;
	if (!Sim.IsValid() || !Sim->V.Contains(NpcId) || Kind.IsEmpty())
	{
		return FString();
	}
	SyncFromActors();
	const int32 From = Sim->Log.Num();
	const FVillageLife::FRequestResult R = Sim->RequestKnown(NpcId, Kind, Place, Said);
	HandleNewLog(From);
	if (R.Kind.IsEmpty())
	{
		return FString();
	}
	StageSave(); // a promise must survive a quit right after it
	bOutSetsOff = R.bAccepted;
	const TSharedPtr<FJsonObject> P = LifePrompts()->GetObjectField(TEXT("together"));
	auto What = [](const FString& Kind, const FString& Place)
	{
		return FVillageLife::TogetherText(Kind, TEXT("what")).Replace(TEXT("{place}"), *FVillageLife::PlaceDisplay(Place));
	};
	const FString Places = FString::Join(FVillageLife::NamedPlaces(), TEXT(", "));
	FString Note;
	if (R.Why == TEXT("unknown place"))
	{
		Note = P->GetStringField(TEXT("unknown_place")).Replace(TEXT("{said}"), *R.Unknown).Replace(TEXT("{places}"), *Places);
	}
	else if (R.Why == TEXT("no place"))
	{
		Note = P->GetStringField(TEXT("no_place")).Replace(TEXT("{places}"), *Places);
	}
	else if (R.Why == TEXT("already promised"))
	{
		const FVillageLife::FVillager* Vil = Find(NpcId);
		Note = P->GetStringField(TEXT("busy")).Replace(TEXT("{what}"), *What(R.Kind, R.Place))
			.Replace(TEXT("{promised}"), Vil ? *What(Vil->Together.Kind, Vil->Together.Place) : TEXT(""));
	}
	else if (R.bAccepted)
	{
		Note = P->GetStringField(FVillageLife::TogetherText(R.Kind, TEXT("target")) == TEXT("here") ? TEXT("accepted_wait") : TEXT("accepted"))
			.Replace(TEXT("{what}"), *What(R.Kind, R.Place));
	}
	else
	{
		// why, in words: its feelings for the player, or what else it has to do (the same words as its goodbyes, spec C3)
		FString Why = R.Why;
		const TSharedPtr<FJsonObject>* Words = nullptr;
		if (!(P->TryGetObjectField(TEXT("why"), Words) && (*Words)->TryGetStringField(R.Why, Why)))
		{
			LifePrompts()->GetObjectField(TEXT("leave_reasons"))->TryGetStringField(R.Why, Why);
		}
		Note = P->GetStringField(TEXT("refused")).Replace(TEXT("{what}"), *What(R.Kind, R.Place)).Replace(TEXT("{why}"), *Why);
	}
	UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s was asked to %s: %s (%s)"), *NpcId, *What(R.Kind, R.Place), R.bAccepted ? TEXT("agreed") : TEXT("no"), *R.Why);
	return Note;
}

void UVillageLifeSubsystem::Event(const FString& Source, const FString& Target, double Desirability, double Threat)
{
	if (!Sim.IsValid())
	{
		return;
	}
	SyncFromActors();
	const int32 From = Sim->Log.Num();
	Sim->Event(Source, Target, Desirability, Threat, TEXT("social event"));
	HandleNewLog(From);
	StageSave(); // a fright or a grudge must survive a quit right after it (spec LG7)
}

void UVillageLifeSubsystem::Talked(const FString& A, const FString& B, double Outcome)
{
	if (Sim.IsValid())
	{
		const int32 From = Sim->Log.Num();
		Sim->OnTalked(A, B, Outcome);
		if (auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>()) { Commissions->Meet(A, B); }
		HandleNewLog(From);
		StageSave();
	}
}

bool UVillageLifeSubsystem::FeelForTest(const FString& Target, const FString& Emotion, double Amount,
	const FString& Source, const FString& About, const FString& Cause)
{
	auto* Vil = Sim ? Sim->V.Find(Target) : nullptr;
	if (!Vil || !FMath::IsFinite(Amount)) { return false; }
	for (int32 Index = 0; Index < FVillageLife::FVillager::NumEmo; ++Index)
	{
		if (Emotion != FVillageLife::EmotionName(Index)) { continue; }
		Vil->Emo[Index] = FMath::Clamp(Amount, 0.0, 1.0);
		Vil->EmoSource[Index] = Source;
		Vil->EmoAbout[Index] = About;
		Vil->EmoCause[Index] = Cause;
		StageSave();
		return true;
	}
	return false;
}

float UVillageLifeSubsystem::AnswerRadius() const
{
	return static_cast<float>(LifeTuning().Num(TEXT("conversation"), TEXT("answer_radius")));
}

void UVillageLifeSubsystem::RefreshTopics()
{
	const UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!Sim.IsValid() || !Mem)
	{
		return;
	}
	const int32 MinImp = static_cast<int32>(LifeTuning().Num(TEXT("conversation"), TEXT("topic_min_importance")));
	auto* Commissions = GetWorld()->GetSubsystem<UVillageCommissionSubsystem>();
	for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
	{
		FString Fact;
		int32 Imp = 0;
		if (P.Value.Activity == TEXT("approach") || (P.Key == TestTopicFor && P.Value.Topic > 0.0))
		{
			continue; // already on its way to say it (or a test gave it this topic)
		}
		if (Mem->NewsForPlayer(P.Key, MinImp, Fact, Imp))
		{
			if (Fact != P.Value.TopicText)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s has something to tell the player: %s"), *P.Key, *Fact);
			}
			Sim->SetTopic(P.Key, FMath::Clamp(Imp / 10.0, 0.0, 1.0), Fact);
		}
		else if (const FString Errand = Commissions ? Commissions->OfferTopic(P.Key) : FString(); !Errand.IsEmpty())
		{
			Sim->SetTopic(P.Key, FMath::Clamp(MinImp / 10.0, 0.0, 1.0), Errand);
		}
		else
		{
			Sim->SetTopic(P.Key, 0.0, FString());
		}
	}
}

void UVillageLifeSubsystem::SetTopicForTest(const FString& NpcId, double Weight, const FString& Text)
{
	if (Sim.IsValid())
	{
		Sim->SetTopic(NpcId, Weight, Text);
		TestTopicFor = NpcId;
		UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s has something to tell the player: %s (test)"), *NpcId, *Text);
	}
}

void UVillageLifeSubsystem::PlayerIgnored(const FString& NpcId)
{
	if (!Sim.IsValid() || !Sim->V.Contains(NpcId))
	{
		return;
	}
	UE_LOG(LogVillageLifeGame, Log, TEXT("[life] the player walked on: %s was ignored"), *NpcId);
	if (UVillageMemorySubsystem* Mem = GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>())
	{
		FString Fact;
		LifePrompts()->TryGetStringField(TEXT("ignored_fact"), Fact);
		const int32 Imp = static_cast<int32>(LifeTuning().Num(TEXT("conversation"), TEXT("ignored_importance")));
		const FString Ev = UVillageMemorySubsystem::RecordEventText(TEXT("ignored"), {});
		Mem->AddRecord(NpcId, TEXT("did"), TEXT("player"), NpcId, FString(), Ev, Fact, Imp, 0, 0, FString(), FString(), TEXT("reputation"));
		Mem->MarkSpokeWithPlayer(NpcId); // being ignored is not news to bring up again at once
	}
	Event(TEXT("player"), NpcId, LifeTuning().Num(TEXT("conversation"), TEXT("ignored_desirability")), 0.0);
}

void UVillageLifeSubsystem::CheckConversation()
{
	const APlayerController* PC = GetWorld()->GetFirstPlayerController();
	AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr;
	AVillageCharacter* Npc = Player ? Player->GetTalkingTo() : nullptr;
	const FVillageLife::FVillager* Vil = Npc ? Find(Npc->EntityID) : nullptr;
	if (!Vil || !Player->IsDialogueIdle() || Vil->Activity == TEXT("flee"))
	{
		return; // never mid-reply; fleeing has its own, immediate way out (ApplyToActors)
	}
	FString Why;
	if (Sim->WantsToLeave(*Vil, Player->GetPlayerTurns(), Why))
	{
		Player->NpcEndsConversation(Why);
	}
}

FString UVillageLifeSubsystem::MoodLine(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil || Vil->MoodLabel == TEXT("content"))
	{
		return FString();
	}
	FString Word = Vil->MoodLabel, Line;
	const TSharedPtr<FJsonObject>* Moods = nullptr;
	if (LifePrompts()->TryGetObjectField(TEXT("moods"), Moods))
	{
		(*Moods)->TryGetStringField(Vil->MoodLabel, Word);
	}
	LifePrompts()->TryGetStringField(TEXT("mood_line"), Line);
	return Line.Replace(TEXT("{mood}"), *Word).Replace(TEXT("{cause}"), *Vil->MoodCause);
}

FString UVillageLifeSubsystem::NowLine(const FString& EntityId) const
{
	// tools/village_life.py now_text: the game's facts (FVillageLife::Now) in the words of prompts/life.json now
	if (!Sim.IsValid() || !Sim->V.Contains(EntityId))
	{
		return FString();
	}
	const FVillageLife::FNow N = Sim->Now(EntityId);
	const TSharedPtr<FJsonObject> W = LifePrompts()->GetObjectField(TEXT("now"));
	const TSharedPtr<FJsonObject> Where = W->GetObjectField(TEXT("where"));
	const TMap<FString, FString> Names = VillagerNames();
	auto Who = [&Names](const FString& E) { return E == TEXT("player") ? FString(TEXT("the player")) : (Names.Contains(E) ? Names[E] : E); };
	auto P = [](const FString& Place) { return FVillageLife::PlaceDisplay(Place); };
	FString WhereText;
	if (!N.Here.IsEmpty())
	{
		WhereText = Where->GetStringField(TEXT("here")).Replace(TEXT("{here}"), *P(N.Here));
	}
	else if (!N.Heading.IsEmpty() && !N.Near.IsEmpty())
	{
		WhereText = Where->GetStringField(TEXT("heading_near")).Replace(TEXT("{near}"), *P(N.Near)).Replace(TEXT("{heading}"), *P(N.Heading));
	}
	else if (!N.Heading.IsEmpty())
	{
		WhereText = Where->GetStringField(TEXT("heading")).Replace(TEXT("{heading}"), *P(N.Heading));
	}
	else if (!N.Near.IsEmpty())
	{
		WhereText = Where->GetStringField(TEXT("near")).Replace(TEXT("{near}"), *P(N.Near));
	}
	else
	{
		WhereText = Where->GetStringField(TEXT("out"));
	}
	FString Doing, Together, Last;
	if (N.bTogether)
	{
		const TSharedPtr<FJsonObject> TW = W->GetObjectField(TEXT("together"));
		if (N.TState == TEXT("go"))
		{
			Together = TW->GetStringField(TEXT("go")).Replace(TEXT("{place}"), *P(N.TPlace)) + (N.bWaiting ? TW->GetStringField(TEXT("waiting")) : FString());
		}
		else if (N.bEating)
		{
			Together = TW->GetStringField(TEXT("eating")).Replace(TEXT("{place}"), *P(N.TPlace));
		}
		else if (FVillageLife::TogetherText(N.TKind, TEXT("target")) == TEXT("here"))
		{
			Together = TW->GetStringField(TEXT("wait"));
		}
		else
		{
			Together = TW->GetStringField(TEXT("there")).Replace(TEXT("{place}"), *P(N.TPlace));
		}
	}
	else if (N.Heading.IsEmpty() || N.Doing == TEXT("visit") || N.Doing == TEXT("confront") || N.Doing == TEXT("flee") || N.Doing == TEXT("approach") || N.Doing == TEXT("talk"))
	{
		// on the way somewhere, 'where' already says so; what it will do there is not yet what it is doing
		W->GetObjectField(TEXT("doing"))->TryGetStringField(N.Doing, Doing);
		Doing = Doing.Replace(TEXT("{other}"), *Who(N.Other));
	}
	if (N.bLast)
	{
		const FString What = FVillageLife::TogetherText(N.LastKind, TEXT("what")).Replace(TEXT("{place}"), *P(N.LastPlace));
		Last = W->GetObjectField(TEXT("last"))->GetStringField(N.bLastDone ? TEXT("done") : TEXT("cancelled")).Replace(TEXT("{what}"), *What).Replace(TEXT("{why}"), *N.LastWhy);
	}
	return W->GetStringField(TEXT("line")).Replace(TEXT("{where}"), *WhereText).Replace(TEXT("{doing}"), *Doing).Replace(TEXT("{together}"), *Together).Replace(TEXT("{last}"), *Last);
}

void UVillageLifeSubsystem::BriefPlaceAndDoing(const FString& EntityId, FString& OutPlace, FString& OutDoing, bool bAllowMemConversation) const
{
	OutPlace.Reset();
	OutDoing = TEXT("resting");
	if (!Sim.IsValid() || !Sim->V.Contains(EntityId))
	{
		return;
	}
	const FVillageLife::FVillager* Vil = Find(EntityId);
	const FVillageLife::FNow N = Sim->Now(EntityId);
	const UVillageMemorySubsystem* Mem = bAllowMemConversation && GetWorld() && GetWorld()->GetGameInstance()
		? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	const AVillageCharacter* NpcActor = Actor(EntityId);
	const bool bTalkingToPlayer = (Vil && Vil->TalkingWith == TEXT("player"))
		|| (NpcActor && NpcActor->bInConversation)
		|| (Mem && Mem->IsInConversation(EntityId));
	const TMap<FString, FString> Names = VillagerNames();
	auto Who = [&Names](const FString& E) { return E == TEXT("player") ? FString(TEXT("the traveller")) : (Names.Contains(E) ? Names[E] : E); };
	auto P = [](const FString& Place) { return FVillageLife::PlaceDisplay(Place); };

	if (Vil && Vil->bAsleep && !bTalkingToPlayer)
	{
		OutPlace = !Vil->Home.IsEmpty() ? FString::Printf(TEXT("at %s"), *P(Vil->Home)) : FString(TEXT("at home"));
		OutDoing = TEXT("sleeping");
		return;
	}
	if (!N.Here.IsEmpty())
	{
		OutPlace = FString::Printf(TEXT("at %s"), *P(N.Here));
	}
	else if (!N.Heading.IsEmpty() && !N.Near.IsEmpty())
	{
		OutPlace = FString::Printf(TEXT("near %s, on the way to %s"), *P(N.Near), *P(N.Heading));
	}
	else if (!N.Heading.IsEmpty())
	{
		OutPlace = FString::Printf(TEXT("on the way to %s"), *P(N.Heading));
	}
	else if (!N.Near.IsEmpty())
	{
		OutPlace = FString::Printf(TEXT("near %s"), *P(N.Near));
	}
	else if (Vil && !Vil->Place.IsEmpty())
	{
		OutPlace = FString::Printf(TEXT("at %s"), *P(Vil->Place));
	}

	if (N.bTogether)
	{
		if (N.TState == TEXT("go"))
		{
			OutDoing = FString::Printf(TEXT("taking the traveller to %s"), *P(N.TPlace));
		}
		else if (N.bEating)
		{
			OutDoing = TEXT("eating with the traveller");
		}
		else if (FVillageLife::TogetherText(N.TKind, TEXT("target")) == TEXT("here"))
		{
			OutDoing = TEXT("waiting here for the traveller");
		}
		else
		{
			OutDoing = FString::Printf(TEXT("with the traveller at %s"), *P(N.TPlace));
		}
		return;
	}
	if (bTalkingToPlayer && N.Doing != TEXT("flee"))
	{
		if (!N.Here.IsEmpty())
		{
			OutPlace = FString::Printf(TEXT("at %s"), *P(N.Here));
		}
		else if (!N.Near.IsEmpty())
		{
			OutPlace = FString::Printf(TEXT("near %s"), *P(N.Near));
		}
		else if (Vil && !Vil->Place.IsEmpty())
		{
			OutPlace = FString::Printf(TEXT("at %s"), *P(Vil->Place));
		}
		OutDoing = FString::Printf(TEXT("talking with %s"), *Who(TEXT("player")));
		return;
	}
	if (N.Doing == TEXT("work")) OutDoing = TEXT("working");
	else if (N.Doing == TEXT("eat")) OutDoing = TEXT("eating");
	else if (N.Doing == TEXT("socialise")) OutDoing = TEXT("resting");
	else if (N.Doing == TEXT("idle")) OutDoing = TEXT("taking it easy");
	else if (N.Doing == TEXT("sleep")) OutDoing = TEXT("sleeping");
	else if (N.Doing == TEXT("talk")) OutDoing = FString::Printf(TEXT("talking with %s"), *Who(N.Other));
	else if (N.Doing == TEXT("visit")) OutDoing = FString::Printf(TEXT("going to see %s"), *Who(N.Other));
	else if (N.Doing == TEXT("fetch")) OutDoing = FString::Printf(TEXT("going to trade with %s"), *Who(N.Other));
	else if (N.Doing == TEXT("flee")) OutDoing = FString::Printf(TEXT("getting away from %s"), *Who(N.Other));
	else if (N.Doing == TEXT("confront")) OutDoing = FString::Printf(TEXT("confronting %s"), *Who(N.Other));
	else if (N.Doing == TEXT("approach")) OutDoing = TEXT("coming over to talk");
}

FString UVillageLifeSubsystem::BriefNeighboursLines(const FString& SelfId) const
{
	const FString File = TEXT("prompts/brief.json");
	const TSharedPtr<FJsonObject> B = VillageData::Json(File);
	if (!B.IsValid() || !GetWorld())
	{
		return FString();
	}
	struct FNeighbourEntry
	{
		FString Id;
		FString Name;
	};
	TArray<FNeighbourEntry> Others;
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		if (!It->IsPlayerControlled() && !It->EntityID.IsEmpty() && It->EntityID != SelfId && !It->DisplayName.IsEmpty())
		{
			Others.Add({It->EntityID, It->DisplayName});
		}
	}
	Others.Sort([](const FNeighbourEntry& A, const FNeighbourEntry& BEntry) { return A.Name < BEntry.Name; });
	const FString SeenT = VillageData::Str(B, TEXT("neighbour"), File);
	const FString UnseenT = VillageData::Str(B, TEXT("neighbour_unseen"), File);
	const FString NobodyElse = VillageData::Str(B, TEXT("nobody_else"), File);

	TArray<FString> Lines;
	for (const FNeighbourEntry& O : Others)
	{
		const VillagePrompts::FPersonRole Role = VillagePrompts::PersonRole(O.Id, O.Name);
		FString NPlace, NDoing;
		BriefPlaceAndDoing(O.Id, NPlace, NDoing, false);
		if (NPlace.IsEmpty())
		{
			Lines.Add(UnseenT.Replace(TEXT("{name}"), *O.Name).Replace(TEXT("{role}"), *Role.Role));
		}
		else
		{
			Lines.Add(SeenT.Replace(TEXT("{name}"), *O.Name).Replace(TEXT("{role}"), *Role.Role)
				.Replace(TEXT("{place}"), *NPlace).Replace(TEXT("{doing}"), *NDoing));
		}
	}
	if (!NobodyElse.IsEmpty())
	{
		Lines.Add(NobodyElse);
	}
	return FString::Join(Lines, TEXT("\n"));
}

FString UVillageLifeSubsystem::BriefTogetherPromise(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil || !Vil->bHasTogether)
	{
		return FString();
	}
	const FString File = TEXT("prompts/brief.json");
	const TSharedPtr<FJsonObject> B = VillageData::Json(File);
	const FString What = FVillageLife::TogetherText(Vil->Together.Kind, TEXT("what")).Replace(TEXT("{place}"), *FVillageLife::PlaceDisplay(Vil->Together.Place));
	if (What.IsEmpty())
	{
		return FString();
	}
	if (B.IsValid())
	{
		const FString T = VillageData::Str(B, TEXT("between_activity"), File);
		if (!T.IsEmpty())
		{
			return T.Replace(TEXT("{when}"), TEXT("earlier today")).Replace(TEXT("{activity}"), *What);
		}
	}
	return FString::Printf(TEXT("you agreed earlier today to %s with them"), *What);
}

bool UVillageLifeSubsystem::TraitsAndMood(const FString& EntityId, TMap<FString, double>& OutTraits, TMap<FString, double>& OutValues, FString& OutMoodLabel) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil)
	{
		return false;
	}
	OutTraits = Vil->Traits;
	OutValues = Vil->Values;
	OutMoodLabel = Vil->MoodLabel;
	return true;
}

TArray<UVillageLifeSubsystem::FHookDayEvent> UVillageLifeSubsystem::DayEvents(const FString& EntityId) const
{
	TArray<FHookDayEvent> Out;
	if (!Sim.IsValid() || EntityId.IsEmpty())
	{
		return Out;
	}
	const int32 Today = Sim->Day();
	const TMap<FString, FString> Names = VillagerNames();
	auto DisplayOf = [&Names](const FString& Id) -> FString
	{
		const FString* N = Names.Find(Id);
		return N && !N->IsEmpty() ? *N : Id;
	};
	auto FieldOf = [](const FVillageLife::FLogEntry& E, const TCHAR* Key) -> FString
	{
		for (const TPair<FString, FString>& F : E.Fields)
		{
			if (F.Key == Key)
			{
				return F.Value;
			}
		}
		return FString();
	};
	for (const FVillageLife::FLogEntry& E : Sim->Log)
	{
		if (E.Who != EntityId || static_cast<int32>(E.Minute / 1440 + 1) != Today)
		{
			continue;
		}
		if (E.Kind == TEXT("small_event"))
		{
			const FString What = FieldOf(E, TEXT("what"));
			if (!What.IsEmpty())
			{
				FHookDayEvent Ev;
				Ev.Key = FString::Printf(TEXT("day:small:%lld:%s"), E.Minute, *What);
				Ev.Kind = E.Kind;
				Ev.Sentence = FString::Printf(TEXT("Earlier today, %s."), *What);
				Ev.Salience = 0.18;
				Out.Add(MoveTemp(Ev));
			}
		}
		else if (E.Kind == TEXT("fetch_arrived"))
		{
			const FString Item = FieldOf(E, TEXT("item")).Replace(TEXT("_"), TEXT(" "));
			const FString Sup = DisplayOf(FieldOf(E, TEXT("supplier")));
			if (!Item.IsEmpty() && !Sup.IsEmpty())
			{
				FHookDayEvent Ev;
				Ev.Key = FString::Printf(TEXT("day:fetch:%lld:%s"), E.Minute, *Item);
				Ev.Kind = E.Kind;
				Ev.Sentence = FString::Printf(TEXT("Earlier today, you went to %s for %s."), *Sup, *Item);
				Ev.Salience = 0.16;
				Out.Add(MoveTemp(Ev));
			}
		}
		else if (E.Kind == TEXT("warns"))
		{
			const FString Target = DisplayOf(FieldOf(E, TEXT("target")));
			const FString Reason = FieldOf(E, TEXT("reason"));
			if (!Target.IsEmpty())
			{
				FHookDayEvent Ev;
				Ev.Key = FString::Printf(TEXT("day:warn:%lld:%s"), E.Minute, *Target);
				Ev.Kind = E.Kind;
				Ev.Sentence = Reason.IsEmpty()
					? FString::Printf(TEXT("Earlier today, you spoke with %s in concern."), *Target)
					: FString::Printf(TEXT("Earlier today, you warned %s because %s."), *Target, *Reason);
				Ev.Salience = 0.20;
				Out.Add(MoveTemp(Ev));
			}
		}
		else if (E.Kind == TEXT("talk"))
		{
			const FString Other = DisplayOf(FieldOf(E, TEXT("other")));
			const double Outcome = FCString::Atod(*FieldOf(E, TEXT("outcome")));
			if (!Other.IsEmpty() && FMath::Abs(Outcome) >= 0.25)
			{
				FHookDayEvent Ev;
				Ev.Key = FString::Printf(TEXT("day:talk:%lld:%s"), E.Minute, *Other);
				Ev.Kind = E.Kind;
				Ev.Sentence = FString::Printf(TEXT("Earlier today, you talked with %s."), *Other);
				Ev.Salience = 0.10;
				Out.Add(MoveTemp(Ev));
			}
		}
	}
	return Out;
}

FVillageLife::FSit UVillageLifeSubsystem::SitScore(const FString& EntityId, const FString& Activity) const
{
	return Sim.IsValid() ? Sim->SitScore(EntityId, Activity) : FVillageLife::FSit();
}

double UVillageLifeSubsystem::PoseReach() const
{
	return LifeTuning().Num(TEXT("poses"), TEXT("reach_cm"));
}

FVillageLife::FShare UVillageLifeSubsystem::ShareChoice(const FString& Teller, const FString& Listener, int32 Importance, int32 Valence, const FString& About, int32 Hops, bool bAsked) const
{
	return Sim.IsValid() ? Sim->ShareChoice(Teller, Listener, Importance, Valence, About, Hops, bAsked) : FVillageLife::FShare();
}

TSet<FString> UVillageLifeSubsystem::PlacesHereOf(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil)
	{
		return TSet<FString>();
	}
	TSet<FString> Here = FVillageLife::PlacesHere(Vil->Pos);
	if (Vil->bHasTogether && Vil->Together.State == TEXT("go"))
	{
		Here.Remove(Vil->Together.Place); // not there until it arrives
	}
	return Here;
}

// ---------- thoughts (stage D1, spec TH1-TH4) ----------
TMap<FString, FString> UVillageLifeSubsystem::VillagerNames() const
{
	TMap<FString, FString> Names;
	for (TActorIterator<AVillageCharacter> It(GetWorld()); It; ++It)
	{
		if (!It->IsPlayerControlled() && !It->EntityID.IsEmpty() && !It->DisplayName.IsEmpty())
		{
			Names.Add(It->EntityID, It->DisplayName);
		}
	}
	return Names;
}

FString UVillageLifeSubsystem::BeliefsText(const FVillageLife::FVillager& Vil) const
{
	// tools/village_life.py beliefs_text: strongest first, each with what it rests on
	const TSharedPtr<FJsonObject> P = ThoughtPrompts();
	TArray<TPair<FString, FVillageLife::FBelief>> Sorted = Vil.Beliefs;
	Sorted.StableSort([](const TPair<FString, FVillageLife::FBelief>& A, const TPair<FString, FVillageLife::FBelief>& B) { return A.Value.Strength > B.Value.Strength; });
	const TMap<FString, FString> Names = VillagerNames();
	TArray<FString> Items;
	for (const TPair<FString, FVillageLife::FBelief>& B : Sorted)
	{
		FString How;
		for (const TSharedPtr<FJsonValue>& W : P->GetArrayField(TEXT("strength_words")))
		{
			const TArray<TSharedPtr<FJsonValue>>& Pair = W->AsArray();
			if (B.Value.Strength >= Pair[0]->AsNumber())
			{
				How = Pair[1]->AsString();
				break;
			}
		}
		FString Evidence = B.Value.Evidence; // hearsay names the teller: "blacksmith told me: ..." reads as "Garrick told me: ..."
		for (const TPair<FString, FString>& N : Names)
		{
			if (Evidence.StartsWith(N.Key + TEXT(" told me: ")))
			{
				Evidence = N.Value + Evidence.RightChop(N.Key.Len());
				break;
			}
		}
		Items.Add(P->GetStringField(TEXT("belief_item")).Replace(TEXT("{claim}"), *B.Key).Replace(TEXT("{how}"), *How).Replace(TEXT("{evidence}"), *Evidence));
	}
	return Items.Num() > 0 ? FString::Join(Items, TEXT("; ")) : P->GetStringField(TEXT("no_beliefs"));
}

FString UVillageLifeSubsystem::BeliefLine(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil || Vil->Beliefs.Num() == 0)
	{
		return FString();
	}
	return ThoughtPrompts()->GetStringField(TEXT("belief_line")).Replace(TEXT("{beliefs}"), *BeliefsText(*Vil));
}

FString UVillageLifeSubsystem::DescribeThoughts(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil)
	{
		return TEXT("(no life)");
	}
	TArray<FString> Bs;
	for (const TPair<FString, FVillageLife::FBelief>& B : Vil->Beliefs)
	{
		Bs.Add(FString::Printf(TEXT("%s %.2f"), *B.Key, B.Value.Strength));
	}
	const FVillageLife::FIntention* It = Sim->CurIntention(*Vil);
	return FString::Printf(TEXT("thinks: %s  |  plan: %s"), Bs.Num() ? *FString::Join(Bs, TEXT(", ")) : TEXT("nothing yet"),
		It ? *FString::Printf(TEXT("%s%s (%s)"), *It->Verb, It->Target.IsEmpty() ? TEXT("") : *(TEXT(" ") + It->Target), *It->Reason) : TEXT("none"));
}

void UVillageLifeSubsystem::Reflect(const FString& EntityId, int64 AsleepAt)
{
	UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
	const UVillageMemorySubsystem* Mem = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	UVillageDialogueSubsystem* D = GI ? GI->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	const AVillageCharacter* A = Actor(EntityId);
	FVillageLife::FVillager* Vil = Sim.IsValid() ? Sim->V.Find(EntityId) : nullptr;
	const TArray<FVillageMemoryFact>* Facts = Mem ? Mem->GetFacts(EntityId) : nullptr;
	if (!Vil || !D || !A || !Facts || Facts->Num() == 0 || Reflecting.Contains(EntityId))
	{
		return;
	}
	const int64 At = AsleepAt < 0 ? Sim->Minute : AsleepAt;
	TArray<FString> Memories, ToRead;
	MemoryDays.FindOrAdd(EntityId).Reset();
	for (const FVillageMemoryFact& F : *Facts)
	{
		const FString RecText = F.Kind == TEXT("legacy") ? F.Fact : Mem->RenderRecord(EntityId, F, false);
		Memories.Add(RecText);
		MemoryDays[EntityId].Add(F.Day);
		if (!Vil->Readings.Contains(RecText))
		{
			ToRead.AddUnique(RecText);
		}
	}
	Reflecting.Add(EntityId);
	UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s thinks over %d memories (%d new)"), *EntityId, Memories.Num(), ToRead.Num());
	const uint32 Gen = SimGen;
	if (ToRead.Num() == 0)
	{
		FinishReflection(EntityId, At, Memories, Gen);
		return;
	}
	TSharedRef<int32> Left = MakeShared<int32>(ToRead.Num());
	TWeakObjectPtr<UVillageLifeSubsystem> WeakThis(this);
	const FString Id = EntityId;
	FString User;
	ThoughtPrompts()->TryGetStringField(TEXT("read_user"), User);
	for (const FString& M : ToRead)
	{
		FVillageLLMRequest Req;
		Req.SystemPrompt = ThoughtReadPrompt(A->Persona, M, Req.SchemaJson);
		Req.Messages.Add({TEXT("user"), User});
		Req.Temperature = 0.0f;
		Req.MaxTokens = 30;
		// NumCtx stays the default for every request (spec RS3a): another size reloads the model and the player's next turn waits for it
		Req.Priority = 2; // background (spec RS1: after lines the player is about to see)
		Req.Tag = TEXT("think:") + Id;
		D->Submit(Req, [WeakThis, Id, M, Memories, At, Gen, Left](bool bOk, const FString& Content, const FString& Error)
		{
			UVillageLifeSubsystem* Self = WeakThis.Get();
			if (!Self || Gen != Self->SimGen || !Self->Sim.IsValid())
			{
				return;
			}
			FVillageLife::FVillager* V = Self->Sim->V.Find(Id);
			TSharedPtr<FJsonObject> J;
			FString Word;
			if (bOk && V && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), J) && J.IsValid() && J->TryGetStringField(TEXT("shows"), Word))
			{
				TArray<FString> Claims;
				ThoughtPrompts()->TryGetStringArrayField(TEXT("claims"), Claims);
				if (Claims.Contains(Word) || Word == ThoughtPrompts()->GetStringField(TEXT("nothing")))
				{
					V->Readings.Add(M, Word); // read once, kept (spec TH1)
					UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s reads \"%s\" as: %s"), *Id, *M, *Word);
				}
			}
			else
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s could not read \"%s\" (%s)"), *Id, *M, bOk ? TEXT("no answer in the reply") : *Error);
			}
			if (--(*Left) == 0)
			{
				Self->FinishReflection(Id, At, Memories, Gen);
			}
		});
	}
}

void UVillageLifeSubsystem::FinishReflection(const FString& Id, int64 AsleepAt, const TArray<FString>& Memories, uint32 Gen)
{
	FVillageLife::FVillager* Vil = Sim.IsValid() && Gen == SimGen ? Sim->V.Find(Id) : nullptr;
	UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
	UVillageDialogueSubsystem* D = GI ? GI->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
	const AVillageCharacter* A = Actor(Id);
	if (!Vil || !D || !A)
	{
		Reflecting.Remove(Id);
		return;
	}
	// the game forms the beliefs from the readings and keeps what is grounded (spec TH1, TH2)
	TArray<FString> Readings;
	for (const FString& M : Memories)
	{
		Readings.Add(Vil->Readings.FindRef(M));
	}
	FVillageLife::FReflection R;
	const int64 NightOf = (AsleepAt - 4 * 60 >= 0 ? (AsleepAt - 4 * 60) / 1440 : -1) + 1; // days start at 04:00
	R.Beliefs = FVillageLife::ProposeFromReadings(Readings, Memories.Num(), MemoryDays.FindRef(Id), static_cast<int32>(NightOf));
	const TMap<FString, FString> Names = VillagerNames();
	int32 From = Sim->Log.Num();
	Sim->ApplyReflection(Id, R, Memories, Names, AsleepAt);
	HandleNewLog(From);
	StageSave();
	if (Vil->Beliefs.Num() == 0)
	{
		UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s makes nothing of it yet"), *Id);
		Reflecting.Remove(Id);
		return;
	}
	// then one call picks tomorrow's plan from its goals and beliefs; the rules keep it only if it fits them
	const TSharedPtr<FJsonObject> P = ThoughtPrompts();
	TArray<FString> Goals;
	if (const TSharedPtr<FJsonObject>* VO = nullptr; VillageData::Json(TEXT("data/life.json"))->GetObjectField(TEXT("villagers"))->TryGetObjectField(Id, VO))
	{
		(*VO)->TryGetStringArrayField(TEXT("goals"), Goals);
	}
	TArray<FString> Others, Verbs;
	for (const FString& N : Sim->Order)
	{
		if (N != Id)
		{
			Others.Add(FString::Printf(TEXT("%s (%s)"), Names.Contains(N) ? *Names[N] : *N, *N));
		}
	}
	TArray<FString> VerbIds;
	P->TryGetStringArrayField(TEXT("verbs"), VerbIds);
	for (const FString& Vb : VerbIds)
	{
		FString W = Vb;
		P->GetObjectField(TEXT("verb_words"))->TryGetStringField(Vb, W);
		Verbs.Add(W);
	}
	FVillageLLMRequest Req;
	Req.SystemPrompt = P->GetStringField(TEXT("plan_prompt")).Replace(TEXT("{persona}"), *A->Persona).Replace(TEXT("{goals}"), *FString::Join(Goals, TEXT("; ")))
		.Replace(TEXT("{beliefs}"), *BeliefsText(*Vil)).Replace(TEXT("{others}"), *FString::Join(Others, TEXT(", "))).Replace(TEXT("{verbs}"), *FString::Join(Verbs, TEXT(", ")));
	Req.Messages.Add({TEXT("user"), P->GetStringField(TEXT("plan_user"))});
	Req.SchemaJson = ThoughtSchemaText(P->GetObjectField(TEXT("plan_schema")).ToSharedRef());
	Req.Temperature = 0.0f;
	Req.MaxTokens = 120;
	// NumCtx: the default, as every request (spec RS3a)
	Req.Priority = 2; // background (spec RS1)
	Req.Tag = TEXT("think:") + Id;
	TWeakObjectPtr<UVillageLifeSubsystem> WeakThis(this);
	D->Submit(Req, [WeakThis, Id, Memories, AsleepAt, Gen, Names](bool bOk, const FString& Content, const FString& Error)
	{
		UVillageLifeSubsystem* Self = WeakThis.Get();
		if (!Self || Gen != Self->SimGen || !Self->Sim.IsValid())
		{
			return;
		}
		Self->Reflecting.Remove(Id);
		TSharedPtr<FJsonObject> J;
		if (!bOk || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Content), J) || !J.IsValid())
		{
			UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s made no plan (%s)"), *Id, bOk ? TEXT("no answer in the reply") : *Error);
			return;
		}
		FVillageLife::FReflection Plan;
		J->TryGetStringField(TEXT("verb"), Plan.Verb);
		J->TryGetStringField(TEXT("target"), Plan.Target);
		J->TryGetStringField(TEXT("reason"), Plan.Reason);
		const int32 From = Self->Sim->Log.Num();
		Self->Sim->ApplyReflection(Id, Plan, Memories, Names, AsleepAt);
		UE_LOG(LogVillageLifeGame, Log, TEXT("[think] %s proposed plan: %s %s (%s) -> %s"), *Id, *Plan.Verb, *Plan.Target, *Plan.Reason,
			Self->Sim->V[Id].bHasIntention ? TEXT("kept") : TEXT("not kept"));
		Self->HandleNewLog(From);
		Self->StageSave();
	});
}

FString UVillageLifeSubsystem::Describe(const FString& EntityId) const
{
	const FVillageLife::FVillager* Vil = Find(EntityId);
	if (!Vil)
	{
		return TEXT("(no life)");
	}
	int32 Trust = 0;
	if (const UVillageMemorySubsystem* M = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr)
	{
		Trust = M->GetRelationship(EntityId, TEXT("player")).Trust;
	}
	const FVillageLife::FRel* PR = Vil->FindRel(TEXT("player"));
	return FString::Printf(TEXT("%s%s | %s%s%s (%s) | energy %.0f food %.0f company %.0f | joy %.2f sad %.2f anger %.2f fear %.2f pride %.2f gratitude %.2f worry %.2f hurt %.2f | trust %+d, fear of player %.2f%s"),
		*Vil->MoodLabel, Vil->MoodCause.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" (%s)"), *Vil->MoodCause),
		*Vil->Activity, Vil->Place.IsEmpty() ? TEXT("") : *(TEXT(" @") + Vil->Place), Vil->TargetAgent.IsEmpty() ? TEXT("") : *(TEXT(" -> ") + Vil->TargetAgent), *Vil->Reason,
		Vil->Needs[0], Vil->Needs[1], Vil->Needs[2], Vil->Emo[0], Vil->Emo[1], Vil->Emo[2], Vil->Emo[3], Vil->Emo[4], Vil->Emo[5], Vil->Emo[6], Vil->Emo[7],
		Trust, PR ? PR->Fear : 0.0, Vil->bAsleep ? TEXT(" | asleep") : (Vil->bIndoors ? TEXT(" | indoors") : TEXT("")));
}

void UVillageLifeSubsystem::SetDebug(bool bOn)
{
	bDebug = bOn;
	UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Debug] %s"), bOn ? TEXT("on") : TEXT("off"));
	if (!bOn && Sim.IsValid())
	{
		for (TPair<FString, FVillageLife::FVillager>& P : Sim->V)
		{
			if (AVillageCharacter* A = Actor(P.Key))
			{
				A->SetDebugText(FString());
			}
		}
	}
	DebugAccum = 1.0;
}
