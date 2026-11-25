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
	VILLAGESIMHD2D_API FString AppraisalPrompt(const FString& NpcName, const TSet<FString>& Excluded = {});
	/** The judge's schema; its request field may only name an enabled capability or none (spec A7, data/capabilities.json). */
	VILLAGESIMHD2D_API FString AppraisalSchema(const TSet<FString>& Excluded = {});

	/** T-052: single-reading appraisal outcome looked up from data/appraisal.json (act x addressee). */
	struct FAppraisalOutcome
	{
		FString Act = TEXT("smalltalk");
		FString Addressee = TEXT("self");
		FString TellsField = TEXT("none");
		FString TellsValue;
		FString Sentiment = TEXT("neutral");
		int32 TrustDelta = 0;
		bool bStore = false;
		int32 Importance = 0;
		FString Judgement = TEXT("neither");
		bool bApology = false;
	};
	VILLAGESIMHD2D_API FAppraisalOutcome ResolveAppraisal(const FString& NpcName, const FString& PlayerLine,
		const FString& RawAct, const FString& RawAddressee, const FString& RawTellsField, const FString& RawTellsValue);
	VILLAGESIMHD2D_API bool HasApologyWords(const FString& PlayerLine);
	VILLAGESIMHD2D_API int32 ApologyAmount();

	/** Legacy JudgeCounts kept only if needed; live code uses ResolveAppraisal. */
	VILLAGESIMHD2D_API void JudgeCounts(const FString& Act, FString& InOutSentiment, FString& InOutJudgement);
	/** How far a judged sentiment moves trust (the game decides this, never the model). */
	VILLAGESIMHD2D_API int32 SentimentDelta(const FString& Sentiment);
	/** Daily cap on trust earned by words alone (spec S9). */
	VILLAGESIMHD2D_API int32 WordTrustDailyCap();
	/**
	 * Apology bonus (spec S7): only while CurrentTrust < 0, and never more than brings trust back to 0.
	 * bOutApologised tells whether the line was an apology that counted.
	 */
	VILLAGESIMHD2D_API int32 ApologyBonus(const FString& PlayerLine, int32 CurrentTrust, bool& bOutApologised);

	/** "JUST NOW: ..." text telling the NPC how the player just behaved; empty for plain chat. */
	VILLAGESIMHD2D_API FString JustNow(const FString& Sentiment, bool bApologised);

	/** Output guard (prompts/guard.json): does a reply talk about AI / prompts / the game (outside a quote attributed to the player)? */
	VILLAGESIMHD2D_API bool LeaksCharacter(const FString& Dialogue, const FString& PlayerSaidContext = FString());
	/** Extra system-prompt text for the one retry after a leak. */
	VILLAGESIMHD2D_API FString GuardRetryNote();
	/** Spec V9: numbers in Reply (digits or number words from prompts/guard.json) that do not appear in Context (the prompt and the conversation). */
	VILLAGESIMHD2D_API TArray<int32> UngroundedNumbers(const FString& Reply, const FString& Context);
	/** Spec V8: names (capitalised mid-sentence words) in Reply that appear nowhere in Context. */
	VILLAGESIMHD2D_API TArray<FString> UngroundedNames(const FString& Reply, const FString& Context);
	/** Both, as text: what the reply made up. Empty = grounded. */
	VILLAGESIMHD2D_API TArray<FString> Ungrounded(const FString& Reply, const FString& Context);
	/** Reply without the sentences that carry ungrounded numbers (may be empty). */
	VILLAGESIMHD2D_API FString DropUngrounded(const FString& Reply, const FString& Context);
	/** The note for the one retry, listing the made-up numbers. */
	VILLAGESIMHD2D_API FString UngroundedNote(const TArray<FString>& Made);
	/** The sentences of a text (split after . ! ?). */
	VILLAGESIMHD2D_API TArray<FString> Sentences(const FString& Text);
	/** Spec T11: '<number> <currency word>' amounts in a sentence ('one' counts here, 'a' does not). */
	VILLAGESIMHD2D_API TArray<int32> PriceClaims(const FString& Sentence);
	/** Spec T12: the sentence asks the player to do a job (prompts/guard.json job_offer_patterns), not negated in its clause. */
	VILLAGESIMHD2D_API bool JobOffer(const FString& Sentence);
	/** In-character line shown if the retry leaked too. Seed picks one deterministically. */
	VILLAGESIMHD2D_API FString FallbackLine(int32 Seed);
	/** Spec V9: a neutral line for when a reply was nothing but made-up parts (prompts/guard.json unsure_lines). */
	VILLAGESIMHD2D_API FString UnsureLine(int32 Seed);

	/** Memory block pieces. */
	VILLAGESIMHD2D_API FString PeriodName(float Hour);
	VILLAGESIMHD2D_API FString Today(int32 Day, float Hour);
	VILLAGESIMHD2D_API FString NeverMet();
	/** prompts/memory_section.json neighbours: who else lives in the village (spec V8). */
	VILLAGESIMHD2D_API FString Neighbours(const FString& Names);
	/** When something happened, relative to now (spec M7): "just now, in this conversation" (bThisConversation), "earlier today", "yesterday", "3 days ago". */
	VILLAGESIMHD2D_API FString When(int32 FactDay, int32 Day, bool bThisConversation);
	VILLAGESIMHD2D_API FString MetBefore(const FString& LastWhen, int32 Trust, const FString& Disposition);
	VILLAGESIMHD2D_API FString RememberHeader();
	VILLAGESIMHD2D_API FString FactLine(const FString& When, const FString& Fact);

	/** Spec V13: a villager with its role (data/life.json villagers role, role_words). */
	struct FPersonRole
	{
		FString Name, Role;
		TArray<FString> RoleWords;
	};
	/** The role and role words of a villager from data/life.json (Name is filled by the caller, from the character). */
	VILLAGESIMHD2D_API FPersonRole PersonRole(const FString& EntityId, const FString& DisplayName);
	/** 'Garrick (the blacksmith)': how the prompt names a neighbour. Mirror of village_prompts.person_label. */
	VILLAGESIMHD2D_API FString PersonLabel(const FString& Name, const FString& Role);
	/** Spec V13: a known person set beside a role that is not theirs, or the speaker giving itself another's role, as the
	 *  fact-check reports it ('Garrick as the innkeeper (Garrick is the blacksmith)'). Mirror of village_prompts.role_mismatches. */
	VILLAGESIMHD2D_API TArray<FString> RoleMismatches(const FString& Text, const TArray<FPersonRole>& People, const FString& Speaker);
	/** Spec V14: places the text says the villager (or it and the player) is at right now that are not in Here. Forms: every
	 *  name of a place (lower case) -> the place, in file order (FVillageLife::PlaceForms). Mirror of village_prompts.wrong_places. */
	/** Spec G7: (teller, what was told) if Fact was stored as told by another villager (data/gossip.json heard_template), else ("", Fact). */
	VILLAGESIMHD2D_API TPair<FString, FString> HeardParts(const FString& Fact);
	/** Spec G7 (E74): a sentence saying the player told it something it only heard from another villager. Mirror of
	 *  village_prompts.told_by_mismatches. */
	VILLAGESIMHD2D_API TArray<FString> ToldByMismatches(const FString& Text, const TArray<FString>& Facts);
	/** Spec V15: [the note] if the reply calls the person it talks to 'the player' (prompts/guard.json player_words). */
	VILLAGESIMHD2D_API TArray<FString> PlayerMentions(const FString& Text);
	/** Spec K1: directions, journeys, creatures or land in a reply to a where-question that Known (the game's answer and the player's
	 *  line) does not contain (prompts/guard.json where_words). Mirrors village_prompts.where_mismatches. */
	VILLAGESIMHD2D_API TArray<FString> WhereMismatches(const FString& Text, const FString& Known);
	/** Spec V16: the note for the one extra try when every sentence of the retried reply made something up. */
	VILLAGESIMHD2D_API FString RescueNote();
	VILLAGESIMHD2D_API TArray<FString> WrongPlaces(const FString& Text, const TSet<FString>& Here, const TArray<TPair<FString, FString>>& Forms);
	/** Spec CV1: familiarity claims ('again', 'good to see you', 'welcome back'...) in a first meeting before the first conversation ends. */
	VILLAGESIMHD2D_API TArray<FString> FirstMeetingMismatches(const FString& Text);
	VILLAGESIMHD2D_API FString ScrubFirstMeeting(const FString& Text);
	/** T-054 (spec CV11, CV13, CV14): per-villager voice lines, manner, parting example, strange_talk and first-meeting curiosity from data/voices.json. */
	VILLAGESIMHD2D_API FString VoiceBlock(const FString& EntityId, bool bFirstConversation, bool bWantsQuestion, const TSet<FString>& KnownAcqFields, TArray<int32>& InOutSampleIndices, int32& InOutPartingIndex, FString& InOutCuriousKey);
	/** T-054 (spec CV11): villager's own unsure line from data/voices.json, falling back to prompts/guard.json if unconfigured. */
	VILLAGESIMHD2D_API FString UnsureLineFor(const FString& EntityId, int32 Seed);
	/** T-054 (spec CV14): empty if Reply neither shares its first sentence with Recent nor reuses any 4-word phrase from Recent; else returns the repeated phrase. */
	VILLAGESIMHD2D_API FString RepeatMismatch(const FString& Reply, const TArray<FString>& Recent);
	VILLAGESIMHD2D_API FString RepeatNote(const FString& Phrase);

	/** T-053: deterministic claim checks against acquaintance fields, T-051 records, jobs/stock, and the brief. */
	struct FClaimCheckInput
	{
		FString Brief;
		FString BriefMemoriesLower;
		FString SpeakerEntityId;
		FString SpeakerName;
		TArray<FPersonRole> People;
		TArray<FString> AbsentPeople;
		FString PlayerKnownName;
		bool bHasHeard = false;
		bool bHasGossipForOtherWork = false;
		bool bAskedFirstMeet = false;
		TArray<FString> CurrentConvPlayerLines;
		FString AllPlayerSaidText;
		TArray<TPair<FString, FString>> ItemAliases; // lowercase alias -> item id, longest first
		TSet<FString> BriefOutOfStockItems;
		TMap<FString, TSet<int32>> BriefItemNumbers;
	};
	VILLAGESIMHD2D_API TArray<FString> ClaimMismatches(const FClaimCheckInput& In, const FString& Text);
	VILLAGESIMHD2D_API void PopulateBriefItemStats(const FString& Brief, const TArray<TPair<FString, FString>>& ItemAliases,
		TSet<FString>& OutOfStockItems, TMap<FString, TSet<int32>>& OutItemNumbers);
}
