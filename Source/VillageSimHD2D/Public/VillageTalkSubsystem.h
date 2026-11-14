#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageTalkSubsystem.generated.h"

class AVillageCharacter;

/**
 * Villagers talking to each other (spec N1-N4, data/talk.json, prompts/talk.json).
 *
 * The GAME decides everything that matters: when two free villagers close together start talking (a chance that grows
 * with how well they get on), what about (news one has and the other lacks, moved under the gossip rules; otherwise small
 * talk about an interest they share, data/life.json), and what comes of it (their regard for each other goes up after a
 * pleasant talk, down after an unpleasant one, so friends talk more). Only if the player is within earshot does the model
 * write the lines, in one background call; they play as alternating speech bubbles. Out of earshot the talk is silent.
 *
 *   console: village.Talk <a> <b>   make two villagers talk now (tests; same code path as a natural meeting)
 *            village.TalkChance <p> fix the chance per check (tests); -1 restores the rule
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageTalkSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageTalkSubsystem, STATGROUP_Tickables); }

	/** A and B talk now. bForced skips the chance roll and the cooldown (tests). */
	void Meet(AVillageCharacter* A, AVillageCharacter* B, bool bForced);

	/** Test hook (village.TalkChance): a fixed chance per check instead of the one from regard; < 0 restores the rule. */
	float ChanceOverride = -1.0f;

private:
	struct FVillager
	{
		TSet<FString> Interests;
		float Temper = 0.5f;
	};

	bool IsFree(const AVillageCharacter* C) const;
	float Compatibility(const FString& A, const FString& B) const;
	void Speak(AVillageCharacter* A, AVillageCharacter* B, const FString& Topic, const FString& News, bool bNews, const FString& FallbackFact);
	void PlayLines(AVillageCharacter* A, AVillageCharacter* B, const TArray<TPair<int32, FString>>& Lines);

	TMap<FString, FVillager> Villagers;
	TMap<FString, double> LastTalk;     // "a|b" -> absolute game hour
	TMap<FString, double> TalkingUntil; // entity -> real time (seconds) the current talk ends
	TArray<FTimerHandle> LineTimers;

	float CheckMinutes = 10.0f, Radius = 450.0f, Earshot = 900.0f, CooldownMinutes = 90.0f;
	float ChanceBase = 0.3f, ChancePerRegard = 0.03f, OutcomeCompat = 0.6f, OutcomeNoise = 0.35f, OutcomeBias = 0.1f, BubbleSeconds = 3.6f;
	int32 RegardStep = 1, LinesMin = 2, LinesMax = 4;
	FString SystemTemplate, NewsTemplate, TopicNews, TopicSmallTalk, SchemaJson;
	TArray<FString> FallbackNews, FallbackSmallTalk;
	double LastCheck = -1.0;
	float Accum = 0.0f;
};
