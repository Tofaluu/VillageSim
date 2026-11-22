#pragma once

#include "CoreMinimal.h"

class UVillageInventorySubsystem;
class UVillageQuestSubsystem;
class UWorld;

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
		FString Person;    // target person: the villager (entity id) it is about (spec A6)
		TArray<TPair<FString, int32>> Items;
		bool IsLife() const { return Handler.StartsWith(TEXT("life.")); }
		bool IsQuests() const { return Handler.StartsWith(TEXT("quests.")); }
	};

	/** A villager of the game a request may name: entity id, display name, role words (data/life.json role_words). */
	struct FPerson
	{
		FString Id, Name;
		TArray<FString> Roles;
	};
	/** The game's villagers, except Except (the one being spoken to). */
	VILLAGESIMHD2D_API TArray<FPerson> People(UWorld* World, const FString& Except);

	/** What a handler is given and gives back (spec A6: a capability is added by its definition and its handler). */
	struct FHandlerArgs
	{
		UWorld* World = nullptr;
		FString NpcId, Line, About;
		FResolved Asked;
	};
	struct FHandlerResult
	{
		FString Note;           // for the reply prompt
		bool bAccepted = false; // a commitment was made (its promises are backed, spec V12)
		bool bSetsOff = false;  // the villager leaves with the player now: the box closes after the reply
	};
	using FHandler = TFunction<FHandlerResult(const FHandlerArgs&)>;
	/** Registers the handler of a system ("life", "gossip"): capabilities whose handler is "<system>.<kind>" go to it. */
	VILLAGESIMHD2D_API void RegisterHandler(const FString& System, FHandler Handler);
	/** Hands a resolved request to its system's handler; an empty result if none is registered (the trade rules run in ApplyRules). */
	VILLAGESIMHD2D_API FHandlerResult Dispatch(const FHandlerArgs& Args);

	/** Spec V12: what the reply prompt says the villager can do with or for the player. */
	VILLAGESIMHD2D_API FString AbilitiesLine();
	/** Spec V12: the promises in Text the game does not back (Backed: the capabilities committed now). Mirrors promise_mismatches. */
	VILLAGESIMHD2D_API TArray<FString> PromiseMismatches(const FString& Text, const TSet<FString>& Backed);
	/** The capability whose handler is Handler ("life.lead" -> "lead"), or "". */
	VILLAGESIMHD2D_API FString CapOf(const FString& Handler);

	/** Ids of the enabled capabilities, in file order. */
	VILLAGESIMHD2D_API TArray<FString> Enabled();
	/** The judge's menu: "lead (take the player to a place in the village); ..." with {name} filled in. */
	VILLAGESIMHD2D_API FString Menu(const FString& Name, const TSet<FString>& Excluded = {});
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
		const UVillageQuestSubsystem* Quests, const TArray<FPerson>& People = TArray<FPerson>());
}
