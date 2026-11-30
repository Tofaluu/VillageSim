# Dialogue state: one record of what is open, read by the model, ruled by the game

Claude, 2026-11-29. Owner agreed ("let's do it"). Status: design; nothing built yet. Read with `AGENTS.md` §6 (NOW,
evening) and `docs/CONVERSATION_FEEL.md`.

## Why

Blind rounds sit at 4-5.5 (the 8/10 bar is a blind player's wrong rate of about 1 in 20 or less, and real feel). The
core holds: the game decides what is true, the model only says it (the replay judge finds about 5% wrong). What
breaks with each new player style is the layer that works out what the player's line means:

- the model's first reading (`understand.py`: kind, request type, agrees, recall) plus about 270 English regex
  overrides in `chat_proto.py` `decide` / `other_parts`, each added for one failure; a new phrasing misfires one or
  falls between them, the villager answers the wrong question, and the blind player reads it as false;
- the state those decisions read is scattered: `st["offer"]` (one slot: a price quote replaced a job offer),
  `st["job"]`, `st["job_offer"]`, `st["asked"]`, `st["recalled"]`, `mem.s["promises"]`, `heard`, episodes. Most of
  the apprentice rounds' wrongs (s3_p22: 3.2, s3_p22n: 4.0) were this state going stale or being overwritten.

## The design

### 1. One record of open items, per villager and player

`st["open"]`: a list of items, each with an id, a kind, its terms, who it waits on, when it was raised, and its state.

| kind | terms | closes when |
|---|---|---|
| quote | item, qty, price, direction (they buy / they sell) | yes (trade), no, a new quote for the same thing, the day ends |
| job_offer | task id | yes (becomes job), no, the day ends |
| job | task id, delivered so far | all delivered and paid |
| gift_offer | item, qty | handed over, refused |
| message_out | to whom, what (the player's words) | delivered (then a `message_reply` may come back) |
| message_in | from whom, what | told to the player |
| plan | what, where, when | kept, missed, cancelled |
| asked_of_me | the player's question about the villager's wishes or views, the villager's answer | never (a record of what was said) |
| secret | what | never |

Several items can be open at once (a job offer and a price quote no longer fight over one slot). Every move of goods
or coins happens only through closing an item, and only with the player's say-so (`may_move`: a button, a plain yes, a
hand-over or payment in words): this is tonight's gate, made the only path.

### 2. The model reads the line against the record

Instead of open-ended reading plus overrides, the first step gets the open items as a short numbered list and the
player's line, and answers in a fixed format, one entry per thing the line does:

    {"acts": [{"item": 2, "does": "yes"}, {"item": null, "does": "new", "kind": "quote", "thing": "charcoal", "qty": 12},
              {"item": null, "does": "ask_past", "about": "what Maren said about candles"}]}

`does` is one of: yes, no, ask (about its terms), counter (new terms), hand_over, cancel, new (a new item: quote, job
request, message, plan, gift), ask_past (recall), talk (no game act). A choice among a few listed items is far easier
for a small model than the open reading, and every answer is checked by code against the record and the rules
(a `yes` to an item that waits on the villager is no yes; a `hand_over` needs the things carried; a counter is quoted
the true price back). Disagreement between the model and the hard signals (a button; numbers and item names the code
reads exactly) goes to the hard signal.

### 3. Regexes become guard rails

Kept: number and item reading (`COUNT_WORDS`, `item_in`), the consent / objection reading behind `may_move`, the
checks on the reply (invented facts, claims of moves). Dropped as each is covered: the routing overrides in `decide`
and `other_parts`. The per-language patterns that stay move to data, which is what ports to the next game.

### 4. Replies

Unchanged: the game's notes and blanks (`fill`), the reply plan (`plan_parts`), the checks. Notes are made per act,
in the order the line gave them, so a line asking three things gets three answers (the dodges).

## How it is built and switched

1. Build the record and the reading beside the current code (`dialogue_state.py`), driven by the same `say`; a switch
   picks old or new routing.
2. The new routing must pass `tools/feel_sessions_s2.json`, `feel_records_1129.json`, the guard files and the whole
   suite (`test_feel.py --cases all`), and come out ahead on the free stress run (`tools/stress_run.py`).
3. Then paired blind rounds (Sonnet player, the same briefs on old and new): switch when the blind wrong rate is lower.
4. Then the C++ port follows this shape (`VillageDialogueSubsystem`), not the regex layer.

## Model choice comes first

A bigger model reads the line against the record better, so the bake-off (`AGENTS.md` §6, NOW evening, step 2)
runs before step 2 of the build. Only models that fit beside the running game count.
