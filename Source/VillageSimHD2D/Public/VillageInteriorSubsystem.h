#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageInteriorSubsystem.generated.h"

/**
 * Seeing inside buildings (spec B2). Every building built by tools/build_village.py is a real room: its floor actor is tagged
 * "interior:<Building>", and its roof, gables, chimney and camera-side wall are tagged "cut:<Building>". While the player
 * stands over a building's floor, that building's cut actors are hidden in game but still cast shadows, so the camera sees
 * the room and the room stays shaded. Outside, "occluder:<Building>" shells between the active camera and the player
 * fade (B4); their collision and shadows stay solid. No loading, no teleport: inside and outside are the same space.
 *
 *   console: village.Interior                 log which building the player is in and how many pieces are hidden
 *            village.TeleportPlayer <x> <y>   move the player (tests)
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageInteriorSubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Deinitialize() override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageInteriorSubsystem, STATGROUP_Tickables); }

	/** The building the player is inside ("" outside), and how many actors are currently hidden. */
	FString Describe() const;

private:
	struct FFadeSlot
	{
		TWeakObjectPtr<class UPrimitiveComponent> Component;
		int32 Index = 0;
		TWeakObjectPtr<class UMaterialInterface> Original;
		TWeakObjectPtr<class UMaterialInstanceDynamic> Dynamic;
	};
	struct FBuilding
	{
		FBox2D Floor = FBox2D(ForceInit);
		float FloorZ = 0.0f;
		TArray<TWeakObjectPtr<AActor>> Cut;
		TArray<TWeakObjectPtr<AActor>> Shell;
		TArray<FFadeSlot> FadeSlots;
		float Opacity = 1.0f;
	};

	bool RegisterActor(AActor* Actor);
	void OnLevelAddedToWorld(ULevel* Level, UWorld* World);
	void OnLevelRemovedFromWorld(ULevel* Level, UWorld* World);
	void SetCut(const FString& Name, bool bHidden);
	void UpdateOcclusion(const class APawn* Player, float DeltaTime);

	TMap<FString, FBuilding> Buildings;
	FString Inside;
	FDelegateHandle LevelAddedHandle;
	FDelegateHandle LevelRemovedHandle;
};
