# How small local models behave: research and our own measurements

What is known about 4-9B local models on the jobs this game gives them (reading what a player's line means,
keeping to the game's state, saying given facts without inventing), from published work and from our own controlled
experiments. **Read before designing a change**; add findings as they come, each with its source or our measurement.
Ledger of what we tried: `docs/TRIED.md`. (Claude, started 2026-11-29.)

## Published findings

**Making the model state the current state in its output is what makes it follow state rules.** Kim et al. 2025,
"State-Inference-Based Prompting for Natural Language Trading with Game NPCs" (arXiv 2507.07203): an NPC trades in
free text; one call per turn outputs JSON with the last trading state, the new state, items and the reply. Compliance
with the confirm-before-sell rule over 88 dialogues: states and transitions explained 84.1%; plus the model writing
the previous state into its output 94.3% (+10.2, the largest single gain); plus being told to identify it first
97.7%. Being told to identify it without writing it did not help (77.3%). Caveats: cloud Gemini models only (2.0 /
2.5 Flash, 2.5 Pro), no 4-9B model tested, rules enforced by the prompt only, narrow metrics.
- **For us:** supports the restructure's core (the model names which open item a line touches and what it does,
  as output, before anything is decided), but only shows it on much stronger models: we must measure it on ours.

**Placeholders filled by code fix numbers, and let a weaker model match a stronger one.** Same paper: price accuracy
in the offer, 2.5 Flash 79.7% -> 100% with a `__PRICE__` placeholder the code fills; 2.0 Flash 49.4% -> 100%.
Structured-output mode alone: 79.7 -> 82.3%, at more latency. Long placeholder names came back misspelt
("__PRICE_PLACEHOLDE__"); short ones were reliable.
- **For us:** confirms our facts-as-blanks method (kept since 11-27). Keep blank names short.

**Small models are weaker at keeping to given context than to their own priors, and worse when the context is
long or wrapped.** Vectara FaithJudge (RAG faithfulness): Llama 3.1 8B 28% hallucination, Ministral 8B 31%, Phi-4-mini
38%. A 2026 document-QA study: faithfulness Qwen3 4B (2507) 81, Qwen3 8B 77, Llama 3.1 8B 63 at 32k context, the 4B
dropping at longer contexts. OnionEval: small models far more swayed by how the context is wrapped.
- **For us:** matches our measurements: the Qwen3 4B 2507 beat bigger Qwen models (11-28), full memory (a longer
  prompt) made more wrong replies (11-29), and pointed questions flip answers toward priors (11-27). The prompt should
  stay short and hold only what the line needs.

**Constrained decoding helps choosing among options more than open-ended extraction.** RANLP 2025: classification
stays stable under constrained decoding while open-ended tasks degrade. Zero-shot intent classification with open
7-8B models (arXiv 2607.27421, free text, no constraint): Mistral 7B 0.66, Llama 3.1 8B 0.64 aggregate: open intent
reading by 7-8B models is far from reliable.
- **For us:** suggests a choice among a few listed items ("which open item, and yes/no/ask/...") with a fixed
  vocabulary is a better job for a small model than an open reading. Still to be measured on ours (acts_probe).

**Practice in LLM-NPC systems:** keep the small model's job narrow (dialogue only, no planning), couple it to a game
state the game owns, validate its outputs against that state before speaking (mapping study arXiv 2611.05427; a
Skyrim local-LLM mod validating outputs against quest state, with QLoRA routing accuracy 53% vs 19% untuned, self-
reported). No controlled benchmark of these for 4-9B models was found.

## Our own measurements (controlled)

| Question | Result | Date |
|---|---|---|
| Does a bigger model keep to a script better? | No: Qwen3 4B 2507 10.6% wrong vs Qwen3 8B, Qwen3.5 9B 15.7% (replays); Qwen3.5 9B 3.0 vs Nemotron 4.0 (blind) | 11-28, 11-29 |
| Does more context help? | No: full memory, wrong 12 -> 16 on 4 rounds | 11-29 |
| Does the prompt's wording of records matter? | Little: diary voice, slot labels, temperature 0.3 / 0.7 all equal or worse (42/48) | 11-27 |
| Pointed vs open questions about the past | open 8/8 right; pointed about half flipped to priors | 11-27 |
| Fine-tuning on own judged replies | more natural, not truer; small sets learn stories as facts | 11-28, 11-29 |

## Fault attribution, 2026-11-29 (bake-off rounds, 81 blind-player wrongs, sorted by a Sonnet reader, Nemotron rounds checked by hand)

Each wrong a blind player tagged, replayed with the game's decision at that line, sorted by where the system first
went wrong (brief: `tools/attribute_brief.txt`; logs `$TEMP/attrib/*/claude_log.txt`, replays `Saved/eval/attrib/`):

| Cause | Wrongs | Share |
|---|---|---|
| the line misread (deal direction, item, count, a job's yes as a sale, a haggle/refund/return as a new buy, news vs message, a plan read into "come back tomorrow") | 35 | 43% |
| the record wrong or stale (a quote replacing the job, a reversed deal stored then accepted, a plan not corrected, false facts about the player: "Right" as a name, "my master" as family) | 15 | 19% |
| the decision right, the reply said it wrong ("Pip's master will visit" -> "you will visit") | 14 | 17% |
| no game decision on the point, the model's own words false (news the player told never recorded, then denied; invented plans) | 12 | 15% |
| the relay between villagers | 3 | 4% |
| not wrong | 2 | 2% |

By domain, about 45 of 81 (55%) are about what is open between player and villager (deals and jobs ~33, messages
~6, plans and recall ~6); about 5 are false facts stored about the player. Nemotron's own rounds (18 wrongs): misread
4, state 5, said wrong 5, no note 3, relay 1 (fewer misreads than Qwen's 10 of 21). One of the 11-29 patches misfired
(a request to pass a message read as news). **What this says:** the open-items restructure is the largest single
lever (about half the wrongs, and the deals that cap a score at 4), but alone it cannot reach 8: about a third are on
the reply side (said wrong, no note), which needs a check of each reply against the decision and recording what the
player tells a villager.

## The reading against the open record, probed (2026-11-29 night)

`tools/acts_probe.py` with `tools/dialogue_state.py`: the model reads a line against the numbered open items and
answers in a fixed format; dev set `acts_cases.json` (20, tuned on), held-out `acts_cases_heldout.json` (12 real
misreads from the fault attribution, never tuned on).
- **Field order decides it.** With "item" first the model attached every line to item 1 and never read a question
  about the past (dev 11/20). Writing its own short reading first, then "is it about the past?", then what it does,
  then the item: dev 16/20 (the past questions all right). Same lesson as Kim et al. (state written first).
- **Prompt tuning on the dev set did not carry to held-out:** Nemotron dev 11 -> 16, held-out 7 -> 7 (6 on reruns).
  Nemotron's reading also changed between runs on 3 of 12 lines at temperature 0.
- **The current routing on the same 12 setups: 6/12** (it fails the deals: wrong item, a complaint or refund read as
  a new buy, a yes to a job read as buying). So Nemotron's new reading is no better than the routing it would replace.
- **The reader matters more than the prompt.** Held-out, two runs each: Gemma 4 12B 12/12 and 12/12; Qwen3 8B 11 and
  10; Qwen3 4B Instruct 9 and 8; Llama 3.1 8B 8 and 8; Ministral 3 8B 6 and 8; Nemotron 6 and 6. Dev: Gemma 18/20
  (both misses look like setup artifacts), Qwen3 8B 17/20. Reading time a line: Gemma ~1.5 s, Qwen3 8B ~1.3 s,
  Nemotron ~0.5 s. The model that writes the best replies is not the one that reads best.
- **Larger held-out set** (`acts_cases_heldout2.json`, 60 real player lines labelled by a Sonnet reader, 11-30):
  Gemma 4 12B 47/60 and 47/60 (stable), Qwen3 8B 37 and 40, Nemotron 35. Over both held-out sets (72 lines):
  Gemma ~82%, Nemotron ~55%, the current routing ~50% (on the 12). Gemma's misses are mostly lines doing two things
  (the second act read the wrong way, or an act added) and "what's the pay again?" read as the past. Expected effect
  if built: misreads (43% of wrongs) cut by about 60% and stale records mostly gone: wrong rate ~17% -> ~10-11%
  (about +1.5 points, not 8); the reply side (said wrong, no note: 32%) needs its own fix.
- Open: a larger held-out set (the 12 are few); whether Gemma's replies hold up given the right decision (the oracle);
  whether one model for both (Gemma ~8 GB, Qwen3 8B ~5.2 GB) fits beside the running game and replies fast enough.

## CORRECTION (2026-11-30): the reading scores above were inflated

The probe counted a case right when the expected acts were among those read, and ignored extra ones; and the reading
re-read the earlier talk given as context (acts from two lines back, "asks about work", offering the job again). Both
fixed (context marked as context only; any extra act that would change the game now fails the case). **Strict
scores:** dev / held-out 1 / held-out 2 (held-out total of 72): Gemma 4 12B 16/20, 8/12, 31/60 (**54%**); Qwen3 8B
15/20, 7/12, 33/60 (**56%**); Nemotron 14/20, 5/12, 24/60 (**40%**). The main failure is adding acts a line does not
do (a plan in "perhaps another day", two plans in "I'll ask Maren and come back"), mostly on lines doing two things.
So no local model reads hard lines well enough for the restructure as built; the ~82% / "80% confident" said on
11-29/30 rested on the lenient scoring. Next measured step: a yes/no check of each game-changing act.

**A yes/no check of each game-changing act** (`verify` in dialogue_state.py, 11-30; designed after seeing held-out
2's misses, so that set is not fully independent for it): held-out Gemma 39 -> 43 of 72 (60%), Qwen3 8B 40 -> 35
(worse). Prompting tops out around 60% on hard lines: the reading stays off. If it is wanted again, the remaining
evidence-backed route is training the reader on labelled lines.

## The same decisions, another writer (2026-11-30)

Two judged s2 sessions (p16, p17) replayed with Nemotron reading and Gemma 4 12B writing every reply, Sonnet judge,
against the Nemotron-written side on the same lines: ok 79 -> 89 of 122, wrong 6 -> 2, dodge 27 -> 19, stiff 10 -> 12.
Gemma writes truer and dodges less on identical decisions. (p19, p21 not run: both models loaded together ran the
machine out of RAM.) With the reading result: **Gemma 4 12B as the one model, reading against the open record and
writing the replies**, is the evidence-backed choice for the restructure (owner decision 11-30: build it).

## Teacher data (distillation): what is known (2026-11-30 morning)

No published test matches ours (a frontier teacher, a 4-12B student, grounded game dialogue). Related evidence: RA2FD
(EMNLP 2024) distilled a retrieval-grounded teacher into a student and raised faithfulness on three knowledge-grounded
dialogue sets by 33% on average; HaLo (GPT-4 guiding BLOOM 7B) reduced hallucination in QA; smoothed (soft-label)
distillation beat plain fine-tuning on faithfulness in summarisation and QA. Our own: fine-tuning Nemotron on its own
judge-passed replies made replies more natural (stiff 33 -> 21 on held-out rounds) and, with varied data and one epoch
(`village-nem2`), better on held-out replays (ok 128 -> 145, wrong 11 -> 12); a small, narrow set learnt its stories as
facts (`village-nem`). So: teacher replies are likely to help style and dodging; whether they cut wrong replies has
to be measured, held out, by paired replay. `village-nem2` was dropped on one blind round (3.2 vs 4.0), inside the
noise: being re-checked by paired replay (11-30).

## Memory on this machine (measured 2026-11-30, RTX 5060 Ti 16 GB, 31 GB RAM, Ollama 0.40.16, desktop alone 0.8 GB GPU)

Each model loaded alone (num_ctx 4096):
- **Nemotron 3.5 Bolt E4B (the default) and Gemma 4 12B both fill the card: 15.8 of 16 GB**, as three server
  processes (about 11 GB of RAM private for two of them). Both are Gemma 4 builds with vision and audio projectors,
  and Nemotron carries a draft model for speculative decoding (`draft_num_predict 7` in `ollama show`): each part is
  its own runner, and this Ollama reserves spare GPU memory. Whether it yields that memory when the game needs it is
  untested: **the default may not fit beside the running game either**; test with the game running before any
  model choice is final.
- **Qwen3 8B: 6.9 GB of GPU, one process** (about 6-7 GB RAM).
- Two Gemma-4-based models loaded together took about 34 GB of RAM and the run was stopped for low memory (11-30).

## Still to measure before the restructure (planned 11-29)

1. **Fault attribution:** every blind-player wrong of the 11-29 rounds, by cause (line misread / open state lost /
   right decision said wrong / message content / tester error): the restructure's ceiling.
2. **Reading accuracy:** `tools/acts_probe.py` on Nemotron: the new reading against the current routing on the same
   labelled lines.
3. **Oracle:** the faulty turns replayed with the right decision handed in: does the reply come out right?
