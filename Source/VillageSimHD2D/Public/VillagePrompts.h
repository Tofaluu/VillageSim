#pragma once

#include "CoreMinimal.h"

/**
 * Prompt text and tuning loaded from <Project>/prompts/ (npc_rules.txt, appraisal.json, memory_section.json). The same
 * files are read by tools/village_prompts.py, so the offline eval/sim harness and the game cannot drift apart.
 * Loaded once on first use; a missing file is logged as an error and leaves that text empty.
 */
namespace VillagePrompts
{
	/** Forces the files to load now and logs what was found. False if rules, appraisal or memory templates are missing. */
	VILLAGESIMHD2D_API bool Validate();

	/** The RULES block of an NPC system prompt. */
	VILLAGESIMHD2D_API FString Rules(const FString& NpcName);

	/** System prompt of the appraisal (judge) call and the JSON schema for its reply. */
	VILLAGESIMHD2D_API FString AppraisalPrompt(const FString& NpcName);
	VILLAGESIMHD2D_API const FString& AppraisalSchema();

	/**
	 * Total trust change for one player line (the game decides this, never the model): the judged sentiment's delta plus an
	 * apology bonus. An apology only counts while CurrentTrust < 0 and can lift trust at most back to 0 (spec S7).
	 * bOutApologised tells whether the bonus applied.
	 */
	VILLAGESIMHD2D_API int32 TrustChange(const FString& Sentiment, const FString& PlayerLine, int32 CurrentTrust, bool& bOutApologised);

	/** "JUST NOW: ..." text telling the NPC how the player just behaved; empty for plain chat. */
	VILLAGESIMHD2D_API FString JustNow(const FString& Sentiment, bool bApologised);

	/** Output guard (prompts/guard.json): does a reply talk about AI / prompts / the game? */
	VILLAGESIMHD2D_API bool LeaksCharacter(const FString& Dialogue);
	/** Extra system-prompt text for the one retry after a leak. */
	VILLAGESIMHD2D_API FString GuardRetryNote();
	/** In-character line shown if the retry leaked too. Seed picks one deterministically. */
	VILLAGESIMHD2D_API FString FallbackLine(int32 Seed);

	/** Memory block pieces. */
	VILLAGESIMHD2D_API FString PeriodName(float Hour);
	VILLAGESIMHD2D_API FString Today(int32 Day, float Hour);
	VILLAGESIMHD2D_API FString NeverMet();
	VILLAGESIMHD2D_API FString MetBefore(int32 LastDay, int32 Trust, const FString& Disposition);
	VILLAGESIMHD2D_API FString RememberHeader();
	VILLAGESIMHD2D_API FString FactLine(int32 Day, const FString& Fact);
}
