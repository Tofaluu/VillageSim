#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageMemorySubsystem.generated.h"

/** One remembered record (design docs/CONVERSATION.md §1, ticket T-051; legacy saves load with Kind="legacy"). */
struct FVillageMemoryFact
{
	int32 Day = 1;
	float Hour = -1.0f;            // when it was stored (-1 = unknown, from an older save)
	int32 ConversationId = 0;      // id of the conversation that produced it (0 if outside a conversation/legacy)
	FString Kind = TEXT("legacy"); // said | did | saw | heard | legacy
	FString Who;                   // "player" or <villager id>
	FString RecordTo;              // recipient ("elder", "blacksmith", "player", ...) for JSON "to"
	FString Quote;                 // verbatim player words (at most 120 chars) for kind="said" / "heard"
	FString Event;                 // game event text (from prompts/records.json events) for kind="did" / "saw" / "heard"
	FString Fact;                  // legacy text, or human-readable summary for logs, dedup and fallback
	int32 Importance = 5;          // 1..10
	int32 Valence = 0;             // how good/bad the event was for the NPC's view of the player (the trust change it caused)
	int32 Hops = 0;                // 0 = seen first-hand, n = heard through n gossips
	FString Source;                // who told the NPC (empty = first-hand)
	FString Origin;                // the original first-hand wording, used to avoid telling someone what they already know
	FString About;                 // what it is about (the judge's 'about'; empty = nothing in particular), for choosing what to tell (spec G6)
	FString To;                    // spec A6: a message it promised the player to pass on to this villager, not yet passed on (empty = none)
	FString Message;               // spec A6: the player's words to pass on
};

/** How one entity feels about another (schemas/npc_memory_schema.json: relationships). */
struct FVillageRelationship
{
	int32 Trust = 0; // -100..100
	int32 LastInteractionDay = 0;
	int32 WordGainDay = 0;   // day the counter below belongs to
	int32 WordGainToday = 0; // trust earned by words alone today (capped, see AddWordTrust)
};

/** One known field about a person (T-050, design §2): unknown (Value empty), told(Day) (Source empty), or heard(Source, Day). */
struct FVillageAcquaintanceField
{
	FString Value;
	FString Source; // empty = told by the person themselves; non-empty = heard from <villager id>
	int32 Day = 0;
	float Hour = -1.0f;

	bool IsKnown() const { return !Value.IsEmpty(); }
	bool IsTold() const { return !Value.IsEmpty() && Source.IsEmpty(); }
	bool IsHeard() const { return !Value.IsEmpty() && !Source.IsEmpty(); }
};

/** What a villager knows about a person as structured fields (T-050, design §2). met changes only when a conversation ends. */
struct FVillageAcquaintance
{
	int32 FirstMetDay = 0;   // 0 = never completed a conversation
	int32 LastMetDay = 0;
	int32 Conversations = 0; // completed conversations before the current one
	FVillageAcquaintanceField Name;
	FVillageAcquaintanceField Origin;
	FVillageAcquaintanceField Purpose;
};

struct FVillageNPCRecord
{
	TArray<FVillageMemoryFact> Facts;
	TMap<FString, FVillageRelationship> Relationships;
	TMap<FString, FVillageAcquaintance> Acquaintances;
	double LastSpoke = -1.0; // day*24+hour of the last conversation with the player (or the last time it spoke to them first)
};

/**
 * Persistent NPC memory: at most MaxFacts prioritised facts per NPC plus relationship metrics, saved as readable JSON in
 * Saved/Village/npc_memory.json after every change (delete the file to reset the village's memory).
 * Later this folds into a proper save-slot system.
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageMemorySubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	static constexpr int32 MaxFacts = 20;

	int32 GetDay() const { return CurrentDay; }
	float GetHour() const { return Hour; }
	/** Called by UVillageClockSubsystem. Cheap (no disk write); Flush() persists it. */
	void SetTime(int32 Day, float InHour);
	/** Stage the memory and write every staged file now, as one set (VillageSave). */
	void Flush() const;
	/** village.Reset: forget everything (facts, relationships) and go back to day 1, 08:00; saved at once. */
	void ResetAll() { Records.Empty(); ConversationStart.Empty(); LastConversationLine.Empty(); PendingConversationEnd.Empty(); ActiveConversationId.Empty(); NextConversationId.Empty(); CurrentDay = 1; Hour = 8.0f; Flush(); }

	/** Current active conversation id with NpcId (0 if none). */
	int32 CurrentConversationId(const FString& NpcId) const { return ActiveConversationId.FindRef(NpcId); }
	/** T-051: clips PlayerLine verbatim to <= MaxLen chars, keeping the first sentence plus the sentence matching Hint when it fits. */
	static FString ClipQuote(const FString& Line, const FString& Hint = FString(), int32 MaxLen = 120);
	/** T-051: renders an event template from prompts/records.json events.<EventKey>. */
	static FString RecordEventText(const FString& EventKey, const TMap<FString, FString>& Args);
	/** Adds a structured record (merging duplicates and evicting beyond MaxFacts). */
	void AddRecord(const FString& NpcId, const FString& Kind, const FString& Who, const FString& RecordTo, const FString& Quote, const FString& Event,
		const FString& Summary, int32 Importance, int32 Valence = 0, int32 Hops = 0, const FString& Source = FString(), const FString& Origin = FString(), const FString& About = FString());
	/** Renders one record using prompts/records.json (or plain clause when bWithWhenAndBullet is false). */
	FString RenderRecord(const FString& NpcId, const FVillageMemoryFact& F, bool bWithWhenAndBullet = true) const;
	/** Display name for EntityId (player's known name / "the traveller", or villager display name). */
	FString DisplayNameForRecord(const FString& NpcId, const FString& EntityId) const;

	/** A conversation with this NPC starts / ends: what is stored in between is "just now, in this conversation" (spec M7). */
	void BeginConversation(const FString& NpcId);
	void EndConversation(const FString& NpcId);
	bool IsInConversation(const FString& NpcId) const { return ConversationStart.Contains(NpcId); }
	/** Marks that NpcId's conversation just ended with a farewell reply (finalized on box close, next line, or time advance). */
	void MarkConversationEnding(const FString& NpcId) { PendingConversationEnd.Add(NpcId); }
	/** Notes a line spoken in a conversation with NpcId (starts or continues the conversation after checking 2-hour timeout). */
	void NoteConversationLine(const FString& NpcId, const FString& PlayerLine);
	/** T-052: records one acquaintance field (name, origin, or purpose) read by the single appraisal call. */
	bool RecordTells(const FString& NpcId, const FString& Field, const FString& Value, const FString& TargetId = TEXT("player"));
	/** Closes any open conversation that has had no line for 2 in-game hours (T-050). */
	void CheckConversationTimeouts();
	/** Structured acquaintance of NpcId with TargetId ("player" by default). */
	FVillageAcquaintance GetAcquaintance(const FString& NpcId, const FString& TargetId = TEXT("player")) const;
	/** Relative time string ("just now, in this conversation", "earlier today", "yesterday", ...) for an acquaintance field. */
	FString FieldWhen(const FString& NpcId, const FVillageAcquaintanceField& Field) const;
	/** Gossip carries acquaintance fields (T-050): known name/origin/purpose on TellerId can be passed to ListenerId as heard(TellerId, CurrentDay). */
	bool ShareAcquaintance(const FString& TellerId, const FString& ListenerId, const FString& TargetId = TEXT("player"));
	/** The villager and the player spoke: what it remembers from before is no longer news to raise with them (spec C1). */
	void MarkSpokeWithPlayer(const FString& NpcId);
	/** The most important memory about the player, of at least MinImportance, newer than the last time they spoke (spec C1, C5). */
	bool NewsForPlayer(const FString& NpcId, int32 MinImportance, FString& OutFact, int32& OutImportance) const;

	/** Adds a fact, merging duplicates and evicting the least important/oldest beyond MaxFacts. */
	void AddFact(const FString& NpcId, const FString& Fact, int32 Importance, int32 Valence = 0, int32 Hops = 0, const FString& Source = FString(), const FString& Origin = FString(), const FString& About = FString());

	/** Spec A6: the villager promised the player to pass Message on to To: kept as a memory (Fact says so) until it is passed on. */
	void AddPromise(const FString& NpcId, const FString& Fact, const FString& To, const FString& Message, const FString& About);
	/** Spec A6: the messages NpcId still has to pass on to To (all recipients when To is empty): (index into its facts, message). */
	TArray<TPair<int32, FString>> PendingMessages(const FString& NpcId, const FString& To = FString()) const;
	/** Spec A6: the promise at Index was kept: its memory now says so (Done) and it is no longer pending. */
	void MarkPassedOn(const FString& NpcId, int32 Index, const FString& Done);

	/** Changes Subject's trust in Target by Delta (clamped) and stamps the interaction day. */
	void AddTrust(const FString& NpcId, const FString& TargetId, int32 Delta);

	/**
	 * Trust change caused by WORDS alone. Gains are capped at DailyCap per day (so flattery cannot buy friendship); losses are
	 * never capped. Returns the change actually applied.
	 */
	int32 AddWordTrust(const FString& NpcId, const FString& TargetId, int32 Delta, int32 DailyCap);

	FVillageRelationship GetRelationship(const FString& NpcId, const FString& TargetId) const;
	const TArray<FVillageMemoryFact>* GetFacts(const FString& NpcId) const;
	/** Does this NPC already know (first-hand or by gossip) the event with this original wording? */
	bool KnowsEvent(const FString& NpcId, const FString& OriginalFact) const;
	/** One line per fact and the trust, for logs and tests. */
	FString DescribeNpc(const FString& NpcId) const;

	static FString DispositionFor(int32 Trust);

	/** Prompt text: relationship to the player and the NPC's memories, most important first. */
	FString BuildPromptSection(const FString& NpcId, const FString& TargetId) const;
	/** Prompt text: only the THINGS YOU REMEMBER section (without TODAY IS DAY / NeverMet / MetBefore, which the brief covers). */
	FString BuildFactsOnlySection(const FString& NpcId) const;

private:
	void Load();
	void Save() const;

	int32 EnsureConversationId(const FString& NpcId);

	TMap<FString, FVillageNPCRecord> Records;
	static double TimeKey(int32 Day, float H) { return Day * 24.0 + H; }
	TMap<FString, double> ConversationStart;    // npc -> day*24+hour when the open conversation began
	TMap<FString, double> LastConversationLine; // npc -> day*24+hour of the last line in the open conversation
	TSet<FString> PendingConversationEnd;       // npcs whose farewell reply was just sent
	TMap<FString, int32> ActiveConversationId;  // npc -> active conversation id
	TMap<FString, int32> NextConversationId;    // npc -> next id to assign
	int32 CurrentDay = 1;
	float Hour = 8.0f; // 0..24, set by the clock
};
