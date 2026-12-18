#pragma once

#include "CoreMinimal.h"
#include "Components/ActorComponent.h"
#include "VillageScheduleComponent.generated.h"

/**
 * Daily routine of an NPC (data/schedules.json, keyed by the owner's EntityID): follows the village clock and walks, over
 * the navigation mesh, to the place of the current entry. No LLM is involved - routines cost nothing (docs/NPC_BEHAVIOR_SPEC.md).
 * Pauses while the player is talking to the NPC. Does nothing on the player's own character.
 *
 *   console: village.Where        log every NPC's position, place and state
 */
UCLASS(ClassGroup = (Village), meta = (BlueprintSpawnableComponent))
class VILLAGESIMHD2D_API UVillageScheduleComponent : public UActorComponent
{
	GENERATED_BODY()

public:
	UVillageScheduleComponent();

	virtual void TickComponent(float DeltaTime, ELevelTick TickType, FActorComponentTickFunction* ThisTickFunction) override;

	/** Place name of the current schedule entry ("" when the NPC has no schedule). */
	const FString& GetCurrentPlace() const { return CurrentPlace; }
	/** Where an NPC's routine puts it at an hour (data/schedules.json); false if it has no routine. Used to simulate time the player skips. */
	static bool PlaceAtHour(const FString& EntityId, float Hour, FString& OutPlace, FVector& OutPos);
	/** Put the owner at its current schedule place at once (after a skipped night). */
	void SnapToSchedule(float Hour);
	/** What the NPC is doing now, e.g. "works the forge". */
	const FString& GetActivity() const { return Activity; }
	/** At its place: arrived, or arrived and now settling onto a seat there (spec PO2: it is at its place, only sitting down). */
	bool IsAtDestination() const { return bArrived || !SeatTarget.IsEmpty(); }
	FVector GetDestination() const { return Destination; }

	FString Describe() const;

private:
	void MoveTowardDestination(float DeltaTime);
	/** Spec PO1-PO5: lie in its bed while asleep; sit (or eat) on a free seat when it has arrived for a sitting activity and its
	 *  own sit score says so; stand at once when that changes. Returns true while the pose holds the villager in place. */
	bool UpdatePose(class AVillageCharacter* Owner, const class UVillageLifeSubsystem* Life, const FVector& Goal);
	void StandUp(class AVillageCharacter* Owner, const TCHAR* Why, bool bStepOff);
	FString SeatTarget;       // the seat it is walking to or sitting on
	FString SeatFor;          // the activity and place it sat down for ("activity@place")
	bool bSitDecided = false; // the sit question is asked once per arrival
	FVector PoseAnchor = FVector::ZeroVector; // where the actor stood when it took the pose (moved by skipped time: the pose ends)

	FString CurrentPlace;
	FString Activity;
	FVector Destination = FVector::ZeroVector;
	bool bHasDestination = false;
	bool bArrived = false;
	bool bNavFailureLogged = false;
	float StuckTime = 0.0f;
	float RepathCooldown = 0.0f;
};
