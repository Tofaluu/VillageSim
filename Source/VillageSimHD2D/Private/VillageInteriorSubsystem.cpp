#include "VillageInteriorSubsystem.h"

#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageInterior, Log, All);

namespace
{
	FAutoConsoleCommandWithWorldAndArgs GInteriorCmd(TEXT("village.Interior"), TEXT("village.Interior: log the building the player is in"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (const UVillageInteriorSubsystem* S = World ? World->GetSubsystem<UVillageInteriorSubsystem>() : nullptr)
			{
				UE_LOG(LogVillageInterior, Log, TEXT("[village.Interior] %s"), *S->Describe());
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GTeleportCmd(TEXT("village.TeleportPlayer"), TEXT("village.TeleportPlayer <x> <y>: move the player (tests)"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			APawn* P = World ? UGameplayStatics::GetPlayerPawn(World, 0) : nullptr;
			if (P && Args.Num() >= 2)
			{
				const FVector L = P->GetActorLocation();
				P->SetActorLocation(FVector(FCString::Atof(*Args[0]), FCString::Atof(*Args[1]), L.Z + 30.0f), false, nullptr, ETeleportType::TeleportPhysics);
				UE_LOG(LogVillageInterior, Log, TEXT("[village.TeleportPlayer] %s"), *P->GetActorLocation().ToString());
			}
		}));
}

bool UVillageInteriorSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

void UVillageInteriorSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	for (TActorIterator<AActor> It(&InWorld); It; ++It)
	{
		for (const FName& Tag : It->Tags)
		{
			const FString T = Tag.ToString();
			FString Name;
			if (T.Split(TEXT(":"), nullptr, &Name) && T.StartsWith(TEXT("interior:")))
			{
				FVector Origin, Extent;
				It->GetActorBounds(false, Origin, Extent);
				FBuilding& B = Buildings.FindOrAdd(Name);
				B.Floor = FBox2D(FVector2D(Origin.X - Extent.X, Origin.Y - Extent.Y), FVector2D(Origin.X + Extent.X, Origin.Y + Extent.Y));
				B.FloorZ = Origin.Z + Extent.Z;
			}
			else if (T.StartsWith(TEXT("cut:")) && T.Split(TEXT(":"), nullptr, &Name))
			{
				Buildings.FindOrAdd(Name).Cut.Add(*It);
			}
		}
	}
	int32 Pieces = 0;
	for (const TPair<FString, FBuilding>& B : Buildings)
	{
		Pieces += B.Value.Cut.Num();
	}
	UE_LOG(LogVillageInterior, Log, TEXT("interiors: %d buildings, %d cutaway pieces"), Buildings.Num(), Pieces);
}

void UVillageInteriorSubsystem::Tick(float DeltaTime)
{
	Accum += DeltaTime;
	if (Accum < 0.1f)
	{
		return;
	}
	Accum = 0.0f;
	const APawn* P = UGameplayStatics::GetPlayerPawn(GetWorld(), 0);
	if (!P)
	{
		return;
	}
	const FVector L = P->GetActorLocation();
	FString Now;
	for (const TPair<FString, FBuilding>& B : Buildings)
	{
		// the pawn's centre is about a capsule half-height above the floor; allow up to one storey
		if (B.Value.Floor.IsInside(FVector2D(L.X, L.Y)) && L.Z > B.Value.FloorZ - 50.0f && L.Z < B.Value.FloorZ + 350.0f)
		{
			Now = B.Key;
			break;
		}
	}
	if (Now != Inside)
	{
		if (!Inside.IsEmpty())
		{
			SetCut(Inside, false);
		}
		if (!Now.IsEmpty())
		{
			SetCut(Now, true);
		}
		UE_LOG(LogVillageInterior, Log, TEXT("player %s"), Now.IsEmpty() ? *FString::Printf(TEXT("left %s"), *Inside) : *FString::Printf(TEXT("entered %s"), *Now));
		Inside = Now;
	}
}

void UVillageInteriorSubsystem::SetCut(const FString& Name, bool bHidden)
{
	FBuilding* B = Buildings.Find(Name);
	if (!B)
	{
		return;
	}
	for (const TWeakObjectPtr<AActor>& A : B->Cut)
	{
		if (!A.IsValid())
		{
			continue;
		}
		TArray<UPrimitiveComponent*> Prims;
		A->GetComponents<UPrimitiveComponent>(Prims);
		for (UPrimitiveComponent* C : Prims)
		{
			C->SetCastHiddenShadow(true); // hidden pieces keep shading the room
			C->SetHiddenInGame(bHidden);
		}
	}
}

FString UVillageInteriorSubsystem::Describe() const
{
	int32 Hidden = 0;
	int32 Total = 0;
	for (const TPair<FString, FBuilding>& B : Buildings)
	{
		for (const TWeakObjectPtr<AActor>& A : B.Value.Cut)
		{
			if (!A.IsValid())
			{
				continue;
			}
			++Total;
			TArray<UPrimitiveComponent*> Prims;
			A->GetComponents<UPrimitiveComponent>(Prims);
			Hidden += (Prims.Num() > 0 && Prims[0]->bHiddenInGame) ? 1 : 0;
		}
	}
	TArray<FString> Names;
	Buildings.GetKeys(Names);
	Names.Sort();
	return FString::Printf(TEXT("inside=%s hidden=%d total=%d buildings=%s"), Inside.IsEmpty() ? TEXT("none") : *Inside, Hidden, Total, *FString::Join(Names, TEXT(",")));
}
