#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageLife.h"
#include "VillageLifeSubsystem.generated.h"

class AVillageCharacter;

/**
 * The villagers' lives in the game (ROADMAP 8b stage L1, spec LG1-LG5): the rules of data/life.json (FVillageLife, the
 * port of tools/village_life.py) decide what each villager does, minute by game minute, and this subsystem makes it
 * visible: the villager walks there over the navmesh (UVillageScheduleComponent asks GetGoal), sleeps at home out of sight,
 * walks faster or slower with its mood, flees home or confronts when the player's words threaten or anger it, and its
 * mood goes into what it says. Skipped time (sleeping, village.SetHour) runs the same rules without movement and puts
 * everyone where the rules left them.
 *
 *   console: village.Life              log each villager's mood, needs, activity and reason
 *            village.Debug <0|1>       show that above their heads (testing aid; players see moods only through behaviour)
 *            village.LifeEvent <source> <target> <desirability> <threat>   an event, as any source (tests)
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageLifeSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageLifeSubsystem, STATGROUP_Tickables); }

	/** True if the life rules run this villager (the schedule then follows GetGoal instead of data/schedules.json). */
	bool Manages(const FString& EntityId) const;
	/** Where the villager is heading and why. Place may be empty (following someone). */
	bool GetGoal(const AVillageCharacter* Npc, FVector& OutGoal, FString& OutPlace, FString& OutActivity) const;
	const FVillageLife::FVillager* Find(const FString& EntityId) const;

	/** What the player said, as the judge labelled it, becomes an event for that villager (and witnesses). */
	void PlayerEvent(const FString& NpcId, const FString& Sentiment);
	/** Spec F2-F5: what the player said, as the judge read it, through the villager's values (FVillageLife::LineEvent). */
	void PlayerLine(const FString& NpcId, const FString& Sentiment, const FString& Act, const FString& About, const FString& Judgement);
	/** Two villagers talked (the talk system, spec N1-N4): their need for company and their regard. */
	void Talked(const FString& A, const FString& B, double Outcome);
	/** The mood line for the reply prompt, empty when content (prompts/life.json, spec LG4). */
	FString MoodLine(const FString& EntityId) const;

	FString Describe(const FString& EntityId) const;
	void SetDebug(bool bOn);
	void Event(const FString& Source, const FString& Target, double Desirability, double Threat);
	/** Run the rules over skipped time at once and put everyone where they end up (sleeping through the night). */
	void CatchUp();
	/** The player walked on after a villager spoke to them first (spec C2). */
	void PlayerIgnored(const FString& NpcId);
	/** Test hook (village.Topic): a topic set by hand, kept until the villager raises it. */
	void SetTopicForTest(const FString& NpcId, double Weight, const FString& Text);
	FString TestTopicFor;
	float AnswerRadius() const;

private:
	int64 ClockMinute() const;
	/** New lives from 04:00 of the day; on the first start of a session the saved lives are restored instead (spec LG7). True if restored. */
	bool Restart(int64 Target);
	/** The lives go into the save set with everything else (VillageSave, spec W1, LG7). */
	void StageSave();
	bool bTriedSave = false;
	void SyncFromActors();
	void ApplyToActors(bool bSnap);
	void HandleNewLog(int32 From);
	/** What each villager has on its mind about the player (memories newer than their last talk, spec C1). */
	void RefreshTopics();
	/** Spec C3: the villager talking with the player leaves when its life outweighs the talk. */
	void CheckConversation();
	AVillageCharacter* Actor(const FString& EntityId) const;

	TUniquePtr<FVillageLife> Sim;
	bool bDebug = false;
	double DebugAccum = 0.0;
	double BoxAccum = 0.0;
	TMap<FString, double> BaseSpeed;
};
