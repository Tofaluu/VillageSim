#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "VillageCommissions.h"
#include "VillageCommissionSubsystem.generated.h"

/** Persists the commission ledger with the life, inventory and memory saves. */
UCLASS()
class VILLAGESIMHD2D_API UVillageCommissionSubsystem : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	void AttachLife(FVillageLife& Life, bool bRestore);
	void ResetAll();
	void TickLedger();
	void Meet(const FString& A, const FString& B);
	void PlayerMeets(const FString& Villager);
	FString Offer(const FString& Villager);
	bool OfferedBy(const FString& Villager) const;
	FString Respond(const FString& Villager, bool bAccept);
	FString WorkSection(const FString& Villager) const;
	FString ActiveErrands() const;
	FString PassOnLine(const FString& Villager) const;
	FString PassOn(const FString& Villager);
	TOptional<FVillageCommissions::FRecord> IncomingWord(const FString& Villager) const;
	FString DeliverWord(const FString& Villager, int32 Id, FVillageCommissions::ERelay Relay, const FString& Heard, const FVillageCommissions::FReading& Reading);
	FString AcceptFor(const FString& Villager, const FString& Recipient);
	FString OfferTopic(const FString& Villager);
	FString DisplayName(const FString& Id) const;
	FString Describe() const;

private:
	FString DescribeOffer(const FVillageCommissions::FRecord& Record) const;
	FString CommitDelivery(const FString& Villager, const FVillageCommissions::FRelayResult& Result);
	const FVillageCommissions::FRecord* FindByState(const FString& Villager, FVillageCommissions::EState State, bool bReceiver) const;
	void RefreshWorld();
	void StageSave() const;
	TUniquePtr<FVillageCommissions> Core;
	FVillageLife* LifeState = nullptr;
};
