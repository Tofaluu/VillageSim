#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageInventorySubsystem.h"
#include "VillageQuestSubsystem.generated.h"

/** What the quest/trade layer decided about one player line. */
struct FVillageQuestResult
{
	FString Notes;        // "JUST NOW: ..." text for the NPC's prompt
	FString Event;        // offered | accepted | declined | completed | quoted | traded | refused | failed | no_work | distrust | reminded | ""
	bool bTrustOverride = false;
	int32 TrustDelta = 0; // replaces the plain gift trust when a task completes
	TArray<TPair<FString, int32>> Facts; // (fact, importance) the NPC should remember
	int32 Price = 0;      // for quotes
};

/** One row of the Give / Buy / Sell lists behind the dialogue buttons. */
struct FVillageItemRow
{
	FString Item;
	FString Label; // e.g. "Bread - 2 coins each (3 in stock)"
	int32 Max = 0; // most the player can pick
};

/**
 * Tasks (chores) and trade, from data/tasks.json (shared with tools/village_quests.py). The GAME detects what the player
 * wants from whole-word tokens (asking for work, accepting, declining, buying, selling) and decides every outcome against
 * inventory, trust and task state; the model only phrases it. Task state is saved to Saved/Village/quests.json.
 *
 *   console: village.Quests            list task states
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageQuestSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** village.Reset: no chore taken or done, no open offer; saved at once. */
	void ResetAll() { Status.Empty(); Progress.Empty(); Pending.Empty(); Tasks.RemoveAll([](const FTaskDef& T) { return T.bMade; }); Used.Empty(); MadeAcc.Empty(); MadeInputs.Empty(); Save(); }
	/** Spec J1: Npc spent Minutes at Activity (its life's activity): its work uses up what it needs (data/tasks.json needs). */
	void Use(const FString& Npc, const FString& Activity, double Minutes);
	/** Spec NV3: Npc spent Minutes at Activity: its work makes goods from inputs while below max (data/tasks.json makes). */
	void Make(const FString& Npc, const FString& Activity, double Minutes);
	/** Spec J1: what Npc's work uses, its stock, and whether anyone here can supply it ("" if its work uses nothing). */
	FString StockLine(const FString& Npc) const;
	/** Spec J1: the village can supply Item to Npc (gathered somewhere, or sold by another villager with stock). */
	bool Obtainable(const FString& Item, const FString& Npc) const;
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Gift is the parsed player line; a verified gift has ALREADY been moved into the NPC's inventory. */
	FVillageQuestResult Handle(const FString& NpcId, const FString& Line, int32 Trust, const FVillageGift& Gift);

	/**
	 * A button press instead of a typed line. Kind = give | ask_work | accept | decline | buy | sell; Items for give/buy/sell.
	 * Same outcome as typing ActionLine(Kind, Items) (checked by tools/sim_npc.py T7 and tools/test_in_engine.py U2).
	 */
	FVillageQuestResult HandleAction(const FString& NpcId, const FString& Kind, int32 Trust, const FVillageGift& Gift, const TArray<TPair<FString, int32>>& Items);

	/** The sentence the dialogue box shows for a button press (data/tasks.json action_lines). */
	FString ActionLine(const FString& Kind, const TArray<TPair<FString, int32>>& Items) const;

	/** "" | task | buy | sell: the NPC is waiting for the player to accept or decline. */
	FString PendingKind(const FString& NpcId) const;
	/** Spec A7: the trade and job rules read something from the line's words, before any offer is considered: ask_work, or an
	 *  item named with selling, buying or a price question (what Handle reads, without the pending-offer part). Mirrors reads. */
	bool ReadsIntent(const FString& Line) const;
	/** Spec V12: the villager has a job the player took and has not finished. */
	bool HasActiveTask(const FString& NpcId) const { return ActiveTask(NpcId) != nullptr; }
	/** Spec T17: when the game offered a job this turn (Event "offered"), [the note] if the reply names none of its items. */
	TArray<FString> OfferOmissions(const FString& Reply, const FString& NpcId, const FString& Event) const;

	/** Rows for Mode = give | buy | sell: what the player may pick. Empty if nothing can change hands. */
	TArray<FVillageItemRow> ListItems(const FString& NpcId, const FString& Mode, int32 Trust) const;

	FString Summary() const;
	/** "Bring iron ore (from blacksmith)" for the first active task, empty if none. */
	FString ActiveTaskLine() const;

	/** Prices, in coins (also used by the tests). */
	/** What the NPC really trades, at the game's prices and with its stock, for its prompt (spec T8, prompts/goods.json). */
	FString GoodsSection(const FString& Npc, int32 Trust) const;
	/** Spec T11: coin amounts said for an item in Reply that are not that item's game price (nor a total in Notes). */
	TArray<FString> PriceMismatches(const FString& Reply, const FString& Npc, int32 Trust, const FString& JustNowNotes, const TArray<FString>& Asked = TArray<FString>()) const;
	/** Spec T12: the job the NPC really has for the player (none, not yet offered, offered, under way), for its prompt. */
	FString WorkSection(const FString& Npc) const;
	/** Spec T12: sentences of Reply that offer the player a job the NPC does not have (or name items that job does not need). */
	TArray<FString> JobMismatches(const FString& Reply, const FString& Npc, const FString& JustNowNotes) const;
	int32 SellPrice(const FString& Item, int32 Qty, int32 Trust) const;
	int32 BuyPrice(const FString& Item, int32 Qty) const;

private:
	struct FTaskDef
	{
		FString Id, Giver, Title, Offer;
		TArray<TPair<FString, int32>> Requires, Reward;
		int32 Trust = 0, MinTrust = 0;
		bool bMade = false; // spec J1: made from a villager's shortage (saved with the state)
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

	/** What the player wants, found from keywords (a typed line) or set directly (a button). */
	struct FIntent
	{
		bool bDecline = false, bAccept = false, bAskWork = false, bSell = false, bBuy = false, bAskPrice = false, bPricePays = false;
		TArray<TPair<FString, int32>> Items;
	};
	FVillageQuestResult Resolve(const FString& Npc, int32 Trust, const FVillageGift& Gift, const FIntent& Intent);

	bool Has(const FString& Line, const TCHAR* Intent) const;
public:
	/** Spec C6: is the player taking leave? Words in data/tasks.json intents.farewell. Mirrors village_quests.is_farewell. */
	bool IsFarewell(const FString& Line) const;
	/** data/tasks.json notes.farewell: the reply prompt's note when the player leaves. */
	FString FarewellNote() const;
private:
	const FTaskDef* TaskFor(const FString& Npc) const;
	/** Spec J1: the job Npc's first shortage (data order) makes, added to the jobs; null if none. Mirrors need_job. */
	const FTaskDef* NeedJob(const FString& Npc) const;
	const FTaskDef* ActiveTask(const FString& Npc) const;
	FVillageQuestResult AskWork(const FString& Npc, int32 Trust);
	FVillageQuestResult Quote(const FString& Npc, int32 Trust, bool bBuy, const TArray<TPair<FString, int32>>& Items);
	/** Spec T8: the game's answer to a price question, item by item; no deal is opened. */
	FVillageQuestResult PriceAnswer(const FString& Npc, int32 Trust, const TArray<TPair<FString, int32>>& Items, bool bPays);
	TArray<FString> PricePaysPhrases;
	FVillageQuestResult Accept(const FString& Npc, const FPending& Pend);
	FString Note(const TCHAR* Key, std::initializer_list<TPair<const TCHAR*, FString>> Values) const;
	int32 PercentFor(int32 Trust) const;
	void Load();
	void Save() const;
	void LoadState();

	mutable TArray<FTaskDef> Tasks;     // the fixed jobs, then the ones made from shortages (spec J1)
	TMap<FString, double> Used;         // spec J1: "npc|item" -> used by its work, not yet taken from the stock (a fraction)
	TMap<FString, double> MadeAcc;      // spec NV3: "npc|item" -> production fraction accrued
	TMap<FString, double> MadeInputs;   // spec NV3: "npc|input" -> fractional input consumed by production
	TMap<FString, FTradeRules> Trade;
	TArray<TPair<int32, int32>> Multipliers; // (min trust, percent)
	int32 RefuseBelow = -49;
	int32 SellPercent = 50;
	TMap<FString, TArray<FString>> IntentWords, IntentPhrases;
	TMap<FString, FString> Notes;
	TMap<FString, FString> ActionLines;
	FString FactAccepted, FactCompleted, FactDelivered;
	int32 ImportanceAccepted = 6, ImportanceCompleted = 8, ImportanceDelivered = 5;
	TMap<FString, TMap<FString, int32>> Progress; // task id -> item -> brought so far (spec T14: a job may come in parts)

	TMap<FString, FString> Status;   // task id -> active | done
	TMap<FString, FPending> Pending; // npc -> open offer or quote

	UVillageInventorySubsystem* Inv() const;
};
