#pragma once

#include "CoreMinimal.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "VillageLLMBackend.h"
#include "VillagePrompts.h"
#include "VillageCapabilities.h"
#include "VillageDialogueSubsystem.generated.h"

class UWorld;

class AVillageCharacter;
class FJsonObject;

struct FVillageGameAction
{
	FString Type;
	TSharedPtr<FJsonObject> Parameters;
};

/** What the game concluded about the player's line before the NPC answers (single judge reading + data table). */
struct FVillageTells
{
	FString Field = TEXT("none"); // none | name | origin | purpose
	FString Value;
	bool IsSet() const { return !Field.IsEmpty() && Field != TEXT("none") && !Value.TrimStartAndEnd().IsEmpty(); }
};

struct FVillageAppraisal
{
	FString Sentiment = TEXT("neutral");  // threatening | rude | neutral | kind | generous (generous only for verified gifts)
	bool bApologised = false;             // an apology that counted (spec S7)
	FString Notes;                        // extra "JUST NOW" text, e.g. a verified or fake handover of items
	FString Act = TEXT("smalltalk");      // T-052 closed list: greeting|farewell|question|request|answer|smalltalk|compliment|thanks|insult|threat|apology|gift_claim|promise|meta
	FString Addressee = TEXT("self");     // T-052: self | other | nobody
	FVillageTells Tells;                  // T-052: name / origin / purpose stated by player, or none
	FString About = TEXT("nothing");
	FString Judgement = TEXT("neither");
	FString Fact;                         // the memory summary this line left (empty if none), its importance and trust change (spec M10)
	int32 FactImportance = 0;
	int32 FactValence = 0;
	bool bEnds = false;                   // the box closes after this reply: the player said goodbye (spec C6) or the villager sets off with them (spec A5)
	VillageCapabilities::FResolved Asked; // what the player asked it to do, read by the judge (or the phrase lists) and resolved (spec A7)
	bool bAgreed = false;                 // it agreed to that this turn: a commitment (spec V12)
	FString QuestEvent;                   // what the trade and job rules did this turn (quoted, traded, offered...; spec V12)
};

/** A dialogue button instead of a typed line (give / ask_work / accept / decline / buy / sell). */
struct FVillagePlayerAction
{
	FString Kind;
	TArray<TPair<FString, int32>> Items; // for give, buy and sell
};

/** A parsed schemas/npc_action_schema.json reply. */
struct FVillageNPCResponse
{
	bool bOk = false;
	FString Dialogue;
	FString Emotion = TEXT("neutral");
	FString AudioBark;
	TArray<FVillageGameAction> Actions;
	FString Error;
	bool bEndsConversation = false; // spec C6, A5: show it as the last word, then close the box
};

/**
 * Owns the LLM backend and each NPC's working memory (last few exchanges). Backend choice:
 *   VILLAGE_LLM_BACKEND = ollama (default) | gemini
 *   VILLAGE_LLM_MODEL   = model name (default llama3.2:3b for ollama, gemini-2.5-flash for gemini)
 *   VILLAGE_OLLAMA_URL  = default http://127.0.0.1:11434
 *   GEMINI_API_KEY      = only for the gemini backend
 */
UCLASS()
class VILLAGESIMHD2D_API UVillageDialogueSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	/** Every villager in the world with its role (spec V13), for the role check. */
	static TArray<VillagePrompts::FPersonRole> PeopleOf(UWorld* World);
	/** village.Reset: forget every conversation's working history (the last exchanges sent to the model). */
	void ResetConversations()
	{
		History.Empty();
		ConversationVoices.Empty();
		ConversationHooks.Empty();
		RaisedHookKeys.Empty();
		RecentOpeners.Empty();
		RecentFarewells.Empty();
	}
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;

	/** The dialogue bridge (VILLAGE_DIALOGUE_BRIDGE, e.g. http://127.0.0.1:8765; tools/dialogue_server.py): set, the
	 *  conversation system in Python answers the player and decides what moves (VillageDialogueBridge.cpp). */
	bool IsBridged() const { return !BridgeUrl.IsEmpty(); }
	/** The buttons the bridge asked for after this villager's last answer (accept, decline, give). */
	TArray<FString> BridgeButtons(const FString& EntityID) const
	{
		const TArray<FString>* B = LastBridgeButtons.Find(EntityID);
		return B ? *B : TArray<FString>();
	}
	/** Tells the bridge something happened outside the talk: "bye" (the conversation ended), "meet". */
	void BridgeEvent(const FString& Type);

	/** Asks the NPC to answer PlayerLine. OnDone runs on the game thread, always (bOk=false carries a fallback line). */
	void RequestDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, TFunction<void(const FVillageNPCResponse&)> OnDone);

	/**
	 * The player pressed a button. The game applies exactly the rules a typed line would, but needs no judge call: it already
	 * knows what happened. The model then only phrases the NPC's reaction.
	 */
	void RequestAction(const AVillageCharacter* Npc, const FVillagePlayerAction& Action, TFunction<void(const FVillageNPCResponse&)> OnDone);
	/** The sentence shown for a button press. */
	FString ActionLine(const FVillagePlayerAction& Action) const;

	/** Forgets the working memory of one NPC. */
	void ClearHistory(const FString& EntityID)
	{
		History.Remove(EntityID);
		ConversationVoices.Remove(EntityID);
		ConversationHooks.Remove(EntityID);
	}

	/** T-050 (design §3, spec CV10): the brief of what is true right now for Npc, from prompts/brief.json and game state. */
	FString BuildBrief(const AVillageCharacter* Npc) const;

	static FVillageNPCResponse ParseResponse(const FString& Json);
	/** The first Max sentences of Text; cuts only at real sentence ends, never at an ellipsis (spec V1, V11). */
	static FString TrimToSentences(const FString& Text, int32 Max);

	/**
	 * Every LLM call goes through this queue, one request on the model at a time (a single local GPU serialises anyway).
	 * Lower Req.Priority runs first, so a player waiting for an answer is never stuck behind background chatter.
	 */
	void Submit(const FVillageLLMRequest& Req, FVillageLLMCallback Callback);

	/** Drops queued (not yet started) requests tagged with this NPC, e.g. when the player walks away from a conversation. */
	void CancelPending(const FString& Tag);

	/** Asks the model, at background priority, to phrase what Speaker tells Listener. OnLine gets "" if it fails or breaks character. */
	void RequestGossipLine(const AVillageCharacter* Speaker, const FString& ListenerName, const FString& Fact, TFunction<void(const FString&)> OnLine);

	/** One line a villager says unprompted about a situation the game decided (prompts/life.json remark), at background
	 *  priority. OnLine gets "" if it fails, breaks character or makes something up (spec V4, V8, V9). */
	void RequestRemark(const AVillageCharacter* Speaker, const FString& Situation, TFunction<void(const FString&)> OnLine);
	/** The villager spoke first (spec C2): its line opens the conversation's history, so its next reply follows on from it. */
	void SeedOpening(const FString& EntityId, const FString& Line);
	/** The villager ends the conversation itself (spec C3): its goodbye, told why, with everything a reply knows. */
	void RequestGoodbye(const AVillageCharacter* Npc, const FString& Why, TFunction<void(const FString&)> OnLine);
	/** Test hook (village.BgLoad): queue N cheap background requests. */
	void QueueBackgroundLoad(int32 Count);

	int32 QueuedCount() const { return Queue.Num() + (bBusy ? 1 : 0); }

private:
	/** Executes the model's game_actions against game state. Unimplemented ones are logged. */
	void ApplyActions(const AVillageCharacter* Npc, const FString& NpcId, const FVillageNPCResponse& R);
	/** The game's own rules for one player turn (gifts, table trust, apology, tasks, trade). Action is null for a typed line. */
	FVillageAppraisal ApplyRules(const FString& NpcId, const FString& PlayerLine, const VillagePrompts::FAppraisalOutcome& Reading, bool bJudged, const FVillagePlayerAction* Action,
		const VillageCapabilities::FResolved* Asked = nullptr);
	/** First pass: judges the player's treatment (applies trust and a fact), then calls Then with the sentiment. */
	void Appraise(const FString& NpcId, const FString& NpcName, const FString& PlayerLine, TFunction<void(const FVillageAppraisal&)> Then);
	void ContinueDialogue(const AVillageCharacter* Npc, const FString& PlayerLine, const FString& OwnWords, const FString& Notes,
		TFunction<void(const FVillageNPCResponse&)> OnDone);
	/** Second pass: the in-character reply, written knowing the sentiment and the updated trust. */
	/** After the judge: a request to do something together (spec A5) or a goodbye (spec C6) adds its note and may end the talk. */
	void AfterJudged(const AVillageCharacter* Npc, const FString& Id, const FString& PlayerLine, FVillageAppraisal& Read);
	void SendDialogue(TWeakObjectPtr<const AVillageCharacter> WeakNpc, const FString& Id, const FString& PlayerLine,
		const FVillageAppraisal& Appraisal, TFunction<void(const FVillageNPCResponse&)> OnDone);
	/** Builds deterministic claim-check context for SendDialogue, RequestRemark, RequestGossipLine and RequestGoodbye (T-053). */
	VillagePrompts::FClaimCheckInput BuildClaimCheckInput(const AVillageCharacter* Npc, const FString& PlayerLine = FString(), const FString& ExtraContext = FString()) const;
	FString BuildSystemPrompt(const AVillageCharacter* Npc, const FVillageAppraisal& Appraisal) const;
	/** Game-derived emotion label; the model's own is unreliable at 3B. */
	static FString EmotionFor(const FString& Sentiment, int32 Trust, const FString& ModelEmotion);

	struct FQueued
	{
		FVillageLLMRequest Req;
		FVillageLLMCallback Callback;
		uint64 Seq = 0;
		double EnqueuedAt = 0.0;
	};
	void Pump();
	TArray<FQueued> Queue;
	bool bBusy = false;
	/** The running request (spec Q2): a background one is interrupted when a player request arrives, then queued again. */
	TSharedPtr<FQueued> Active;
	bool bInterrupting = false;
	uint64 NextSeq = 0;

	TUniquePtr<IVillageLLMBackend> Backend;
	void BridgeSay(const AVillageCharacter* Npc, const FString& Line, const FString& Button, TFunction<void(const FVillageNPCResponse&)> OnDone);
	/** A Buy / Sell menu trade (or the Accept / Decline of its quote): the game's rules, a fixed line, no model. */
	void ScriptedTrade(const AVillageCharacter* Npc, const FVillagePlayerAction& Action, TFunction<void(const FVillageNPCResponse&)> OnDone);
	FString BridgeUrl;
	TMap<FString, TArray<FString>> LastBridgeButtons;
	FString SchemaJson;
	TMap<FString, TArray<FVillageChatMessage>> History;

	struct FConversationVoice
	{
		TArray<int32> SampleIndices;
		int32 PartingIndex = INDEX_NONE;
		FString CuriousKey;
	};
	struct FConversationHook
	{
		int32 ConversationId = 0;
		FString Key;
		FString Kind;
		FString Sentence;
		TArray<FString> Keywords;
		int32 PromptedReplies = 0;
		bool bRaised = false;
		bool bActiveForBrief = false;
	};
	mutable TMap<FString, FConversationVoice> ConversationVoices;
	mutable TMap<FString, FConversationHook> ConversationHooks;
	TMap<FString, TSet<FString>> RaisedHookKeys;
	TMap<FString, TArray<FString>> RecentOpeners;
	TMap<FString, TArray<FString>> RecentFarewells;
	void RecordVariety(const FString& EntityID, bool bOpener, bool bFarewell, const FString& Dialogue);
	const FConversationHook* EnsureConversationHook(const AVillageCharacter* Npc) const;
	void AdvanceHookForNewTurn(const FString& EntityID);
	void ObserveHookReply(const FString& EntityID, const FString& Dialogue);

	static constexpr int32 MaxHistoryMessages = 12; // 6 exchanges
	static constexpr int32 MaxRecentVariety = 5;
};
