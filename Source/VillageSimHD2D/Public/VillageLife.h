#pragma once

#include "CoreMinimal.h"

/**
 * Living world, stage L1 (ROADMAP 8b, spec L1-L8, LG1-LG5): the rules of tools/village_life.py, ported line for line.
 * Villagers have needs that run down, emotions that fade, a relationship with everyone they meet, and general activities
 * scored by utility. Anything that happens is an event with general features (desirability, threat, who caused it);
 * nothing here knows a specific situation. Data: data/life.json (shared with the Python mirror).
 *
 * Plain C++ (no UObject): the same core runs headless (village.LifeSim, the parity test LG1, skipped time) and live in
 * the game (UVillageLifeSubsystem), where positions come from the actors and movement is done by the navmesh.
 */
class VILLAGESIMHD2D_API FVillageLife
{
public:
	struct FRel
	{
		double Affection = 0.0, Familiarity = 0.0, Fear = 0.0;
	};

	/** Stage D1 (spec TH1-TH3): what a villager believes about the player, and what it means to do tomorrow. */
	struct FBelief
	{
		double Strength = 0.0;
		FString Evidence; // the memory it rests on, in words
		int32 Day = 0;    // the night it was last supported
	};
	struct FIntention
	{
		FString Verb, Target, Reason;
		int64 Until = 0;
	};
	/** A night's reflection as proposed (by the model, or a script): the game decides what of it counts (ApplyReflection). */
	struct FProposedBelief
	{
		FString Claim;
		double Strength = 0.0;
		int32 Evidence = 0; // memory number, from 1
	};
	struct FReflection
	{
		TArray<FProposedBelief> Beliefs;
		FString Verb, Target, Reason;
	};

	/** Spec A5: what a villager promised to do with the player (lead them somewhere, eat with them, wait for them). */
	struct FTogether
	{
		FString Kind, Place, State; // State: "go" (on the way), "there" (staying, eating or waiting)
		double Pos[2] = {0.0, 0.0}; // where it is going (or waiting)
		int64 Since = 0, Lost = -1, Until = 0;
		bool bAway = false, bWaited = false;
	};
	/** Spec V14: the last shared activity with the player, once ended. */
	struct FTogetherLast
	{
		FString Kind, Place, Why;
		bool bDone = false, bHas = false;
		int64 Minute = 0;
	};
	/** Spec V14 (E72): the game's truth about a villager's present, for the reply prompt (tools/village_life.py Sim.now). */
	struct FNow
	{
		FString Here, Near, Heading, Doing, Other;
		bool bTogether = false, bWaiting = false, bEating = false;
		FString TKind, TPlace, TState;
		bool bLast = false, bLastDone = false;
		FString LastKind, LastPlace, LastWhy;
	};
	/** Spec G6: does a teller want to pass a fact about the player on, and why. */
	struct FShare
	{
		double Score = 0.0;
		bool bShare = false;
		FString Why;
	};
	/** Spec PO2: does a villager, arrived for an activity, want to sit, and the term that decided. */
	struct FSit
	{
		double Score = 0.0;
		bool bSit = false;
		FString Why;
	};
	/** Spec NV8: a reported stock shortage the villager may walk to a supplier to buy in person. */
	struct FShortage
	{
		FString Item, Supplier;
		double Severity = 0.0;
	};
	/** Spec A5: the game's answer to a request (Kind empty: the line asked for nothing it knows). */
	struct FRequestResult
	{
		FString Kind, Place, Why, Unknown;
		bool bAccepted = false;
	};

	struct FVillager
	{
		FString Name, Home, Work;
		TMap<FString, double> Traits;
		TArray<FString> Interests;
		double Wake = 6.0, Bed = 22.0;
		bool bHasWork = false;
		double WorkFrom = 0.0, WorkTo = 0.0;

		double Pos[2] = {0.0, 0.0};
		double Needs[3] = {0.0, 0.0, 0.0}; // energy, satiety, social
		static constexpr int32 NumEmo = 8;
		double Emo[NumEmo] = {}; // joy, sadness, anger, fear, pride, gratitude, worry, hurt (tools/village_life.py EMOTIONS)
		FString EmoSource[NumEmo]; // who or what last caused it
		FString EmoCause[NumEmo];  // what it was about, in words, when a line caused it (spec F3)
		FString EmoAbout[NumEmo];  // the structured topic of the last appraisal (GB1, GB3)
		TMap<FString, double> Values; // how much it cares about each thing a line can be about (spec F2)
		TArray<FString> Guards;       // what a question or news about unsettles it
		TArray<TPair<FString, FRel>> Rel; // insertion order matters (ties), as in the Python dict
		FString Activity = TEXT("sleep"), Reason = TEXT("night"), Place, TargetAgent;
		int64 BusyUntil = 0;
		bool bAsleep = true, bForceDecide = false, bEating = false, bIndoors = true;
		double WakeToday = 6.0, BedToday = 22.0, DayMood = 0.0, DayBase = 0.0, SleepAdj = 0.0, Mood = 0.0;
		FString DayCause, MoodLabel = TEXT("content"), MoodCause;
		double Topic = 0.0;      // something to tell the player (0..1), set by the game from memory (spec C1)
		FString TopicText;
		int64 ApproachUntil = 0; // no approaching the player again before this minute
		TArray<TPair<FString, FShortage>> Shortages; // spec NV8: item -> reported shortage (insertion order)
		FString FetchItem;        // item being fetched when Activity == "fetch"
		bool bFetchTrading = false; // arrived at supplier and spending trade_minutes before handover
		TArray<TPair<FString, FBelief>> Beliefs; // claim about the player -> belief, in insertion order (as the Python dict)
		bool bHasIntention = false;
		FIntention Intention;
		TMap<FString, FString> Readings; // game only: memory text -> the word it showed (each memory is read once, spec TH1)
		bool bHasTogether = false;        // spec A5: a promise to the player, being kept
		FTogether Together;
		FTogetherLast TogetherLast;       // spec V14
		bool bWaiting = false;            // leading the player, it stands still until they catch up (the game keeps it in place)
		FString TalkingWith;              // spec C7: who it is in a conversation with (set by the game; empty = nobody)
		const FBelief* FindBelief(const FString& Claim) const;

		FRel& R(const FString& Other);
		const FRel* FindRel(const FString& Other) const;
		double Trait(const TCHAR* K) const { const double* Val = Traits.Find(K); return Val ? *Val : 0.0; }
		double Trait(const FString& K) const { const double* Val = Traits.Find(K); return Val ? *Val : 0.0; }
	};

	struct FLogEntry
	{
		int64 Minute = 0;
		FString Who, Kind;
		TArray<TPair<FString, FString>> Fields; // already formatted, in emit order
	};

	/** Names = villagers to simulate (empty = all in data/life.json). Days start at 04:00 of StartDay. */
	FVillageLife(int32 InSeed, const TArray<FString>& Names = TArray<FString>(), int32 FirstDay = 1);

	static bool DataLoaded();
	/** Every villager in data/life.json, in file order; bInGameOnly drops those marked "in_game": false. */
	static TArray<FString> AllVillagers(bool bInGameOnly);
	static FString VillagerName(const FString& Id);
	static bool PlacePos(const FString& Place, double& X, double& Y);
	static double MoodSpeed(const FString& Mood);
	/** Spec A5: does the line ask the villager to do something with the player? Kind, the place named (or ''), and the word said
	 *  where a place was expected but none is known ('the mill'). Mirrors recognise_request. */
	static bool RecogniseRequest(const FString& Line, FString& OutKind, FString& OutPlace, FString& OutSaid);
	/** Spec A7: the first known place named in Text, scanning from the left, longest name first at each word (bFood: only a place
	 *  with food), or "". Mirrors tools/village_capabilities.py _place_in. */
	static FString PlaceIn(const FString& Text, bool bFood);
	/** Every word of every place name (the typo vocabulary of spec A7). */
	static TArray<FString> PlaceWords();
	/** The words skipped before a place name ("the", "old"; data/life.json together.skip_words). */
	static TArray<FString> SkipWords();
	/** How a villager is told a place: its first name in data/life.json ('the tavern'); the id if it has none. */
	static FString PlaceDisplay(const FString& Place);
	/** Spec V14: where the villager is, what it is doing, and where a shared activity with the player stands. */
	FNow Now(const FString& Name) const;
	/** Spec G6: whether Teller wants to tell Listener a fact about the player (data/gossip.json share; tools/village_life.py share_choice). */
	FShare ShareChoice(const FString& Teller, const FString& Listener, int32 Importance, int32 Valence, const FString& About, int32 Hops, bool bAsked = false) const;
	/** Spec PO2: whether Name, arrived for Activity, wants to sit (data/life.json poses; tools/village_life.py sit_score). */
	FSit SitScore(const FString& Name, const FString& Activity) const;
	/** The facts of Now as a log entry (parity, scenario=together). */
	void EmitNow(const FString& Name);
	/** Spec V14: every named place a villager at Pos may truly say it is at (within now.claim_ok_cm). */
	static TSet<FString> PlacesHere(const double Pos[2]);
	/** Every name of every place (lower case) -> the place, in file order (for the place-claim guard). */
	static TArray<TPair<FString, FString>> PlaceForms();
	/** Every place that has a name, as PlaceDisplay gives it (for a villager told what places it knows). */
	static TArray<FString> NamedPlaces();
	/** data/life.json together.activities.<Kind>.<Key> as text ('what', 'target'), empty if absent. */
	static FString TogetherText(const FString& Kind, const TCHAR* Key);
	/** data/life.json judge_to_event: the appraisal label of a player line as general event features. */
	static bool JudgeToEvent(const FString& Sentiment, double& Desirability, double& Threat);
	static const TCHAR* EmotionName(int32 Index);

	// time
	int64 Minute = 0;
	int32 Day() const { return static_cast<int32>(Minute / 1440 + 1); }
	double Hour() const { return static_cast<double>(Minute % 1440) / 60.0; }

	// state
	int32 Seed = 1;
	TArray<FString> Order;       // villagers in insertion order
	TArray<FString> SortedOrder; // villagers sorted case-sensitively (cached once at load)
	TMap<FString, FVillager> V;
	TArray<TPair<FString, TArray<double>>> Sources; // non-villagers that can be near ("player", "wolf"), insertion order
	TArray<FLogEntry> Log;
	TMap<FString, int64> PairCooldown;

	/** Live mode (in the game): the core does not move anyone (the navmesh does), counts "arrived" within ArriveCm of the
	 *  goal, and leaves villager-to-villager meetings to the talk system (spec N1-N4). */
	bool bLive = false;
	double ArriveCm = 25.0;

	double Rnd(const TArray<FString>& Keys) const;
	void Emit(const FString& Who, const FString& Kind, const TArray<TPair<FString, FString>>& Fields);
	const double* PosOf(const FString& Name) const;
	void SetSource(const FString& Name, const double* XY);
	/** Spec C7: the game says who a villager is in a conversation with (empty when it ends). = Sim.set_talking */
	void SetTalking(const FString& Name, const FString& Other) { if (FVillager* P = V.Find(Name)) { P->TalkingWith = Other; } }

	void Event(const FString& Source, const FString& Target, double Desirability, double Threat, const FString& What, const FString& About = FString());
	/** Spec F2/F3: a line said to Target, as the judge read it (sentiment, act, about, judgement): the general event, then
	 *  data/life.json appraisal_rules by how much the villager cares. Mirrors Sim.line_event. */
	/** Returns how much the line moved the villager: the sum of the feelings it raised (spec M10). */
	double LineEvent(const FString& Source, const FString& Target, const FString& Sentiment, const FString& Act, const FString& About, const FString& Judgement,
		double MessengerShare = 0.0);
	/** The life rules' pull to visit or directly confront another villager, for the send-or-go choice. */
	double SocialPull(const FVillager& Sender, const FVillager& Receiver) const;
	/** Spec M10 (E71): never less than the judge said, at least importance_per_stir x how much the line moved the villager, at most 10. */
	static int32 MemoryImportance(int32 Judged, double Moved);
	/** Spec TH2: what of a night's reflection counts. A belief needs a known word and a real memory number, and moves at most
	 *  max_move of the way to the proposed strength; an intention needs a known verb that fits the beliefs and, to warn, another
	 *  villager (Names: id -> display name, for targets given by name). At = the minute the villager fell asleep (-1: now).
	 *  Mirrors Sim.apply_reflection. */
	void ApplyReflection(const FString& Name, const FReflection& R, const TArray<FString>& Memories, const TMap<FString, FString>& Names, int64 At = -1);
	/** Spec TH1, TH8: beliefs from per-memory readings (Readings[i] = the word memory i+1 showed, or empty). MemDays[i] = the day
	 *  memory i was formed (empty: all count fully); Night = the night of the reflection. Older memories count for less, and
	 *  readings on the other side weigh against a word. Mirrors reflection_proposal. */
	static TArray<FProposedBelief> ProposeFromReadings(const TArray<FString>& Readings, int32 NumMemories, const TArray<int32>& MemDays = TArray<int32>(), int32 Night = -1);
	/** The intention for today, if any (null once it has run out). */
	const FIntention* CurIntention(const FVillager& Vil) const;
	/** Spec C8: is Agent (a villager or "player") in a conversation with someone other than Me? Mirrors Sim.talking_with_other. */
	bool TalkingWithOther(const FString& Agent, const FString& Me) const;
	/** What a villager walking up to the player will bring up (spec C1, C5; its line is prepared from it, spec RS1).
	 *  Mirrors Sim.approach_topic. */
	FString ApproachTopic(const FVillager& Vil) const;
	/** The game tells a villager it has something to say to the player (spec C1); 0 clears it. */
	void SetTopic(const FString& Name, double Weight, const FString& Text);
	/** Spec NV8: the game tells a villager it is short of an item sold by Supplier (severity 0..1; <= 0 clears it). */
	void SetShortage(const FString& Name, const FString& Item, double Severity, const FString& Supplier);
	/** Spec NV8: true while the life rules would choose (or are already carrying out) fetch for this shortage. */
	bool FetchWins(const FString& Name, const FString& Item, const FString& Supplier) const;
	/** Spec C3: would this villager, talking with the player after Turns player lines, leave now, and why. */
	bool WantsToLeave(const FVillager& Vil, int32 Turns, FString& OutWhy) const;
	/** Testing aid: "stay 0.92 vs eat 0.40 (mealtime)", the numbers WantsToLeave compares. */
	FString DescribeStay(const FVillager& Vil, int32 Turns) const;
	/** Spec A5: the player asks Name to do something with them; the game decides, and an agreement is a promise at once.
	 *  Mirrors Sim.request. */
	FRequestResult Request(const FString& Name, const FString& Line);
	/** Spec A5/A7: as Request, when the game already knows what is asked (the judge's reading, resolved by VillageCapabilities).
	 *  Kind empty asks nothing. Mirrors Sim.request_known. */
	FRequestResult RequestKnown(const FString& Name, const FString& Kind, const FString& Place, const FString& Said);
	/** A conversation with the player just started: wake the villager if asleep, using the life system's wake state, and hold them awake during the talk. */
	void WakeForTalk(const FString& Name, int64 HoldMinutes = 15);
	/** A conversation with the player just ended: no walking up to them again before the approach cooldown (spec C1, C6).
	 *  Mirrors Sim.spoke_with_player. */
	void SpokeWithPlayer(const FString& Name);
	/** A conversation between two villagers happened elsewhere (the talk system): company and a lift, as in Talk(). */
	void OnTalked(const FString& A, const FString& B, double Outcome);

	FString Weather(int32 ForDay = -1) const;
	void Step();
	void Run(int64 Minutes);

	/** "minute who kind k=v ..." per entry, the same text tools/village_life.py canonical() prints (spec LG1). */
	FString CanonicalLog() const;

	/** Everything that changes as the lives go on (not the log), with every number stored exactly (spec LG7). */
	FString SaveState() const;
	/** Restores SaveState() output into a sim built with the same villagers and seed; false (and unchanged) if it does not fit. */
	bool LoadState(const FString& Json);

private:
	friend class FLifeApi;

	void StartDay(FVillager& Vil);
	void Wake(FVillager& Vil);
	void OnWake(FVillager& Vil);
	void Appraise(FVillager& Vil, const FString& Source, double Desirability, double Threat, const FString& Cause, const FString& About = FString());
	void Feel(FVillager& Vil, int32 Emo, double Amount, const FString& Source, const FString& Cause = FString(), const FString& About = FString());
	void Affect(FVillager& Vil, const FString& Other, double Amount);
	void UpdateMood(FVillager& Vil);
	FString LowCause(const FVillager& Vil, double Stress, const double* Floors) const;
	bool Night(const FVillager& Vil) const;
	double PlacePenalty(const FVillager& Vil, const FString& Place) const;
	double CompanyAt(const FVillager& Vil, const FString& Place) const;
	bool BestPlace(const FVillager& Vil, const FString& Activity, double& OutScore, FString& OutPlace) const;
	FString ThreatNearby(const FVillager& Vil, int32 Emo, double Radius) const;
	struct FOption
	{
		double Score = 0.0;
		FString Activity, Place, Target, Reason, Item;
	};
	TArray<FOption> Options(const FVillager& Vil) const;
	void Decide(FVillager& Vil);
	bool Free(const FVillager& Vil) const;
	void Encounters();
	double Compat(const FVillager& A, const FVillager& B) const;
	void Talk(FVillager& A, FVillager& B, double Aff);
	void SmallEvents();
	void Act(FVillager& Vil);
	FString VillagerNamed(const FString& Said, const TMap<FString, FString>& Names) const;
	bool PlanFits(const FVillager& Vil, const FString& Requires) const;
	void BeliefEffects(FVillager& Vil);
	double PlanFear(const FVillager& Vil, const FString& Other) const;
	void Warn(FVillager& Teller, FVillager& Listener, const FIntention& It);
	bool EatScore(const FVillager& Vil, double& Out) const;
	FString FoodPlace(const FVillager& Vil) const;
	double Help(const FVillager& Vil, const FString& Kind, const double* Goal, FString& OutAgainst) const;
	void EndTogether(FVillager& Vil, bool bDone, const FString& Why);
	void ActTogether(FVillager& Vil);
};
