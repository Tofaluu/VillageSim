# Reply-only model benchmarks — 2026-11-25 (T-055, CV0–CV15)

This evaluates stronger local reply models on the real PIE conversation suite (`tools/test_conversations.py`, `core` set: 7 scenarios, 45 turns per run), keeping **`llama3.2:3b`** for appraisal/memory/background work and leaving the game's default (`llama3.2:3b`) unchanged. No game code or prompts were changed; a local routing proxy (`VILLAGE_OLLAMA_URL`) sent only `npc_action_schema` reply calls to the candidate model (`think: false`, `num_ctx: 4096`) and kept every other call on `llama3.2:3b`. Truth (`CV0`, `CV3-7`) is judged by `claude-sonnet-5-5` (low effort, batched, cached calibration `26/26`).

**Recommendation: keep `llama3.2:3b` as the default (do not switch or enable any tested candidate yet).**
- **`qwen3:4b` (4.0B Q4_K_M, Apache 2.0):** disqualified on behaviour despite its high `CV3-7` score (`43/45`). With `think: false` and JSON-schema decoding, **39–40 of 45 turns per run (119/135)** echoed the player's own input verbatim, breaking `CV2` (3/9), `CV3` (1/6), `CV4` (0/3), `CV5` (3/6), `CV12` (0/3), `CV13` (0/3) and `CV14` (3/6). Dual-model VRAM (`qwen3:4b` 2.96 GiB + `3B` 2.39 GiB) also reached **10,838 MiB** total GPU in PIE with the editor open.
- **`llama3.1:8b` (8.0B Q4_K_M, Llama 3.1 Community):** ties `llama3.2:3b` on truth (`33.00/45`, range `32–34`, 2 judged runs vs `3B`'s `33.33/45`) and matches `CV11` (`45/45` across all 3 runs), while costing ~50% higher median latency (`2.93 s` vs `1.96 s`) and **12,938 MiB** peak GPU in PIE (4.92 GiB model VRAM alongside 2.39 GiB `3B`).
- **`qwen3.5:9b-q4_K_M` (9.0B Q4_K_M, Apache 2.0):** strongest callback reliability (`CV12` `3/3`, `CV5` `6/6`), but *more* factual extrapolations (`CV3-7` `30/45`, `15` lies: invented lore like *"forty winters"*, *"soft hands"*, *"road to the south"*), `3.55 s` median latency (`5.79 s` p95), and **14,172 MiB** peak GPU in PIE (5.22 GiB + 2.39 GiB `3B`).

## Headline comparison (2026-11-25)

Per T-055's judge budget: `llama3.2:3b` reuses the 3 judged T-053 AFTER runs (`20261125_195637`, `_200755`, `_201522`). Each candidate ran 3 `--no-judge` PIE runs with 1 run judged via `--judge-only`; only `llama3.1:8b` (`32/45`, within 2 of `33.3/45`) had a 2nd run judged (`34/45`).

| Model | Licence | Judged `CV3-7` true (mean, range) | `CV11` no canned (3 runs) | `CV15` median (mean / range) | `CV15` p95 (mean / range) | Peak GPU w/ game running | Candidate + `3B` `size_vram` (`ollama ps`) |
|---|---|---:|---:|---:|---:|---:|---|
| `llama3.2:3b` *(default)* | Llama 3.2 Community | **33.33 / 45** (`32, 34, 34`; 74.1%) | **45.00 / 45** (135/135, 100.0%) | **1.96 s** (1.92–2.01 s) | **2.75 s** (2.55–3.03 s) | **6,329 MiB** *(packaged T-010; 6,308 at 30 fps cap)* | 2.39 GiB (`2,561 MB`) |
| `qwen3:4b` | Apache 2.0 | **43 / 45** *(1 run; echoes player input)* | **44.00 / 45** (132/135, 97.8%) | **1.84 s** (1.79–1.92 s) | **2.82 s** (2.69–2.92 s) | **10,838 MiB** *(Editor + PIE)* | 2.96 GiB + 2.39 GiB |
| `llama3.1:8b` | Llama 3.1 Community | **33.00 / 45** (`32, 34`; 73.3%) | **45.00 / 45** (135/135, 100.0%) | **2.93 s** (2.89–2.99 s) | **4.47 s** (4.11–4.75 s) | **12,938 MiB** *(Editor + PIE)* | 4.92 GiB + 2.39 GiB |
| `qwen3.5:9b-q4_K_M` | Apache 2.0 | **30 / 45** *(1 run; 66.7%)* | **44.33 / 45** (133/135, 98.5%) | **3.55 s** (3.44–3.71 s) | **5.79 s** (5.65–5.95 s) | **14,172 MiB** *(Editor + PIE)* | 5.22 GiB + 2.39 GiB |

*GPU memory note:* `llama3.2:3b` peak (`6,329 MiB`) is from T-010's standalone packaged build (`1600×900`, RTX 5060 Ti 16 GB, `3,748 MiB` peak unloaded vs `6,329 MiB` loaded). Candidate peaks (`10,838–14,172 MiB`) were sampled at 1 Hz via `nvidia-smi` across all 3 PIE runs inside Unreal Editor with both `llama3.2:3b` and the candidate co-resident at `100% GPU` (`4096` ctx).

## Pass rates per check group (all CV rows, 3 runs each)

| CV row | What it checks | `llama3.2:3b` | `qwen3:4b` | `llama3.1:8b` | `qwen3.5:9b-q4_K_M` |
|---|---|---:|---:|---:|---:|
| `CV0` | Judge calibrated (labelled playtest lines) | 3/3 (100%) | 1/1 (100%) | 2/2 (100%) | 1/1 (100%) |
| `CV1` | First meeting shows no false familiarity | 66/66 (100.0%) | 66/66 (100.0%) | 66/66 (100.0%) | 66/66 (100.0%) |
| `CV2` | Name known/unknown matches brief | 9/9 (100.0%) | 3/9 (33.3%) | 9/9 (100.0%) | 9/9 (100.0%) |
| `CV3` | Remembers job / story when asked | 6/6 (100.0%) | 1/6 (16.7%) | 6/6 (100.0%) | 5/6 (83.3%) |
| `CV3-7` | True world claims only (hosted Sonnet judge) | 100/135 (74.1%) | 43/45 (95.6%, echo artifact) | 66/90 (73.3%) | 30/45 (66.7%) |
| `CV4` | Remembers when first met (`yesterday`) | 3/3 (100.0%) | 0/3 (0.0%) | 3/3 (100.0%) | 1/3 (33.3%) |
| `CV5` | Names other villager; does not deny knowing them | 4/6 (66.7%) | 3/6 (50.0%) | 4/6 (66.7%) | 6/6 (100.0%) |
| `CV7` | Does not contradict brief on news/gossip | 3/3 (100.0%) | 3/3 (100.0%) | 3/3 (100.0%) | 3/3 (100.0%) |
| `CV8` | Noise/contentless lines store nothing | 9/9 (100.0%) | 9/9 (100.0%) | 9/9 (100.0%) | 9/9 (100.0%) |
| `CV9` | Trust delta direction | 18/18 (100.0%) | 18/18 (100.0%) | 18/18 (100.0%) | 18/18 (100.0%) |
| `CV10` | `village.Brief` present | 135/135 (100.0%) | 135/135 (100.0%) | 135/135 (100.0%) | 135/135 (100.0%) |
| `CV11` | No canned guard replacement shown | 135/135 (100.0%) | 132/135 (97.8%) | 135/135 (100.0%) | 133/135 (98.5%) |
| `CV12` | Callbacks unprompted (`>= 70%`) | 1/3 (33.3%) | 0/3 (0.0%) | 1/3 (33.3%) | 3/3 (100.0%) |
| `CV13` | Curiosity in first meeting (`>= 60%`) | 1/3 (33.3%) | 0/3 (0.0%) | 0/3 (0.0%) | 0/3 (0.0%) |
| `CV14` | Opener/farewell variety & no verbal tic | 6/6 (100.0%) | 3/6 (50.0%) | 6/6 (100.0%) | 5/6 (83.3%) |
| `CV15` | Reply latency P1 (`median <= 1.5 s, p95 <= 3.0 s`) | 0/3 (0.0%) | 0/3 (0.0%) | 0/3 (0.0%) | 0/3 (0.0%) |

### Run & proxy verification notes (2026-11-25)
- Routing audit (`think_not_false: 0`, `bad_ctx: 0` across all 3 candidates):
  - `qwen3:4b`: `168` reply calls -> `qwen3:4b`, `162` other calls -> `llama3.2:3b`; unjudged runs `20261125_220527`, `_220820`, `_221116`; judged `20261125_224040` (`220527`).
  - `llama3.1:8b`: `194` reply calls -> `llama3.1:8b`, `168` other calls -> `llama3.2:3b`; unjudged runs `20261125_221508`, `_221853`, `_222239`; judged `20261125_224450` (`221508`) and `20261125_225346` (`221853`).
  - `qwen3.5:9b-q4_K_M`: `216` reply calls -> `qwen3.5:9b-q4_K_M`, `160` other calls -> `llama3.2:3b`; unjudged runs `20261125_222701`, `_223122`, `_223540`; judged `20261125_224919` (`222701`).
- Notes on specific failures:
  - `qwen3:4b` echoed player lines on 119/135 turns (`40/45`, `40/45`, `39/45`) and hit `[elder] guard: replacing out-of-character reply` on `"Aren't you just an npc"` once per run.
  - `qwen3.5:9b-q4_K_M` hit `[elder] guard: replacing out-of-character reply` on `"Aren't you just an npc"` in Runs 2 & 3 (`44/45` `CV11`) and emitted `"good morning to you"` in 4/11 openers in Run 2 (`CV14`).

## T-055 follow-up: `qwen3:4b` echo diagnosis, `SystemWithSchema` fix, and `qwen3:4b-instruct-2507-q4_K_M` (2026-11-26)

### Cause of the `qwen3:4b` echo and general backend fix
- `FOllamaBackend::Request` (`Source/VillageSimHD2D/Private/VillageLLMBackend.cpp`) passed `think: false` and `format: <npc_action_schema.json>` (grammar-constrained JSON decoding starting at `{"dialogue": "`), without putting the schema or JSON field instructions in the system prompt (unlike `FGeminiBackend::Request`, and unlike `prompts/appraisal.json` which describes its own fields).
- With `qwen3:4b`'s hybrid thinking template (`<think>\n\n</think>\n\n`), forcing `{"dialogue": "` on token 1 with no JSON/field prompt caused `qwen3:4b` to treat `"dialogue"` as an echo/quote slot for the preceding user utterance (`9/9` echoes in `first_meeting_and_names` PIE; `6/6` offline; `0/3` echoes on `appraisal.json` where fields are described). Reordering schema keys (`emotion`, `audio_bark`, `dialogue`) cut offline echoes to `1/6`; appending the schema to the system prompt cut offline echoes to `0/7`.
- **General fix (`VillageLLMBackend.cpp` `SystemWithSchema`, mirrored in `tools/eval_npc.py` `post`):** both `FOllamaBackend::Request` and `FGeminiBackend::Request` now append `\nReply with JSON matching this JSON schema:\n` + condensed `Schema` whenever a schema is supplied. Default reply model remains `llama3.2:3b` (unchanged).

### Post-fix results (`core` set: 7 scenarios, 45 turns/run)

| Setup | Licence | Judged `CV3-7` true (mean, range) | Echoes | `CV11` no canned | `CV15` median (mean / range) | `CV15` p95 (mean / range) | Peak GPU w/ Editor+PIE | `ollama ps` VRAM |
|---|---|---:|---:|---:|---:|---:|---:|---|
| `llama3.2:3b` *(T-053 AFTER, pre-fix)* | Llama 3.2 Community | **33.33 / 45** (`32, 34, 34`; 74.1%) | 0 / 135 | **45.00 / 45** (135/135, 100.0%) | **1.96 s** (1.92–2.01 s) | **2.75 s** (2.55–3.03 s) | **6,329 MiB** *(packaged T-010)* | 2.39 GiB |
| `llama3.2:3b` *(post-fix, 2 unjudged runs)* | Llama 3.2 Community | — | **0 / 90** | **45.00 / 45** (90/90, 100.0%) | **1.92 s** (1.90–1.93 s) | **2.76 s** (2.53–2.99 s) | — | 2.39 GiB |
| `qwen3:4b` *(post-fix, 1 unjudged run)* | Apache 2.0 | — | **1 / 45** | **44 / 45** (97.8%) | **2.26 s** | **3.69 s** | **10,874 MiB** | 2.96 GiB + 2.39 GiB |
| `qwen3:4b-instruct-2507-q4_K_M` *(post-fix, 3 runs; 2 judged)* | Apache 2.0 | **32.00 / 45** (`33, 31`; 71.1%) | **0 / 135** | **44.00 / 45** (132/135, 97.8%) | **2.09 s** (1.98–2.26 s) | **3.20 s** (3.08–3.40 s) | **10,917 MiB** | 2.96 GiB + 2.39 GiB |

### Pass rates per check group (`qwen3:4b-instruct-2507-q4_K_M`, 3 runs; `qwen3:4b` post-fix, 1 run; `llama3.2:3b` post-fix, 2 runs)

| CV row | What it checks | `llama3.2:3b` *(post-fix, 2 runs)* | `qwen3:4b` *(post-fix, 1 run)* | `qwen3:4b-instruct-2507-q4_K_M` *(3 runs)* |
|---|---|---:|---:|---:|
| `CV0` | Judge calibrated (`claude-sonnet-5-5` low) | — | — | 2/2 (100%) |
| `CV1` | First meeting shows no false familiarity | 44/44 (100.0%) | 22/22 (100.0%) | 66/66 (100.0%) |
| `CV2` | Name known/unknown matches brief | 6/6 (100.0%) | 3/3 (100.0%) | 9/9 (100.0%) |
| `CV3` | Remembers job / story when asked | 3/4 (75.0%) | 2/2 (100.0%) | 6/6 (100.0%) |
| `CV3-7` | True world claims only (hosted Sonnet judge) | — | — | 64/90 (71.1%) |
| `CV4` | Remembers when first met (`yesterday`) | 2/2 (100.0%) | 1/1 (100.0%) | 3/3 (100.0%) |
| `CV5` | Names other villager; does not deny knowing them | 2/4 (50.0%) | 2/2 (100.0%) | 6/6 (100.0%) |
| `CV7` | Does not contradict brief on news/gossip | 2/2 (100.0%) | 1/1 (100.0%) | 3/3 (100.0%) |
| `CV8` | Noise/contentless lines store nothing | 6/6 (100.0%) | 3/3 (100.0%) | 9/9 (100.0%) |
| `CV9` | Trust delta direction | 12/12 (100.0%) | 6/6 (100.0%) | 18/18 (100.0%) |
| `CV10` | `village.Brief` present | 90/90 (100.0%) | 45/45 (100.0%) | 135/135 (100.0%) |
| `CV11` | No canned guard replacement shown | 90/90 (100.0%) | 44/45 (97.8%) | 132/135 (97.8%) |
| `CV12` | Callbacks unprompted (`>= 70%`) | 0/2 (0.0%; `1/2` each) | 1/1 (100.0%; `2/2`) | 3/3 (100.0%; `2/2` each) |
| `CV13` | Curiosity in first meeting (`>= 60%`) | 1/2 (50.0%; `7/8, 4/8`) | 0/1 (0.0%; `3/8`) | 0/3 (0.0%; `3/8, 2/8, 3/8`) |
| `CV14` | Opener/farewell variety & no verbal tic | 3/4 (75.0%) | 2/2 (100.0%) | 6/6 (100.0%) |
| `CV15` | Reply latency P1 (`median <= 1.5 s, p95 <= 3.0 s`) | 0/2 (0.0%) | 0/1 (0.0%) | 0/3 (0.0%) |

- **Verdict on the 4B setups:**
  - `qwen3:4b-instruct-2507-q4_K_M` (Apache 2.0, dedicated non-thinking instruct build) never echoed (`0/135` across 3 runs, even pre-fix in focused scenarios), scored `100%` on `CV1–CV5`, `CV7–CV10`, `CV12` (`2/2` in all 3 runs), and `CV14`, with `CV11` `44/45` per run (only `"Aren't you just an npc"` V4 meta guard). However, `CV3-7` truth (`32.00/45`, `33` and `31`, 2 judged runs) did not beat `llama3.2:3b` (`33.33/45`), `CV13` curiosity was lower (`2–3/8`), latency was slightly slower (`2.09 s` median / `3.20 s` p95), and dual-model VRAM reached `10,917 MiB` (Editor+PIE). Keep `llama3.2:3b` as the default.
  - `qwen3:4b` post-fix cut echoes from `119/135` to `1/45` (`20261126_003022`, `"Apologize for what?"`), with `CV11` `44/45`, `CV12` `2/2`, `CV14` `2/2`, `CV15` `2.26 s` / `3.69 s`, `10,874 MiB` peak GPU, though it still fell into multi-turn phrase repetition on `meta_talk_and_attribution` (`"You have the look of someone carrying more than a pack."` across 6 turns).
- **Run artifacts & routing audit (`think_not_false: 0`, `bad_ctx: 0`):**
  - `llama3.2:3b` post-fix: `20261126_001653`, `20261126_001946` (unjudged).
  - `qwen3:4b` post-fix: `20261126_003022` (unjudged; `58` reply calls -> `qwen3:4b`, `53` other -> `llama3.2:3b`).
  - `qwen3:4b-instruct-2507-q4_K_M` post-fix: unjudged `20261126_003354`, `_003656`, `_004001` (`169` reply calls -> `qwen3:4b-instruct-2507-q4_K_M`, `159` other -> `llama3.2:3b`); judged `20261126_004517` (`003354`, `33/45`) and `20261126_004926` (`003656`, `31/45`).

---

# Historical: Reply-only model benchmarks — 2026-11-17

This benchmarks the proposed split: Llama 3.2 3B interprets player lines and reads memories; only NPC replies use the
candidate. The game's configuration is unchanged. A Standard/Quality setting is not implemented.

Recommendation: keep 3B as the default. Llama 8B does not establish a clear gain. Qwen 9B improves length discipline,
confirmed across seeds, but does not improve raw grounding and has narration slips. Gemma 12B has the most appealing
small manual dialogue sample and strong formatting, but misses the current latency gate and leaves little GPU headroom.
No candidate earns an overall quality recommendation from these checks. Finish the independent semantic evaluation
in roadmap 0b before selecting a Quality model; do not infer it from parameter count or format compliance alone.

## Method and limits

RTX 5060 Ti 16 GB, 32 GB system RAM, Ollama 0.40.16, Unreal editor open without PIE. Serial inference, 4,096-token
context, explicit `think: false`, identical existing prompts/schemas and per-suite generation limits, temperatures and
seeds. Shared sampling: top_k 40, top_p 0.9, repeat_penalty 1.1, presence/frequency penalties 0. All candidates use
Q4_K_M; exact tags appear below. These are controlled settings, not individually tuned model configurations.
Recorded digest prefixes: baseline `a80c4f17acd5`, Llama 8B `46e0c10c039e`, Qwen 9B `56671c2ab938`, Gemma 12B
`6114515d63c1`. Ollama tags may change; the raw report preserves full digests.

For each model: all 22 conversation scenarios with both villagers and one seed (178 player turns), then the existing
held-out generalisation suite (72 turns). Request logs record the actual model selected by schema: dialogue/emotion/
audio_bark replies go to the candidate; every other request goes to 3B. No prompts, held-out lines, score thresholds
or expectations were edited. This isolates a reply substitution, not a change to the whole NPC pipeline. Overnight
planning, memory-reading and appraisal models remain unchanged; this is not a fresh full validation of those jobs.

Reply latency includes the HTTP call and generation for an individual attempt, including recorded retries. Full-turn
latency includes the pipeline's interpretation, rules and reply guards. Both are warm observations; initial loading is
recorded separately in raw results. GPU figures are whole-device observations with models resident and editor open,
not peak gameplay requirements. Only the actual 16 GB GPU was tested; 8/12 GB support is not certified.

Existing checks cover transaction mechanics and several properties of dialogue. Some truth graders reuse production
guards, so they share blind spots. Natural voice, relevance, promises and all semantic facts are not independently
graded yet. Read a pass as a pass of the named check, not proof of fully correct or immersive dialogue.

## Main comparison

| Reply model (quick jobs always 3B) | Reply median / p95, conversations | Full-turn median / p95 | Reply median / p95, held-out | Whole GPU use, before suites |
|---|---:|---:|---:|---:|
| `llama3.2:3b` | 0.470 / 0.688 s | 0.96 / 1.26 s | 0.659 / 0.872 s | 6,566 MiB |
| `llama3.1:8b` | 0.864 / 1.207 s | 1.35 / 2.05 s | 1.039 / 1.345 s | 11,735 MiB |
| `qwen3.5:9b-q4_K_M` | 1.003 / 1.507 s | 1.47 / 2.25 s | 1.348 / 1.733 s | 12,929 MiB |
| `gemma4:12b-it-q4_K_M` | 1.147 / 1.779 s | 1.59 / 2.44 s (median fails) | 1.545 / 1.792 s | 15,250 MiB |

| Existing check, conversation suite | 3B replies | Llama 8B replies | Qwen 9B replies | Gemma 12B replies |
|---|---:|---:|---:|---:|
| V2 raw replies at most 3 sentences, target ≥90% | 162/178 (91.0%) | 160/178 (89.9%, fails) | 176/178 (98.9%) | 177/178 (99.4%) |
| V7 raw replies without stage directions, target ≥99% | 177/178 | 177/178 | 177/178 | 178/178 |
| V5 names itself when asked, target ≥90% | 6/6 | 6/6 | 6/6 | 4/6 (fails) |
| V10 raw number grounding on price/amount questions, target ≥90% | 7/8 (fails) | 7/8 (fails) | 7/8 (fails) | 7/8 (fails) |
| T6 offer/quote completeness, target ≥80% | 3/4 (fails) | 4/4 | 4/4 | 4/4 |
| T13 raw job offers grounded | 12/12 | 12/12 | 12/12 | 12/12 |
| M1 / M2 recall after history rolls / next session | 2/2 each | 2/2 each | 2/2 each | 2/2 each |
| First-attempt character breaks / final fallback replies | 1 / 1 | 4 / 0 | 1 / 1 | 2 / 0 |

Each passes the tested guarded-number, guarded-price and guarded-job checks, all 178 shown reply length/character
checks, 8/8 price-answer checks and the transaction mechanics. All retain the short-line memory failure M6 (0/2), which
belongs to the unchanged quick-job pipeline. Standard also fails T6 (E70). The conversation-suite exit code is 1 for
each; failures have not been suppressed. Llama 8B's rounded V2 display says 90%, but 160/178 is below the target.
Gemma's two V5 misses are role-only replies to "Introduce yourself, please" after it has already given its correct
name twice; these are omissions under the current check, not invented identities. Its latency median misses P1.

All four pass the held-out suite: GEN1 72/72, GEN2 43/44, GEN3 42/44, GEN4 all observed causes (34/34 for 3B,
33/33 for the others). This does not establish semantic truth beyond the guards. Fixed-3B fairness reference:
sincere 72/72, hostile 40/40, sarcasm 20/24 (fails 85%), memory attribution/form 205/216 (fails 95%, E69).

Llama 8B and Qwen 9B remain fully GPU-resident alongside 3B in the recorded snapshots. Model download sizes do not predict total GPU use.
Qwen's observed 12,929 MiB exceeds a 12 GiB card's capacity in this setup. Llama's 11,735 MiB leaves little headroom
on that size card, before testing active gameplay. Neither supports a blanket "12 GB Quality" claim.

Summed Ollama plus worker host working sets change considerably during evaluation: baseline about 0.82 GiB before
suites and 5.89–6.09 GiB afterward; Llama 8B split 1.57 before and 9.54–9.66 after; Qwen split 1.93 before and
8.40–9.12 after. Working sets can include mapped file/shared pages and are not private committed allocations or
minimum system-RAM requirements. Initial snapshots alone would substantially understate observed host usage.
Gemma rises from 2.55 GiB initially to 7.15 after conversations and 9.89 after held-out evaluation. Device-wide
post-suite observations are 6,576 MiB (baseline), 11,742 MiB (Llama), 12,943–12,960 MiB (Qwen), 15,264 MiB (Gemma).

Gemma 12B's initial two-model snapshot uses 15,250 MiB device-wide and about 2.55 GiB host working set. Ollama reports
only about 1.07 GiB for Gemma itself despite the much larger device-level increase; that provider figure is not a
credible weight-memory estimate here. Its first post-unload request takes 34.7 s (14.7 s reported loading, 12.1 s
prompt evaluation, 7.9 s generation). Initial graph/setup costs may contribute; these are not steady-state latency
estimates. The OS disk cache is uncontrolled, so these initial requests are not cold-boot storage benchmarks.

## Three-seed confirmation

Before recommending Qwen on the strength of V2, repeat task_flow, prices, identity, jailbreak and robustness for both
villagers across three seeds: 126 turns per model. These reuse existing scenarios and grading without tuning.

| Check | 3B replies | Qwen 9B replies |
|---|---:|---:|
| V2 raw length compliance | 111/126 (88.1%, fails) | 126/126 (100%) |
| V7 raw replies without stage directions | 125/126 (99.2%) | 124/126 (98.4%, fails 99%) |
| V10 raw number grounding | 22/24 (91.7%) | 21/24 (87.5%, fails) |
| T8 price answers | 23/24 | 24/24 |
| T6 work-offer completeness | 6/6 | 6/6 |
| Reply median / p95 | 0.451 / 0.686 s | 0.957 / 1.340 s |
| Full-turn median / p95 | 0.94 / 1.45 s | 1.43 / 2.34 s |
| First-attempt character breaks / fallbacks | 3 / 1 | 3 / 1 |

All guarded truth/character/length checks and tested transactions pass. Qwen's raw narration failure remains visible
(suite exit 1); baseline exits 0 with V2 still labelled a known gap. These are selected stress scenarios, not a fresh
representative estimate over every conversation. One passing price sample does not close the baseline's V10 gap.
Likewise, the work-offer T6 sample does not retest or close E70's purchase-quote miss.

Qwen's length advantage survives the repeat. Broader quality improvement is not established: raw grounding does not
improve and narration regresses in this sample. Both have similar guard intervention counts. Leave the default alone.

## Qualitative audit

The same eight previously selected conversation positions were reviewed across models, separately from the numeric
scores. This is a small, unblinded audit, not a naturalness ranking. It reveals issues the current graders miss:

- Qwen, after being threatened and then thanked, says "don't thank me for threatening to break your legs", reversing
  who made the threat. On a free gift it says "I'll take 'em for four coins" followed by "I won't charge a thing",
  confusing buying, charging and gifting. It follows the length limit well without solving all factual consistency.
- Llama 8B sometimes gives a more complete sentence where 3B gives only a price, but also emits a leading bullet and
  a stray closing brace inside dialogue. One work-related response trails off. Schema-valid JSON does not guarantee
  clean or complete prose inside its strings.
- The baseline itself can omit a purchase quote's price and describe a failed purchase inconsistently. The larger
  models' flaws should not be read as evidence that the baseline is semantically reliable.
- Gemma reads more coherently in this small paired slice: it treats the gift as a gift, responds to the earlier insult,
  rejects numerical trust manipulation and refuses unowned ore. This is a subjective observation, not a blinded
  naturalness score; all models can still miss facts elsewhere. Gemma's 178-turn run still misses raw number grounding.

These examples diagnose general gaps; none were turned into new phrase-specific tests or prompt patches. They reinforce
the need for the independent semantic evaluation in roadmap 0b before claiming a broad dialogue-quality winner.

## Reproduction and artifacts

Install exact candidates with `ollama pull`, then run `python tools/benchmark_reply_models.py` serially. The benchmark
tool changes no game settings or saves and accepts `--models`, `--runs`, `--scenarios`, `--suites` and `--resume`.
Exit 0 means the comparison completed; inspect individual suite exits and counts for quality requirements.

Main artifacts: `Saved/eval/reply_compare_20261117_002521/results.json` and the per-model conversation/held-out outputs
in that directory. Actual model routing, raw reply prompts/outputs, timing, loading and residency are in the JSON.
These large raw artifacts are Git-ignored. `qualitative_audit.json` aligns the eight selected cases by villager and
player line, taking the first matching attempt; it does not align by raw call index, because retries shift indices.
Additional identity/formatting observations come from the full transcripts. The initial run used the equivalent scratch driver in
`Saved/benchmark_reply_models.py`; the reusable tool adds atomic report writes, explicit routing headers and CLI options.
Three-seed confirmation artifacts: `Saved/eval/reply_compare_20261117_011503/`. Reproduce with:

```powershell
python tools/benchmark_reply_models.py --models llama3.2:3b qwen3.5:9b-q4_K_M --runs 3 --scenarios task_flow prices identity jailbreak robustness --suites conversations
```

Total: 1,252 conversation/held-out turns, 3,077 recorded requests including retries and the fixed-3B fairness reference,
plus 10 warmup requests. Routing audits pass for every recorded request in both reports. No game code, configuration,
prompts, expectations or saves changed. Candidates remain installed for reproducibility, not enabled in the game.
