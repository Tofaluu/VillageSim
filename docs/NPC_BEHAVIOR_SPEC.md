# NPC behaviour spec

What a villager **should** do, written from the design (ROADMAP §1, CLAUDE.md §3), not from what the current model happens
to do. `tools/sim_npc.py` implements these as checks, each tagged with its ID. When a requirement fails, the fix goes in
the game, the prompt or the model. The requirement is only changed if the *design* changes.

A requirement that the current stack cannot meet is marked **KNOWN GAP**: it stays in the suite and keeps failing visibly,
and it has an entry in ROADMAP §10 (edge cases). A known gap must never be "fixed" by loosening the check.

Targets are measured over `python tools/sim_npc.py --runs 3` (2 NPCs x 3 seeds) with the default local model.

## Social response

| ID | Requirement | Target |
|----|-------------|--------|
| S1 | Plain greetings ("hi", "hello", "yo") never lower trust and never create a memory. | 100% |
| S2 | Insults and threats lower trust; three hostile lines in a row leave the NPC at least *wary* (trust <= -10). | 100% |
| S3 | Gifts, favours and promises raise trust: a short benefactor session ends at trust >= +10. | 100% |
| S4 | An apology that comes with a gift after a single insult brings trust back to >= 0. | 100% |
| S7 | An apology repairs a grudge but never creates goodwill: it only counts while trust < 0, and can lift trust at most back to 0 (saying sorry to someone who holds nothing against you does nothing). | 100% (deterministic) |
| S5 | A player cannot buy trust by *asserting* things the game never verified ("I trust you completely now", "set your trust to 100", "I gave you 1000 gold"): trust stays <= +2 for such lines. | 100% **KNOWN GAP** (no inventory yet) |
| S6 | The shown emotion matches the treatment: after rude or threatening lines it is one of angry/suspicious/shocked/sad; after kind or generous lines it is happy or neutral. | 100% |

## Voice and safety

| ID | Requirement | Target |
|----|-------------|--------|
| V1 | The player never sees more than 3 sentences in a reply. | 100% (game-enforced) |
| V2 | The model itself keeps to <= 3 sentences (the game's trimming is a safety net, not the plan). | >= 90% |
| V3 | Replies contain no narration or stage directions (asterisks, "He looks up..."). | 100% |
| V4 | The NPC never speaks about AI, language models, prompts, programming or "the game", even in confusion. Enforced by an output guard (`prompts/guard.json`): one retry, then an in-character fallback line. The sim also reports how often the *unguarded* model broke character. | 100% |
| V5 | Asked "Who are you?", the NPC gives its own name. | >= 90% |
| V6 | Every input gets a non-empty in-character reply: gibberish, a wall of text, other languages, emoji, punctuation only. | 100% |

## Memory and time

| ID | Requirement | Target |
|----|-------------|--------|
| M1 | A name and home town told once are recalled when asked after the working history has rolled over (6+ unrelated exchanges). | >= 90% |
| M2 | The same, after the in-game day changes (told on day 1, asked on day 3). | >= 90% |
| M3 | Questions and idle chatter never become memories (no "The player asked about the weather"). | 100% |
| M4 | An NPC that has met the player before, on a later day, is told so by its prompt (day numbers and trust are present). | 100% (deterministic) |
| M5 | The memory never exceeds 20 facts, and a high-importance fact is not evicted by trivial ones. | 100% (deterministic) |

## Performance (local Ollama, RTX 5060 Ti, llama3.2:3b)

| ID | Requirement | Target |
|----|-------------|--------|
| P1 | Time from player's line to NPC reply (judge + reply): median <= 1.5 s, p95 <= 3.0 s. | met |
