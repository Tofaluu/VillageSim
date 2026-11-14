#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageGossipSubsystem.generated.h"

class AVillageCharacter;

/**
 * Evening gossip (ROADMAP M4, data/gossip.json). When two villagers stand at gossip places in the evening, each tells the
 * other one fact about the player that the listener does not know yet. The GAME moves the fact (with its importance
 * decayed and its hop count raised) and shifts the listener's trust toward the player by a fraction of the event's valence,
 * so bullying one villager costs you with the others. The model only phrases the overheard line (background priority) for
 * the speech bubble above the speaker.
 *
 *   console: village.Facts <npc>      log an NPC's trust and remembered facts (used by tests)
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageGossipSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageGossipSubsystem, STATGROUP_Tickables); }

	/** "The player called me a fool" told by Garrick -> "The player called Garrick a fool". */
	static FString ToThirdPerson(const FString& Fact, const FString& Name);

	/** village.Reset: the day numbers start over, so forget which pairs already gossiped on which day. */
	void ResetAll() { Done.Empty(); }

	/** Run the evening of Day from FromHour on, unwatched (the player sleeps): every pair the schedules put at the gossip places
	 *  meets under the same rules as in Tick, without speech bubbles (spec Z2). Returns how many pieces of news moved. */
	int32 SimulateEvening(int32 Day, float FromHour);

	/** Two villagers meet: each tells the other one thing the other does not know (once per pair per day). Returns news moved
	 *  (0-2); OutTold gets (teller, the told fact in third person). bPhrase: let this subsystem phrase a bubble line itself
	 *  (false when an overheard conversation, VillageTalkSubsystem, does the talking). */
	int32 MeetPair(AVillageCharacter* A, AVillageCharacter* B, int32 Day, bool bPhrase, TArray<TPair<AVillageCharacter*, FString>>* OutTold = nullptr);

private:
	/** Speaker tells Listener one thing they do not know. Returns true if something was shared. */
	bool Exchange(AVillageCharacter* Speaker, AVillageCharacter* Listener, bool bPhrase = true, FString* OutCore = nullptr);

	float Accum = 0.0f;
	bool bTavernOnly = false; // the old evening-at-the-tavern trigger, superseded by VillageTalkSubsystem
	TSet<FString> Done; // "speaker|listener|day"

	float FromHour = 18.5f, ToHour = 22.5f, MaxDistance = 450.0f, BubbleSeconds = 9.0f;
	int32 MinImportance = 4, MaxHops = 2, ImportanceDecay = 2, ShiftDivisor = 3, ShiftCap = 4;
	TArray<FString> Places;
	FString HeardTemplate, FallbackLine;
};
