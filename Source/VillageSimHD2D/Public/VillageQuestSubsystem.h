#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageInventorySubsystem.h"
#include "VillageQuests.h"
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
	FString Name;  // e.g. "loaf of bread"
	FString Label; // e.g. "loaf of bread - 2 coins each  (3 in stock)"
	int32 Max = 0; // most the player can pick
	bool bHasPrice = false;
	int32 Price = 0;
};

/**
 * Tasks (chores) and trade, from data/tasks.json, backed by the plain C++ core FVillageQuests (shared with the headless
 * runner, spec EC12). The GAME detects what the player wants from whole-word tokens (asking for work, accepting, declining,
 * buying, selling) and decides every outcome against inventory, trust and task state; the model only phrases it. Task state
 * is saved to Saved/Village/quests.json.
 *
 *   console: village.Quests            list task states
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageQuestSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** village.Reset: no chore taken or done, no open offer; saved at once. */
	void ResetAll();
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
	 *  item named with selling, buying or a price question (what Handle reads, without the pending-offer part). */
	bool ReadsIntent(const FString& Line) const;
	/** Spec V12: the villager has a job the player took and has not finished. */
	bool HasActiveTask(const FString& NpcId) const;
	/** Spec T17: when the game offered a job this turn (Event "offered"), [the note] if the reply names none of its items. */
	TArray<FString> OfferOmissions(const FString& Reply, const FString& NpcId, const FString& Event) const;

	/** Rows for Mode = give | buy | sell: what the player may pick. Empty if nothing can change hands. */
	TArray<FVillageItemRow> ListItems(const FString& NpcId, const FString& Mode, int32 Trust) const;

	FString Summary() const;
	/** "Bring iron ore (from blacksmith)" for the first active task, empty if none. */
	FString ActiveTaskLine() const;

	/** What the NPC really trades, at the game's prices and with its stock, for its prompt (spec T8, prompts/goods.json). */
	FString GoodsSection(const FString& Npc, int32 Trust) const;
	/** Spec T11: coin amounts said for an item in Reply that are not that item's game price (nor a total in Notes). */
	TArray<FString> PriceMismatches(const FString& Reply, const FString& Npc, int32 Trust, const FString& JustNowNotes, const TArray<FString>& Asked = TArray<FString>()) const;
	/** Spec T12: the job the NPC really has for the player (none, not yet offered, offered, under way), for its prompt. */
	FString WorkSection(const FString& Npc) const;
	/** T-050: one-line summary of an offered or active job between Npc and the player for the brief (empty if none). */
	FString BriefJobLine(const FString& Npc) const;
	/** Spec T12: sentences of Reply that offer the player a job the NPC does not have (or name items that job does not need). */
	TArray<FString> JobMismatches(const FString& Reply, const FString& Npc, const FString& JustNowNotes) const;
	int32 SellPrice(const FString& Item, int32 Qty, int32 Trust) const;
	int32 BuyPrice(const FString& Item, int32 Qty) const;

	/** Spec C6: is the player taking leave? Words in data/tasks.json intents.farewell. */
	bool IsFarewell(const FString& Line) const;
	/** data/tasks.json notes.farewell: the reply prompt's note when the player leaves. */
	FString FarewellNote() const;

private:
	void Save() const;
	void LoadState();
	static FVillageQuestResult ToResult(const FVillageQuests::FResult& In);
	static FVillageQuests::FGiftInput ToGift(const FVillageGift& In);
	UVillageInventorySubsystem* Inv() const;

	TUniquePtr<FVillageQuests> Core;
};
