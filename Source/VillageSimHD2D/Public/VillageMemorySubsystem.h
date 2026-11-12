#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageMemorySubsystem.generated.h"

/** One remembered fact (schemas/npc_memory_schema.json: episodic_memory). */
struct FVillageMemoryFact
{
	int32 Day = 1;
	FString Fact;
	int32 Importance = 5; // 1..10
};

/** How one entity feels about another (schemas/npc_memory_schema.json: relationships). */
struct FVillageRelationship
{
	int32 Trust = 0; // -100..100
	int32 LastInteractionDay = 0;
};

struct FVillageNPCRecord
{
	TArray<FVillageMemoryFact> Facts;
	TMap<FString, FVillageRelationship> Relationships;
};

/**
 * Persistent NPC memory: at most MaxFacts prioritised facts per NPC plus relationship metrics, saved as readable JSON in
 * Saved/Village/npc_memory.json after every change (delete the file to reset the village's memory).
 * Later this folds into a proper save-slot system.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageMemorySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	static constexpr int32 MaxFacts = 20;

	int32 GetDay() const { return CurrentDay; }
	void SetDay(int32 Day) { CurrentDay = FMath::Max(1, Day); }

	/** Adds a fact, merging duplicates and evicting the least important/oldest beyond MaxFacts. */
	void AddFact(const FString& NpcId, const FString& Fact, int32 Importance);

	/** Changes Subject's trust in Target by Delta (clamped) and stamps the interaction day. */
	void AddTrust(const FString& NpcId, const FString& TargetId, int32 Delta);

	FVillageRelationship GetRelationship(const FString& NpcId, const FString& TargetId) const;
	const TArray<FVillageMemoryFact>* GetFacts(const FString& NpcId) const;

	static FString DispositionFor(int32 Trust);

	/** Prompt text: relationship to the player and the NPC's memories, most important first. */
	FString BuildPromptSection(const FString& NpcId, const FString& TargetId) const;

private:
	void Load();
	void Save() const;

	TMap<FString, FVillageNPCRecord> Records;
	int32 CurrentDay = 1;
};
