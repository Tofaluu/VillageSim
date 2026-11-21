#include "VillageCommissionSubsystem.h"

#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/IConsoleManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "VillageCapabilities.h"
#include "VillageInventorySubsystem.h"
#include "VillageLifeSubsystem.h"
#include "VillageMemorySubsystem.h"
#include "VillageSave.h"

DEFINE_LOG_CATEGORY_STATIC(LogVillageErrands, Log, All);

namespace
{
	using ECommissionState = FVillageCommissions::EState;

	FString CommissionSavePath()
	{
		return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Village/commissions.json"));
	}

	FAutoConsoleCommandWithWorldAndArgs GCommissionOffer(TEXT("village.Errand"), TEXT("Ask a villager for its best available errand"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>& Args, UWorld* World)
		{
			if (UVillageCommissionSubsystem* C = World ? World->GetSubsystem<UVillageCommissionSubsystem>() : nullptr; C && Args.Num() == 1)
			{
				C->Offer(Args[0]);
			}
		}));

	FAutoConsoleCommandWithWorldAndArgs GCommissionList(TEXT("village.Errands"), TEXT("List the commission ledger"),
		FConsoleCommandWithWorldAndArgsDelegate::CreateLambda([](const TArray<FString>&, UWorld* World)
		{
			if (const UVillageCommissionSubsystem* C = World ? World->GetSubsystem<UVillageCommissionSubsystem>() : nullptr)
			{
				UE_LOG(LogVillageErrands, Log, TEXT("[errand] %s"), *C->Describe());
			}
		}));
}

bool UVillageCommissionSubsystem::ShouldCreateSubsystem(UObject* Outer) const
{
	const UWorld* World = Cast<UWorld>(Outer);
	return Super::ShouldCreateSubsystem(Outer) && World && World->IsGameWorld();
}

void UVillageCommissionSubsystem::AttachLife(FVillageLife& Life, bool bRestore)
{
	FString Ledger;
	if (bRestore)
	{
		VillageSave::Recover();
		FFileHelper::LoadFileToString(Ledger, *CommissionSavePath());
	}
	else if (Core)
	{
		Ledger = Core->SaveState(); // a clock rewind may replace the lives without resetting the village
	}
	LifeState = &Life;
	Core = MakeUnique<FVillageCommissions>(Life);
	if (!Ledger.IsEmpty() && !Core->LoadState(Ledger))
	{
		UE_LOG(LogVillageErrands, Warning, TEXT("Could not restore the commission ledger"));
	}
}

void UVillageCommissionSubsystem::ResetAll()
{
	if (LifeState)
	{
		Core = MakeUnique<FVillageCommissions>(*LifeState);
		StageSave();
	}
}

void UVillageCommissionSubsystem::StageSave() const
{
	if (Core) { VillageSave::Stage(CommissionSavePath(), Core->SaveState()); }
}

void UVillageCommissionSubsystem::RefreshWorld()
{
	const UGameInstance* GI = GetWorld()->GetGameInstance();
	const UVillageInventorySubsystem* Inv = GI->GetSubsystem<UVillageInventorySubsystem>();
	const UVillageMemorySubsystem* Memory = GI->GetSubsystem<UVillageMemorySubsystem>();
	FVillageCommissions::FWorld World;
	if (Inv) { World.Coins.Add(TEXT("player"), Inv->Count(TEXT("player"), TEXT("coin"))); }
	for (const FString& Id : LifeState->Order)
	{
		if (Inv) { World.Coins.Add(Id, Inv->Count(Id, TEXT("coin"))); }
		if (Memory) { World.Trust.Add(Id, Memory->GetRelationship(Id, TEXT("player")).Trust); }
	}
	Core->UpdateWorld(World);
}

void UVillageCommissionSubsystem::TickLedger()
{
	if (Core && !Core->Tick().IsEmpty()) { StageSave(); }
}

void UVillageCommissionSubsystem::Meet(const FString& A, const FString& B)
{
	if (!Core) { return; }
	RefreshWorld();
	UVillageMemorySubsystem* Memory = GetWorld()->GetGameInstance()->GetSubsystem<UVillageMemorySubsystem>();
	for (const auto& F : Core->Meet(A, B))
	{
		if (!F.bTold) { continue; }
		if (Memory)
		{
			if (F.TrustDelta) { Memory->AddTrust(F.Learner, TEXT("player"), F.TrustDelta); }
			Memory->AddFact(F.Learner, F.Memory, FVillageLife::MemoryImportance(6, FMath::Abs(F.Desirability)),
				F.TrustDelta, 0, F.Teller, FString(), TEXT("honesty"));
		}
		UE_LOG(LogVillageErrands, Log, TEXT("[errand] found_out %d teller=%s learner=%s trust_delta=%d"),
			F.Commission, *F.Teller, *F.Learner, F.TrustDelta);
	}
	StageSave();
}

void UVillageCommissionSubsystem::PlayerMeets(const FString& Villager)
{
	if (!Core || !FindByState(Villager, ECommissionState::Delivered, false)) { return; }
	RefreshWorld();
	TSet<int32> Due;
	for (const auto& R : Core->List())
	{
		if (R.From == Villager && R.State == ECommissionState::Delivered) { Due.Add(R.Id); }
	}
	Core->PlayerMeets(Villager);
	UVillageInventorySubsystem* Inv = GetWorld()->GetGameInstance()->GetSubsystem<UVillageInventorySubsystem>();
	for (const auto& R : Core->List())
	{
		if (!Due.Contains(R.Id) || R.State != ECommissionState::Paid) { continue; }
		if (Inv && R.Fee > 0) { Inv->Transfer(Villager, TEXT("player"), TEXT("coin"), R.Fee); }
		UE_LOG(LogVillageErrands, Log, TEXT("[errand] paid %d %d"), R.Id, R.Fee);
	}
	StageSave();
}

FString UVillageCommissionSubsystem::Offer(const FString& Villager)
{
	if (Core)
	{
		RefreshWorld();
		if (const auto Offer = Core->Offer(Villager); Offer.IsSet())
		{
			UE_LOG(LogVillageErrands, Log, TEXT("[errand] offered %d %s -> %s fee %d: %s"),
				Offer->Id, *Offer->From, *Offer->To, Offer->Fee, *Offer->Text);
			StageSave();
			return DescribeOffer(Offer.GetValue());
		}
	}
	UE_LOG(LogVillageErrands, Log, TEXT("[errand] none %s"), *Villager);
	return FString();
}

const FVillageCommissions::FRecord* UVillageCommissionSubsystem::FindByState(
	const FString& Villager, ECommissionState State, bool bReceiver) const
{
	return Core ? Core->List().FindByPredicate([&](const FVillageCommissions::FRecord& R)
	{
		return R.State == State && (bReceiver ? R.To : R.From) == Villager
			&& ((State != ECommissionState::Offered && State != ECommissionState::Accepted) || R.Expires > LifeState->Minute);
	}) : nullptr;
}

bool UVillageCommissionSubsystem::OfferedBy(const FString& Villager) const
{
	return FindByState(Villager, ECommissionState::Offered, false) != nullptr;
}

FString UVillageCommissionSubsystem::Respond(const FString& Villager, bool bAccept)
{
	const auto* R = FindByState(Villager, ECommissionState::Offered, false);
	if (!R) { return FString(); }
	const auto Result = Core->Respond(R->Id, bAccept);
	if (!Result.IsSet()) { return TEXT("Your errand list is full."); }
	UE_LOG(LogVillageErrands, Log, TEXT("[errand] %s %d"), bAccept ? TEXT("accepted") : TEXT("declined"), Result->Id);
	StageSave();
	return bAccept ? TEXT("Errand accepted. ") + DescribeOffer(Result.GetValue()) : FString(TEXT("Errand declined."));
}

FString UVillageCommissionSubsystem::DisplayName(const FString& Id) const
{
	for (const auto& Person : VillageCapabilities::People(GetWorld(), FString()))
	{
		if (Person.Id == Id) { return Person.Name; }
	}
	return Id;
}

FString UVillageCommissionSubsystem::DescribeOffer(const FVillageCommissions::FRecord& Record) const
{
	const FString Gist = Record.Text.Replace(*Record.From, *DisplayName(Record.From), ESearchCase::CaseSensitive)
		.Replace(*Record.To, *DisplayName(Record.To), ESearchCase::CaseSensitive);
	return FString::Printf(TEXT("For %s (%d coins): %s"), *DisplayName(Record.To), Record.Fee, *Gist);
}

FString UVillageCommissionSubsystem::WorkSection(const FString& Villager) const
{
	const auto* R = FindByState(Villager, ECommissionState::Offered, false);
	return R ? TEXT("\nYOUR ERRAND FOR THE PLAYER: ") + DescribeOffer(*R) + TEXT("\n") : FString();
}

FString UVillageCommissionSubsystem::ActiveErrands() const
{
	TArray<FString> Lines;
	if (Core)
	{
		for (const auto& R : Core->List())
		{
			if (R.State == ECommissionState::Accepted && R.Expires > LifeState->Minute)
			{
				Lines.Add(DescribeOffer(R));
			}
			else if (R.State == ECommissionState::Delivered)
			{
				Lines.Add(FString::Printf(TEXT("Collect %d coins from %s."), R.Fee, *DisplayName(R.From)));
			}
		}
	}
	return FString::Join(Lines, TEXT("\n"));
}

FString UVillageCommissionSubsystem::PassOnLine(const FString& Villager) const
{
	const auto* R = FindByState(Villager, ECommissionState::Accepted, true);
	return R ? R->Text : FString();
}

FString UVillageCommissionSubsystem::PassOn(const FString& Villager)
{
	const auto* R = FindByState(Villager, ECommissionState::Accepted, true);
	if (!R) { return FString(); }
	RefreshWorld();
	const auto Result = Core->PassOn(R->Id);
	if (!Result.IsSet()) { return FString(); }
	const auto& Delivered = Result->Record;
	const auto& Heard = Delivered.Delivery.GetValue();
	UGameInstance* GI = GetWorld()->GetGameInstance();
	if (UVillageInventorySubsystem* Inv = GI->GetSubsystem<UVillageInventorySubsystem>(); Inv && Result->Tip > 0)
	{
		Inv->Transfer(Villager, TEXT("player"), TEXT("coin"), Result->Tip);
	}
	if (UVillageMemorySubsystem* Memory = GI->GetSubsystem<UVillageMemorySubsystem>())
	{
		Memory->AddFact(Villager, Heard.ReceiverMemory, 6, 0, 0, Delivered.From, Heard.Heard, Delivered.Gist.About);
	}
	UE_LOG(LogVillageErrands, Log, TEXT("[errand] delivered %d relay=faithful heard=%s"), Delivered.Id, *Heard.Heard);
	if (auto* Life = GetWorld()->GetSubsystem<UVillageLifeSubsystem>()) { Life->StageSave(); }
	StageSave();
	return FString::Printf(TEXT("You passed on %s's message."), *DisplayName(Delivered.From));
}

FString UVillageCommissionSubsystem::Describe() const
{
	TArray<FString> Lines;
	if (Core)
	{
		for (const auto& R : Core->List())
		{
			Lines.Add(FString::Printf(TEXT("%d %s -> %s: %s"), R.Id, *R.From, *R.To, *R.Text));
		}
	}
	return Lines.IsEmpty() ? FString(TEXT("no errands")) : FString::Join(Lines, TEXT(" | "));
}
