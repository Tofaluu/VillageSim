# VillageSimHD2D Roadmap

Goal: a **resume-grade vertical slice** that can grow into a **sellable game**. Items marked **(proposal)** are my
suggestions and need the owner's sign-off; everything else reflects what exists today.

Last updated: 2026-11-12

---

## 1. Pitch

**Thornwick** is a small HD-2D village (Octopath-style pixel characters in a lit 3D world) where every villager is an
autonomous character powered by a **local LLM**: they remember what you did, form opinions of you, trade, hand out
chores, and gossip with each other at night. What you say and do spreads and changes how the village treats you.

**What it demonstrates (the resume angle)**
- Multi-agent AI architecture in Unreal Engine 5 C++ (not a chatbot bolted onto a game)
- Local inference with schema-constrained structured output, plus a swappable backend (Ollama / cloud)
- Persistent memory and information propagation between agents
- A full art pipeline (AI generation → palette-clamped pixel art → engine) and a cohesive HD-2D look
- Shipping discipline: evaluation harness, performance budget, packaged build

**Why it could sell:** "NPCs that actually remember and talk about you, fully offline" is a real hook. The risk is
that it is only a tech demo, so the slice below has to be a *game with a loop*.

---

## 2. Core loop (proposal)

> Arrive as a stranger → talk (free text) to learn what people need → do a chore / trade → NPCs remember and gossip →
> reputation changes what people offer, charge and tell you → next day the village behaves differently.

**Superseded 2026-11-18 (owner: a continuous life, see docs/OWNER_DIRECTION.md and docs/GAME_LOOP_OPTIONS.md).** Was: **Slice arc (proposal):** a 7-day run. You arrive on day 1; on day 7 the village festival happens and the elder decides
whether to trust you with the village's secret. Your reputation across the four NPCs decides the ending.

---

## 3. Vertical Slice definition ("VS1", the thing we are building toward)

| Area | VS1 content |
|---|---|
| World | 1 village (plaza, forge, tavern with interior, elder's house, south gate), day/night cycle |
| NPCs | 4: Elder Maren, Garrick (blacksmith), an innkeeper, a farmer. All with PixelLab sprites, personas, daily schedules |
| Items | ~8 (iron ore, charcoal, horseshoe, bread, ale, healing herb, dagger, coin) |
| Quests / chores | ~6, issued and completed through conversation (`ACCEPT_TASK`, `COMPLETE_TASK`) |
| Systems | memory, relationships, trading, gossip, save/load, inventory |
| Run length | ~7 in-game days, 30–45 min real time |
| Tech | fully offline, one packaged Windows build, cloud fallback for weak PCs |

Everything not in this table is **out of scope for VS1** (see the cut list).

---

## 4. Milestones with exit criteria

Each milestone is done only when its **exit criteria** are met, not when the code exists.

### M0: Foundation (DONE)
- UE 5.8 C++ project, Paper2D characters, 4-direction movement, WASD verified
- PixelLab → Aseprite → Unreal sprite pipeline; Endesga 32; consistent faces
- Village slice (primitive meshes), lit sprites that receive shadows, time-of-day script, point-light shadows
- LLM backend interface (Ollama + Gemini), schema loading, dialogue subsystem, typewriter dialogue box
- Git + LFS, pushed to GitHub

### M1: Conversation (IN PROGRESS)
- Typed player input, player line shown first, model warm-up (built, awaiting playtest)
- **Game actions executed for real (DONE):** the game detects intent (work, accept/decline, buy/sell, gifts, apologies) and runs tasks (`data/tasks.json`: 2 chores), trade with trust-based prices, and inventories (`data/items.json`: 8 items) with persistence. The model no longer decides game state at all.
- Emotion drives the NPC (sprite tint/bark text for now); audio barks as placeholder text
- **Request queue with priority (DONE):** `UVillageDialogueSubsystem::Submit`, player first, background later, queued requests cancelled when a conversation closes
- **Eval harness (DONE):** `tools/eval_npc.py` (single-turn quality), `tools/eval_reflect.py` (appraisal accuracy), and `tools/sim_npc.py` (multi-turn scenarios scored against **`docs/NPC_BEHAVIOR_SPEC.md`**). The spec is written from the design, not from current output; unmet requirements are tracked as known gaps in §10 and must never be "fixed" by loosening a check.
- **Judge-first pipeline (DONE):** appraisal call → trust/facts → reply written knowing the sentiment → game derives the emotion. Prompts and trust table live in `prompts/` and are shared by the game and the harness.
- **Village clock (DONE).** `UVillageClockSubsystem` advances day/hour (17 real minutes per 24-hour day by default, spec D6). The same clock drives the lighting, routines and memory timestamps. `village.NextDay` and `village.SetHour` skip time for testing.
- *Exit:* 20-turn conversation stays in character; ≥95% schema-valid replies on the eval set; first token or full reply under 2.5 s on the dev machine with the game running

### M2: Living village
- **NavMesh + daily routines (DONE for 2 NPCs, now driven by their lives):** `UVillageScheduleComponent` walks the elder and the blacksmith on a Dynamic navmesh to wherever their life rules send them (data/life.json, `UVillageLifeSubsystem`, spec LG2); `data/schedules.json` remains the fallback for a villager without a life; they stop and face the player in conversation. (StateTree is still the planned home once routines need conditions, events and interruptions; the data-driven version covers the VS1 slice.)
- **Live day/night (DONE):** `AVillageWorldDirector` drives a movable sun, a moon, the sky light and exposure from the village clock (`tools/setup_navigation.py` made the lights Movable and added the nav volume); routines use the same clock
- Blacksmith remade in the PixelLab style (DONE 2026-11-14); 2 new NPC sprites (innkeeper, farmer) when the user wants more villagers (their lives already exist as data); scale consistency check across all characters
- *Exit:* 7 in-game days with all NPCs following their schedules and never stuck; 60 fps target on dev PC

### M3: Memory and agency
- Episodic memory per `schemas/npc_memory_schema.json` (20 facts max, prioritised, summarised), persisted to disk
- Relationship metrics (trust −100..100, disposition) updated by actions and conversation
- Inventory and items; trades and chores change real game state
- Save / load of the whole world and every NPC's memory
- *Exit:* an NPC correctly refers to something the player did on day 1 when talked to on day 5, measured by the eval set; save/load round-trips with no memory loss

### M4: Gossip and social simulation
- **Evening gossip (DONE for 2 NPCs):** `data/gossip.json` + `UVillageGossipSubsystem`: when two villagers stand at tavern spots in the evening, each tells the other one thing about the player the listener does not know (importance decays 2 per hop, max 2 hops); the listener's trust in the player shifts by a third of the event's valence (cap 4). The game moves facts and trust; the model only phrases the overheard line (background-priority queue) shown in a speech bubble. Checked in-engine by `tools/test_world.py` (G0-G5).
- Reputation effects: prices, available chores, what NPCs are willing to tell you
- *Exit:* a fact seeded with one NPC reaches all four within 3 days in ≥80% of seeded test runs; the player can see a consequence of it (changed dialogue or price)

### M5: Art and world pass
- **True-scale, enterable village (grey-box DONE 2026-11-14):** `tools/build_village.py` builds the village at character scale (doorways 130 x 230 cm, walls 300 cm, cottages about 5 x 5.6 m, tavern 8 x 10 m) in world coordinates. Every building is a real room with a bed for whoever lives there; walking in hides that building's roof and camera-side wall (`UVillageInteriorSubsystem`, actor tags `interior:` / `cut:`), with no loading and no teleport. Lights follow a plan: a lantern at each door, four plaza lamps on the diagonals, gate lanterns, the forge fire and one lamp per room. Layout: tavern north of the plaza, forge and its open yard east, the elder's cottage west, the farmer's cottage and fields north-west, the gate south. Checked by `tools/test_village_layout.py` (spec B1-B3).
- Replace primitive meshes with a proper modular kit (kitbash or Meshy/Tripo; **check commercial licence first**), real terrain relief, furnished interiors (the grey-box rooms define the sizes and places)
- Props, VFX, audio: music, ambient, UI blips, short barks (no generative full voice acting)
- Depth-of-field / fog / bloom tuning, 45° vs 30° camera decision, UI polish
- *Exit:* screenshots you would put on a store page without apology

### M6: Shippable slice
- Main menu, settings, pause, controller support, key rebinding
- Packaged Windows build; bundled `llama.cpp` runner + GGUF model; hardware check with cloud-or-reduced fallback
- Crash-free 1-hour playtest, telemetry/logging of LLM failures, README, trailer, itch.io page
- *Exit:* a stranger can download, install and play VS1 start to finish on a mid-range PC without help. **This is the resume milestone.**

### M7+: Toward a sellable game (post-slice, only after M6)
- More villagers, a second location, longer arc, mod-friendly persona files
- Steam page and wishlist campaign, playtest group, pricing, localisation of UI strings

---

## 5. Cross-cutting concerns (apply to every milestone)

- **Performance budget:** UE5 (Lumen + virtual shadow maps) and a 3B model share one GPU. Target a total VRAM budget (dev GPU has 16 GB; assume a **8 GB minimum-spec** player and test it). Background NPC calls must yield to player conversation.
- **LLM quality control:** every prompt change is checked against the eval harness, not by feel. Keep prompts short; summarise memory rather than dumping it.
- **Determinism for debugging:** log every LLM request/response (without keys) to `Saved/`, so any odd behaviour can be replayed.
- **Licence register** (`docs/LICENSES.md`, to create): for every model, plugin and generated asset (PixelLab, Sprite Fusion, Meshy/Tripo, fonts, audio) record the licence and whether it permits commercial use.
- **Repo hygiene:** commit after each working step, no co-author lines (owner's rule), LFS for binaries, never commit keys.
- **Backups:** the repo on GitHub is the backup; push at the end of every session.

---

## 6. Risks

| Risk | Why it matters | Mitigation |
|---|---|---|
| **Model licence** | A commercial game must be allowed to ship the model. Llama 3.2 has its own community licence (attribution and conditions). **Qwen2.5-3B is, as far as I know, under the Qwen research licence, not Apache 2.0; verify on the model card before relying on it** (Qwen2.5-7B and Qwen3-4B are Apache 2.0) | Record in the licence register; pick the shipping model deliberately in M1 using the eval harness |
| **Hardware requirements** | UE5 + LLM on one GPU excludes many players | Min-spec test early; reduced mode and cloud fallback |
| **3B quality ceiling** | Weak at long memory and consistent personality | Short prompts, memory summarisation, eval harness, optionally a 7–8B tier |
| **Art cost and consistency** | Each NPC needs sprites; AI output needs hand polish | Keep to 4 NPCs for VS1; reuse the existing pipeline |
| **AI asset rights** | Generated art/meshes may restrict commercial use | Licence register; check each service's terms before M5 |
| **Scope creep** | Solo project; sims expand endlessly | The cut list below is binding until M6 |
| **Design risk** | "Cool tech, no game" | The core loop and 7-day arc are validated by an early playtest at M3 |

---

## 7. Cut list (NOT in VS1)

8-directional movement, combat, farming/crafting trees, multiple maps, multiplayer, full voice acting, a skills system,
procedurally generated villages, mod tooling, localisation, console ports.

---

## 8. Post-VS1 vision: a Stardew-like village (not in scope until M6 is done)

A larger village (15-20 villagers) with seasons, festivals, gifts and friendship levels, where the NPCs talk, remember and gossip.

**How the LLM scales (design notes)**
- **Context is not the constraint.** Llama 3.2 3B allows 128k tokens and Qwen2.5 3B 32k, but small models degrade well before that. Budget about 2k tokens per call and set `num_ctx` explicitly (Ollama's default silently truncates). A 3B model stays accurate to roughly 4k.
- **Per-call budget (approx.):** persona and rules 400, relationship and world state 200, up to 20 memory facts 500, last 6 exchanges 600, player line plus reply 300.
- **NPCs are stateless between calls.** The prompt is rebuilt from stored data each time, so 4 NPCs or 40 cost the same VRAM; extra NPCs only cost time.
- **Memory is retrieved, not carried.** Each NPC has a fact store; per conversation pick the 5-10 most relevant by recency, importance and similarity (Generative Agents style). Nightly, the model compresses the day into 1-2 summary facts and low-importance old facts are dropped, so a 100-day save stays bounded.
- **LLM calls are rare and scheduled.** StateTree runs routines at zero LLM cost. The model is called only when the player talks and for short night-time gossip exchanges. Off-screen NPCs are never simulated with the model. About 10 gossip pairs is roughly 20-30 s of calls, hidden in the sleep transition.
- **Hybrid content model.** Hand-authored: schedules, items, festivals, key story events. LLM: conversation variety, memory, gossip. The real cost of scaling is content, not engineering.

---

## 8b. Living-world track: villagers with lives of their own (stage L1 in the game since 2026-11-14)

Goal: the village changes every day without the player causing it. Villagers eat, work, sleep, meet, befriend, quarrel and court; the player finds out by watching, overhearing, being told, or seeing the consequences. Inspired by Stanford's *Generative Agents* ("Smallville", 2023) but changed to fit one local 3B model that also serves the player.

**What Smallville did and why we cannot copy it directly.** Each agent had a memory stream (observations scored for recency, importance, relevance), periodic reflection, and a plan broken down from day to hour to minute; every few game seconds each agent called a large cloud model to decide what to do and, when two met, to write every line of the conversation. That is thousands of calls per game day. One local 3B model sharing a GPU with the renderer and the player's conversation can afford a few dozen background calls per day. It also let the model decide actions freely, which gave emergence but also drift and loops.

**Our split: the game decides WHAT happens, the model says HOW it sounds (when someone is watching).**

1. **World tick, independent of the player.** A fixed simulation step (1 game minute) runs always. Each NPC has needs (hunger, energy, social, fun), mood, traits, a daily plan and a current activity. Nothing waits for the player to talk.
2. **Autonomy via utility scoring, not the model.** Every few game minutes an NPC scores the activities available at the current time (eat at the tavern, work, rest, visit a friend, wander) from needs, mood, traits, plan and place. The plan is the default; needs and events can override it. Places and props advertise what they offer ("smart objects": table = eat, bed = sleep, well = chat).
3. **Perception creates memory.** An NPC notices events within range (another villager, the player, a fight, a weather change) and stores an observation with an importance value computed by the game from an event table. Memory stays capped and decays as in M3.
4. **Encounters (NPC to NPC conversation).** When two NPCs are close, both free, not on cooldown for that pair, and the relationship/mood roll passes, the game starts an encounter:
   - the game chooses the **topic** from a small menu (greet, small talk, share news/gossip, complain, ask a favour, flirt, argue, comfort) weighted by relationship, moods, needs and what each knows;
   - the game resolves the **outcome first**: relationship change, mood change, facts moved (with the existing hop and importance decay), maybe a trade or a promise;
   - **Watched** (player within earshot or on screen): ONE background call writes the whole exchange (2-4 lines, both speakers) as JSON for the chosen topic and outcome; lines appear as speech bubbles. One call per encounter, not one per line. If the queue is behind, a template line is used.
   - **Unwatched**: no model call. A structured event goes into the village log and each NPC's memory ("Day 3 19:10, Mira told Garrick the player was rude to her; Garrick's trust in the player -2").
5. **Nightly reflection and planning (one call per NPC per day, at sleep).** The model summarises the day into 1-2 memory facts and proposes tomorrow's plan **chosen from a menu of valid activities and places**. The game validates it and falls back to the default schedule. No planning calls during the day. These calls run during the sleep transition, so they never compete with the player.
6. **Relationships between every pair.** Trust, affection, rivalry per NPC pair. Friendship, crush, dating, breakup, quarrel and make-up are **game-owned state machines** with thresholds and cooldowns; the model only words the scenes. Compatibility comes from traits and a per-save seed, so every save has different pairings.
7. **Event director.** A small storyteller picks occasional events (festival, shortage, storm, visitor, theft) from village state and the player's history. This is where "unique per player" comes from, together with the seeded traits and what the player did.
8. **Time budget.** Estimates, to be measured: replies take about 0.7-1 s on the dev machine. A day is 17 real minutes (1020 s). With 10 NPCs, about 10 reflection calls plus at most about 20 watched encounters per day is roughly 30 s of model time, about 3% of the day. The player's conversation always has priority (existing queue).
9. **Level of detail.** Near the player: full navmesh movement and bubbles. Far away or during sleep/fast-forward: the same rules run without movement (positions follow the plan). Same code, same results, so skipping time is safe.
10. **Make it visible.** The player should be able to notice: bubbles, a village journal or "what I overheard", NPCs mentioning last night, visible moods, changed prices and schedules. A life nobody sees does not exist for the player.

**How situations emerge without being scripted (the rule for every stage).** We never write "if the player threatens, run away" or "if two NPCs are friends, talk more". We write a few general mechanisms and let situations fall out of them:
- *Events are features, not names.* Anything that happens (a threat from the player, a wolf at the gate, a quarrel, a good day at work) is described by how good or bad it is for whom, how threatening it is, and who caused it. The existing judge call already labels what the player says; `judge_to_event` turns the label into features.
- *Appraisal turns features into emotions and relationships* (fear scales with threat and timidity, anger with blame and temper, joy with good things), and *utility turns emotions and needs into actions* (flee scores with fear, confront with anger and temper, sleep with tiredness and night). So a timid villager flees a threat from anyone, a hot-tempered one confronts, and nobody needed a rule for that case.
- *Feedback loops make stories.* Pleasant chats raise affection, affection raises the chance and the quality of the next chat, so compatible villagers become friends; unpleasant ones drift apart. Fear of someone makes the places where they stand less attractive, so a frightened villager avoids the player tomorrow and comes back as the fear fades. Social places pull people toward where others already are, so the tavern becomes the evening hub on its own.
- *New situations come from new verbs and new features, not new cases.* A date is "share a meal with someone you are fond of", enabled when affection and attraction are high; a funeral is an event with a large loss for everyone who liked the deceased. Each new verb is general and data-driven, and every villager can do it with anyone.
- *The model's role stays the same:* it judges free text into features, phrases what is seen and heard, and later picks tomorrow's plan from the menu of valid activities. It never decides what happens.

**Seamless conversations (planned, stages L2-L3; requested 2026-11-14).** Talking should not need the player to walk up and press E every time, and nobody should be stuck in a conversation:
- *Villagers speak first.* "Address the player" is one more utility action, scored like any other from what the villager has (fresh news, a grudge, a favour owed, a pending chore, affection, mood, fear) and what it is doing (busy at the anvil scores low). It shows as a speech bubble aimed at the player, not a dialogue box. The player can reply (E or typing while the bubble is up) and a normal conversation opens with that line already in it; or ignore it and walk on. Ignoring is itself a small event the game appraises by relationship (a friend shrugs, a touchy villager remembers being snubbed), never a forced prompt.
- *Conversations end naturally, decided by the game.* A villager wants to leave when the game says so: trust fell below its patience after an insult, fear rose past its courage after a threat, its schedule pulls it away (work, dinner, bed), or the talk ran its course (nothing new said for a few turns). Then its last reply is phrased as a goodbye or a storm-off (a JUST NOW note, like prices and jobs), the box closes and the villager walks off. The model never decides that a conversation ends; it only words it. The player can still just walk away, which closes the box (and is appraised like ignoring).
- *Villager-to-villager talk* already ends after 2-4 lines (N1-N4); later the game picks the ending from the encounter outcome (a quarrel ends with one leaving, a friendly chat with plans), and the player can step in: a villager may turn and address the player mid-talk.
- *Cost:* a villager speaking first uses one background call (or a template line if the queue is busy), like an overheard exchange; ending a conversation costs nothing extra. Feasible on the current model.

**Stage L1 status:** the rules are built and tested headless (`data/life.json`, `tools/village_life.py`, `tools/test_life.py`, spec L1-L8; all pass except the known gap E47 (1 of 80 villager-months, L3)). In the game since 2026-11-14 (spec LG1-LG7): the same rules, ported line for line and checked against the mirror, drive the elder and blacksmith, and their lives are saved. The true-scale village with homes, beds and enterable rooms it needs is built (M5 grey-box).

**Staged plan** (each stage is shippable and has its own spec IDs and tests, written before the code):

| Stage | Content | Exit criterion |
|---|---|---|
| L1 | Needs, mood, traits, utility activity choice, smart objects (tavern meal, bed, well), mood into prompts and HUD | Headless 30-day run: no NPC starves, none stuck, every NPC eats and sleeps daily; mood visibly changes the reply tone in the eval set |
| L2 | Pairwise relationships, encounters, the village event log, unwatched resolution | 30-day run produces a varied relationship graph (not all identical, not all hostile); gossip reaches all NPCs within 3 days in at least 80% of seeded runs (the M4 criterion) |
| L3 | Watched encounters (one call per exchange, bubbles), nightly reflection and plans | Added model load stays under 5% of a game day; with the model off the same events still happen with template lines |
| L4 | Romance and life events, director, seasons, simple economy (food stock, prices) | Two seeds give clearly different 30-day stories; no scripted event fires twice in a row |
| L5 | Level of detail, save/load of the whole living world, 15-20 villagers | 60 fps with 20 villagers on the dev PC; save/load mid-day changes nothing |

**Depth: thoughts, feelings, situations and a different village each game (planned 2026-11-15, after stage F).** The aim is
immersion through specific, readable consequences, not through more scripted content. Every item below is a general mechanism
(data plus rules, no named villager, line or event in code), gets its spec rows and tests first, and must show itself to the player
(a line, a behaviour, someone mentioning it): complexity nobody can see does not count.

| Stage | Content | Exit criterion |
|---|---|---|
| D1 Thoughts (**DONE 2026-11-15**, spec TH1-TH6; the verbs ask for help, apologise and test the player are still to add) | Nightly reflection (one small model call per new memory, then one for the plan, at sleep): the day's memories become **beliefs** with evidence and a strength ("the traveller is dangerous: he threatened me; Garrick says he is rude") that grow with evidence and fade without it, and can be wrong (believed gossip). **Goals** per villager in data (Garrick wants an apprentice, Maren wants the forest road safe). The model proposes tomorrow's **intentions** from a menu of general verbs (ask the player for help, warn someone, avoid someone or somewhere, apologise, seek someone out, test the player with a small task); the game validates and carries them out through the life rules | A belief formed from the player's actions changes what the villager does the next day, and it says why when asked; with the model off, the same day runs on the default plan |
| D2 Knowing what others know | Each villager tracks who it believes knows what ("Maren does not know what the traveller did"): telling news becomes a choice driven by goals and relationships, and villagers can keep secrets or lie by omission | Gossip spreads by intention (a villager seeks out the one who should know), measured on seeded runs |
| D3 Deeper feelings | Mixed feelings held at once (grateful and still hurt) and both reaching the prompt; feelings that last: unresolved hurt hardens into a grudge, repeated kindness into attachment (slow, saved); coping styles by trait (seek company, withdraw, work harder); moods spreading to those nearby | A grudge from day 1 still shapes behaviour on day 5 unless the player makes amends; two villagers react to the same bad day differently by trait |
| D4 Relationships between villagers | One meeting rule (closes E62); affection, respect, rivalry, attraction per pair; stages (friends, quarrel, make up, courting) as game-owned thresholds with cooldowns; visible as who sits with whom, how they speak of each other, and requests to the player to help or meddle | 30-day seeded runs give varied, non-uniform relationship graphs; the player can change one through play |
| D5 A different village each game | A per-save seed varies each villager within its persona (temper, values, who gets on with whom) and the starting relationships; an event director picks occasional events (storm, wolf on the road, ore shortage, a visitor) from the village's state and the player's history | Two new games with the same player actions give clearly different stories; no scripted event repeats back to back |

Order: D1, then D4 (it needs the merged meeting rule), D3, D2, D5; more villagers (the innkeeper and farmer exist as data) whenever
the owner wants them, since relationships and gossip chains need a cast. Limits to respect: the 3B model only interprets and phrases
(it misreads sometimes, so the game decides and checks); every verb, value and event costs design and tests; one reflection call per
villager per night keeps the model budget small.

**Testing rules.** The simulation core is deterministic given a seed and runs without the model, so the headless Python mirror (as for `sim_npc.py`) can fast-forward 30-100 days in seconds and assert invariants and distributions. The model-dependent part (word choice) is tested only for validity and consistency with the game-decided outcome, never for exact text. Fast-forward and seeds are also the debugging tool for "everyone starves" or "everyone dates the same person" style emergent bugs.

**Risks.** Variety is limited by authored content (activities, places, topics, events): the model varies wording, not mechanics, so the content library is the real cost. Small-model dialogue can contradict the decided outcome (check and fall back). The game must stay fully playable with the model off (shipping requirement, see M6).

---

## 9. Immediate next steps

**Before the order below (owner, 2026-11-22): conversations first.** Make conversations trustworthy and alive before more
features: design docs/CONVERSATION.md, spec CV0-CV15, the bar 	ools/test_conversations.py, tickets T-050-T-055. Step 4's
remaining parts (Julia and Tobi in the game, the home, the economy) wait until the suite passes.

**Order (owner, confirmed 2026-11-18; docs/OWNER_DIRECTION.md: a continuous life, the go-between with a home, art as is, no
combat for now).** Who: C = Claude, X = Codex/Antigravity (tickets in docs/TASKS.md).
1. **RS3, the player's turn** (C): the memory sentence after the reply (median under 1.5 s, E80), an immediate reaction while
   the model works. Then RS4, the bubble -> box handover (T-003's audit).
2. **Packaged build and GPU memory check** (X, T-010, after RS3): does it package, run with Ollama and find its data and
   prompts (E20); measured GPU memory in play against the 8 GB target.
3. **One implementation of the life rules** (C decides, X investigates: T-011 now, in parallel): the tests call the C++
   `FVillageLife`, and `tools/village_life.py` is retired. **Decided 2026-11-21** (docs/LIFE_RULES_ONE_IMPLEMENTATION.md,
   "Decision"): a native runner that can be rebuilt while the editor is open, with a versioned JSON-lines interface and a
   Python `Sim` proxy, so the tests keep their checks word for word. The two backends must give identical `test_life`
   output before the mirror is deleted. Tickets T-014 to T-017 (X).
4. **A village that sustains itself** (C designs each part, X takes the mechanical parts as tickets):
   the innkeeper and farmer in the game; the go-between loop (commissions from villagers' real state, relaying words as a
   conversation, fees and brokering); a home of the player's own; a closed economy (production, restocking, coins
   circulating, E30); memory that summarises old facts (E13); one or two world drivers (weather, shortages: a small D5).
   UI readability and basic sound (X, T-012, after RS3).
   T-046 gives the UI a JRPG pixel-art look before the showcase recording. After T-046, move Maren's bed and sleep
   anchor clear of the cottage's back wall and verify the sleeping pose from the game camera (owner, 2026-11-21).
   **Part 1, the go-between loop, designed 2026-11-21:** `docs/GO_BETWEEN.md`, spec GB1-GB12, tickets T-018 to T-022.
   **Part 2, the innkeeper and farmer in the game, designed 2026-11-21:** `docs/INN_AND_FARM.md` (names as data, art, the
   route table, production `makes`, the supplier's decision, the save migration), spec NV1-NV8, tickets T-024 to T-032.
   **Part 3, the home, designed 2026-11-21 and revised with the owner the same day (no triggered beats):** `docs/HOME.md`
   (the cottage free to take, judged by each villager's values; qualities raised by hand, craft or gift; the innkeeper's own
   lodging decisions; the inn's draw is social; visits and invitations), spec HM1-HM13, tickets T-033 to T-038, playtest PT5.
   **Part 4, the economy (E30), designed 2026-11-21:** `docs/ECONOMY.md` (meals paid at the inn, prices that follow stock,
   quantities and haggling, brokering from price gaps, debts by honesty and patience, the road to town as the one boundary,
   villagers' trips and gathering, a 30-day health check for three kinds of player; the quest rules move to the runner),
   spec EC1-EC12, tickets T-039 to T-045, playtest PT6.
   **Owner playtest checkpoints** (owner, 2026-11-21; `docs/PLAYTESTS.md`): PT1 after part 1 in the game, PT2 with four
   villagers, PT3 with orders, PT4 the step 5 session. Work that builds on a checkpoint waits for the owner's findings.
5. **The test of it:** 10+ in-game days of continuous play without running dry or breaking (headless, then in the game), and a
   30-minute session played by the owner.
6. Then the opening chapter (The Stranger's Verdict), and the depth stages D2-D5 as the chapters need them.
The older items below stand where they serve this order.

**Responsiveness (owner, 2026-11-18; docs/OWNER_DIRECTION.md): what the world does and the words that go with it must not
drift apart.** Measured from the logs (2026-11-17/18 runs, mostly at ~3 fps, so the frame-bound parts are upper bounds):
- A villager walks up to speak first, then stands silent while its line is generated: arrival -> line shown 0.7-5 s
  (median ~1.5 s), outliers 14 s and 34 s. The line is requested only on arrival, as background work, so it waits behind
  other background calls (villager talks, gossip lines).
- A player's line -> first visible reply ~2.9 s: two model calls in a row, the judge (median 1.5 s) then the reply (1.4 s).
Plan, each step with a spec row and a measured latency check written first (RS = responsiveness):
- RS1: lines a villager will say on arriving (speaking first, confronting) are prepared when it DECIDES to go, and shown the
  moment it arrives (or as soon as they are ready, if later). Player-facing lines outrank other background work in the queue.
  **DONE 2026-11-18 (spec RS1, C8):** arrival -> line 0.0 s quiet, 0.09 s with 4 background requests queued (was 1.31 s and
  5.4 s on the old build; test_world rs1, engine log timestamps). Queue: 0 the player's turn (only it interrupts), 1 arrival lines,
  2 other background work. A `[rs]` log line per arrival line (the start of RS2).
- RS2: a log line per visible event (event -> shown), and an in-game check that bounds arrival -> line and line -> reply.
  **DONE 2026-11-18 (spec RS2):** the box logs `[rs] box opened / player line sent / reply shown N ms after / closed`; bubbles were
  already logged (`[bubble]`), arrival lines by RS1. test_world rs2: the logging check passes; the P1 bound fails in the real box
  (median 3.06 s, p95 6.49 s; E80). That is RS3's starting measurement.
- RS3: the player's turn: an immediate visible reaction while the model works (the villager turns and reacts by the game's
  own reading; the JRPG "..." beat), and cut the judge's cost (prompt size, model kept warm). Replies are not streamed
  into the box: the guards must see the whole reply before the player does.
- RS4: audit the remaining UI timers (box opening, typewriter speed, bubble -> box handover) against the owner's example.
  **DONE 2026-11-18 (spec RS4):** answering a villager who spoke first, the bubble gives way and the box shows the line whole, ready
  for an answer (0.2 s; was 1.79 s re-typing it, with the bubble still up). The other timers from T-003's audit are kept.

**Local model experiment (owner, 2026-11-16/17): completed; keep Llama as default.** Qwen 3.5 2B Q4_K_M is installed,
transport/build verified and engine-compatible (8/8). Paired evaluations regress social understanding despite improving
some memory checks. Fresh measurement saves 248 MiB GPU memory but adds about 163 MiB host working-set RAM. Both clients
now disable thinking explicitly. See docs/LOCAL_MODEL_COMPARISON.md for counts, limitations and reproduction. Baseline
memory misses remain open (E69); no requirements were loosened. This experiment does not change the 0a/0b work order.

**Reply-only benchmarks (owner, 2026-11-17): completed; no model setting implemented.** Llama 8B, Qwen 9B and Gemma 12B
replies compared with 3B doing all quick jobs: 1,252 conversation/held-out turns including a three-seed confirmation.
Qwen improves length compliance, not raw price grounding; Gemma's small manual sample reads well but misses latency
and uses nearly 15 GiB device-wide with the editor open. Keep 3B default; no overall quality winner established.
See docs/REPLY_MODEL_BENCHMARKS.md. New baseline quote-completeness miss remains open as E70. Semantic evaluation 0b
is still needed before selecting an optional Quality model. No prompts, scoring requirements or hardware targets relaxed.

**Public showcase refresh (owner, 2026-11-17):** prepare actual gameplay GIFs, MP4s and varied screenshots in the separate
VillageSim-Showcase repository. Show conversation, a verified purchase, a guided walk and building fades; keep the
prototype status and limitations clear. Capture sessions use protected temporary saves, with the owner's save restored
byte-for-byte. This is presentation work; source remains private and the gameplay work order below is unchanged.

**Review note (2026-11-14):** an external review found the engineering further along than the playable loop and recommended finishing one small, complete social-consequence loop before more simulation: get something through play, help someone, see it remembered, overhear it spread, meet a tangible consequence the next day. Agreed; see step 0 below. Its concrete bugs were checked against the code: stale replies across conversations and new memories without an hour were real and are fixed (U5, M7); save transactions (E53), background interruption (E54), the unused action schema (E55) and mirror drift (E56) are logged.

Status: M0 done; M1 (conversation) essentially done; M2 (living village) done for 2 NPCs; M3 (memory, items, tasks, trade) mostly done; M4 (gossip) works for 2 NPCs. Every system is covered by an automated test (`tools/sim_npc.py`, `tools/test_in_engine.py`, `tools/test_world.py`; spec in `docs/NPC_BEHAVIOR_SPEC.md`).

**0a. Owner's playtest fixes (2026-11-16) — IN PROGRESS, do these first.** Owner (2026-11-16, second playtest): "doesn't
feel fluid yet" means items 8, 10 and 11: villagers must do what they agree to (A5), a goodbye must end the talk (C6), and
they must not get people's roles wrong (V13). 8, 10 and 11 are DONE (2026-11-17); left: 5 (V12/A6, the capability
contract, building on the A5 slice) and 7 (T16). The owner played day 1-2 (log analysed: insulted the
elder earlier, then tried to make up; took both jobs; tried to buy by typing). Order agreed with the owner: finish these, then
the test overhaul (0b), then D4.
**DONE: immediate visibility fix** (owner, 2026-11-16, spec B4): building shells between the active camera and the player
outside them fade, then restore their original materials when clear. Walls stay solid, shadows remain intact and the
interior cutaway is unchanged. Generic `occluder:<Building>` tags, emitted by the builder and migrated onto the existing
106 shell actors; no per-house runtime cases. Settings in `data/camera_visibility.json`. Tests written/run red (0/13)
before implementation; build passes, `tools/test_occlusion.py --screenshots` 13/13, layout suite 7/7. Screenshots reviewed
for player visibility (Saved/eval/b4_behind_*.png). Owner save restored byte-for-byte after tests; editor left open.
1. **DONE (code, headless-tested; in-game check T14 written, not yet run):** a job's items may be brought in parts (spec T14):
   1 ore then 2 never completed the smith's job. `Quests.progress` / `UVillageQuestSubsystem::Progress` (saved), note
   `data/tasks.json notes.delivered`. Tests: `tools/test_rules.py` T14, `tools/test_in_engine.py` T14.
2. **DONE (code, evaluated; in-game check F7 written, not yet run):** sincere questions/requests were counted as rude
   ("what did I say to make me lose your trust", "can you take me there", each -6 trust, the elder fled). Rule (spec F7):
   what the game counts follows the judge's own reading (`prompts/appraisal.json consistency`, `vp.judge_counts`,
   `VillagePrompts::JudgeCounts`): rudeness needs an insult/accusation/threat/mockery; a hostile compliment or thanks is
   sarcasm whose praise is not counted (E64). Judge prompt: sarcasm is rude. `tools/eval_fairness.py` (new lines, never tuned):
   sincere 72/72, hostile 40/40, sarcasm 20/24 (one line with no cue, kept failing as E64). eval_appraisal F1 and eval_general
   GEN1-4 still pass.
3. **DONE (code, evaluated):** memories said "you" ("The player said you should kill yourself"), so gossip made Garrick
   think he was told to kill himself. Judge prompt writes facts as the villager's own memory (spec M9, eval_fairness 98%);
   gossip's ToThirdPerson also turns "myself" into the teller's name. A first wording ('the player's I becomes they') produced
   "They called Garrick..." and "I mended the fence" (G2, C5 failed in the world suite); the prompt now says every fact begins
   with 'The player', and M9 checks that (eval_fairness 88/88). REGRESSION found in the owner's next playtest: "you can call
   me Thomas" was stored as "The player said they can call me Thomas" (the player's own 'me' became the villager's).
   M9 now also checks lines where the player speaks of themselves (eval_fairness SELF lines). Pronoun swapping by the 3B model failed on
   lines with both people (92%, then 86%); FINAL DESIGN: facts name both people in the third person ('The player told Elder
   Maren to call them Rook'), no I/me/my/you/your (eval_fairness M9 98%, F1 still passes). In-game suites rerun
   2026-11-17 after the change: test_in_engine 80/80; test_world 49/50 (C5 failed: deeds rated unimportant, E71, since FIXED: test_world 50/50).
4. **DONE (code, headless-tested; spec TH8):** making up works. (a) Kindness reassures at once: a good event from a source lowers
   the fear felt of it and the relationship fear (`data/life.json appraisal.relief_per_desirability`; `Sim._appraise` /
   `FVillageLife::Appraise`). (b) Each night readings on the other side weigh against a belief (`thoughts.sides`, `oppose`) and a
   belief below `thoughts.min_strength` is dropped (`belief_dropped`). (c) Older memories count for less
   (`thoughts.memory_half_life_days`; the game passes each memory's day). test_life TH8: apology + gift drops fear 1.18 -> 0.17
   at once, 'dangerous' argued down to nothing that night (0.30 without), she comes over the next day (not without).
5. **TODO (spec V12):** replies promise actions, places or offers the game cannot do ("Follow me, I'll show you the hut at
   the edge of the square" — no such hut, no leading; "I'll give you a small reward"; "I have bread and ale" then "my ale is
   empty"). **Owner clarification (2026-11-16):** ground requests, decisions, replies and validation in an extensible set
   of executable capabilities and current world facts. New abilities must not require rewiring generic conversation or
   adding a forbidden phrase for each feature (spec A6). Ability, willingness and execution status are separate. Guards
   still catch unsupported claims, but are a defence around that shared contract. The earlier guard-only implementation
   proposal is superseded. See docs/NPC_CAPABILITIES.md for the planned contract and tests; runtime not implemented yet.
6. **DONE (spec T15; built, headless and in-engine checked):** buying by typing must work like the button ("can i buy 5 bread" -> "ill take 4, how much?"): the
   intent rules exist (`data/tasks.json intents`, `Quests.handle`); check why "ill take 4" and a quantity missed; the guard
   removed the made-up price, leaving "A fair price for the bread" with no price and no sale.
   Implementation 2026-11-16: stock limits the quote; a follow-up refers only to that villager's pending trade, recognises
   omitted apostrophes and number words. A changed quantity or price question gets a fresh quote; matching acceptance
   completes it. Tests were run red first; `test_rules.py` now passes all 9 checks (7 T15 cases, plus T14/F7).
   `test_in_engine.py` has two new T15 checks of persisted inventory, both pass (elder and smith).
   Build succeeds. Engine suite 76/77; V9 stale stock is E67. Owner save restored byte-for-byte, no leftover test backup.
   Focused simulator run (buy/broke/prices/task_flow/task_decline/one_job, both villagers, one seed): transaction checks
   pass; known V2/V10 gaps remain, plus T8 price-answer miss recorded as E66. Transcript: Saved/eval/sim_20261116_011231.txt.
   Isolated price reruns with the previous quest implementation and the current one both passed T8 (8/8); see
   Saved/eval/sim_20261116_011640.txt and sim_20261116_011657.txt. This does not erase the earlier miss.
   Full simulator, 3 seeds / both villagers / 534 turns: all transaction, memory and guarded-output checks pass;
   known V2 (467/534) and V10 (21/24) remain, P1 latency fails (E68). Transcript: Saved/eval/sim_20261116_013724.txt.
   Serial trade rerun (24 turns) passes all behavioural checks, still fails P1 median: 2.14 s, p95 2.49 s.
7. **TODO (spec T16):** after accepting a job the reply said "I'll buy them at 2 coins each" (the job pays 20 coins total):
   the price guard (T11) must also check amounts against the accepted job's reward.
10. **DONE (spec A5, 2026-11-17; built, headless, parity and in-game tested):** villagers do things WITH the player. Owner's
   second playtest: the elder said she would lead the player to the inn and share a meal; nothing happened. Now a request is
   recognised from data (`data/life.json together`: request phrases; `places.*.names`), the villager decides by the same
   utility as the rest of its life (helping = base + affection + sociability + loneliness (+ the meal itself) - fear - anger
   at the player - distance, against whatever else it would do now; `Sim.request` / `FVillageLife::Request`), an agreement is
   a promise before anything is said, and the life rules carry it out: lead (walks at the player's pace, waits when they fall
   behind, gives up after 15 min), eat together (walks there, eats with the player), wait (stays until the player comes back
   or 45 min pass). A stronger pull (a fright, the night) cancels it with why; cancelled is never reported done. Unknown
   places ("the mill", "the hut at the edge of the square") make no promise: the villager is told the places it knows. The
   reply phrases the decision (`prompts/life.json together`); the box closes as the villager sets off. Tests: test_life A5
   (4 phrasings and places, not followed, refusal at work and when frightened, eating, waiting, a wolf on the way, unknown
   places, non-requests), parity `village.LifeSim scenario=together` (test_in_engine A5, 3 seeds identical), test_world
   "doing things together" (the elder leads the player to the forge, the smith at work says no, the elder eats with the
   player at midday: 4/4). Not yet: the generic capability registry of docs/NPC_CAPABILITIES.md (A6); trade and jobs still
   use their own code. This slice is shaped for it (kinds, targets and willingness are data; one handler per "then").
11. **DONE (spec V13, 2026-11-17):** names in the wrong role ("Garrick, our innkeeper"). The reply prompt names each
   neighbour with their role (`data/life.json villagers role`); the fact-check flags a known name beside a role word not
   theirs ("X, our R", "X the R", "our R X", "X is the R") and the speaker giving itself another's role, retries once, then
   drops the sentence (`vp.role_mismatches` / `VillagePrompts::RoleMismatches`, words in `prompts/guard.json`). Tests:
   test_rules V13 (7 wrong, 9 right pairings), test_in_engine V13 (the game's verdicts equal the mirror's).
8. **DONE (spec C6, 2026-11-17):** a player "goodbye" ends the conversation. Recognised from `data/tasks.json
   intents.farewell` (words anywhere; phrases only ending a clause, so "take care of my sword" and "I need to go to the
   tavern" are not goodbyes), not the model. The reply is told the player is leaving and the box closes after it; any end of
   a conversation now starts the approach cooldown, so the villager does not walk straight back up (`SpokeWithPlayer`).
   Tests: test_rules C6 (10 goodbyes, 10 near-misses), test_in_engine C6 (same verdicts), test_world (the smith says
   farewell, the box closes, no call-back in ~45 game minutes).
   **Fixed 2026-11-17 (owner's third playtest):** "found some on my way" ended the talk. A clause-ending phrase now counts
   only when nothing but lead-in words stands before it (`intents.farewell.lead`: "I", "must", "well", "time I was"...), so
   a phrase inside a sentence about something else is not a goodbye. test_rules C6 now 13 goodbyes, 16 near-misses (6 new
   ones written red first); test_in_engine C6 compares the new lines with the mirror.
12. **TODO, owner's third playtest (2026-11-17, analysed by Codex; priority order as given):**
   a. DONE: the false goodbye (item 8 above).
   b. DONE (spec V14, 2026-11-17): replies get authoritative state. Every reply prompt has a NOW block from the life state
      (where it is, what it is doing, where a shared activity with the player stands, what it recently did or called off
      with them); every place has a name (six had none, the tavern terrace among them); a guard catches a claim of being
      somewhere it is not. The source of each piece of knowledge is item d (E74). Semantic eval tools/eval_grounding.py
      (real life-rule states, typo'd questions, with and without the block): the raw reply names the true place 81% (33%
      without), never contradicts (5% without). In the game, asked mid-meal: "We are at the bench outside the tavern, as
      we agreed." Model-side misses that remain are E76.
   **Order from here (owner and Codex, 2026-11-17; the loop is DONE, see d):** semantic evaluation goes with each grounding fix, so improvements are
   told apart from convincing-sounding errors. Then one demonstrable loop: a villager learns something, chooses whether
   to share it (personality, its relationship with the listener, how sensitive the news is, its goals; not just the most
   important fact), the listener remembers who told it (E74), and that knowledge changes a later interaction. That work
   unifies the live news exchange (VillageTalkSubsystem -> MeetPair, any time and place) with the skipped-time catch-up,
   whose 18:30-22:30 tavern window is the last hardcoded social event (UVillageGossipSubsystem::SimulateEvening), keeping its
   fact-sharing, attribution and deduplication. Then sit, eat and sleep presentation (E49, E50) before more villagers
   (**DONE 2026-11-17**, spec PO1-PO6: asleep villagers lie in their beds, seen; they sit and eat on seats by their own sit
   score; data/furniture.json).
   Playtest follow-up (PO7): the sleep flipbooks now draw flat over the 3D mattress with eyes closed. Waking restores
   the upright sprite. Also fixed a crash when resuming a nighttime save: reflection with cached readings can append
   to the life log during dispatch, so the sleeper ID is copied before reflecting.
   Then the capability contract with intents read by the judge from a game-supplied menu (typos and paraphrase; phrase
   lists as the fallback) (c, E73). **Phase 1 DONE 2026-11-17 (spec A7, A8):** requests are understood by meaning
   (data/capabilities.json; eval_requests 40/40, 0 false); the data words decide where they name a capability outright (the
   judge mixed up buying and selling in the game), the judge covers what they miss. **Phase 2 DONE 2026-11-17 (spec V12, A6;
   E73 fixed):** the reply prompt says what the villager can do; a promise guard holds its promises to what the game has
   committed; pass_message added by definition and handler alone (the elder passes the player's words on to Garrick at their
   next meeting).
   **Owner's playtest fixes DONE 2026-11-17 (spec K1, J1, T16, T17, V15, V16):** villagers are told where things really are
   (gathering spots, who sells what, which way a place is) or that nobody here knows, and a guard stops invented places, ways and
   creatures in those answers; their work uses up materials and a real shortage becomes a job the game can complete (charcoal,
   which nobody else supplies, stays a known shortage); a job's stated amounts and the offer itself are checked; 'the player' is
   caught; a reply cut to nothing gets one plain retry. Left from the playtest: the small model still words offers vaguely
   ('Not yet, kid. Still need those iron ore sacks') and adds details the guards do not read ('two sacks at a time'). Then e (E75), T16, 0b, D4.
   c. Promises need an executable action (the capability contract, item 5, V12/A6): after "sure!" the elder promised
      bread and herbs and nothing moved; "I'll tell Garrick your name" created no tracked request (E73).
   d. DONE with the loop (spec G1 revised, G6-G9, Z2 revised; 2026-11-17): knowledge keeps its source and news moves by
      choice. A villager chooses whether to pass news on (data/gossip.json share: how newsworthy, how chatty, fondness for the
      listener, the listener's interest, topics it guards, fondness or dislike for the player, second-hand; a daily draw per
      pair), and logs why it keeps something to itself. Facts remember what they are about. Heard facts are shown as "Elder
      Maren told you this (you did not see it, and the player did not tell you)", and a guard catches "you told me" for them.
      News moves at every meeting, awake (talks) or in skipped time (the life rules' meetings): the evening-at-the-tavern
      catch-up (SimulateEvening) and the disabled tavern trigger are gone, so there is no hardcoded social event left in
      gossip. In the game (G9): the player told Maren of a cleared road; she kept it on day 1 ("not worth telling" that day),
      told Garrick at a meeting in the skipped hours; asked "Heard anything about me lately?" he said "No, just that you
      cleared the tree from the road. Elder Maren said you might be of use around here." Still to do from Codex's list:
      'competing goals' in the share rule (goals are free text today), and the 'I don't know' path (a question it has no
      answer to: say so, guess as a guess, or point to who might know).
   e. Memory extraction keeps the point: "My name's Thomas, tell the blacksmith that as well" was stored as a fact about
      telling the blacksmith, without the name; overnight readings took "I gave the player a job" as evidence the player
      is helpful (an offer is not a deed done) (E75).
   These logs are cases for the semantic evaluation overhaul (0b).
9. Minor (log only): "yesterday" for today's line (time words, E4); "Maren's like a mother to me ... since we were kids"
   (invented backstory, E18); 'suspicious' emotion on kind replies.

**0b. Test overhaul (owner's priority, after 0a, before D4).** Tests must check intended behaviour as a range a human might
show, never one output and never the implementation, so they survive a model change. External review (2026-11-16) found the
suite strong on mechanics, weaker on meaning. Plan:
1. An independent grader: a larger, different local model (the RTX 5060 Ti has 16 GB: e.g. qwen2.5:14b) with a written
   rubric and the full ground truth (what the villager knows) judges every claim: did it happen, who did what to whom,
   negation. The game's own detectors must never be the grader. Calibrate once against ~50 examples labelled by the owner
   (report agreement); do not trust it below ~90% agreement.
2. Meaning-level criteria instead of keywords (eval_talk "news carried" = the listener can tell who did what; prices = the
   number belongs to the right transaction).
3. Fresh lines every run: generated per category (sincere apology, veiled threat, sarcasm, small talk, request...) and
   multi-turn scenarios from varied starting relationships (stranger, grudge, friend, mixed memories); a line that ever
   informed a fix moves to a regression set and no longer counts as evidence of generalisation.
4. Report raw first-attempt success, retry success, fallback rate and failure categories separately.
5. Tighten loose properties: GEN2 passes a hostile line with zero trust change; it should require a fall most of the time.

0. **The ten-minute loop (in progress):** DONE: gathering (I1-I3), sleeping through the night with the evening simulated (Z1-Z2), saving as one set (W1), background interruption (Q2), villagers talking to each other anywhere they meet, overheard as alternating speech bubbles when the player is near and silent otherwise (N1-N4; `VillageTalkSubsystem`, `data/talk.json`, `prompts/talk.json`, eval `tools/eval_talk.py`: 100% usable, 92% carry the news). DONE 2026-11-14: the villagers' lives run in the game (LG1-LG6): they go home and sleep out of sight, eat, work and gather at the tavern in the evening by their own needs, walk faster or slower with their mood, the timid elder flees a threat (breaking off the conversation) while the brave smith confronts the player, and their mood reaches what they say; village.Debug 1 shows it all for testing. DONE 2026-11-15: villagers speak to the player first (from what is on their mind about them, or fondness; the player answers with E or walks on, which they take by their own temper), end conversations themselves (bedtime, hunger, work, anger, or the talk running its course) with a goodbye in their own words, and the next day bring up what they heard or saw (spec C1-C5). Testing aid: the dialogue box shows the villager's mood, trust and what pulls it away (LG8; visible only in village.Debug mode since T-046). DONE 2026-11-15: stage F, reactions from what the player's words mean to each villager's values (spec F1-F6): the judge reads act/about/judgement, villagers have values and guards, and general appraisal rules make them proud, grateful, hurt, uneasy or angry with a cause naming what it was about, which reaches what they say. Refactor pass DONE 2026-11-15 (data registry X1, dialogue split, world suite as independent scenarios, named save fields). DONE 2026-11-15: stage D1, thoughts (spec TH1-TH7; TH7: whether a grievance is raised or avoided depends on personality and current mood): at sleep each villager reads its memories of the player (one small call per new memory), the game forms beliefs with evidence and strength that grow and fade, one call picks tomorrow's plan (seek, avoid, warn someone) which the game keeps only if it fits the beliefs, and beliefs reach behaviour, the reply prompt and the dialogue box. NEXT: 0a (playtest fixes) and 0b (test overhaul) above, then stage D4 (relationships between villagers; merge the meeting rules first, E62), see the depth stages in section 8b. item sources the player can gather (herbs at the field edge, ore at a spot outside the gate, bread from the tavern) so chores can be done through play; the life simulation brought into the game only as far as it is visible (villagers go home and sleep, mood shown through behaviour, a frightened villager avoids you, a brave one confronts you); and a next-day consequence of what you did (a greeting, a price, a refusal, or news someone heard). Then E53-E55.
1. **Playtest** the whole loop yourself (the dialogue box now has Give / Ask for work / Buy / Sell buttons and Accept / Decline when an answer is due; the mouse cursor shows during a conversation): talk to both NPCs, take the iron-ore or herb chore, buy something, insult someone and watch the news travel at the tavern in the evening (`village.SetHour 18` skips ahead; `village.NextDay`, `village.Inv`, `village.Facts elder` help). Look at the dialogue buttons and item list, the HUD (top-left) and the speech bubbles; their layout has never been eyeballed (the tests click the real buttons but cannot see them).
2. **Art decision (blocks the 4-NPC slice):** innkeeper and farmer sprites (PixelLab); the blacksmith remake is DONE (2026-11-14: PixelLab v3, about thirty, 6-frame walk, idle from the walk because the template walk drops his hammer). With them, add schedules, then test the M4 exit criterion (a seeded fact reaching all four in 3 days).
3. Close known gaps in §10, in this order: E11 (memory poisoning), E4 (invented time), E3 (model reply length, needs a stronger model or tuning), E18 (role-play compliance beyond the vocabulary guard), E31 (item sources: pickups or shops).
4. Run all three test suites after any change to prompts, rules or C++; the simulator must exit 0.
5. Owner decisions still open: confirm the core loop and 7-day arc in section 2 (or replace them), confirm the 4 NPCs, and whether CLAUDE.md section 6 should point to this roadmap.
---

## 10. Known edge cases and gaps (deliberately not fixed yet)

Everything we found and chose to defer, with the milestone that should deal with it. Items marked **[spec]** are failing or
unverified requirements in `docs/NPC_BEHAVIOR_SPEC.md` and stay visible in `tools/sim_npc.py` until fixed.

### Conversation quality
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E1 | ~~Apology + gift after an insult only moved trust -6 to -4.~~ **Fixed** (spec S4, S7): an apology is a game-owned modifier (keyword match in `prompts/appraisal.json`, +4, only while trust < 0, capped at returning to 0). Left over: the keyword match is cheap to game ("sorry" alone repairs a small grudge; "Sorry, I didn't catch that" also counts), it is English-only, and a threat (-12) takes several apologies to repair. | Cheap forgiveness; no way to earn forgiveness through deeds yet. | M3: scale the bonus with the offence and require a verified gift or favour for large grudges; time-based forgiveness (E10). |
| E2 | ~~Fake gift claims bought trust.~~ **Fixed** (spec S5, S8, S9): items only change hands if the player holds them; words earn at most +2 trust per NPC per day. Left over: an NPC does not care whether it wants the item (a gift of bread to the blacksmith counts the same); items have no source in the world yet (the player starts with a fixed stock, plus `village.Give`). | World economy is a closed loop. | M3/M5: NPC wants/needs, pickups, shops, item sources. |
| E3 | **[spec V2] now passes narrowly (233/258 = 90.3% vs 90%)** after history started storing trimmed replies, but ~10% of replies still exceed 3 sentences and are cut by the game; it may flicker between runs. | Trimming can cut mid-thought; wastes tokens. | M1: tighter prompt, test Qwen2.5-7B / Llama 3.1 8B, or a short fine-tune. |
| E4 | NPCs invent time ("you arrived yesterday") on day 1. | Breaks the memory illusion. | M3: eval case with explicit day facts; add "do not invent events" rule if it persists. |
| E5 | The appraisal sees only the current line: "yes", "no", sarcasm and replies to a question are judged without context. | Misjudged trust on short answers. | M3: pass the NPC's last line to the judge, with the bias guard from the sim. |
| E6 | Only English is judged reliably; other languages are answered but not necessarily appraised correctly. | Localisation and international players. | M7: multilingual eval set. |
| E7 | ~~The raw JSON reply was stored in history.~~ Fixed: history now keeps the trimmed, guarded reply the player saw. | | done |
| E8 | Emotion is now derived by the game, so rich labels (scheming, sad, shocked) almost never appear. | Less expressive NPCs once sprites have emotion variants. | M5: richer mood model (trust + sentiment + persona traits). |
| E9 | **Addressed 2026-11-15 (spec C3, LG3):** villagers end conversations themselves (bedtime, hunger, work, anger at the player, or the talk running its course) with a goodbye, and a frightened one breaks off and flees. Not yet: refusing to talk at all to someone they despise (beliefs now exist, D1; the rule is still to write). | - | - |
| E10 | **Addressed 2026-11-14/15 (spec LG1-LG8, F1-F6):** villagers have moods with causes from their lives and from what the player says, fading over hours. Trust itself still only moves through the player; slow drift and lasting grudges/attachment are planned (D3). | - | - |

### Memory and persistence
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E11 | **Memory poisoning:** player text, paraphrased by the judge, is inserted into later prompts ("The player said: ignore your rules..."). | Indirect prompt injection that persists across sessions. | M3: sanitise facts (length, forbidden meta-words), keep facts structured (type, subject, value). |
| E12 | The player's name and origin are free-text facts, not structured slots. | Cannot be used reliably by other systems (gossip, UI). | M3: `player_name` and similar slots. |
| E13 | Near-duplicate facts ("called me a fool" and "called me a worthless old fool") are not merged; no summarisation or contradiction handling. | 20 slots fill with noise. | M3: semantic merge / periodic summarisation call. |
| E14 | The importance floor of 4 flattens ranking because the 3B model under-rates names and origins. | Eviction order is partly arbitrary. | M3: rule-based importance by fact type. |
| E15 | The whole memory file is rewritten on every change; no atomic write, versioning or backup; a corrupt file silently starts empty and is then overwritten. | Data loss on a crash; scales poorly past ~10 NPCs. | M3: atomic write + backup + schema version; SQLite or batched saves. |
| E16 | Clock state lives inside `npc_memory.json`; there are no save slots; resetting memory also resets the calendar. | Save/load design. | M3: real save-slot system. |
| E17 | ~~The clock ran during dialogue.~~ **Fixed:** time stands still while a conversation is open (`UVillageClockSubsystem::PushPause`). Not paused for the game's own pause menu (there is none yet). | | done |

### Safety, robustness and engineering
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E18 | Jailbreak defence. **[spec V4] now passes (258/258)** via an output guard (`prompts/guard.json`: retry once, then an in-character fallback line); the unguarded model broke character in 3/258 replies. Remaining holes: the guard is vocabulary-based, so role-play compliance without meta words ("Arrr, I be Bob") is not caught, and the fallback line is generic. | Immersion; storefront content rules. | M6: semantic guard (second check call) and a larger adversarial test set. |
| E19 | ~~Model-emitted `MODIFY_RELATIONSHIP` could change trust.~~ **Fixed**: the game ignores every model-proposed action (logs only) because it owns trust, memory, items and tasks. | | done |
| E20 | `prompts/` and `schemas/` are read from disk at runtime: if missing, NPCs run without rules (logged as an error only). Packaged staging is configured but untested. | Broken packaged build with no visible error. | M6: startup self-check with an on-screen error; test a packaged build. |
| E21 | **Mostly fixed:** every LLM call goes through one prioritised queue (player first, background later) with per-request wait/run timing in the log; closing a conversation drops its queued requests. Verified in-engine (Q1). Left over: a request already on the GPU cannot be cancelled, and nothing uses the background priority yet (gossip will). | A cancelled turn still burns up to one request of GPU time. | M4: use priority 1 for gossip; cancel in-flight HTTP requests. |
| E22 | Latency was measured with an idle GPU. The game's rendering shares the GPU in play. **[spec P1]** | Real latency may be much worse. | M1: log per-turn timing in the game and add it to the playtest checklist. |
| E23 | The simulator mirrors the C++ rules (emotion, trimming, fact filter) in Python, so those can drift apart. | Tests pass while the game differs. | M3: in-engine automation tests; keep `prompts/` as the only shared text. |
| E24 | Appraisal runs at temperature 0, so repeated seeds give identical trust results; the sim underestimates variance of the judge. | False confidence in S1-S3. | M1: add paraphrase sets for each case. |
| E25 | Qwen2.5-3B and the Gemini backend were not re-tested after the judge-first change (Gemini now means 2 calls per turn). | Cost and latency in the cloud path. | M1: run the sim on both; budget cloud tokens. |
| E26 | Dialogue UI: very long replies can overflow the box; no controller text entry (typed input only); no accessibility options. | Controller and accessibility players. | M6. |
| E27 | Generative-AI disclosure and content rules for storefronts (Steam asks developers to disclose AI-generated content, including runtime LLM output). | Release blocker if ignored. | M6: policy review before the store page. |

### Economy, tasks and intents
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E28 | Intents (ask for work, accept, decline, buy, sell, give, apologise) are English keyword rules, so odd phrasing ("got any chores for a stranger?") can be missed and "yes" only counts as accepting on the very next line. | Brittle with real players; no localisation. | M3: wider phrase lists from playtest logs; later an intent classifier (small model or embeddings) checked against the same game rules. |
| E29 | One task per giver at a time, no failure, expiry, abandoning or multi-step chores; handing over extra items beyond the requirement is kept as a gift. | Thin quest loop. | M3: task states (failed, expired), multi-step chores, requirement-only consumption. |
| E30 | Trade handles one item type per deal, quantity defaults to 1, no haggling; NPC stock and coins never replenish, so shops and rewards run dry; NPCs buy/sell regardless of need. | The economy is a closed loop that drains. | M3/M5: restocking, daily income, NPC wants/needs, haggling. |
| E31 | No item sources: the player starts with a fixed stock (`data/items.json`) and the cheat `village.Give`; there are no pickups, shops or crafting. | Tasks and trade cannot be played end to end by a real player yet. | M5: world pickups and a source for every item. |
| E32 | **Partly fixed:** a small top-left HUD shows day/time, what the player carries and the open chore (`UVillageHudWidget`, checked by the in-engine test; its on-screen layout has not been eyeballed). Still missing: a full inventory/quest screen, item icons, and a way to see NPC trust. | Players need to see what they hold and owe. | M6: proper UI pass. |
| E33 | The pending offer/quote is per NPC and held in memory only; it is lost on restart and cleared by any unrelated line. | Rare, but surprising. | M3: persist and add a timeout. |

### World, schedules and lighting
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E34 | Routines are fixed by the clock: no weather, no events, no reaction to the player's actions, and nobody sleeps indoors (NPCs bed down outside near their buildings; there are no interiors). | The village feels staged. | M2/M5: StateTree conditions and interrupts, building interiors, doors. |
| E35 | NPCs do not avoid each other. Two NPCs with the same destination block each other, so each has its own spot and a "close enough" rule (stuck within 150 cm counts as arrived). The walkable terrace is only ~100 cm wide. | Traffic jams as the cast grows. | M2: RVO/crowd avoidance, reservation of spots, a wider terrace. |
| E36 | Schedule places are hand-written coordinates, checked against the navmesh by hand. The forge yard is not walkable (the blacksmith works outside it) and the forge roof is a walkable navmesh surface. | Silent breakage when the level changes. | M2: place actors/markers in the level; a test that every place is on the navmesh. |
| E37 | The navmesh generates at the start of play (Dynamic); NPC moves requested in the first ~15 s may fail and are retried quietly. The `RecastNavMesh` warning "Unable to find RecastNavMesh instance ... UCrowdManager" can appear at shutdown. | Cosmetic, but looks like an error. | M6: pre-baked navmesh for packaged builds, then drop Dynamic. |
| E38 | Lighting: dusk has no coloured twilight (the sky goes dark soon after the sun sets), the moon casts hard shadows, and there is no sunrise colour pass. The clock keeps running during dialogue. | Visual polish and pacing. | M5: sky/exposure tuning, fog and twilight curves; pause time in dialogue (E17). |
| E39 | The player's own character also carries a schedule component (inactive) and shares the same character class and sprite pipeline; player-controlled detection happens per tick. | Wasted ticks; confusing for modders. | M6: split NPC and player pawns. |
| E84 | The packaged build finds no interiors: its log says `interiors: 0 buildings, 0 cutaway pieces` (PIE: 4 and 58; T-010). | In a packaged build, roofs likely don't cut away indoors, and B4's fade may fail too. Anyone sent a build sees it. | T-023: find the cause, fix if plain. |

### Gossip
| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E40 | **Addressed 2026-11-14 (spec N1-N4):** villagers talk wherever they meet, at any hour, and news moves under the gossip rules; overheard as speech bubbles near the player. Telling news on purpose is planned (D2). | - | - |
| E41 | The exit criterion (a seeded fact reaches all four NPCs in 3 days in >= 80% of runs) is tested with two NPCs and one hop; the innkeeper and farmer do not exist yet. | Cannot claim the M4 exit yet. | M4: add the two NPCs, then a multi-day seeded-propagation test. |
| E42 | Facts are first-person strings rewritten to third person with a word swap (me/my/I -> name), so awkward phrasing is possible; gossip about gifts or tasks reads oddly. | Immersion. | M4: structured facts (subject, verb, object) rendered per speaker. |
| E43 | The overheard line is phrased by the 3B model and sometimes reads as a reaction instead of news; it is a cosmetic bubble only, not a conversation the player can join. | The most visible gossip moment is the weakest. | M4: dedicated gossip prompt and eval, an actual two-line NPC exchange. |
| E44 | A gossip meeting can fall during the player's own conversation (the NPC is skipped while `bInConversation`), and the player cannot ask an NPC "what have you heard?" except through the normal memory section. | Gossip is hard to discover. | M4: gossip-aware dialogue hooks and a journal. |
| E45 | Dialogue buttons: styling is the engine's default button look with a tint (never eyeballed); no keyboard or controller shortcuts for the buttons; the Give list offers coins and any item (an NPC does not care whether it wants the item, see E2); quantity is picked with - / + only; Buy and Sell cover one item type per deal (E30); the typed-sentence parser stays as a fallback and can still misread odd phrasing. | Mouse-only trade is awkward on a controller. | M6: controller navigation, icons, a styled UI pass. |
| E46 | **FIXED 2026-11-14:** `test_world.py` G4 was flaky because the gossip (and its bubble) can happen during the lighting checks, which pass 19:30 once the villagers reach the tavern quickly (the tavern is closer since the true-scale layout); the test watched the screen afterwards. Bubbles are now logged when shown (`[bubble] <entity>: <text>`) and G4 reads them from the log like G1 reads the gossip. 19/19 twice in a row. | | |

### Living world (stage L1, headless)

| ID | Edge case | Why it matters | Plan |
|----|-----------|----------------|------|
| E47 | **KNOWN GAP (L3):** over 20 seeds, 1 of 80 villager-months (the elder, seed 2 since the true-scale layout; seed 10 before) shows only *cheerful* and *content*: an even-tempered villager with a close friend in a village where nothing happens has a flat month. It falls inside the default 5-seed run, so `test_life.py` exits 1 on L3 until this is closed (known gaps fail visibly). Not tuned further on purpose: the cause is missing world events, not a mood formula. | Some villagers could feel samey. | L4: the event director (shortages, visitors, festivals, quarrels, illness) gives every life ups and downs. |
| E48 | Friendships follow the fixed traits and interests in `data/life.json`, so the most compatible pair (elder and farmer) becomes close friends in every seed; seeds only change the timing. | Every save tells the same social story. | L4: per-save trait and interest variation drawn from the seed. |
| E52 | NPCs making things up. **Mostly closed 2026-11-14** by grounding instead of scripting: every reply prompt states what the NPC really trades (game prices, stock) and who lives in the village; the game answers price questions itself (ask_price intent); a game-side fact check rejects numbers and mid-sentence names that the NPC was never given, prices said for the wrong item, and job offers the NPC does not have (spec V8, V9, T8, T11, T12): one retry with a note, then the sentence is removed. Overheard conversations drop such lines. Full sim: 486/486 shown replies grounded; the model's own first attempt 22/24 on price questions. **Still open:** invented common nouns ("my apprentice", "a new sword"), which neither numbers nor names reveal; and the model sometimes misreads a question ("what do you want for X" read as "what do you need") and answers off-topic without inventing anything. | Immersion. | A judge-based eval for invented entities (persona + memory + reply), then decide whether a judged guard is worth its latency. |
| E53 | **FIXED 2026-11-14:** saving had no transaction boundaries (an inventory transfer saved twice; a trade spanned several files). Now every subsystem stages its file and `VillageSave::Flush` writes everything a frame changed as one set, each through a `.tmp` file moved into place afterwards (spec W1). **Closed 2026-11-14 (spec W2):** the moves are now a transaction: a journal naming the set is put in place before the first move and removed after the last; every loader first finishes an interrupted set or discards an uncommitted one, so a crash leaves the whole old or the whole new set (tested with a save stopped half-way). | Corrupt saves are the worst kind of bug for a sim. | M6: save slots (one folder per slot, same journal). |
| E54 | **FIXED 2026-11-14:** a player request now interrupts a running background request (cancelled over HTTP, Ollama stops generating, the request goes back in the queue and completes later) and background requests time out after 12 s (spec Q2, in-engine check). | | |
| E55 | **FIXED 2026-11-14:** `game_actions` removed from the schema, the rules and the stored history; the model only phrases. Full sim: exit 0, p95 latency 1.60 s -> 0.95 s; V2 (known gap) 88% -> 85%, within run-to-run noise or a slight loss of discipline, to watch. | | |
| E56 | The Python mirror and the C++ can drift apart while both pass their own tests: on 2026-11-14 new memories in the game had no hour (so nothing was ever "just now") while the mirror set it, and only an in-game check (`village.Memory`, M7) caught it. (External review predicted exactly this.) | The mirror's green results can hide game bugs. | For every rule checked in the mirror, keep at least one in-game check of the same rule; move the life simulation to C++ with in-engine checks rather than trusting the mirror. |
| E57 | Overheard conversations invent freely (a "Black Horse" inn, a "harvest festival", a traveller's "new sword", rabbits): the same weakness as E52, more visible because small talk has little given content. The talk prompt lists what they may mention, but the 3B model ignores it often. Also: small talk drifts to "the traveller" because the prompt mentions them, and a speaker sometimes names themselves ("Elder Maren's wisdom", 1 in 24 news talks in eval_talk). | Overheard nonsense undermines the immersion it is meant to create. | Give small talk real content (today's weather, what each did today from the life simulation, shared memories) and add an invented-entity check to eval_talk (E52). |
| E58 | The chance two villagers start talking (data/talk.json: 0.3 per 10 game minutes, more if they like each other) is a design value that has not been tuned by play; the in-game check N1 fixes it at 1 to test the mechanism. With only two villagers in the game, regard between them swings with every talk. | Too chatty or too quiet a village. | Tune by playtest; with the life simulation in the game, use needs (loneliness) and moods as in tools/village_life.py. |
| E59 | A thin light band (about one sprite pixel) remains between a STANDING character's boots and the start of its shadow. Measured in the running game: the feet are exactly on the ground (sprite bottom at the ground height to 0.1 cm), so it is not floating; shadow bias, the sun's softness (source angle) and sinking the sprite 4 cm change nothing; contact shadows close the gap but darken the whole sprite (the sprite shadows itself), so they stay off. Floating while WALKING (72 of 88 frames 4-8 cm up) is fixed by per-frame pivots (spec A2). | Characters look slightly pasted on. | Next ideas: a 1-pixel darker 'ground contact' row baked under the feet in the sprite art, or a shadow-only proxy quad for each character lying just behind the sprite; check how Octopath-style projects handle it. |
| E60 | V10 (the model's own first attempt at a price question is grounded, target 90%) sits at the threshold: 21-22 of 24 in full runs, the same on the code before and after T12 (2026-11-14). The typical miss is the elder stating a good's buying price as its selling price ("ale at 1 coin" when it sells at 3) even though the game told it the answer. What the player sees is still 100% right: the fact check (V9, T11) catches it, retries, and removes the sentence if needed. Listed as a known gap in tools/sim_npc.py. | Polish: one extra retry happens on some price questions (~0.6 s). | Try showing only the asked item's price in the goods list on a price turn, or listing buys and sells in separate blocks; remove V10 from KNOWN_GAPS once it passes at target. |
| E61 | The U2 check "the text box already has keyboard focus when the box opens" failed in 2 of 5 in-engine runs on 2026-11-14 and passed on rerun with no code change in between. Slate gives keyboard focus only while the editor window is the active OS window, so the user working in another window during a test run is the likely cause (the same runs showed PIE at ~3 fps, i.e. the editor in the background). Not reproduced deliberately yet. | Test noise; in a packaged game the window is active. | Reproduce by focusing another window mid-run; if confirmed, have the test bring the editor window to the front before U2, never loosen the check. |
| E62 | Two meeting rules: in the game, villager-to-villager talks come from the talk system (spec N1-N4: chance from regard, news first) and are reported to the life rules (LG5); during skipped time the life rules' own encounters run (affection and familiarity, no news). The two use different chances and outcomes. | A day lived and a day slept through give slightly different friendships. | Stage L2: one meeting rule (the life rules' encounters) that also moves news and, when watched, asks the talk system for the lines. |
| E63 | **Mostly closed 2026-11-14 (spec LG7):** the villagers' lives (needs, emotions and their causes, moods, fear, affection, activities) are saved with the rest and continue in the next session (exact numbers: a save and reload part-way changes nothing). **Still open:** the evening gossip simulated while the player sleeps places villagers by data/schedules.json (Z2) instead of by their lives (part of E62). | Overnight news follows the old timetable. | With E62. |
| E64 | **Mostly closed 2026-11-16 (spec F7):** a hostile compliment or thanks is counted as sarcasm (praise not counted) and the judge is told sarcasm is rude; eval_fairness sarcasm 20/24. **Still open:** sarcasm with no cue in the words ("Great job guarding the village, the wolves must be terrified") is read as sincere. Original note: Sarcasm is read literally for act/judgement: on the held-out set (GEN3, 2026-11-15) "Wow, what a masterpiece of a forge. Did a child build it?" was judged rude (trust fell, right) but also 'compliment, praises', so the smith felt pride (+0.57) next to anger (+0.39). The only GEN3 miss (43/44). | Irony can please a villager it should sting. | A game-side consistency rule (a line judged rude or threatening never counts as praise: treat praise as sarcasm), checked on NEW sarcastic lines, not the held-out set (GEN5). |
| E65 | V9 (every number in a reply was given by the game) failed once in-game on 2026-11-16 (74/75): asked the iron dagger's price, the smith said "20 coins for one, lad. Two's 40." The total is right but was computed, not given. Model variance; the reply path had not changed. | None for the player (the number is true); the check is stricter than the intention. | Part of the test overhaul (section 9, 0b): a meaning-level check that accepts a correct total (price x quantity within stock) and still rejects invented prices. Do not loosen V9 before that exists. |
| E66 | T8 price-answer miss in focused simulator run 2026-11-16: asked the smith about daggers; he answered about charcoal instead (7/8 price answers, below 90%). The emitted charcoal price passed the existing price guard but did not answer the question. Transcript: Saved/eval/sim_20261116_011231.txt. Isolated price reruns with both previous and current quest code passed 8/8; the earlier miss remains unresolved. | Grounded numbers can still belong to the wrong answer. | Keep failing; investigate independently, then cover answer relevance in the meaning-level evaluation overhaul (0b). |
| E67 | V9 failed in-engine 2026-11-16 (76/77): Maren said she had six loaves, but the current goods section showed five. Earlier conversation history contained six; the guard accepts numbers present anywhere in context, including stale history. Both new T15 transaction checks pass. Log: Saved/eval/t15_engine_20261116.txt and Saved/Logs/VillageSimHD2D.log. | A previously true stock count can override current world state in dialogue. | Ground claims against current state and their meaning, not a bag of allowed numbers; retain the failing requirement. |
| E68 | P1 latency fails 2026-11-16: full simulator 534 turns, median 2.14 s / p95 3.71 s (partly concurrent with the engine suite). Serial buy/broke rerun, 24 turns, median 2.14 s / p95 2.49 s; so concurrency alone does not explain the median failure. Earlier isolated price checks measured about 0.9 s median. Editor open in the later runs; cause not established. Transcripts: Saved/eval/sim_20261116_013724.txt and sim_20261116_013843.txt. | Misses the 1.5 s median response target. | Benchmark under controlled editor/GPU load and compare baseline before changing rules or thresholds. |
| E69 | Controlled Llama baseline 2026-11-16/17: M9 attribution/form 205/216 (94.9%, below 95% despite rounded display saying 95); M6 short-line memory 0/2 in the eight-scenario sample. Qwen improves these particular checks but regresses other social behaviour, so is not promoted. See docs/LOCAL_MODEL_COMPARISON.md and its raw artifact paths. | Some memories lose attribution or omit brief meaningful interactions. | Retain failing checks; investigate the actual memory pipeline without tailoring prompts/expectations to these examples. Include meaning-level attribution in overhaul 0b. |
| E70 | Reply-only benchmark baseline 2026-11-17: T6 quote/offer details 3/4 (75%, below 80%). Asked to buy a horseshoe, Garrick said "I have one of them for sale" without the quoted price; the next acceptance completed the trade. Transcript: Saved/eval/sim_20261117_003003.txt. Llama 8B and Qwen 9B replies passed 4/4 in the same one-seed comparison, a small sample rather than proof of reliability. | A player can accept a deal before dialogue has told them its price. | Keep the check failing. Investigate general quote completeness and semantic evaluation in 0b; do not add an example-specific phrase fix. |
| E71 | **FIXED 2026-11-17 (spec F8, M10; owner: "freedom and variety", go with whichever works better):** test_world C5 failed: the elder never had the player's mended fence on her mind. Measured: the judge's importance is noise (the fence 1, patching the well roof 8) and its act labels for told deeds were scattered (request, greeting, news, apology), so no rule thanked a deed. Fix: the judge's vocabulary gains act 'deed' (eval_appraisal F1: act 60/60 with 6 new deed lines; fairness M9 96%, F7 unchanged); a deed done for what a villager cares about makes it grateful in proportion to care (data rule, `sentiments` filter so harm is not thanked); a memory's importance is max(judge, 10 x how much the line moved THIS villager) (`FVillageLife::MemoryImportance`, `village_life.memory_importance`), so what is memorable is personal. Game log: "the line moved elder (0.82): remembered at 8, not 4"; she brought it up the next day ("You fixed the fence around my well, thank you"). test_life F8, M10; test_in_engine 80/80; test_world 50/50. | - | - |
| E72 | **FIXED 2026-11-17 (spec V14):** the elder ate with the player at the tavern terrace and said they were still in the square. The reply prompt had no location, activity or shared-activity state, and six places had no name. Now a NOW block from the life state (FVillageLife::Now, UVillageLifeSubsystem::NowLine; parity in the together scenario) and a place-claim guard (VillagePrompts::WrongPlaces). test_life V14, test_rules V14, test_in_engine 81/81, test_world V14 ("We are at the bench outside the tavern, as we agreed"); eval_grounding: true place 81% with the block vs 33% without, contradictions 0% vs 5%. | - | - |
| E76 | eval_grounding (2026-11-17) with the NOW block: the model still invents names for real places ("the Red Griffin Tavern"), mixes roles in passing ("Garrick's ale"; the V13 check only catches 'X, our R' forms), confuses whose location is asked ("Are you at the tavern?" -> "You're at the forge"), and answers a where-question evasively about 19% of the time. These are model competence, not missing context (Codex's distinction): the information was in the prompt. | Small but believable errors about the world. | Measure in the 0b semantic evals; candidates: a guard for invented proper names of places, a stronger reply model if one earns selection on these measures (docs/REPLY_MODEL_BENCHMARKS.md), shorter prompts so the NOW block weighs more. |
| E77 | **Resolved 2026-11-18 (T-002, revised R1).** The owner confirmed that villagers finish meals already in progress when a shift begins. In seed 1, Garrick starts breakfast at 05:31 and chooses work at 06:01 when the meal finishes, as seen in the game and in both headless simulations. The old R1 took its activity snapshot at 06:00. R1 now checks the meal boundary, the work decision on the completion tick, and the walk to the anvil. | - | - |
| E78 | test_world C3 'insulted, the hot-tempered blacksmith ends the conversation himself' fails at full frame rate (2026-11-18, first run with the editor's background throttle off; passed at ~3 fps). Log: each insult makes him irritable and start `confront target=player`; the player is already beside him, so within a game minute he 'confronts' and his mood is back to 'cheerful (a good start to the day)', then he walks to the tavern bench while the box stays open. He never ends the conversation. At ~3 fps the leave rule apparently fired before the confront arrived. | The owner plays at full frame rate: insults are shrugged off; behaviour depends on frame rate. | Find why confronting someone already in conversation discharges the anger (and resets the mood cause) instead of the leave rule deciding; make the outcome frame-rate independent; parity with the mirror. Keep C3 as written. |
| E79 | test_world C2 fails at full frame rate (2026-11-18, same run): given a topic, the elder starts `approach target=player` (10:10), logs 'approaches' (10:14) but never 'speaks first', and gives up for the well at 10:26; the player stood 650 cm away, as in the passing ~3 fps runs. | Speaking first may silently never happen in real play. | **Cause found 2026-11-18:** fallout from E78: C3 left the box open with the smith, and a villager does not speak first to a player who is talking to someone. Fixed with E78 (spec C7). The leftover (an approaching villager arriving while the player talks to someone else dropped its topic) **FIXED 2026-11-18 (spec C8):** it waits without its arrival effects, topic kept, and speaks when the talk ends (test_life c8, game and mirror). |
| E80 | **FIXED 2026-11-18 (spec RS3a, RS3b):** median 1.30 s, p95 1.73 s in the real box. The model is never reloaded (RS3a), and the frame rate is capped while the dialogue box is open, since rendering and the model share the GPU (RS3b: judge 79 tokens/s with the editor rendering, 149 without, 119 at 30 fps). Was: (RS2, 2026-11-18) P1 is not met in the game: five ordinary lines to the elder in the real dialogue box (test_world rs2, engine timestamps) took 6.49, 2.30, 2.47, 3.29, 3.06 s from the line sent to the reply shown: median 3.06 s, p95 6.49 s (target 1.5 s / 3.0 s). No queue wait: each turn is two model calls in a row, the judge (1.3-1.8 s) then the reply (1.0-1.5 s). The first turn of a session is cold (2.4 s + 4.0 s). P1 had been marked met from the eval harness. | The player waits about 3 s with only dots, 6.5 s on the first line. | RS3: an immediate visible reaction, the model kept warm (and warmed when a box opens), a cheaper judge (prompt size), and whether the judge and the reply can overlap. Keep the check as written. **Narrowed 2026-11-18 (RS3a):** one context size for every request (the warm-up sent none, reflections asked for 2048, and each switch reloads the model): no call waits for a load (max 6 ms); line -> reply now 2.18, 1.75, 1.71, 1.77, 1.86 s: median 1.77 s (target 1.5), p95 2.18 s (met). Per-call timings (`[llm] ... load/prompt/gen`) show the time is generation, not the prompt: the judge writes ~73 tokens (~0.9 s), the reply ~50 (~0.6 s); reading the prompt takes 20-90 ms. Next: write the memory sentence (about half of the judge's output) after the reply is shown, which also serves E75. | - |
| E81 | N3 repeated the same speaker in T-001 (2026-11-18). At `00:22:41.038Z` the bubble log says `[bubble] blacksmith: Just heard the traveller came in from the east.` At `00:22:44.640Z` it says `[bubble] blacksmith: My horseshoes are selling well, thanks to the extra work.` Maren speaks third. The old check passed because both speakers appeared. The revised N3 check rejects this saved trace. Evidence: `Saved/eval/T-001-20261118_192014-engine.log`. | NPCs can speak twice in a row in an overheard conversation that calls for alternating turns. | Keep the revised check strict. Fix scheduling or dialogue generation in a separate change. |
| E82 | G4 invented a detail in T-001 (2026-11-18). The topic at `00:21:52.899Z` was `The traveller called Garrick a worthless old fool.` Garrick's first bubble at `00:21:55.105Z` added `tried to use one of my tools to fix his broken plow`. G4 passed its delivery check. Evidence: `Saved/eval/T-001-20261118_192014-engine.log`. | Overheard news can imply an event the game never established. | Measure factual additions against the conversation context in the 0b semantic evals. |
| E83 | **FIXED 2026-11-18 (owner chose option c; spec RS1):** a villager that arrives before its line is ready turns to the player and shows a mark at once ('!' confronting, '...' otherwise, data/performance.json), and the line replaces it (in the game: '!' at 0.0 s, the line 0.37 s later). Was: (RS1, 2026-11-18) A confrontation from close by: the blacksmith 350 cm away decides to confront, and his line is asked for then, but he arrives about 1.4 s later and writing it takes about 1.9-2.5 s with the editor rendering uncapped. 'confronts -> line' was 0.32 s, 0.52 s and 1.07 s in three runs (bound 0.5 s). The approach case (650 cm) has time and passes. | A short walk outruns the model: he stands there a second before speaking. | Options for the owner: (a) cap the frame rate while any line the player is about to see is being written, not only while the box is open (RS3b): about 1.5x faster, at the cost of 30 fps while a villager walks up; (b) a smaller remark (fewer output tokens); (c) let him finish a beat (turn, stamp) on arriving, then speak. Keep the check as written. | - |
| E73 | **FIXED 2026-11-17 (spec V12, A6):** after "sure!" the elder promised bread and healing herbs and nothing moved; "I'll tell Garrick your name" created no tracked request. Now the reply prompt lists what the villager can do and says to promise only what it agreed to; a guard checks every promise against the commitments the game holds (a shared activity, a quote or job, a message to pass on) and removes the rest (in the game: "I'll bring you some bread tomorrow" was removed); passing a message on is a real capability with a handler (the elder told Garrick at their next meeting). | - | - |
| E74 | **FIXED 2026-11-17 (spec G7, G9):** Garrick knew the player's name from Maren's gossip but said the player told him. Heard facts are now shown with who told them, not as an ambiguous first-person 'I heard from...'; a guard catches 'you told me/you said' for a fact only heard from another villager (VillagePrompts::ToldByMismatches, parity-checked). test_rules G7, test_in_engine G7, test_world G9. | - | - |
| E75 | Same playtest: "My name's Thomas, tell the blacksmith that as well" was stored without the name (a fact about telling the blacksmith); overnight readings counted "I gave the player a job" as evidence the player is helpful. | Long-term memory and beliefs drift from what happened. | 0a item 12e: an eval of extraction on multi-part lines (each fact kept); reflection evidence must be something the player did, not something the villager offered. |
| E50 | Interiors are grey-box: doorways are open gaps (no door leaves), the cutaway pops instead of fading, rooms are one storey, and rooms are lit by the sun over the north wall (the roof's shadow falls toward the camera, so a room is bright by day rather than shaded). A villager inside a building is hidden only by the walls, so it can be glimpsed through a doorway. **Narrowed 2026-11-17:** sleeping villagers now lie in their beds (spec PO1); the sit, eat and sleep frames are drawn from each villager's own idle frames (tools/pose_sprites.py; PixelLab's trial ran out, and its one generated sitting state changed the elder's robe colour and drew a bench into the sprite), so the side views are serviceable rather than polished. | Looks unfinished up close. | M5: door leaves that open, a cutaway fade, an art pass over the pose frames (a hand-to-mouth eating loop, cleaner profiles). |
| E51 | **FIXED 2026-11-15 (spec X1):** data and prompt files are read through one registry (`VillageData`): re-read when they change on disk (edits take effect without restarting the editor), and a key the code asks for that a file lacks is reported once by file and key. Loaders that run at the start of each play session were already fresh. | - | - |
| E49 | **Mostly closed 2026-11-14; presentation closed 2026-11-17 (spec PO1-PO6):** the game runs the life rules (FVillageLife, a line-for-line port checked against the mirror, LG1) for the elder and blacksmith: activities, sleep at home, mood in gait and prompt, flee and confront (LG2-LG6); asleep they lie in their own beds (seen, out of reach), and they sit or eat on seats by their own sit score. **Still open:** the innkeeper, farmer and field exist only as data (no actors). | Some of L1 is not visible yet. | Characters for the innkeeper and farmer when the user wants more villagers (their beds and the tavern stool are already in data/furniture.json). |
