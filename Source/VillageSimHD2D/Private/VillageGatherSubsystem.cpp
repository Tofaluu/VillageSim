#include "VillageGatherSubsystem.h"

#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/Level.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "VillageCharacter.h"
#include "VillageInventorySubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageGather, Log, All);

namespace
{
	FString GatherStatePath() { return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village"), TEXT("gather.json")); }

	FAutoConsoleCommandWithWorldAndArgs GGatherCmd(TEXT("village.Gather"), TEXT("village.Gather: gather at the player's position, as E does"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			UVillageGatherSubsystem* G = World ? World->GetSubsystem<UVillageGatherSubsystem>() : nullptr;
			AVillageCharacter* P = World ? Cast<AVillageCharacter>(UGameplayStatics::GetPlayerPawn(World, 0)) : nullptr;
			if (G && P)
			{
				FString Msg;
				const bool bInReach = G->TryGather(P->GetActorLocation(), Msg);
				if (bInReach)
				{
					P->ShowBubble(Msg, 2.5f);
				}
				UE_LOG(LogVillageGather, Log, TEXT("[village.Gather] %s"), bInReach ? *Msg : TEXT("nothing to gather here"));
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GSpotsCmd(TEXT("village.Spots"), TEXT("village.Spots: log every gathering spot's stock"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (const UVillageGatherSubsystem* G = World ? World->GetSubsystem<UVillageGatherSubsystem>() : nullptr)
			{
				UE_LOG(LogVillageGather, Log, TEXT("[village.Spots] %s"), *G->Describe());
			}
		}));
}

bool UVillageGatherSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* W = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && W && W->IsGameWorld();
}

void UVillageGatherSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *FPaths::Combine(FPaths::ProjectDir(), TEXT("data"), TEXT("gather.json")))
		|| !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		UE_LOG(LogVillageGather, Error, TEXT("data/gather.json is missing or unreadable: nothing to gather"));
		return;
	}
	double R = Radius;
	if (Root->TryGetNumberField(TEXT("radius"), R))
	{
		Radius = static_cast<float>(R);
	}
	const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
	if (Root->TryGetArrayField(TEXT("spots"), Arr))
	{
		for (const TSharedPtr<FJsonValue>& V : *Arr)
		{
			const TSharedPtr<FJsonObject> O = V->AsObject();
			if (!O.IsValid())
			{
				continue;
			}
			FSpot S;
			O->TryGetStringField(TEXT("id"), S.Id);
			O->TryGetStringField(TEXT("item"), S.Item);
			O->TryGetStringField(TEXT("label"), S.Label);
			S.Pos = FVector2D(O->GetNumberField(TEXT("x")), O->GetNumberField(TEXT("y")));
			S.PerPick = FMath::Max(1, static_cast<int32>(O->GetNumberField(TEXT("per_pick"))));
			S.Max = FMath::Max(1, static_cast<int32>(O->GetNumberField(TEXT("max"))));
			S.RegrowHours = FMath::Max(0.1f, static_cast<float>(O->GetNumberField(TEXT("regrow_hours"))));
			S.Stock = S.Max;
			Spots.Add(MoveTemp(S));
		}
	}
	LoadState();
	UE_LOG(LogVillageGather, Log, TEXT("gathering: %d spots"), Spots.Num());
}

bool UVillageGatherSubsystem::RegisterActor(AActor* Actor)
{
	if (!Actor)
	{
		return false;
	}
	bool bMatched = false;
	for (const FName& Tag : Actor->Tags)
	{
		TArray<FString> Parts;
		Tag.ToString().ParseIntoArray(Parts, TEXT(":"));
		if (Parts.Num() == 3 && Parts[0] == TEXT("gather"))
		{
			const int32 N = FCString::Atoi(*Parts[2]);
			for (FSpot& S : Spots)
			{
				if (S.Id == Parts[1] && N >= 1)
				{
					if (S.Pieces.Num() < N)
					{
						S.Pieces.SetNum(N);
					}
					if (!S.Pieces[N - 1].Contains(Actor))
					{
						S.Pieces[N - 1].Add(Actor);
						bMatched = true;
					}
				}
			}
		}
	}
	return bMatched;
}

void UVillageGatherSubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	int32 Pieces = 0;
	for (TActorIterator<AActor> It(&InWorld); It; ++It)
	{
		if (RegisterActor(*It))
		{
			++Pieces;
		}
	}
	for (FSpot& S : Spots)
	{
		UpdateVisuals(S);
	}
	LevelAddedHandle = FWorldDelegates::LevelAddedToWorld.AddUObject(this, &UVillageGatherSubsystem::OnLevelAddedToWorld);
	LevelRemovedHandle = FWorldDelegates::LevelRemovedFromWorld.AddUObject(this, &UVillageGatherSubsystem::OnLevelRemovedFromWorld);
	UE_LOG(LogVillageGather, Log, TEXT("gathering: %d pieces across %d spots"), Pieces, Spots.Num());
}

void UVillageGatherSubsystem::Deinitialize()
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

void UVillageGatherSubsystem::OnLevelAddedToWorld(ULevel* Level, UWorld* World)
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
		for (FSpot& S : Spots)
		{
			UpdateVisuals(S);
		}
		UE_LOG(LogVillageGather, Log, TEXT("gathering (streamed +%d): %d spots"), Added, Spots.Num());
	}
}

void UVillageGatherSubsystem::OnLevelRemovedFromWorld(ULevel* Level, UWorld* World)
{
	if (World != GetWorld())
	{
		return;
	}
	for (FSpot& S : Spots)
	{
		for (TArray<TWeakObjectPtr<AActor>>& Unit : S.Pieces)
		{
			Unit.RemoveAll([Level](const TWeakObjectPtr<AActor>& A) { return !A.IsValid() || (Level && A->GetLevel() == Level); });
		}
	}
}

double UVillageGatherSubsystem::NowHours() const
{
	const UGameInstance* GI = GetWorld() ? GetWorld()->GetGameInstance() : nullptr;
	const UVillageMemorySubsystem* M = GI ? GI->GetSubsystem<UVillageMemorySubsystem>() : nullptr;
	return M ? M->GetDay() * 24.0 + M->GetHour() : 0.0;
}

void UVillageGatherSubsystem::Tick(float DeltaTime)
{
	Accum += DeltaTime;
	if (Accum < 1.0f)
	{
		return;
	}
	Accum = 0.0f;
	const double Now = NowHours();
	bool bChanged = false;
	for (FSpot& S : Spots)
	{
		while (S.Stock < S.Max && S.NextAt >= 0.0 && Now >= S.NextAt)
		{
			++S.Stock;
			S.NextAt = S.Stock < S.Max ? S.NextAt + S.RegrowHours : -1.0;
			bChanged = true;
		}
		if (S.Stock < S.Max && S.NextAt < 0.0)
		{
			S.NextAt = Now + S.RegrowHours; // e.g. after a reset of the clock
			bChanged = true;
		}
		if (bChanged)
		{
			UpdateVisuals(S);
		}
	}
	if (bChanged)
	{
		Save();
	}
}

bool UVillageGatherSubsystem::TryGather(const FVector& Where, FString& OutMessage)
{
	FSpot* Best = nullptr;
	float BestDist = Radius;
	for (FSpot& S : Spots)
	{
		const float D = FVector2D::Distance(S.Pos, FVector2D(Where.X, Where.Y));
		if (D <= BestDist)
		{
			Best = &S;
			BestDist = D;
		}
	}
	if (!Best)
	{
		return false;
	}
	UGameInstance* GI = GetWorld()->GetGameInstance();
	UVillageInventorySubsystem* Inv = GI ? GI->GetSubsystem<UVillageInventorySubsystem>() : nullptr;
	if (Best->Stock <= 0 || !Inv)
	{
		OutMessage = FString::Printf(TEXT("Nothing left at %s. It will grow back."), *Best->Label);
		return true;
	}
	const int32 Qty = FMath::Min(Best->PerPick, Best->Stock);
	if (Best->Stock == Best->Max)
	{
		Best->NextAt = NowHours() + Best->RegrowHours; // regrowth starts with the first unit taken
	}
	Best->Stock -= Qty;
	Inv->Add(TEXT("player"), Best->Item, Qty);
	UpdateVisuals(*Best);
	Save();
	OutMessage = FString::Printf(TEXT("Got %s."), *Inv->ItemName(Best->Item, Qty));
	UE_LOG(LogVillageGather, Log, TEXT("[gather] %s: player took %d %s, %d left"), *Best->Id, Qty, *Best->Item, Best->Stock);
	return true;
}

void UVillageGatherSubsystem::UpdateVisuals(FSpot& S)
{
	for (int32 i = 0; i < S.Pieces.Num(); ++i)
	{
		for (const TWeakObjectPtr<AActor>& W : S.Pieces[i])
		{
			if (AActor* A = W.Get())
			{
				A->SetActorHiddenInGame(i >= S.Stock);
				A->SetActorEnableCollision(false);
			}
		}
	}
}

void UVillageGatherSubsystem::ResetAll()
{
	for (FSpot& S : Spots)
	{
		S.Stock = S.Max;
		S.NextAt = -1.0;
		UpdateVisuals(S);
	}
	Save();
}

FString UVillageGatherSubsystem::Describe() const
{
	TArray<FString> Parts;
	for (const FSpot& S : Spots)
	{
		int32 Visible = 0;
		for (const TArray<TWeakObjectPtr<AActor>>& Unit : S.Pieces)
		{
			Visible += (Unit.Num() > 0 && Unit[0].IsValid() && !Unit[0]->IsHidden()) ? 1 : 0;
		}
		Parts.Add(FString::Printf(TEXT("%s=%d/%d visible=%d next=%.2f"), *S.Id, S.Stock, S.Max, Visible, S.NextAt));
	}
	return FString::Printf(TEXT("now=%.2f %s"), NowHours(), *FString::Join(Parts, TEXT(" ")));
}

void UVillageGatherSubsystem::Save() const
{
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	for (const FSpot& S : Spots)
	{
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetNumberField(TEXT("stock"), S.Stock);
		O->SetNumberField(TEXT("next_at"), S.NextAt);
		Root->SetObjectField(S.Id, O);
	}
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	VillageSave::Stage(GatherStatePath(), Text); // written with the other files at the end of the frame (spec W1)
}

void UVillageGatherSubsystem::LoadState()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	VillageSave::Recover(); // finish or discard a save a crash interrupted, before reading (spec W2)
	if (!FFileHelper::LoadFileToString(Text, *GatherStatePath()) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root.IsValid())
	{
		return;
	}
	for (FSpot& S : Spots)
	{
		const TSharedPtr<FJsonObject>* O = nullptr;
		if (Root->TryGetObjectField(S.Id, O))
		{
			S.Stock = FMath::Clamp(static_cast<int32>((*O)->GetNumberField(TEXT("stock"))), 0, S.Max);
			S.NextAt = (*O)->GetNumberField(TEXT("next_at"));
		}
	}
}
