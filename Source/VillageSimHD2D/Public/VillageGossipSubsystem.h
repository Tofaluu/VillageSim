#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageCapabilities.h"
#include "VillageGossipSubsystem.generated.h"

class AVillageCharacter;

/**
 * News about the player moving between villagers (data/gossip.json, spec G1, G2, G6-G9). Whenever two villagers meet (a talk,
 * VillageTalkSubsystem; or a meeting the life rules make in time skipped through sleep, MeetInSkippedTime) each may tell the
 * other one fact about the player that the listener does not know yet, if it chooses to (FVillageLife::ShareChoice). The GAME moves the fact (with its importance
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

	/** Spec G8, Z2: the meetings the life rules made in skipped time ((minute, villager, villager) in order), unwatched: news
	 *  moves under the same rules, without speech bubbles. Returns how many pieces of news moved. */
	int32 MeetInSkippedTime(const TArray<TTuple<int64, FString, FString>>& Meetings);

	/** Two villagers meet: each tells the other one thing the other does not know (once per pair per day). Returns news moved
	 *  (0-2); OutTold gets (teller, the told fact in third person). bPhrase: let this subsystem phrase a bubble line itself
	 *  (false when an overheard conversation, VillageTalkSubsystem, does the talking). */
	int32 MeetPair(AVillageCharacter* A, AVillageCharacter* B, int32 Day, bool bPhrase, TArray<TPair<AVillageCharacter*, FString>>* OutTold = nullptr);

	/** Spec A6, the pass_message handler: the villager decides by its share rule with the player's asking counted; agreed, the
	 *  player's words are kept as a promise in its memory, passed on at its next meeting with that villager (MeetPair). */
	VillageCapabilities::FHandlerResult PassMessage(const VillageCapabilities::FHandlerArgs& Args);

private:
	/** Spec A6: Teller passes on to Listener the player's words it promised to (each once). Returns how many. */
	int32 DeliverMessages(AVillageCharacter* Teller, AVillageCharacter* Listener);
	/** Speaker tells Listener one thing they do not know. Returns true if something was shared. */
	bool Exchange(AVillageCharacter* Speaker, AVillageCharacter* Listener, bool bPhrase = true, FString* OutCore = nullptr);

	TSet<FString> Done; // "speaker|listener|day"

	float BubbleSeconds = 9.0f;
	int32 MinImportance = 4, MaxHops = 2, ImportanceDecay = 2, ShiftDivisor = 3, ShiftCap = 4;
	FString HeardTemplate, FallbackLine;
};
