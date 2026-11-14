#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageInteriorSubsystem.generated.h"

/**
 * Seeing inside buildings (spec B2). Every building built by tools/build_village.py is a real room: its floor actor is tagged
 * "interior:<Building>", and its roof, gables, chimney and camera-side wall are tagged "cut:<Building>". While the player
 * stands over a building's floor, that building's cut actors are hidden in game but still cast shadows, so the camera sees
 * the room and the room stays shaded. No loading, no teleport: inside and outside are the same space.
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
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UVillageInteriorSubsystem, STATGROUP_Tickables); }

	/** The building the player is inside ("" outside), and how many actors are currently hidden. */
	FString Describe() const;

private:
	struct FBuilding
	{
		FBox2D Floor = FBox2D(ForceInit);
		float FloorZ = 0.0f;
		TArray<TWeakObjectPtr<AActor>> Cut;
	};

	void SetCut(const FString& Name, bool bHidden);

	TMap<FString, FBuilding> Buildings;
	FString Inside;
	float Accum = 0.0f;
};
