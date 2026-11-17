# Reply-only model benchmarks — 2026-11-17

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
