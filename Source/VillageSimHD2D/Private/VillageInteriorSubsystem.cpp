#include "VillageInteriorSubsystem.h"
#include "VillageData.h"
#include "Camera/PlayerCameraManager.h"
#include "Materials/MaterialInstanceDynamic.h"

#include "Components/PrimitiveComponent.h"
#include "Engine/Level.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#if WITH_EDITOR
#include "WorldPartition/WorldPartition.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogVillageInterior, Log, All);

namespace
{
#if WITH_EDITOR
	FAutoConsoleCommandWithWorldAndArgs GSetWPStreamingCmd(TEXT("village.SetWorldPartitionStreaming"),
		TEXT("village.SetWorldPartitionStreaming <0|1>: toggle World Partition streaming on the active editor map and mark it dirty"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			UWorldPartition* WP = World ? World->GetWorldPartition() : nullptr;
			if (!WP || Args.Num() < 1)
			{
				UE_LOG(LogVillageInterior, Warning, TEXT("[village.SetWorldPartitionStreaming] missing world partition or 0/1 arg"));
				return;
			}
			const bool bEnable = FCString::Atoi(*Args[0]) != 0;
			WP->SetEnableStreaming(bEnable);
			WP->MarkPackageDirty();
			if (World->PersistentLevel)
			{
				World->PersistentLevel->MarkPackageDirty();
			}
			UE_LOG(LogVillageInterior, Log, TEXT("[village.SetWorldPartitionStreaming] %s streaming=%d"), *World->GetName(), bEnable ? 1 : 0);
		}));
#endif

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

bool UVillageInteriorSubsystem::RegisterActor(AActor* Actor)
{
	if (!Actor)
	{
		return false;
	}
	bool bMatched = false;
	for (const FName& Tag : Actor->Tags)
	{
		const FString T = Tag.ToString();
		FString Name;
		if (T.Split(TEXT(":"), nullptr, &Name) && T.StartsWith(TEXT("interior:")))
		{
			FVector Origin, Extent;
			Actor->GetActorBounds(false, Origin, Extent);
			FBuilding& B = Buildings.FindOrAdd(Name);
			B.Floor = FBox2D(FVector2D(Origin.X - Extent.X, Origin.Y - Extent.Y), FVector2D(Origin.X + Extent.X, Origin.Y + Extent.Y));
			B.FloorZ = Origin.Z + Extent.Z;
			bMatched = true;
		}
		else if (T.StartsWith(TEXT("cut:")) && T.Split(TEXT(":"), nullptr, &Name))
		{
			FBuilding& B = Buildings.FindOrAdd(Name);
			if (!B.Cut.Contains(Actor))
			{
				B.Cut.Add(Actor);
				bMatched = true;
				if (Inside == Name)
				{
					TArray<UPrimitiveComponent*> Prims;
					Actor->GetComponents<UPrimitiveComponent>(Prims);
					for (UPrimitiveComponent* C : Prims)
					{
						C->SetCastHiddenShadow(true);
						C->SetHiddenInGame(true);
					}
				}
			}
		}
		else if (T.StartsWith(TEXT("occluder:")) && T.Split(TEXT(":"), nullptr, &Name))
		{
			FBuilding& B = Buildings.FindOrAdd(Name);
			if (!B.Shell.Contains(Actor))
			{
				B.Shell.Add(Actor);
				bMatched = true;
			}
		}
	}
	return bMatched;
}

void UVillageInteriorSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	for (TActorIterator<AActor> It(&InWorld); It; ++It)
	{
		RegisterActor(*It);
	}
	LevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UVillageInteriorSubsystem::OnLevelAddedToWorld);
	LevelRemovedHandle = FWorldDelegates::LevelRemovedFromWorld.AddUObject(this, &UVillageInteriorSubsystem::OnLevelRemovedFromWorld);
	int32 Pieces = 0;
	for (const TPair<FString, FBuilding>& B : Buildings)
	{
		Pieces += B.Value.Cut.Num();
	}
	UE_LOG(LogVillageInterior, Log, TEXT("interiors: %d buildings, %d cutaway pieces"), Buildings.Num(), Pieces);
}

void UVillageInteriorSubsystem::Deinitialize()
{
	if (LevelAddedHandle.IsValid())
	{
		FWorldDelegates::LevelAddedToWorld.Remove(LevelAddedHandle);
		LevelAddedHandle.Reset();
	}
	if (LevelRemovedHandle.IsValid())
	{
		FWorldDelegates::LevelRemovedFromWorld.Remove(LevelRemovedHandle);
		LevelRemovedHandle.Reset();
	}
	Super::Deinitialize();
}

void UVillageInteriorSubsystem::OnLevelAddedToWorld(ULevel* Level, UWorld* World)
{
	if (!Level || World != GetWorld())
	{
		return;
	}
	int32 Added = 0;
	for (AActor* Actor : Level->Actors)
	{
		if (RegisterActor(Actor))
		{
			++Added;
		}
	}
	if (Added > 0)
	{
		int32 Pieces = 0;
		for (const TPair<FString, FBuilding>& B : Buildings)
		{
			Pieces += B.Value.Cut.Num();
		}
		UE_LOG(LogVillageInterior, Log, TEXT("interiors (streamed +%d): %d buildings, %d cutaway pieces"), Added, Buildings.Num(), Pieces);
	}
}

void UVillageInteriorSubsystem::OnLevelRemovedFromWorld(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	for (TPair<FString, FBuilding>& Pair : Buildings)
	{
		FBuilding& B = Pair.Value;
		B.Cut.RemoveAll([Level](const TWeakObjectPtr<AActor>& A) { return !A.IsValid() || (Level && A->GetLevel() == Level); });
		B.Shell.RemoveAll([Level](const TWeakObjectPtr<AActor>& A) { return !A.IsValid() || (Level && A->GetLevel() == Level); });
		B.FadeSlots.RemoveAll([](const FFadeSlot& S) { return !S.Component.IsValid(); });
	}
}

void UVillageInteriorSubsystem::Tick(float DeltaTime)
{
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
	UpdateOcclusion(P, DeltaTime);
}

void UVillageInteriorSubsystem::UpdateOcclusion(const APawn* Player, float DeltaTime)
{
	const APlayerCameraManager* Camera = UGameplayStatics::GetPlayerCameraManager(GetWorld(), 0);
	if (!Camera) return;
	const FString File = TEXT("data/camera_visibility.json");
	const auto Settings = VillageData::Json(File);
	const float Low = FMath::Clamp(static_cast<float>(VillageData::Num(Settings, TEXT("occluded_opacity"), File, 0.12)), 0.0f, 1.0f);
	const float Seconds = FMath::Max(0.01f, static_cast<float>(VillageData::Num(Settings, TEXT("fade_seconds"), File, 0.2)));
	const float Margin = FMath::Max(0.0f, static_cast<float>(VillageData::Num(Settings, TEXT("view_margin_cm"), File, 35.0)));
	const FVector Start = Camera->GetCameraLocation();
	const FVector End = Player->GetActorLocation() + FVector(0, 0, VillageData::Num(Settings, TEXT("player_target_height_cm"), File, 30.0));
	const FVector Direction = End - Start;
	for (auto& Pair : Buildings)
	{
		FBuilding& B = Pair.Value;
		bool bBlocks = false;
		if (Pair.Key != Inside)
		{
			for (const auto& Actor : B.Shell)
			{
				if (!Actor.IsValid()) continue;
				TArray<UPrimitiveComponent*> Components;
				Actor->GetComponents(Components);
				for (const auto* C : Components)
				{
					if (!C->bHiddenInGame && FMath::LineBoxIntersection(C->Bounds.GetBox().ExpandBy(Margin), Start, End, Direction))
					{
						bBlocks = true;
						break;
					}
				}
				if (bBlocks) break;
			}
		}
		const float Target = bBlocks ? Low : 1.0f;
		if (bBlocks && B.FadeSlots.IsEmpty())
		{
			for (const auto& Actor : B.Shell)
			{
				if (!Actor.IsValid()) continue;
				TArray<UPrimitiveComponent*> Components;
				Actor->GetComponents(Components);
				for (auto* C : Components)
				{
					for (int32 Index = 0; Index < C->GetNumMaterials(); ++Index)
					{
						UMaterialInterface* Original = C->GetMaterial(Index);
						if (auto* M = C->CreateDynamicMaterialInstance(Index, Original))
						{
							B.FadeSlots.Add({C, Index, Original, M});
						}
					}
				}
			}
		}
		B.Opacity = FMath::FInterpConstantTo(B.Opacity, Target, DeltaTime, (1.0f - Low) / Seconds);
		for (const auto& Slot : B.FadeSlots)
		{
			if (Slot.Dynamic.IsValid()) Slot.Dynamic->SetScalarParameterValue(TEXT("CameraOpacity"), B.Opacity);
		}
		if (B.Opacity >= 1.0f && !B.FadeSlots.IsEmpty())
		{
			for (const auto& Slot : B.FadeSlots)
			{
				if (Slot.Component.IsValid()) Slot.Component->SetMaterial(Slot.Index, Slot.Original.Get());
			}
			B.FadeSlots.Empty();
		}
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
