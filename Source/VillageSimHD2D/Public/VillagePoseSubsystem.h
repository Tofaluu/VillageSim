#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillagePoseSubsystem.generated.h"

class AVillageCharacter;

/**
 * Seats and beds (data/furniture.json) and who is using them (spec PO1-PO6). The poses only show what the life rules decided:
 * UVillageScheduleComponent asks here for the villager's own bed when it is asleep, and for a free seat near its goal when it
 * has arrived for a sitting activity and wants to sit (FVillageLife::SitScore). One villager per seat or bed (PO3).
 *
 *   console: village.Furniture     every seat and bed, and who holds it (tests)
 */
UCLASS()
class VILLAGESIMHD2D_API UVillagePoseSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	struct FSeat
	{
		FString Id;
		FVector Seat = FVector::ZeroVector; // the seat point, z = its top
		FVector2D Stand = FVector2D::ZeroVector;
		TCHAR Face = TEXT('d');
	};
	struct FBed
	{
		FString Id, Home;
		FVector Centre = FVector::ZeroVector; // z = its top
		double Length = 200.0;
	};

	/** The nearest seat within Reach (cm) of Where that nobody else holds; null if none. */
	const FSeat* FreeSeatNear(const FVector& Where, double Reach, const AVillageCharacter* For) const;
	/** The bed that belongs to a home place (data/life.json), or null. */
	const FBed* BedOf(const FString& Home) const;
	const FSeat* Seat(const FString& Id) const;

	/** Takes a seat or bed for Who; false if someone else holds it. */
	bool Claim(const FString& Id, AVillageCharacter* Who);
	/** Frees whatever Who holds. */
	void Release(const AVillageCharacter* Who);
	FString HolderOf(const FString& Id) const;

	/** Where a sitter's sprite puts its feet (its lowest pixel row) on this seat facing Face; FloorZ is the floor under it. */
	static FVector SitFeet(const FSeat& S, TCHAR Face, double FloorZ);
	/** Where a sleeper's sprite puts its lowest row (the blanket's foot end): the bed's foot end, on its top. */
	static FVector LieFeet(const FBed& B);

	TArray<FString> Describe() const;

private:
	void Load() const;
	mutable TArray<FSeat> Seats;
	mutable TArray<FBed> Beds;
	mutable uint32 Loaded = 0;
	TMap<FString, TWeakObjectPtr<AVillageCharacter>> Holders;
};
