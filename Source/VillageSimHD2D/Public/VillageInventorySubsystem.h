#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageInventorySubsystem.generated.h"

/** What a player line says about handing items over (see ParseGift). */
struct FVillageGift
{
	TArray<TPair<FString, int32>> Items; // item id, quantity (empty: not a gift line, or no item named)
	bool bVerified = false;              // the giver really holds all of it
	int32 Value = 0;                     // total catalogue value
};

/**
 * Items and inventories of the player and every NPC, from data/items.json (shared with tools/village_world.py), saved to
 * Saved/Village/world_state.json. The game, not the model, decides what changes hands: a gift only counts if the player
 * really holds the items (spec S8).
 *
 *   console: village.Inv [owner]            list an inventory (default: player)
 *            village.Give <item> <qty> [owner]   cheat: add items
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageInventorySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** village.Reset: everyone back to the starting inventories of data/items.json; saved at once. */
	void ResetAll();
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	int32 Count(const FString& Owner, const FString& Item) const;
	void Add(const FString& Owner, const FString& Item, int32 Qty);
	/** Moves Qty of Item; false (and nothing changes) if Src holds fewer. */
	bool Transfer(const FString& Src, const FString& Dst, const FString& Item, int32 Qty);

	/** Reads a player line: a handover of named items (a promise, a request or a question is not one). */
	FVillageGift ParseGift(const FString& Line, const FString& Giver) const;

	/** A handover of exactly these items (the dialogue buttons; typed lines go through ParseGift). */
	FVillageGift MakeGift(const TArray<TPair<FString, int32>>& Items, const FString& Giver) const;

	/** Item ids the owner holds (at least one). */
	TArray<FString> ItemsOf(const FString& Owner) const;

	/** A handover line: a gift verb, and not a request or a promise. */
	bool IsGiftLine(const FString& Line) const;
	/** Every word of every item alias (the typo vocabulary of spec A7). */
	TArray<FString> AliasWords() const
	{
		TArray<FString> Out;
		for (const TPair<TArray<FString>, FString>& A : Aliases)
		{
			for (const FString& W : A.Key)
			{
				Out.AddUnique(W);
			}
		}
		return Out;
	}
	/** Every item named in the line with its quantity (default 1). */
	TArray<TPair<FString, int32>> MentionedItems(const FString& Line) const;
	/** Lower-case word tokens ([a-z0-9']+), the unit all the game's keyword rules work on. */
	static void Tokenize(const FString& Line, TArray<FString>& Out);
	/** First explicit number in an elliptical trade answer; articles a/an are not quantities here. */
	int32 ExplicitQuantity(const FString& Line, int32 Default) const;

	int32 ItemValue(const FString& Item) const;
	bool HasItem(const FString& Item) const { return Catalogue.Contains(Item); }
	/** Trust earned by a verified gift of this total value. */
	int32 GiftTrust(int32 TotalValue) const;
	int32 GiftFactImportance() const { return FactImportance; }

	FString ItemName(const FString& Item, int32 Qty) const;
	FString Describe(const TArray<TPair<FString, int32>>& Items) const;
	FString GiftNote(bool bVerified, const TArray<TPair<FString, int32>>& Items) const;
	FString GiftFact(const TArray<TPair<FString, int32>>& Items) const;

	/** "3 iron ore, 20 coins" for display. */
	FString Contents(const FString& Owner) const;

private:
	struct FItemDef
	{
		FString Name;
		int32 Value = 1;
	};

	void LoadCatalogue();
	void Load();
	void Save() const;
	TMap<FString, FItemDef> Catalogue;
	TArray<TPair<TArray<FString>, FString>> Aliases; // token sequence -> item id, longest first
	TMap<FString, int32> NumberWords;
	TArray<FString> GiftVerbs, GiftPhrases, RequestPhrases, PromiseWords, QuestionWords;
	FString NoteVerified, NoteUnverified, FactVerified;
	int32 FactImportance = 7;
	int32 ValueDivisor = 2;
	int32 MaxGiftTrust = 10;

	TMap<FString, TMap<FString, int32>> Inventories;
};
