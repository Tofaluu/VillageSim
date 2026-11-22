#pragma once

#include "CoreMinimal.h"
#include "VillageLife.h"

/** GB1–GB11. The game scores, records and settles words and replies sent through the player. */
class VILLAGESIMHD2D_API FVillageCommissions
{
public:
	enum class EState { Offered, Accepted, Delivered, Paid, Declined, Expired, Refused, Astray };
	enum class ERelay { None, Faithful, Softened, Embellished, Twisted };

	struct FGist
	{
		FString Intent, About, Cause, Item;
		int32 Quantity = 0;
	};

	struct FReading
	{
		FString Sentiment, Act, About, Judgement;
	};

	struct FDelivery
	{
		ERelay Relay = ERelay::None;
		FString Heard, GistText, ReceiverMemory;
		int64 At = 0;
		double SenderAffectionDelta = 0.0;
		double HeardValence = 0.0;
	};

	struct FRecord
	{
		int32 Id = 0, ReplyTo = 0;
		FString From, To, Text;
		FGist Gist;
		double Valence = 0.0;
		int32 Sensitivity = 0, Fee = 0;
		EState State = EState::Offered;
		int64 Expires = 0;
		TOptional<FDelivery> Delivery;
		bool bMissedPromise = false;
		bool bSenderKnows = false, bReceiverKnows = false;
		int32 Carried = 0, Bill = 0, Owed = 0;
		bool IsOrder() const { return Gist.Intent == TEXT("order"); }
		bool TimeIsOpen(int64 Minute) const { return Expires == 0 || Minute < Expires; }
	};

	struct FScore
	{
		FString Source, To, Why;
		double Score = 0.0;
	};

	struct FConsider
	{
		TOptional<FRecord> Offer;
		TArray<FScore> Scores;
	};

	struct FRelayResult
	{
		FRecord Record;
		double SenderAffectionDelta = 0.0, PlayerAffectionDelta = 0.0;
		int32 Tip = 0;
		TOptional<FRecord> Reply;
		struct FSupply
		{
			int32 Sent = 0, Bill = 0;
			bool bRefused = false;
		};
		TOptional<FSupply> Supply;
	};

	struct FGive
	{
		int32 Commission = 0;
		int64 BillPaid = 0, Owed = 0;
		bool bCompleted = false, bAstray = false;
	};

	struct FPayment
	{
		int32 Paid = 0, TipTotal = 0;
	};

	struct FFinding
	{
		int32 Commission = 0;
		FString Teller, Learner, Memory;
		bool bTold = false;
		FVillageLife::FShare Share;
		double Desirability = 0.0;
		int32 TrustDelta = 0;
	};

	struct FFetchResult
	{
		FString Buyer, Supplier, Item;
		int32 Sent = 0, Bill = 0;
		bool bRefused = false;
	};

	struct FWorld
	{
		TMap<FString, int32> Trust, Coins;
		TMap<FString, TMap<FString, double>> Beliefs;
		TMap<FString, int64> LastMet;
		TMap<FString, TMap<FString, int32>> Stock, Needs;
		TMap<FString, TArray<FString>> Sells;
	};

	explicit FVillageCommissions(FVillageLife& InLife);
	void UpdateWorld(const FWorld& State);
	FConsider Consider(const FString& Villager);
	TOptional<FRecord> Offer(const FString& Villager);
	/** Unset on invalid transition or capacity limit. */
	TOptional<FRecord> Respond(int32 Id, bool bAccept);
	TOptional<FRelayResult> Deliver(int32 Id, ERelay Relay, const FString& Heard, const FReading& Reading);
	TOptional<FRelayResult> PassOn(int32 Id);
	FPayment PlayerMeets(const FString& Villager);
	TArray<FFinding> Meet(const FString& A, const FString& B, bool bForce = false);
	TArray<int32> Tick();
	FGive Give(const FString& Receiver, const TMap<FString, int32>& Items);
	/** Spec NV8: settle an in-person fetch on arrival using the same supplier decision, moving coins and goods at once. */
	FFetchResult CompleteFetch(const FString& Buyer, const FString& Supplier, const FString& Item);
	/** Spec NV8: sync life events and return any in-person fetches settled since the last drain. */
	TArray<FFetchResult> DrainFetches();
	const FWorld& Ledger();
	const TArray<FRecord>& List() const { return Records; }
	/** Save the commission ledger and meeting history. Current purses and trust come from UpdateWorld. */
	FString SaveState() const;
	/** Load a complete ledger, leaving the current state alone if the data is invalid. */
	bool LoadState(const FString& Json);

private:
	FVillageLife& Life;
	FWorld World;
	TArray<FRecord> Records;
	TArray<FFetchResult> CompletedFetches;
	int64 StartMinute = 0;
	int32 NextId = 1, TalkCursor = 0, TipTotal = 0;

	void ReadMeetings();
	bool HasOffer(const FString& Villager) const;
	bool CanOffer(const FString& Villager, int32 Sensitivity) const;
	int32 AvailableCoins(const FString& Name) const;
	FRecord MakeRecord(const FVillageLife::FVillager& From, const FVillageLife::FVillager& To, const FGist& Gist, int32 Sensitivity) const;
	FRecord Add(FRecord Record);
	FRecord* Find(int32 Id);
	TOptional<FRecord> MakeReply(const FRecord& Record, double Moved);
	void ConsiderOrders(const FVillageLife::FVillager& Sender, FConsider& Result, double& Best) const;
	int32 StockOf(const FString& Villager, const FString& Item) const;
	int32 KeepOf(const FString& Villager, const FString& Item) const;
	FRelayResult::FSupply DecideSupply(const FString& Buyer, const FString& Supplier, const FString& Item, int32 Quantity, const FString& Holder) const;
	FRelayResult::FSupply DecideSupply(const FRecord& Record) const;
	void SupplyOrder(FRecord& Record, FRelayResult& Result);
	void Reveal(FRecord& Record, FFinding& Finding);
};
