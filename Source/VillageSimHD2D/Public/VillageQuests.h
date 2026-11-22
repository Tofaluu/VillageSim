#pragma once

#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "Templates/Function.h"

/**
 * Plain C++ core for tasks (chores), trade, pricing, J1 needs use and NV3 production (spec T1-T17, C6, J1, NV3, EC12).
 * Depends only on Core, Json and VillageData so the same implementation runs both in the game (UVillageQuestSubsystem)
 * and headless in the native runner (tools/life_runner).
 */
class VILLAGESIMHD2D_API FVillageQuests
{
public:
	struct FTaskDef
	{
		FString Id, Giver, Title, Offer;
		TArray<TPair<FString, int32>> Requires, Reward;
		int32 Trust = 0, MinTrust = 0;
		bool bMade = false; // spec J1: made from a villager's shortage
	};

	struct FTradeRules
	{
		TArray<FString> Sells, Buys;
	};

	struct FPending
	{
		FString Kind; // task | buy | sell
		FString TaskId, Item;
		int32 Qty = 0, Price = 0;
	};

	struct FGiftInput
	{
		TArray<TPair<FString, int32>> Items;
		bool bVerified = false;
		int32 Value = 0;
	};

	struct FIntent
	{
		bool bDecline = false, bAccept = false, bAskWork = false, bSell = false, bBuy = false, bAskPrice = false, bPricePays = false;
		TArray<TPair<FString, int32>> Items;
	};

	struct FReadIntentResult
	{
		bool bAskWork = false, bSell = false, bBuy = false, bAskPrice = false;
		TArray<TPair<FString, int32>> Items;
	};

	struct FResult
	{
		FString Notes;
		FString Event;
		bool bTrustOverride = false;
		int32 TrustDelta = 0;
		TArray<TPair<FString, int32>> Facts;
		bool bHasPrice = false;
		int32 Price = 0;
		bool bStateChanged = false; // true when status, progress or made changed and should be saved
	};

	struct FItemRow
	{
		FString Item;
		FString Label;
		int32 Max = 0;
		bool bHasPrice = false;
		int32 Price = 0;
	};

	/** Optional callbacks to bind to an external inventory (UVillageInventorySubsystem in the game).
	 *  When unbound, FVillageQuests owns a standalone stock map loaded from data/items.json (headless runner). */
	struct FStockAccess
	{
		TFunction<int32(const FString&, const FString&)> Count;
		TFunction<void(const FString&, const FString&, int32)> Add;
		TFunction<bool(const FString&, const FString&, const FString&, int32)> Transfer;
		TFunction<int32(const FString&)> ItemValue;
		TFunction<FString(const FString&, int32)> ItemName;
		TFunction<FString(const TArray<TPair<FString, int32>>&)> Describe;
		TFunction<TArray<TPair<FString, int32>>(const FString&)> MentionedItems;
		TFunction<bool(const FString&)> IsGiftLine;
		TFunction<int32(const FString&, int32)> ExplicitQuantity;
		TFunction<TArray<FString>(const FString&)> ItemsOf;
		TFunction<void(const FString&)> OnLog;
	};

	FVillageQuests();
	explicit FVillageQuests(FStockAccess InStock);

	void Load();
	void ResetAll();

	/** Serialize/deserialize quest state (Saved/Village/quests.json). */
	FString SaveState() const;
	bool LoadState(const FString& Json);

	/** Headless standalone stock access (unused when bound to an external FStockAccess). */
	TMap<FString, TMap<FString, int32>>& StandaloneStock() { return OwnStock; }
	const TMap<FString, TMap<FString, int32>>& StandaloneStock() const { return OwnStock; }

	/** Optional fixture override for data/tasks.json makes (headless tests, NV3). */
	void SetMakesOverride(const TSharedPtr<FJsonObject>& Override) { MakesOverride = Override; }

	/** Spec J1: Npc spent Minutes at Activity: uses up what its work needs. Returns items changed (item -> new stock). */
	TArray<TPair<FString, int32>> Use(const FString& Npc, const FString& Activity, double Minutes);
	/** Spec NV3: Npc spent Minutes at Activity: makes goods from inputs while below max. Returns items changed. */
	TArray<TPair<FString, int32>> Make(const FString& Npc, const FString& Activity, double Minutes);

	int32 PercentFor(int32 Trust) const;
	int32 SellPrice(const FString& Item, int32 Qty, int32 Trust) const;
	int32 BuyPrice(const FString& Item, int32 Qty) const;

	bool Obtainable(const FString& Item, const FString& Npc) const;
	const FTaskDef* NeedJob(const FString& Npc) const;
	const FTaskDef* TaskFor(const FString& Npc) const;
	const FTaskDef* ActiveTask(const FString& Npc) const;

	FString StockLine(const FString& Npc) const;
	FString WorkSection(const FString& Npc) const;
	FString GoodsSection(const FString& Npc, int32 Trust) const;
	TArray<FItemRow> ListItems(const FString& Npc, const FString& Mode, int32 Trust) const;

	bool Has(const FString& Line, const TCHAR* Intent) const;
	bool IsFarewell(const FString& Line) const;
	FString FarewellNote() const;
	FReadIntentResult ReadIntent(const FString& Line) const;
	bool ReadsIntent(const FString& Line) const;

	FResult Handle(const FString& Npc, const FString& Line, int32 Trust, const FGiftInput& Gift);
	FResult HandleAction(const FString& Npc, const FString& Kind, int32 Trust, const FGiftInput& Gift, const TArray<TPair<FString, int32>>& Items);
	FResult Resolve(const FString& Npc, int32 Trust, const FGiftInput& Gift, const FIntent& Intent);

	FString ActionLine(const FString& Kind, const TArray<TPair<FString, int32>>& Items) const;
	FString PendingKind(const FString& Npc) const;
	FString Summary() const;
	FString ActiveTaskLine() const;
	TArray<FString> OfferOmissions(const FString& Reply, const FString& Npc, const FString& Event) const;

	/** Tokenizer shared with item/intent matching ([a-z0-9']+). */
	static void Tokenize(const FString& Line, TArray<FString>& Out);

	// Direct state access (for save/load, subsystem prompt guards, and runner sync)
	mutable TArray<FTaskDef> Tasks;
	TMap<FString, FString> Status;
	TMap<FString, TMap<FString, int32>> Progress;
	TMap<FString, FPending> Pending;
	TMap<FString, double> Used;
	TMap<FString, double> MadeAcc;
	TMap<FString, double> MadeInputs;
	TMap<FString, FTradeRules> Trade;

	// Standalone stock helpers (also callable on headless instances)
	int32 StockCount(const FString& Owner, const FString& Item) const;
	void StockAdd(const FString& Owner, const FString& Item, int32 Delta);
	bool StockTransfer(const FString& Src, const FString& Dst, const FString& Item, int32 Qty);
	int32 ItemValue(const FString& Item) const;
	FString ItemName(const FString& Item, int32 Qty) const;
	FString Describe(const TArray<TPair<FString, int32>>& Items) const;
	TArray<TPair<FString, int32>> MentionedItems(const FString& Line) const;
	bool IsGiftLine(const FString& Line) const;
	int32 ExplicitQuantity(const FString& Line, int32 Default) const;
	TArray<FString> ItemsOf(const FString& Owner) const;

private:
	FResult AskWork(const FString& Npc, int32 Trust);
	FResult Quote(const FString& Npc, int32 Trust, bool bBuy, const TArray<TPair<FString, int32>>& Items);
	FResult PriceAnswer(const FString& Npc, int32 Trust, const TArray<TPair<FString, int32>>& Items, bool bPays);
	FResult Accept(const FString& Npc, const FPending& Pend);
	FString Note(const TCHAR* Key, std::initializer_list<TPair<const TCHAR*, FString>> Values) const;
	TArray<TSharedPtr<FJsonValue>> MakesOf(const FString& Npc) const;
	void LoadCatalogue();

	FStockAccess Stock;
	bool bExternalStock = false;
	TMap<FString, TMap<FString, int32>> OwnStock;
	TSharedPtr<FJsonObject> MakesOverride;

	// Standalone item catalogue (loaded from data/items.json when !bExternalStock)
	struct FItemDef
	{
		FString Name;
		int32 Value = 1;
	};
	TMap<FString, FItemDef> Catalogue;
	TArray<TPair<TArray<FString>, FString>> Aliases;
	TMap<FString, int32> NumberWords;
	TArray<FString> GiftVerbs, GiftPhrases, RequestPhrases, PromiseWords, QuestionWords;

	// Loaded from data/tasks.json
	TArray<TPair<int32, int32>> Multipliers;
	int32 RefuseBelow = -49;
	int32 SellPercent = 50;
	TMap<FString, TArray<FString>> IntentWords, IntentPhrases;
	TArray<FString> PricePaysPhrases;
	TMap<FString, FString> Notes;
	TMap<FString, FString> ActionLines;
	FString FactAccepted, FactCompleted, FactDelivered;
	int32 ImportanceAccepted = 6, ImportanceCompleted = 8, ImportanceDelivered = 5;
};
