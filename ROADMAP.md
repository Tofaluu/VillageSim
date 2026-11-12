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

**Slice arc (proposal):** a 7-day run. You arrive on day 1; on day 7 the village festival happens and the elder decides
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
- Execute `game_actions` for real (`ACCEPT_TASK`, `REJECT_TASK`, `COMPLETE_TASK`, `TRADE_PROPOSAL`, `MODIFY_RELATIONSHIP`, `RECORD_MEMORY`) against game state
- Emotion drives the NPC (sprite tint/bark text for now); audio barks as placeholder text
- Request queue with priority (player conversation first) so background calls never stall a reply
- **Eval harness v1:** a script that replays ~30 scripted player lines per NPC against a model and reports JSON validity, in-character rate, action correctness, latency
- *Exit:* 20-turn conversation stays in character; ≥95% schema-valid replies on the eval set; first token or full reply under 2.5 s on the dev machine with the game running

### M2: Living village
- NavMesh + StateTree daily routines (wake, work, eat, tavern, sleep) for the 4 NPCs
- Real time-of-day loop tied to routines and lighting (the script exists; make it live)
- Remake blacksmith in PixelLab style; 2 new NPC sprites; scale consistency check across all characters
- *Exit:* 7 in-game days with all NPCs following their schedules and never stuck; 60 fps target on dev PC

### M3: Memory and agency
- Episodic memory per `schemas/npc_memory_schema.json` (20 facts max, prioritised, summarised), persisted to disk
- Relationship metrics (trust −100..100, disposition) updated by actions and conversation
- Inventory and items; trades and chores change real game state
- Save / load of the whole world and every NPC's memory
- *Exit:* an NPC correctly refers to something the player did on day 1 when talked to on day 5, measured by the eval set; save/load round-trips with no memory loss

### M4: Gossip and social simulation
- Night-time NPC↔NPC exchange at the tavern/plaza per `schemas/npc_gossip_schema.json`; valence-weighted propagation
- Reputation effects: prices, available chores, what NPCs are willing to tell you
- *Exit:* a fact seeded with one NPC reaches all four within 3 days in ≥80% of seeded test runs; the player can see a consequence of it (changed dialogue or price)

### M5: Art and world pass
- Replace primitive meshes with a proper modular kit (kitbash or Meshy/Tripo; **check commercial licence first**), real terrain relief, tavern and house interiors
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

## 9. Immediate next steps (next 1–2 sessions)

1. Playtest typed dialogue with Elder Maren and Garrick (E key), fix whatever breaks.
2. Commit and push M1 progress.
3. Build the eval harness v1 and run both local models through it (also settles the model-licence question with data).
4. Execute `game_actions` (start with `RECORD_MEMORY`, `MODIFY_RELATIONSHIP`, `ACCEPT_TASK`).
5. Owner decisions needed: confirm the core loop and 7-day arc in section 2 (or replace them), and confirm the 4 NPCs.
