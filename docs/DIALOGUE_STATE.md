# Dialogue state: open items read by a model, decided by the game

Status (2026-11-30): built and the default. A trained reader reads each player line against the numbered open items;
the game's handlers decide what happens. The pattern routing remains available with `VILLAGE_OPEN_READING=0`.

## How it works

`tools/dialogue_state.py` keeps a per-villager/player record of numbered open items: quotes, job offers and jobs,
gifts waiting to be handed over, messages promised to pass on, and plans. The reading model returns acts in a fixed format, pointing
to an open item or proposing a new act. It only reads; it cannot change game state.

By default, `village-reader2` reads the line. It is a Qwen3 4B Instruct fine-tuned on 1,223 Sonnet-labelled lines.
Code guard rails check acts against open items, terms, consent, carried goods, and game rules. Each act is then
decided by the game's handlers (`decide_acts` / `act_note` in `chat_proto.py`). The step-1 reading still handles
secrets, parts to play, and words carried from the other villager. `decide_talk` handles messages, secrets, plans,
and past questions. Swaps and buying goods back follow the game's rules. Goods and coins move only through a button.

## What was measured

Prompted readers scored 40-60% on strict held-out lines; adding a yes/no check did not lift them past 60%. The
trained reader scored 71% on held-out lines (51/72). In blind rounds, the trained-reader version scored 4.9 -> 6.4
mean and wrong replies fell from 12.7% -> 7.3%.

## How this differs from the plan

Prompting the main model against the open record was not enough. A separate small trained reader became the default;
the main model still writes replies. The pattern routing is retained as a fallback (`VILLAGE_OPEN_READING=0`).

## Still open

- Measure GPU memory with the game running (`nemotron-lean`, about 4.2 GB alone, plus the 2.5 GB reader).
- Port the same reading and decision flow to C++.
- Address known misreads: the ore job's 15 coins versus 3 each, and a sale recalled backwards; the newcomer brief
  also stayed around 10% wrong, with looping offers and "vending machine" slips remaining.
