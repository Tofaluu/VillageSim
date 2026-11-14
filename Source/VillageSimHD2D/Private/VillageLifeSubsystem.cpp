#include "VillageLifeSubsystem.h"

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
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VillageCharacter.h"
#include "VillageClockSubsystem.h"
#include "VillageDialogueSubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageLifeGame, Log, All);

namespace
{
	constexpr double LiveArriveCm = 160.0; // the navmesh stops a little short of the exact spot
	constexpr int64 SkipMinutes = 5;       // a jump larger than this is skipped time: run it at once, then snap
	constexpr int64 SaveEveryMinutes = 30; // game minutes between saves of the lives (and after anything happens)

	FString LifeSavePath() { return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("life.json")); }

	const TSharedPtr<FJsonObject>& LifePrompts()
	{
		static TSharedPtr<FJsonObject> P;
		if (!P.IsValid())
		{
			FString Text;
			FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("prompts"), TEXT("life.json")));
			FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), P);
			if (!P.IsValid())
			{
				UE_LOG(LogVillageLifeGame, Error, TEXT("prompts/life.json is missing: moods do not reach the prompt"));
				P = MakeShared<FJsonObject>();
			}
		}
		return P;
	}

	UVillageLifeSubsystem* LifeOf(UWorld* World) { return World ? World->GetSubsystem<UVillageLifeSubsystem>() : nullptr; }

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

	FAutoConsoleCommandWithWorldAndArgs GMoodCmd(TEXT("village.Mood"), TEXT("village.Mood <npc>: log the mood line its reply prompt gets (tests, spec LG4)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World); L && Args.Num() > 0)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[village.Mood] %s | %s"), *Args[0], *L->MoodLine(Args[0]).TrimEnd());
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GDebugCmd(TEXT("village.Debug"), TEXT("village.Debug <0|1>: show each villager's mood, needs and activity above its head (testing)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageLifeSubsystem* L = LifeOf(World))
			{
				L->SetDebug(Args.Num() == 0 || Args[0] != TEXT("0"));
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
	if (!bTriedSave)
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
		// fear outranks manners: a villager whose life says flee breaks off a conversation with the player at once (spec LG3)
		if (A->bInConversation && Vil.Activity == TEXT("flee"))
		{
			const APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (AVillageCharacter* Player = PC ? Cast<AVillageCharacter>(PC->GetPawn()) : nullptr)
			{
				UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s breaks off the conversation (%s)"), *P.Key, *Vil.Reason);
				Player->CloseDialogue();
			}
		}
		// asleep at home, or taken refuge indoors: out of sight and out of reach until it comes out (spec LG2)
		const bool bHide = (Vil.bAsleep || Vil.bIndoors) && !A->bInConversation;
		if (A->IsHidden() != bHide)
		{
			A->SetActorHiddenInGame(bHide);
			A->SetActorEnableCollision(!bHide);
			UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %s %s"), *P.Key, bHide ? TEXT("goes inside (hidden)") : TEXT("comes out"));
		}
		UCharacterMovementComponent* M = A->GetCharacterMovement();
		double& Base = BaseSpeed.FindOrAdd(P.Key, M->MaxWalkSpeed);
		M->MaxWalkSpeed = static_cast<float>(Base * FVillageLife::MoodSpeed(Vil.MoodLabel)); // mood shows in the gait (spec LG4)
		if (bSnap)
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
	for (int32 i = From; i < Sim->Log.Num(); ++i)
	{
		const FVillageLife::FLogEntry& E = Sim->Log[i];
		FString Fields;
		for (const TPair<FString, FString>& F : E.Fields)
		{
			Fields += TEXT(" ") + F.Key + TEXT("=") + F.Value;
		}
		UE_LOG(LogVillageLifeGame, Log, TEXT("[life] %02lld:%02lld %s %s%s"), (E.Minute % 1440) / 60, E.Minute % 60, *E.Who, *E.Kind, *Fields);

		// a confrontation is seen and heard: the villager says one line to the player's face (background call)
		if (E.Kind == TEXT("confronts") && Sim->bLive)
		{
			AVillageCharacter* A = Actor(E.Who);
			UVillageDialogueSubsystem* D = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageDialogueSubsystem>() : nullptr;
			const FVillageLife::FVillager* Vil = Find(E.Who);
			if (A && D && Vil && !A->bInConversation)
			{
				FString Situation;
				LifePrompts()->GetObjectField(TEXT("situations"))->TryGetStringField(TEXT("confront"), Situation);
				Situation = Situation.Replace(TEXT("{cause}"), *Vil->Reason);
				TWeakObjectPtr<AVillageCharacter> Weak(A);
				D->RequestRemark(A, Situation, [Weak](const FString& Line)
				{
					if (AVillageCharacter* Who = Weak.Get(); Who && !Line.IsEmpty())
					{
						Who->ShowBubble(Line, 5.0f);
					}
				});
			}
		}
	}
}

void UVillageLifeSubsystem::CatchUp()
{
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
	Sim->ArriveCm = 25.0;
	const int32 From = Sim->Log.Num();
	Sim->Run(Target - Sim->Minute);
	HandleNewLog(From);
	Sim->bLive = true;
	Sim->ArriveCm = LiveArriveCm;
	ApplyToActors(true);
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
			HandleNewLog(From);
			ApplyToActors(false);
			if (Sim->Minute % SaveEveryMinutes == 0)
			{
				StageSave();
			}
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
	if ((Vil->Activity == TEXT("visit") || Vil->Activity == TEXT("confront")) && !Vil->TargetAgent.IsEmpty())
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
	if (Vil->Activity == TEXT("talk") || Vil->Place.IsEmpty() || !FVillageLife::PlacePos(Vil->Place, X, Y))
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

void UVillageLifeSubsystem::Event(const FString& Source, const FString& Target, double Desirability, double Threat)
{
	if (!Sim.IsValid())
	{
		return;
	}
	SyncFromActors();
	const int32 From = Sim->Log.Num();
	Sim->Event(Source, Target, Desirability, Threat, Source + TEXT(" -> ") + Target);
	HandleNewLog(From);
	StageSave(); // a fright or a grudge must survive a quit right after it (spec LG7)
}

void UVillageLifeSubsystem::Talked(const FString& A, const FString& B, double Outcome)
{
	if (Sim.IsValid())
	{
		const int32 From = Sim->Log.Num();
		Sim->OnTalked(A, B, Outcome);
		HandleNewLog(From);
		StageSave();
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
	return FString::Printf(TEXT("%s%s | %s%s%s (%s) | energy %.0f food %.0f company %.0f | joy %.2f sad %.2f anger %.2f fear %.2f | trust %+d, fear of player %.2f%s"),
		*Vil->MoodLabel, Vil->MoodCause.IsEmpty() ? TEXT("") : *FString::Printf(TEXT(" (%s)"), *Vil->MoodCause),
		*Vil->Activity, Vil->Place.IsEmpty() ? TEXT("") : *(TEXT(" @") + Vil->Place), Vil->TargetAgent.IsEmpty() ? TEXT("") : *(TEXT(" -> ") + Vil->TargetAgent), *Vil->Reason,
		Vil->Needs[0], Vil->Needs[1], Vil->Needs[2], Vil->Emo[0], Vil->Emo[1], Vil->Emo[2], Vil->Emo[3],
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
