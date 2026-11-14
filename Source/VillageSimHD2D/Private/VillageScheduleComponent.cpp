#include "VillageScheduleComponent.h"

#include "AIController.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "NavigationSystem.h"
#include "Navigation/PathFollowingComponent.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VillageCharacter.h"
#include "VillageMemorySubsystem.h"
#include "VillageLifeSubsystem.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageSchedule, Log, All);

namespace
{
	struct FEntry
	{
		float FromHour = 0.0f;
		FString Place;
		FString What;
	};

	struct FScheduleData
	{
		TMap<FString, FVector> Places;
		TMap<FString, TArray<FEntry>> Schedules;

		FScheduleData()
		{
			FString Text;
			TSharedPtr<FJsonObject> Root;
			if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("schedules.json")))
				|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
			{
				UE_LOG(LogVillageSchedule, Error, TEXT("data/schedules.json is missing or unreadable: NPCs will stand still"));
				return;
			}
			const TSharedPtr<FJsonObject>* Ps = nullptr;
			if (Root->TryGetObjectField(TEXT("places"), Ps))
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Ps)->Values)
				{
					const TSharedPtr<FJsonObject> O = P.Value->AsObject();
					if (O.IsValid())
					{
						Places.Add(P.Key, FVector(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")), 0.0));
					}
				}
			}
			const TSharedPtr<FJsonObject>* Ss = nullptr;
			if (Root->TryGetObjectField(TEXT("schedules"), Ss))
			{
				for (const TPair<FString, TSharedPtr<FJsonValue>>& P : (*Ss)->Values)
				{
					TArray<FEntry>& List = Schedules.Add(P.Key);
					for (const TSharedPtr<FJsonValue>& V : P.Value->AsArray())
					{
						const TSharedPtr<FJsonObject> O = V->AsObject();
						if (O.IsValid())
						{
							FEntry E;
							E.FromHour = static_cast<float>(O->GetNumberField(TEXT("from_hour")));
							O->TryGetStringField(TEXT("place"), E.Place);
							O->TryGetStringField(TEXT("what"), E.What);
							List.Add(E);
						}
					}
					List.Sort([](const FEntry& A, const FEntry& B) { return A.FromHour < B.FromHour; });
				}
			}
			UE_LOG(LogVillageSchedule, Log, TEXT("schedules: %d places, %d routines"), Places.Num(), Schedules.Num());
		}
	};

	/** Reloaded when data/schedules.json changes (checked at most every 2 s), so an editor session that outlives a layout
	 *  change does not keep walking villagers to the old places. */
	const FScheduleData& ScheduleData()
	{
		static TUniquePtr<FScheduleData> D;
		static FDateTime Stamp;
		static double LastCheck = -1.0;
		const double Now = FPlatformTime::Seconds();
		if (!D.IsValid() || Now - LastCheck > 2.0)
		{
			LastCheck = Now;
			const FDateTime T = IFileManager::Get().GetTimeStamp(*FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("schedules.json")));
			if (!D.IsValid() || T != Stamp)
			{
				Stamp = T;
				D = MakeUnique<FScheduleData>();
			}
		}
		return *D;
	}

	FAutoConsoleCommandWithWorldAndArgs GWhereCmd(TEXT("village.Where"), TEXT("Log every NPC's position, place and state"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (!World)
			{
				return;
			}
			for (TActorIterator<AVillageCharacter> It(World); It; ++It)
			{
				if (const UVillageScheduleComponent* S = It->FindComponentByClass<UVillageScheduleComponent>())
				{
					const FVector L = It->GetActorLocation();
					UE_LOG(LogVillageSchedule, Log, TEXT("[village.Where] %s | %.0f | %.0f | %s | %s | %s"), *It->EntityID, L.X, L.Y, *(S->Describe() + (It->IsHidden() ? TEXT(" hidden") : TEXT(""))), It->IsPlayerControlled() ? TEXT("player") : TEXT("npc"), *It->GetBubbleText());
				}
			}
		}));
}

bool UVillageScheduleComponent::PlaceAtHour(const FString& EntityId, float Hour, FString& OutPlace, FVector& OutPos)
{
	const TArray<FEntry>* List = ScheduleData().Schedules.Find(EntityId);
	if (!List || List->Num() == 0)
	{
		return false;
	}
	const FEntry* Current = &List->Last(); // before the first entry = wraps from the last
	for (const FEntry& E : *List)
	{
		if (Hour >= E.FromHour)
		{
			Current = &E;
		}
	}
	const FVector* Where = ScheduleData().Places.Find(Current->Place);
	if (!Where)
	{
		return false;
	}
	OutPlace = Current->Place;
	OutPos = *Where;
	return true;
}

void UVillageScheduleComponent::SnapToSchedule(float Hour)
{
	AVillageCharacter* Owner = Cast<AVillageCharacter>(GetOwner());
	FString Place;
	FVector Pos;
	if (UVillageLifeSubsystem* Life = Owner && GetWorld() ? GetWorld()->GetSubsystem<UVillageLifeSubsystem>() : nullptr; Life && Life->Manages(Owner->EntityID))
	{
		Life->CatchUp(); // the life rules run over the skipped time and put the villager where it ends up (spec LG3)
		CurrentPlace = FString();
		return;
	}
	if (!Owner || !PlaceAtHour(Owner->EntityID, Hour, Place, Pos))
	{
		return;
	}
	if (AAIController* AI = Cast<AAIController>(Owner->GetController()))
	{
		AI->StopMovement();
	}
	Owner->SetActorLocation(FVector(Pos.X, Pos.Y, Owner->GetActorLocation().Z), false, nullptr, ETeleportType::TeleportPhysics);
	CurrentPlace = FString(); // the next tick picks the entry again and finds itself already there
}

UVillageScheduleComponent::UVillageScheduleComponent()
{
	PrimaryComponentTick.bCanEverTick = true;
	PrimaryComponentTick.TickInterval = 0.25f;
}

FString UVillageScheduleComponent::Describe() const
{
	return FString::Printf(TEXT("%s (%s) %s"), *CurrentPlace, *Activity, bArrived ? TEXT("arrived") : TEXT("walking"));
}

void UVillageScheduleComponent::TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction)
{
	Super::TickComponent(DeltaTime, TickType, ThisTickFunction);

	AVillageCharacter* Owner = Cast<AVillageCharacter>(GetOwner());
	if (!Owner || Owner->IsPlayerControlled() || Owner->EntityID.IsEmpty() || !GetWorld() || !GetWorld()->IsGameWorld())
	{
		return;
	}
	// a villager with a life (data/life.json) goes where its life rules send it (spec LG2); the timetable is the fallback
	if (const UVillageLifeSubsystem* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>(); Life && Life->Manages(Owner->EntityID))
	{
		FVector Goal;
		FString Place, What;
		if (Life->GetGoal(Owner, Goal, Place, What))
		{
			const FString Key = Place.IsEmpty() ? What : Place;
			if (Key != CurrentPlace || What != Activity || FVector::Dist2D(Goal, Destination) > 150.0f)
			{
				if (Key != CurrentPlace || What != Activity)
				{
					UE_LOG(LogVillageSchedule, Log, TEXT("[%s] life: %s -> %s"), *Owner->EntityID, *What, *Key);
				}
				CurrentPlace = Key;
				Activity = What;
				Destination = FVector(Goal.X, Goal.Y, Owner->GetActorLocation().Z);
				bHasDestination = true;
				bArrived = false;
				StuckTime = 0.0f;
				RepathCooldown = 0.0f;
			}
			if (Owner->bInConversation || Owner->IsHidden())
			{
				if (AAIController* AI = Cast<AAIController>(Owner->GetController()))
				{
					AI->StopMovement();
				}
				return;
			}
			MoveTowardDestination(DeltaTime);
		}
		return;
	}
	const TArray<FEntry>* List = ScheduleData().Schedules.Find(Owner->EntityID);
	const UVillageMemorySubsystem* Clock = GetWorld()->GetGameInstance() ? GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	if (!List || List->Num() == 0 || !Clock)
	{
		return;
	}

	// the entry in force: the latest whose hour has passed, wrapping over midnight to the last one
	const float Hour = Clock->GetHour();
	const FEntry* Current = &List->Last();
	for (const FEntry& E : *List)
	{
		if (Hour >= E.FromHour)
		{
			Current = &E;
		}
	}
	if (Current->Place != CurrentPlace)
	{
		const FVector* Where = ScheduleData().Places.Find(Current->Place);
		if (!Where)
		{
			UE_LOG(LogVillageSchedule, Warning, TEXT("[%s] schedule names unknown place '%s'"), *Owner->EntityID, *Current->Place);
			return;
		}
		CurrentPlace = Current->Place;
		Activity = Current->What;
		Destination = FVector(Where->X, Where->Y, Owner->GetActorLocation().Z);
		bHasDestination = true;
		bArrived = false;
		StuckTime = 0.0f;
		RepathCooldown = 0.0f;
		UE_LOG(LogVillageSchedule, Log, TEXT("[%s] %05.2f h: %s -> %s"), *Owner->EntityID, Hour, *Activity, *CurrentPlace);
	}

	if (Owner->bInConversation)
	{
		if (AAIController* AI = Cast<AAIController>(Owner->GetController()))
		{
			AI->StopMovement();
		}
		return; // the routine resumes when the conversation ends
	}
	if (bHasDestination)
	{
		MoveTowardDestination(DeltaTime);
	}
}

void UVillageScheduleComponent::MoveTowardDestination(float DeltaTime)
{
	AVillageCharacter* Owner = Cast<AVillageCharacter>(GetOwner());
	const FVector Here = Owner->GetActorLocation();
	const float Dist = FVector::Dist2D(Here, Destination);
	// close enough: another villager may be standing on the exact spot, so after being stuck nearby we call it arrived
	const bool bCloseEnough = Dist < 70.0f || (StuckTime > 3.0f && Dist < 150.0f);
	if (bCloseEnough)
	{
		if (!bArrived)
		{
			bArrived = true;
			UE_LOG(LogVillageSchedule, Log, TEXT("[%s] arrived at %s"), *Owner->EntityID, *CurrentPlace);
		}
		if (AAIController* AI = Cast<AAIController>(Owner->GetController()))
		{
			AI->StopMovement();
		}
		return;
	}
	bArrived = false;

	// stuck detection: not moving although we are not there
	StuckTime = Owner->GetVelocity().Size2D() < 5.0f ? StuckTime + DeltaTime : 0.0f;
	RepathCooldown -= DeltaTime;

	AAIController* AI = Cast<AAIController>(Owner->GetController());
	if (AI)
	{
		const EPathFollowingStatus::Type Status = AI->GetMoveStatus();
		if (Status == EPathFollowingStatus::Idle || StuckTime > 2.0f)
		{
			if (RepathCooldown <= 0.0f)
			{
				const EPathFollowingRequestResult::Type R = AI->MoveToLocation(Destination, 40.0f, /*bStopOnOverlap*/ true, /*bUsePathfinding*/ true,
					/*bProjectDestinationToNavigation*/ true, /*bCanStrafe*/ false);
				RepathCooldown = 1.0f;
				StuckTime = 0.0f;
				// the navigation mesh builds at the start of play (Dynamic generation); failures in that window are expected
				const bool bWarmingUp = GetWorld()->GetTimeSeconds() < 15.0f;
				if (R == EPathFollowingRequestResult::Failed && !bWarmingUp && !bNavFailureLogged)
				{
					bNavFailureLogged = true;
					UE_LOG(LogVillageSchedule, Warning, TEXT("[%s] no navigation path to %s (is there a NavMeshBoundsVolume?); walking straight"), *Owner->EntityID, *CurrentPlace);
				}
			}
		}
		if (AI->GetMoveStatus() != EPathFollowingStatus::Moving && RepathCooldown > 0.0f && bNavFailureLogged)
		{
			// no navmesh: walk straight toward the target so the village still lives
			Owner->AddMovementInput((Destination - Here).GetSafeNormal2D(), 1.0f);
		}
	}
	else
	{
		Owner->AddMovementInput((Destination - Here).GetSafeNormal2D(), 1.0f);
	}
}
