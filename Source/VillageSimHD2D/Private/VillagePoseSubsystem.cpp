#include "VillagePoseSubsystem.h"

#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "VillageCharacter.h"
#include "VillageData.h"

namespace
{
	const TCHAR* FurnitureFile = TEXT("data/furniture.json");
}

void UVillagePoseSubsystem::Load() const
{
	const uint32 V = VillageData::Version(FurnitureFile);
	if (Loaded == V && (Seats.Num() > 0 || Beds.Num() > 0))
	{
		return;
	}
	Loaded = V;
	Seats.Reset();
	Beds.Reset();
	const TSharedPtr<FJsonObject> Root = VillageData::Json(FurnitureFile);
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (Root.IsValid() && Root->TryGetArrayField(TEXT("seats"), List))
	{
		for (const TSharedPtr<FJsonValue>& J : *List)
		{
			const TSharedPtr<FJsonObject> O = J->AsObject();
			FSeat S;
			S.Id = VillageData::Str(O, TEXT("id"), FurnitureFile);
			S.Seat = FVector(VillageData::Num(O, TEXT("x"), FurnitureFile), VillageData::Num(O, TEXT("y"), FurnitureFile), VillageData::Num(O, TEXT("z"), FurnitureFile));
			const FString Face = VillageData::Str(O, TEXT("face"), FurnitureFile, TEXT("d"));
			S.Face = Face.IsEmpty() ? TEXT('d') : Face[0];
			const TArray<TSharedPtr<FJsonValue>>* St = nullptr;
			if (O->TryGetArrayField(TEXT("stand"), St) && St->Num() == 2)
			{
				S.Stand = FVector2D((*St)[0]->AsNumber(), (*St)[1]->AsNumber());
			}
			else
			{
				VillageData::Missing(FurnitureFile, S.Id + TEXT(".stand"));
				S.Stand = FVector2D(S.Seat);
			}
			Seats.Add(S);
		}
	}
	if (Root.IsValid() && Root->TryGetArrayField(TEXT("beds"), List))
	{
		for (const TSharedPtr<FJsonValue>& J : *List)
		{
			const TSharedPtr<FJsonObject> O = J->AsObject();
			FBed B;
			B.Id = VillageData::Str(O, TEXT("id"), FurnitureFile);
			B.Home = VillageData::Str(O, TEXT("home"), FurnitureFile);
			B.Centre = FVector(VillageData::Num(O, TEXT("x"), FurnitureFile), VillageData::Num(O, TEXT("y"), FurnitureFile), VillageData::Num(O, TEXT("z"), FurnitureFile));
			B.Length = VillageData::Num(O, TEXT("length"), FurnitureFile, 200.0);
			Beds.Add(B);
		}
	}
}

const UVillagePoseSubsystem::FSeat* UVillagePoseSubsystem::FreeSeatNear(const FVector& Where, double Reach, const AVillageCharacter* For) const
{
	Load();
	const FSeat* Best = nullptr;
	double BestD = Reach;
	for (const FSeat& S : Seats)
	{
		const double D = FVector::Dist2D(Where, S.Seat);
		const TWeakObjectPtr<AVillageCharacter>* H = Holders.Find(S.Id);
		const bool bFree = !H || !H->IsValid() || H->Get() == For;
		if (bFree && D <= BestD)
		{
			Best = &S;
			BestD = D;
		}
	}
	return Best;
}

const UVillagePoseSubsystem::FBed* UVillagePoseSubsystem::BedOf(const FString& Home) const
{
	Load();
	return Beds.FindByPredicate([&](const FBed& B) { return B.Home == Home; });
}

const UVillagePoseSubsystem::FSeat* UVillagePoseSubsystem::Seat(const FString& Id) const
{
	Load();
	return Seats.FindByPredicate([&](const FSeat& S) { return S.Id == Id; });
}

bool UVillagePoseSubsystem::Claim(const FString& Id, AVillageCharacter* Who)
{
	const TWeakObjectPtr<AVillageCharacter>* H = Holders.Find(Id);
	if (H && H->IsValid() && H->Get() != Who)
	{
		return false;
	}
	Release(Who);
	Holders.Add(Id, Who);
	return true;
}

void UVillagePoseSubsystem::Release(const AVillageCharacter* Who)
{
	for (auto It = Holders.CreateIterator(); It; ++It)
	{
		if (!It.Value().IsValid() || It.Value().Get() == Who)
		{
			It.RemoveCurrent();
		}
	}
}

FString UVillagePoseSubsystem::HolderOf(const FString& Id) const
{
	const TWeakObjectPtr<AVillageCharacter>* H = Holders.Find(Id);
	return H && H->IsValid() ? H->Get()->EntityID : FString();
}

FVector UVillagePoseSubsystem::SitFeet(const FSeat& S, TCHAR Face, double FloorZ)
{
	// the sprite is a vertical plane facing the camera (-X). Seen from behind (u) the sitter's lowest row is its seat, on the seat,
	// just behind the seat's middle so the seat's front edge is in front of it; otherwise its feet are on the floor in front of the
	// seat, so the seat is behind the legs.
	if (Face == TEXT('u'))
	{
		return FVector(S.Seat.X + 4.0, S.Seat.Y, S.Seat.Z);
	}
	return FVector(S.Seat.X - 16.0, S.Seat.Y, FloorZ);
}

FVector UVillagePoseSubsystem::LieFeet(const FBed& B)
{
	// the head is at the +X end (away from the camera); the sprite stands at the foot end and is drawn as foreshortened as the bed
	return FVector(B.Centre.X - B.Length / 2.0 - 2.0, B.Centre.Y, B.Centre.Z);
}

TArray<FString> UVillagePoseSubsystem::Describe() const
{
	Load();
	TArray<FString> Out;
	for (const FSeat& S : Seats)
	{
		Out.Add(FString::Printf(TEXT("seat %s | %.0f | %.0f | %.0f | %c | %s"), *S.Id, S.Seat.X, S.Seat.Y, S.Seat.Z, S.Face, *HolderOf(S.Id)));
	}
	for (const FBed& B : Beds)
	{
		Out.Add(FString::Printf(TEXT("bed %s | %.0f | %.0f | %.0f | %s | %s"), *B.Id, B.Centre.X, B.Centre.Y, B.Centre.Z, *B.Home, *HolderOf(B.Id)));
	}
	return Out;
}

static FAutoConsoleCommandWithWorld GFurnitureCmd(TEXT("village.Furniture"), TEXT("village.Furniture: every seat and bed (data/furniture.json) and who holds it (spec PO)"),
	FConsoleCommandWithWorldDelegate::CreateLambda([](UWorld* World)
	{
		for (TObjectIterator<UVillagePoseSubsystem> It; It; ++It)
		{
			if (It->GetWorld() && It->GetWorld()->IsGameWorld())
			{
				World = It->GetWorld();
			}
		}
		const UVillagePoseSubsystem* P = World ? World->GetSubsystem<UVillagePoseSubsystem>() : nullptr;
		for (const FString& L : P ? P->Describe() : TArray<FString>())
		{
			UE_LOG(LogTemp, Log, TEXT("[village.Furniture] %s"), *L);
		}
		UE_LOG(LogTemp, Log, TEXT("[village.Furniture] end"));
	}));
