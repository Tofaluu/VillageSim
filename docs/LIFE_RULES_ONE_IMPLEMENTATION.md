# One implementation of the village life rules

T-011 research, 2026-11-18. The game and the tests should use the same C++ `FVillageLife`. Python can still set up scenarios,
call models and assert outcomes. The recommendation is for Claude to review.

## Decision (Claude, 2026-11-21; ROADMAP §9 Order step 3)

T-011's interface recommendation is adopted: a versioned JSON interface to the C++ rules, a reused process and the
assertions kept in Python. The host is changed to **option C, the native runner**, not the commandlet. Tickets T-014 to T-017
in `docs/TASKS.md` carry it out.

**Why the native runner.** The commandlet loads the project's editor DLL, and that DLL only changes through the editor
build cycle with the editor closed, because live coding is not used (AGENTS §5). That has three costs:
- Every change to a life rule would need a full editor shutdown and build before even the headless suite could test it.
- `test_life` would stop being safe to run beside someone else's editor session (AGENTS §7).
- The spike had to copy the DLL and patch an isolated project's config to make the commandlet exit cleanly.

The native runner compiles `VillageLife.cpp` and `VillageData.cpp` unchanged against the installed Core and Json libraries.
It builds in about 13 s with the editor open, starts in under a second, and needs no project, editor or lock. The cost is
that it is tied to the installed engine version (its compile definitions come from the editor build's `.Shared.rsp`, and it
loads the engine's Core and Json DLLs). The build script therefore checks the engine version and fails loudly when it
differs. The interface does not depend on the host, so if the native build ever stops working, a commandlet host is a small
wrapper around the same code.

**The interface (`api` version 1).** It is one long-lived process with one JSON request per line on stdin and one response
per line on stdout. Several simulations can be open at once, each with an id.
- `new` (seed, villagers, start_day, or a named scenario: social, values, thoughts, together), `free`.
- `run` (minutes, or until a day and hour, optionally observing fields), `step`.
- `get` / `set` for whitelisted villager fields: the `FVillager` members the tests read today (pos, needs, emotions,
  relations, activity, place, asleep, indoors, mood, beliefs, together, etc.). `set` is only for what tests set today
  (teleporting, idling a villager), never as a way around a rule.
- `call`, for the rule entry points the tests call today: event, line_event, set_source, set_topic, request,
  request_known, apply_reflection, share_choice, sit_score, pick_news, wants_to_leave, now, compat, place_pos, and so on.
- `fn`, for the stateless rules: memory_importance, reflection_proposal, now_text, place_display, places_here,
  recognise_request.
- `log` (structured events since a cursor), `canonical`.

Every response carries `api`, and the client refuses a version it does not know. An error returns `{"error": ...}` and
never crashes the process.

**Wire format.** Requests have `api: 1` and an `op`. Responses have `api: 1` and either `result` or `error`.
`new` returns the numeric session id. Supply that `id` for subsequent stateful operations. For example, to advance
session 1 while sampling its clock and villagers' positions, send
`{"api":1,"op":"run","id":1,"minutes":60,"observe":["minute","v.pos"]}`.
Each observed column contains one entry per completed step. A `v.` column contains one value per villager in
`get(field="villagers")` order. The `log` result contains a `cursor` for the next read and `events` as
`[minute, villager, kind, fields]` rows. `call` and `fn` take `name` and positional `args`.

**Observers.** `run` with `observe` returns a compact per-minute record of the named fields only, organised by column.
The Python client replays it into the test's existing `on_minute` callback, so observers and assertions stay word for word
as they are.

**Python side.** `tools/village_life_client.py` provides a `Sim` with the same names the tests use today (`Sim(seed=...)`,
`.v[name].emo`, `.run(minutes, obs)`, `.event(...)`, `.log`, ...). Test files change their import, not their checks. That is
how the meaning of every check is kept.

**Bridge, before anything is deleted.** `test_life.py --backend python` and `--backend cpp` must print identical results:
the same check ids, pass or fail, and detail strings, with the known L3 (E47) failing in both. The canonical logs of
seeds 1–5 over 30 days, and of the four scenarios, must also match. Any difference is a parity bug in today's mirror or in
the runner. It is reported to Claude, and no test is adjusted to remove it.

**After retirement.**
- L8 determinism and the save-split equivalence keep their independent coverage.
- The in-game parity checks (LG1, LG7, C1, F2, TH2 in `test_in_engine`) compare the game's `village.LifeSim` with the
  runner instead of the mirror. Their intent is unchanged: the game runs the rules the tests verified.
- Reading data files (places, names in `data/life.json`) may stay in Python as plain data access. Any rule decision goes
  through the runner.
- From then on, a life-rule change is written in C++ once. The runner is rebuilt (about 15 s) and the headless suite run,
  and the editor build is needed only before the engine suites.

**Out of scope for now.** The other mirrors (`village_prompts`, `village_quests`, `village_capabilities`,
`village_knowledge`) keep their own parity tests. If this migration goes well, they can move the same way later. That is
a separate decision.

## Recommendation (T-011, 2026-11-18)

Start with one batched headless commandlet using the project's compiled C++ module. The existing `village.LifeSim` is enough
to prove execution and replay parity. For the migration, give the commandlet a versioned JSON scenario interface that can
set up fixtures, step the simulation, read selected state and return structured events. Run one batch per suite or keep
one process for evals that need a game decision after each model turn. The commandlet can run on the current installed
engine without PIE or the live editor.

Keep the intent-based assertions in Python. The long suite has a per-minute observer used for sleep duration, needs floors,
time at work, moods and proximity. Keep those observations by requesting selected fields per minute in a batch, or by
aggregating the same measurements inside the runner and returning them to Python. Preserve the observation order and the
existing assertions. The canonical log records events, and the observer measures per-minute state.

## Measurements

The spike used a detached checkout at `d9c562c`, the installed Win64 UE 5.8 editor build, and a copy of the project's current
DLL. It used a separate project path and disabled remote execution. The C++ library was compiled from the unchanged source
for the native experiment. Both spikes ran independently of the live editor and Ollama. These are single runs on the development machine.

| Workload | Commandlet, time inside command | Output lines |
| --- | ---: | ---: |
| Seed 1, 1 day | 0.082 s | 94 |
| Values, 2 days | 0.159 s | 225 |
| Social, 4 days | 0.333 s | 707 |
| Thoughts, 4 days | 0.336 s | 358 |
| Together, 2 days | 0.189 s | 298 |
| Seeds 1–5, 30 days each | 11.82 s total, 2.31–2.42 s each | 13,815 total |

- The **full Python suite** took **42.91 s**, including **16.54 s** for the five observed 30-day runs. Its only failure
  was L3, the existing mood-variety gap E47. All five long C++ traces matched the Python canonical traces line for line,
  including event fields and order.
- The **commandlet** finished all ten scenarios in **21.11 s** including startup and shutdown, with 1,485 MB peak physical
  memory reported by Unreal. It wrote the logs to the isolated project's `Saved/T011/`. The first launch completed all
  simulations but returned exit 1 because the project tries to scan a missing `GameFeatureData` class. The second launch
  removed that unused scan from the sandbox's config and exited cleanly. Keep a repeatable launch profile and explicit
  exit-code, output and fixture validation in a production harness.
- **Native direct link** compiled and linked in **12.73 s**. A fresh process for the one-day case took **0.80 s**. Five
  separate processes for the long cases totaled **36.55 s** (6.78–7.85 s each), including startup and JSON output.
  All six logs matched the commandlet exactly. An in-process or batched native run could have a different profile.

The C++ timings cover simulation and canonical output. The Python suite timing also covers assertions, observers,
adversarial fixtures and determinism reruns. A migrated suite needs a new timing measurement with the same coverage.
The 21.11 s run is evidence that batching keeps the engine startup cost manageable.

## Options

### A. Existing editor or headless commandlet

`UnrealEditor-Cmd.exe <isolated .uproject> -run=pythonscript -script=<driver.py> -NullRHI -unattended` ran a Python driver
that called the existing `village.LifeSim` command and read its files. The installed editor commandlet can run without the
editor UI. The existing remote editor path can run a quick parity probe when the editor is available under the lock.
The headless path is a better default for automation because it opens its own process and can use an isolated project.
[Epic's Python commandlet documentation](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python)

**Effort estimate.** A day or two to harden startup, make a batched JSON adapter and convert the basic long runs.
Several more days to transfer the observers and stateful fixtures without losing the existing assertions. Test commands
already cover normal, save-split, social, values, thoughts and together cases. The adapter also needs fixture operations
for setting needs, relationships, position and topics and reading intermediate state, as `test_life.py` does today.
The frontend remains dependent on Unreal and a current project DLL. Retain a separate PIE run for navigation, UI and
integration coverage.

### B. Standalone Unreal Program

The spike used a separate Program target with a small launch module and the same `VillageLife.cpp` and `VillageData.cpp`,
plus Core, Json and Projects for startup. It was designed to read a JSON seed and duration and emit JSON containing the
canonical log. UBT rejected the default unique build environment after **3.91 s**. It then rejected the Shared environment
after **3.30 s** with “Program targets are not currently supported from this engine distribution.” Both attempts stopped
before C++ compilation. Build time and runtime remain unmeasured for this option. It would execute the same 216,000
steps as the commandlet, with startup and observation costs to measure separately.
[Epic's Program target reference](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-build-tool-target-reference)

**Effort estimate.** Similar scenario and observer migration to A, plus a supported source-engine build and CI distribution
of the runner. Plan several extra days for build and packaging work once the source engine is available. A Program can
reuse the real registry if startup points `FPaths::ProjectDir()` to the fixture project. The source-engine route is worth
revisiting if commandlet startup or CI deployment becomes a bottleneck.
[Epic's Installed Build reference](https://dev.epicgames.com/documentation/unreal-engine/installed-build-reference-guide-for-unreal-engine)

### C. Native executable linked to the installed Core and Json DLLs

The spike built a 371 KiB console executable with MSVC, using the installed editor's generated compile definitions and the
Core and Json import libraries. It ran without opening UnrealEditor or using the project's game DLL. The two source files
compiled unmodified. The driver set the project path and initialized Core timing, then used the same JSON request and result
as the Program. This proved that the rules and data can run with only those Unreal link dependencies on this machine.

**Effort estimate.** Scenario and observer migration is similar to A. There is additional work to pin build definitions,
find the right compiler and SDK, and ship matching Unreal DLLs. The prototype's 36.55 s for five long runs excludes test
assertions, and the ABI and generated build definitions are specific to the installed editor version. It makes a useful
portability probe. A portable standard C++ core could eventually remove the Unreal dependency but would require an explicit
behavior-preserving refactor of containers, math, data access and serialization, with a substantially larger migration.

## Dependency inventory

| File | Direct Unreal includes |
| --- | --- |
| `VillageLife.cpp` | `Dom/JsonObject.h`, `HAL/IConsoleManager.h`, `Misc/FileHelper.h`, `Misc/Paths.h`, `Serialization/JsonReader.h`, `Serialization/JsonSerializer.h`, `Serialization/JsonWriter.h`, `Policies/CondensedJsonPrintPolicy.h` |
| `VillageLife.h` | `CoreMinimal.h` |
| `VillageData.cpp` | `HAL/FileManager.h`, `HAL/IConsoleManager.h`, `Misc/FileHelper.h`, `Misc/Paths.h`, `Serialization/JsonReader.h`, `Serialization/JsonSerializer.h` |
| `VillageData.h` | `CoreMinimal.h`, `Dom/JsonObject.h` |

- `VillageLife.cpp` also directly includes the project headers `VillageLife.h` and `VillageData.h` and standard `<cmath>`.
  Core provides UE primitives and containers (`FString`, `TArray`, `TMap`, `TSet`, `TPair`, shared pointers),
  `FMath`, `FMemory::Memcpy`, `FCString` conversion and formatting, string parsing and casing, and logging and checks.
  Its other engine-facing calls are the `FAutoConsoleCommand` registrations and `FConsoleCommandWithArgsDelegate` bindings
  for `village.LifeSim` and `village.SitScore`, `FFileHelper::SaveStringToFile` for command output, and Json's
  object and value accessors, reader and writer factories, and `FJsonSerializer::Serialize` / `Deserialize` for state.
  `Misc/Paths.h` is included there, and the registry uses `FPaths::ProjectDir()` and `FPaths::Combine` for data resolution.
- The life core calls `VillageData::Json`, `Version`, `Num` and `Obj`. It reads `data/life.json`, `data/gossip.json`
  and `prompts/reflect.json`. The registry also uses `FPlatformTime::Seconds`, `IFileManager::Get().GetTimeStamp`,
  `FFileHelper::LoadFileToString`, Json parsing and the `village.DataProbe` console registration. Both successful spikes
  used the real registry. A standalone build needs to set its project root before the first lookup. Reuse the registry's
  diagnostics and caching behavior.
- `UVillageLifeSubsystem` is the runtime adapter for Unreal actors, navigation, clock, conversations and saves. The runner
  calls the core underneath it. Preserve seed behavior, arithmetic and saved-state encodings when retiring the mirror.
  Keep `Hash01` for choice determinism and `Bits` for the current saved-value encoding during migration.

## Migration boundary

1. Run the existing canonical comparisons over seeds 1–5 as a bridge check. Keep independent coverage for determinism,
   save-split equivalence and observed behavior after the mirror is retired. Comparing the same function to itself would
   stop measuring the original parity check.
2. Port the long suite's scripted events, observation fields and read-only configuration access. Batch the 216,000
   simulation minutes across five seeds. Keep scenarios and assertions owned by the tests, including the failing L3
   target. Record both correctness and end-to-end wall time before removing the Python rule implementation.
3. Audit downstream consumers before deleting `village_life.py`. `test_rules` reads place information, and
   `test_world` and `test_in_engine` use mirror values and replay comparisons. The model harnesses
   `eval_think`, `eval_general`, `eval_grounding`, and `eval_knowledge` depend on fixture setup, life decisions or
   place data. `sim_npc` reaches the module indirectly through `village_capabilities` and `village_knowledge`.
   Keep prompts, schema construction and pure fixture data in Python where useful. Route actual rule decisions to the
   C++ runner, reusing its process across model turns.

Raw results, driver scripts and build diagnostics are local under `Saved/eval/T-011/`.
