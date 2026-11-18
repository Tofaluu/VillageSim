#pragma once

#include "CoreMinimal.h"

class UVillageInventorySubsystem;
class UVillageQuestSubsystem;

/**
 * The capability contract, phase 1 (spec A7, A8; docs/NPC_CAPABILITIES.md): what a player can ask a villager to do, read by the
 * judge from a menu the game supplies (data/capabilities.json), resolved by the game against real places and items, and handed to
 * the handler that decides (the life rules for lead/eat_with/wait, UVillageQuestSubsystem for jobs and trade).
 * Mirrors tools/village_capabilities.py line for line; parity: console village.ResolveRequest (tools/test_in_engine.py A7).
 */
namespace VillageCapabilities
{
	struct FResolved
	{
		FString Cap, Handler, Kind, Place, Said, Source; // Source: "phrases" (life words), "trade" (the trade rules read it), "judge", or ""
		FString TradeLine; // Source "trade": the line with typos corrected, when only that form is read by the trade rules
		TArray<TPair<FString, int32>> Items;
		bool IsLife() const { return Handler.StartsWith(TEXT("life.")); }
		bool IsQuests() const { return Handler.StartsWith(TEXT("quests.")); }
	};

	/** Ids of the enabled capabilities, in file order. */
	VILLAGESIMHD2D_API TArray<FString> Enabled();
	/** The judge's menu: "lead (take the player to a place in the village); ..." with {name} filled in. */
	VILLAGESIMHD2D_API FString Menu(const FString& Name);
	/** Edits from A to B: insertions, deletions, changes, swaps of neighbouring letters (optimal string alignment). */
	VILLAGESIMHD2D_API int32 Edits(const FString& A, const FString& B);
	/** Word is a typo of Known: within 1 edit, or 2 when Known has typo.two_from letters or more (not when equal). */
	VILLAGESIMHD2D_API bool Near(const FString& Word, const FString& Known);
	/** The text as lower-case words, each unknown word of typo.min_len letters or more read as the nearest known place or item word. */
	VILLAGESIMHD2D_API FString Correct(const FString& Text, const UVillageInventorySubsystem* Inv);
	/** A note for the reply prompt (data/capabilities.json notes), e.g. no_item. */
	VILLAGESIMHD2D_API FString Note(const FString& Key);
	/** What the game does with the judge's reading (Request: an id or "none"; Target: the player's words) and the line. */
	VILLAGESIMHD2D_API FResolved Resolve(const FString& Request, const FString& Target, const FString& Line, bool bPending, const UVillageInventorySubsystem* Inv,
		const UVillageQuestSubsystem* Quests);
}
