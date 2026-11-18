#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Tickable.h"
#include "VillageClockSubsystem.generated.h"

/**
 * The village calendar: day number and hour of day, advancing in real time. NPC memory reads it, so "met before, last on
 * day 3" and "it is evening" mean something. The clock state is stored in Saved/Village/npc_memory.json (via
 * UVillageMemorySubsystem) so it survives restarts.
 *
 *   VILLAGE_DAY_MINUTES = real minutes per in-game day (default 17)
 *   console: village.NextDay            skip to 06:00 of the next day
 *            village.SetHour <0-24>     jump within the current day
 *
 * The world director and villager routines follow this clock.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageClockSubsystem : public UGameInstanceSubsystem, public FTickableGameObject
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	// FTickableGameObject
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageClockSubsystem, STATGROUP_Tickables); }
	virtual bool IsTickable() const override { return !IsTemplate(); }

	int32 GetDay() const { return Day; }
	float GetHour() const { return Hour; }

	/** Moves the calendar. Hour wraps into the next day(s) if it is >= 24. */
	void SetTime(int32 NewDay, float NewHour);
	void AdvanceToNextDay() { SetTime(Day + 1, 6.0f); }

	/** Time stands still while any pause is held (an open conversation). Calls must be paired. */
	void PushPause() { ++PauseCount; }
	void PopPause() { PauseCount = FMath::Max(0, PauseCount - 1); }
	bool IsPaused() const { return PauseCount > 0; }

private:
	static constexpr float DefaultDayMinutes = 17.0f;

	void Publish(bool bFlush);

	int32 Day = 1;
	float Hour = 8.0f;
	float HoursPerRealSecond = 24.0f / (DefaultDayMinutes * 60.0f);
	float SecondsSinceFlush = 0.0f;
	int32 PauseCount = 0;
};
