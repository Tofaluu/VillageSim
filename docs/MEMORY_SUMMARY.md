# Keeping memory small without forgetting what matters (design, E13; Claude, 2026-11-22)

Context: `docs/CONVERSATION.md` moves memory to records the game writes (T-051). A villager holds at most 20 facts (spec M5,
`VillageMemorySubsystem.cpp`). Antigravity's review (2026-11-22) asked what happens past day 10. The suite's `ten_days`
scenario (extended set) measures it: ten days of small talk, then what the player said on day 1. Build this only if that
run shows the cap losing what matters; the acquaintance fields (T-050) may already be enough.

## What never takes a slot

- **The acquaintance** (T-050): met, name, origin, purpose, each told or heard. Kept forever, outside the 20.
- **What is open between them**: jobs, commissions, promises, debts. The game tracks these in its own systems and the brief
  shows them; a record about them is only history.
- **Beliefs** (reflection, spec TH): "Thomas is kind (strong)". Already a summary of feelings, kept by the life system.

## Slots per person, not one pool

20 records are split: up to 12 about the player, up to 8 about everything else (other villagers, its own day). A talkative
player can no longer push out what a villager knows about its neighbours, and the other way round. (Numbers in
`data/life.json`, tuned by the `ten_days` run.)

## Summaries written by code, at night

When a villager falls asleep and holds more records about a person than its share, the game folds the oldest, least
important ones into one **summary record**, written by templates, not by the model:

```
{kind: "summary", who: "player", from_day: 2, to_day: 5,
 talks: 4, events: {"gave": ["2 bread"], "took_job": ["4 iron ore"], "finished_job": ["4 iron ore"]},
 treatment: {"kind": 3, "rude": 0},
 kept_quotes: ["I miss the sea. The air here smells of pine."]}
```

Shown as: `- Between day 2 and day 5, Thomas talked with you four times. He gave you 2 bread and brought you the 4 iron ore
you asked for. He was kind to you. He once said: "I miss the sea. The air here smells of pine."`

- Events and treatment are counted from the records' structured fields: exact, never paraphrased.
- At most two quotes survive a fold: the most important ones (importance, then how much they moved the villager, spec M10).
- A record is folded, never just deleted, unless it stored nothing worth keeping (that should not happen after T-051/T-052).
- Summaries fold into older summaries the same way, so a long game keeps one line per stretch of days.
- Gossip reads summaries like any record ("Garrick told you Thomas brought him ore twice").

## Why not let the model summarise

The playtests showed the model changing who said what when it paraphrases (`docs/CONVERSATION.md`, cause 1). A summary
is the same risk at a larger scale. Code templates over structured records cannot change a speaker, a quantity or a day.

## Tests (to add when this is built)

- `ten_days` in `tools/test_conversations.py`: on day 11 the villager still knows the brother's name, where the player
  came from and the hint about the north (CV3), and `village.Facts` shows at most 20 records.
- A deterministic check in the native runner: folding keeps the event counts and quantities exactly, and keeps the two
  most important quotes.
