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
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** Gift is the parsed player line; a verified gift has ALREADY been moved into the NPC's inventory. */
	FVillageQuestResult Handle(const FString& NpcId, const FString& Line, int32 Trust, const FVillageGift& Gift);

	FString Summary() const;
	/** "Bring iron ore (from blacksmith)" for the first active task, empty if none. */
	FString ActiveTaskLine() const;

	/** Prices, in coins (also used by the tests). */
	int32 SellPrice(const FString& Item, int32 Qty, int32 Trust) const;
	int32 BuyPrice(const FString& Item, int32 Qty) const;

private:
	struct FTaskDef
	{
		FString Id, Giver, Title, Offer;
		TArray<TPair<FString, int32>> Requires, Reward;
		int32 Trust = 0, MinTrust = 0;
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

	bool Has(const FString& Line, const TCHAR* Intent) const;
	const FTaskDef* TaskFor(const FString& Npc) const;
	const FTaskDef* ActiveTask(const FString& Npc) const;
	FVillageQuestResult AskWork(const FString& Npc, int32 Trust);
	FVillageQuestResult Quote(const FString& Npc, int32 Trust, bool bBuy, const TArray<TPair<FString, int32>>& Items);
	FVillageQuestResult Accept(const FString& Npc, const FPending& Pend);
	FString Note(const TCHAR* Key, std::initializer_list<TPair<const TCHAR*, FString>> Values) const;
	int32 PercentFor(int32 Trust) const;
	void Load();
	void Save() const;
	void LoadState();

	TArray<FTaskDef> Tasks;
	TMap<FString, FTradeRules> Trade;
	TArray<TPair<int32, int32>> Multipliers; // (min trust, percent)
	int32 RefuseBelow = -49;
	int32 SellPercent = 50;
	TMap<FString, TArray<FString>> IntentWords, IntentPhrases;
	TMap<FString, FString> Notes;
	FString FactAccepted, FactCompleted;
	int32 ImportanceAccepted = 6, ImportanceCompleted = 8;

	TMap<FString, FString> Status;   // task id -> active | done
	TMap<FString, FPending> Pending; // npc -> open offer or quote

	UVillageInventorySubsystem* Inv() const;
};
