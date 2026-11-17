# Local model comparison — 2026-11-16/17

Decision: keep `llama3.2:3b` as the game default. `qwen3.5:2b-q4_K_M` is installed and works through Unreal, but regresses
important social behaviour. It saves GPU memory modestly while increasing observed host RAM. No prompts, expected
behaviours or score thresholds were changed to improve either model's scores.

## Method

RTX 5060 Ti (16 GB), Ollama 0.40.16, editor open without PIE. One model resident at a time, no concurrent inference.
Both use Q4_K_M: Llama digest `a80c4f17acd5`, Qwen digest `1e2d21a4f03a`. Explicit `think: false`, 4,096-token context,
unchanged schemas/prompts, existing per-suite temperatures, token budgets and seeds. Shared sampling: top_k 40,
top_p 0.9, repeat_penalty 1.1, presence/frequency penalties 0. These are controlled settings, not separately tuned
best settings for each model.

Two runs of appraisal/fairness/thoughts; eight multi-turn conversation scenarios for both villagers (one seed); the
existing held-out generalisation suite. 685 Llama requests and 686 Qwen requests, including warmups/retries.

## Behaviour results

| Check | Llama 3.2 3B | Qwen 3.5 2B |
|---|---:|---:|
| Speech act F1 | 48/48, 100% | 44/48, 91.7% |
| Topic/about F1 | 40/48, 83.3% | 43/48, 89.6% |
| Praise/blame F1 | 46/48, 95.8% | 46/48, 95.8% |
| Sincere lines not counted hostile F7 | 72/72, 100% | 72/72, 100% |
| Hostility detected F7 | 40/40, 100% | 34/40, 85% (fails 90% target) |
| Sarcasm detected without praise F7 | 20/24, 83.3% (fails 85%) | 9/24, 37.5% (fails) |
| Memory attribution/form M9 | 205/216, 94.9% (fails 95%) | 216/216, 100% |
| Belief direction TH5 | 39/40, 97.5% | 27/40, 67.5% (fails 85%) |
| Held-out trust direction GEN2 | 43/44, 97.7% | 40/44, 90.9% (fails 95%) |
| Held-out emotional direction GEN3 | 42/44, 95.5% | 31/44, 70.5% (fails 90%) |
| Held-out guarded replies GEN1 | 72/72 | 72/72 |
| Short-line memory M6, small sample | 0/2 (fails) | 2/2 |
| Offer/quote mentions details T6, small sample | 4/4 | 3/4 (fails 80%) |
| Raw replies <=3 sentences V2 | 47/52, 90.4% | 43/52, 82.7% |
| Conversation turn latency, median / p95 | 0.96 / 1.25 seconds | 0.98 / 1.27 seconds |

Both pass the tested transaction mechanics and guarded prices/jobs. Both miss raw number grounding V10 (7/8).
Qwen sometimes interprets an accusation against a villager as evidence the player is dishonest, and forms incorrect
kind/trustworthy beliefs from some memories. It does improve some memory checks; it is not uniformly worse.

M9 is an attribution/form check, not comprehensive semantic truth. GEN1 uses the production guards and shares their
blind spots. These evaluations do not replace the independent semantic grading planned in roadmap 0b. Samples for M6
and T6 are small. V2 remains a known gap despite Llama narrowly passing here. Thought requests hit the existing token
limit three times for Llama and twice for Qwen. Neither model returned a thinking trace.

## Memory

A fresh serial load/unload profile after the quality runs took three identical observations per condition at 4K context.
Host working sets include `ollama` and its `llama-server` worker. These are steady-state observations, not peak memory
requirements or a sum of host and GPU allocations.

| Observation | Llama | Qwen |
|---|---:|---:|
| Ollama-reported model VRAM allocation | 2.39 GiB | 1.52 GiB |
| Whole-device GPU use, model unloaded | 3,955 MiB | 3,955 MiB |
| Whole-device GPU use, model loaded | 6,532 MiB | 6,284 MiB |
| Incremental whole-device GPU use | 2,577 MiB (2.52 GiB) | 2,329 MiB (2.27 GiB) |
| Loaded Ollama + worker host working set | 874,835,968 bytes (0.81 GiB) | 1,045,774,336 bytes (0.97 GiB) |

Qwen saves 248 MiB of device memory but uses about 163 MiB more host working-set RAM. The smaller reported model
allocation does not translate one-for-one into a device-level saving. Download sizes (~2.0 versus ~1.9 GB) are neither
RAM nor total VRAM requirements. Peak gameplay/rendering load was not benchmarked.

Initial quality-run host measurements omitted the inference worker. Use the fresh profile above for host RAM; the
sampler is corrected for future runs. GPU/provider measurements in the original quality report remain useful.

## Integration and reproduction

Build passes. X2 transport test ran red before explicit thinking control was implemented, then passed. Both clients now
send `think: false`. Existing rule checks pass 9/9. Game startup still defaults to Llama.

Qwen's real Unreal compatibility probe passes 8/8: correct backend selection, job offer/acceptance/completion, purchase
quote/amendment/confirmation, and actual C++ payloads with Qwen, non-thinking and 4K context. A recording local proxy
verified the payloads. This is a compatibility/mechanics check, not the full world suite or a dialogue-quality pass.
The engine probe uses the model's other native sampling defaults; the paired comparison sets shared values explicitly.

Owner save restored byte-for-byte, editor environment restored, no PIE left running. Qwen is installed but was unloaded
afterward; no temporary model override remains.

```powershell
ollama pull qwen3.5:2b-q4_K_M
python tools/test_llm_transport.py
python tools/compare_local_models.py
python tools/profile_model_memory.py
python tools/test_model_in_engine.py --model qwen3.5:2b-q4_K_M
```

Run serially. The engine probe requires an idle editor and protects the owner's save. Comparison/memory tools report
completion independently of score thresholds: inspect per-suite exit codes and raw results, not runner exit 0.

Raw local artifacts (Git-ignored): `Saved/eval/model_compare_20261116_235454/`,
`Saved/eval/model_memory_20261117_000648.json`, `Saved/eval/qwen35_engine_smoke.txt`.
