# One implementation of the village life rules

T-011 research, 2026-11-18. The game and the tests should use the same C++ `FVillageLife`. Python can still set up scenarios,
call models and assert outcomes. The recommendation is for Claude to review.

## Recommendation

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
