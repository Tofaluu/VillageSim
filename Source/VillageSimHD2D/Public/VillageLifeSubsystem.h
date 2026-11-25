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
 *            village.Thoughts <npc>    log what it believes about the player (the line its reply prompt gets) and its plan
 *            village.Reflect <npc>     make it think over its memories now, as it does when it falls asleep (tests)
 *
 * Stage D1 (spec TH1-TH4): when a villager falls asleep it thinks over what it remembers about the player. Each memory is
 * read once by a small background call (one word it shows, prompts/reflect.json); the rules (FVillageLife::ApplyReflection)
 * form beliefs from the readings and keep only what is grounded; one more call picks tomorrow's plan from its goals and
 * beliefs, and the rules keep it only if it fits them. Beliefs bound its feelings for the player and go into its reply prompt.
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
	/** Returns how much the line moved the villager (spec M10). */
	double PlayerLine(const FString& NpcId, const FString& Sentiment, const FString& Act, const FString& About, const FString& Judgement);
	/** Spec A5: the player asks the villager to do something with them. The life rules decide (an agreement is a promise at
	 *  once); returns the note for the reply prompt ('' if the line asks nothing), bOutSetsOff when it agreed. */
	FString Request(const FString& NpcId, const FString& Line, bool& bOutSetsOff);
	/** Spec J1: a minute of each villager's life uses up what its activity needs (UVillageQuestSubsystem::Use). */
	void UseNeeds(double Minutes);
	/** Spec A7: the same, when the game already knows what is asked (the judge's reading, resolved by VillageCapabilities). */
	FString RequestKnown(const FString& NpcId, const FString& Kind, const FString& Place, const FString& Said, bool& bOutSetsOff);
	/** A conversation with the player just started: wake the villager if asleep using the life system's wake state. */
	void ConversationStarted(const FString& NpcId);
	/** The player's conversation with it just ended (spec C6): it does not walk straight back up to them. */
	void ConversationEnded(const FString& NpcId);
	/** Two villagers talked (the talk system, spec N1-N4): their need for company and their regard. */
	void Talked(const FString& A, const FString& B, double Outcome);
	/** The mood line for the reply prompt, empty when content (prompts/life.json, spec LG4). */
	FString MoodLine(const FString& EntityId) const;
	/** Spec V14 (E72): where the villager is, what it is doing, where a shared activity with the player stands (the NOW block). */
	FString NowLine(const FString& EntityId) const;
	/** T-050 (spec CV5, CV10): {place} ('at the forge') and {doing} ('working') for EntityId from the life state. */
	void BriefPlaceAndDoing(const FString& EntityId, FString& OutPlace, FString& OutDoing, bool bAllowMemConversation = true) const;
	/** T-050 (spec CV5, CV10): neighbour lines plus nobody_else from prompts/brief.json. */
	FString BriefNeighboursLines(const FString& SelfId) const;
	/** T-050 (spec CV10): between_activity text when EntityId has an agreed shared activity with the player (empty if none). */
	FString BriefTogetherPromise(const FString& EntityId) const;
	/** T-054 part 2: one real event from today's life log for hook selection. */
	struct FHookDayEvent
	{
		FString Key;
		FString Kind;
		FString Sentence;
		double Salience = 0.0;
	};
	/** T-054 part 2: traits, values and current mood label from the live life state. */
	bool TraitsAndMood(const FString& EntityId, TMap<FString, double>& OutTraits, TMap<FString, double>& OutValues, FString& OutMoodLabel) const;
	/** T-054 part 2: real events from today in Sim->Log for EntityId. */
	TArray<FHookDayEvent> DayEvents(const FString& EntityId) const;
	/** Spec PO2: whether the villager, arrived for Activity, wants to sit (FVillageLife::SitScore). */
	FVillageLife::FSit SitScore(const FString& EntityId, const FString& Activity) const;
	/** Spec PO2: how far from its goal a seat may be (data/life.json poses.reach_cm). */
	double PoseReach() const;
	/** Spec G6: whether Teller wants to tell Listener a fact about the player (FVillageLife::ShareChoice). */
	FVillageLife::FShare ShareChoice(const FString& Teller, const FString& Listener, int32 Importance, int32 Valence, const FString& About, int32 Hops, bool bAsked = false) const;
	/** Spec V14: the places the villager may truly say it is at now (never a shared activity's place before arriving). */
	TSet<FString> PlacesHereOf(const FString& EntityId) const;
	/** Spec TH4: what it believes about the player and why, for the reply prompt; empty when it believes nothing yet. */
	FString BeliefLine(const FString& EntityId) const;
	/** Testing aid: beliefs and today's plan, in words. */
	FString DescribeThoughts(const FString& EntityId) const;
	/** Spec TH1: think over its memories of the player (done when it falls asleep; AsleepAt dates the night). */
	void Reflect(const FString& EntityId, int64 AsleepAt = -1);

	FString Describe(const FString& EntityId) const;
	void SetDebug(bool bOn);
	void Event(const FString& Source, const FString& Target, double Desirability, double Threat);
	bool FeelForTest(const FString& Target, const FString& Emotion, double Amount, const FString& Source, const FString& About, const FString& Cause);
	/** Run the rules over skipped time at once and put everyone where they end up (sleeping through the night). */
	void CatchUp();
	/** The player walked on after a villager spoke to them first (spec C2). */
	void PlayerIgnored(const FString& NpcId);
	/** Test hook (village.Topic): a topic set by hand, kept until the villager raises it. */
	void SetTopicForTest(const FString& NpcId, double Weight, const FString& Text);
	FString TestTopicFor;
	float AnswerRadius() const;

private:
	friend class UVillageCommissionSubsystem;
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

	void FinishReflection(const FString& Id, int64 AsleepAt, const TArray<FString>& Memories, uint32 Gen);
	TMap<FString, FString> VillagerNames() const;
	FString BeliefsText(const FVillageLife::FVillager& Vil) const;
	uint32 SimGen = 0;          // a new set of lives: answers to an older one's reflections are dropped
	TSet<FString> Reflecting;   // one reflection at a time per villager
	TMap<FString, TArray<int32>> MemoryDays; // the day each memory being reflected on was formed (spec TH8)

	/** Spec RS1: the line a villager going to the player will say on arriving, asked for when it decides to go. */
	struct FArrivalLine
	{
		FString Kind;            // "approach" or "confront"
		FString Situation;       // what the line was asked about (approach: used only if it still is on arrival)
		FString Line;
		bool bReady = false;
		bool bArrived = false;
		bool bReacted = false;  // spec RS1/E83: it showed a mark while its line was still being written
		double DecidedAt = 0.0;  // real seconds
		double ArrivedAt = 0.0;
		uint32 Id = 0;
	};
	TMap<FString, FArrivalLine> Arrival;
	uint32 NextArrivalId = 0;
	FString ArrivalSituation(const FString& Kind, const FString& Topic, const FString& Cause) const;
	void PrepareArrival(const FString& Who, const FString& Kind, const FString& Situation);
	/** It has arrived: show its prepared line now, or when it is ready (a fresh one if it was asked about something else). */
	void Arrive(const FString& Who, const FString& Kind, const FString& Situation);
	void ShowArrivalLine(const FString& Who, const FArrivalLine& L);

	TUniquePtr<FVillageLife> Sim;
	bool bDebug = false;
	double DebugAccum = 0.0;
	double BoxAccum = 0.0;
	TMap<FString, double> BaseSpeed;
};
