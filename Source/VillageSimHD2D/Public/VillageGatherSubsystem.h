#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageGatherSubsystem.generated.h"

/**
 * Gathering spots (spec I1-I3, data/gather.json). Items come from the world: pressing E at a spot with no villager in front
 * of you takes per_pick items from its stock into your inventory. Stock grows back one unit per regrow_hours game hours up
 * to max. Each unit is a visible piece in the level (tagged gather:<id>:<n> by tools/build_village.py) that is hidden while
 * that unit is missing. State is saved with the rest of the village (Saved/Village/gather.json through VillageSave).
 *
 *   console: village.Gather   gather at the player's position (what E does when no villager is in front)
 *            village.Spots    log each spot's stock and visible pieces (tests)
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageGatherSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageGatherSubsystem, STATGROUP_Tickables); }

	/** Gather at Where for the player. Returns true if something was in reach (taken or empty); OutMessage says what happened. */
	bool TryGather(const FVector& Where, FString& OutMessage);

	FString Describe() const;

	/** village.Reset: every spot full again. */
	void ResetAll();

private:
	struct FSpot
	{
		FString Id, Item, Label;
		FVector2D Pos = FVector2D::ZeroVector;
		int32 PerPick = 1, Max = 1, Stock = 1;
		float RegrowHours = 6.0f;
		double NextAt = -1.0; // absolute game hour of the next regrowth, -1 = full
		TArray<TArray<TWeakObjectPtr<AActor>>> Pieces; // index n-1: the actors that show unit n (a bush and its flowers)
	};

	bool RegisterActor(AActor* Actor);
	void OnLevelAddedToWorld(ULevel* Level, UWorld* World);
	void OnLevelRemovedFromWorld(ULevel* Level, UWorld* World);
	double NowHours() const;
	void UpdateVisuals(FSpot& S);
	void Save() const;
	void LoadState();

	TArray<FSpot> Spots;
	float Radius = 170.0f;
	float Accum = 0.0f;
	FDelegateHandle LevelAddedHandle;
	FDelegateHandle LevelRemovedHandle;
};
