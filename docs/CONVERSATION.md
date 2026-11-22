# Conversations a player can trust (design, 2026-11-22)

Owner direction (2026-11-22, `docs/OWNER_DIRECTION.md`): conversations, memory and honesty are not in a good state. Fewer
baseline tests, more in-depth tests built from the owner's playtests, about **reliability and wowing the player** rather
than emotion labels. A stronger model may be tried, but the owner believes the cause is mostly our system (how villagers
remember, and how they are restricted in what they may say), and that it feels off and robotic.

Spec rows: `docs/NPC_BEHAVIOR_SPEC.md`, "Conversations (playtest suite)" CV1-CV14. Test: `tools/test_conversations.py` with
`tools/conversation_scenarios.json`. Feature work on steps 4.2-4.4 (Julia and Tobi in the game, the home, the economy) waits
until the suite passes.

## What the playtests showed (2026-11-22, `Saved/Logs/Showcase.log`, two sessions)

| Player | Villager | What went wrong |
|---|---|---|
| "Hello, my name's thomas" (fresh save) | "Nice to see you **again**." Stored: "greeted Elder Maren and introduced themselves" | name lost; false familiarity |
| "Hello" to Garrick, never met | "What brings you **back**?" ... "the traveller I met earlier today" | false familiarity |
| "could you tell the other villager my name?" | "I don't know the villager you speak of." | denies a neighbour she knows |
| "Who's the other one here" | "Garrick ... is sitting on a stool nearby, watching us" | he was at his forge: invented whereabouts |
| "So isn't he the other villager" | read as compliment *and* rude, trust -6; then "Garrick, this is Thomas" | contradictory reading; talks to someone absent |
| "You're not real" | stored "...told Elder Maren that **they** are not real"; later "You said 'I am not real' in reference to yourself ... yesterday" | attribution and time garbled |
| "what did i say verbatim" | "you said your name was no more than a test", "you also said 'I am an experiment'" | invented quotes |
| (earlier) | "I told you I sell healing herbs for 8 coins each, and you asked if I wanted to buy some" | history invented from a mis-summary |
| "Who", "What?", "Apologize for what?" | each stored as a memory; the last one +4 trust as an apology | noise in memory and trust |
| (Maren's own plan to see Garrick) | walked to the player: "Garrick's been talkin' about strangers" (0 gossip moved) | invented gossip |
| Garrick, asked what she meant | "a new shipment of charcoal ... delayed again" | invented event |
| guard replacements | "Strange words. I have no idea what you're on about." / "I don't follow your meaning, traveller. Speak plainly." | canned, robotic |

The old suites passed throughout (in-engine 89/93; M1, M3, M4, M8, V8 green). They check pieces in the Python mirror one
line at a time. The game, end to end over a real conversation, behaves differently. **The tests measured the wrong thing.**

## Causes (from the code, not guesses)

1. **The model writes the memories.** The appraisal call paraphrases the player's line into a "fact" sentence. Names,
   speakers and quotes get lost there ("introduced themselves", "they are not real"), and everything after builds on that.
2. **"First meeting" is one buried line, and it can flip on the first line.** Garrick's prompt said "You have never met the
   player before." (no trust change, no memory) and he still said "What brings you back?": the line sits among ten sections
   and loses to the typical RPG greeting. And the appraisal runs before the reply: any trust change on the first line goes
   through `AddTrust`, which sets `LastInteractionDay`, so the reply to the first line is then told "You and the player have
   met before (the last time: today)".
3. **The model is not told what is true, so it guesses.** Nothing says where Garrick is right now, what the player's name is
   or isn't, or that no gossip about the player exists. A 3B model fills gaps with the most typical RPG line.
4. **The guards are patches.** About a dozen regex checks (numbers, names, places, roles, promises, "the player", told-by,
   where) each catch one kind of lie. Claims about the past ("you said...", "we met...") and about people ("he's watching
   us") pass all of them. When a guard fires, a canned line replaces the reply, which is what reads as robotic.
5. **The prompt is a stack of rules.** Persona, neighbours, memory, goods, abilities, mood, beliefs, now-line, notes and a
   RULES paragraph of prohibitions. A small model reads "never/only/do not" as the voice: careful, generic, flat.
6. **The appraisal is two readings reconciled.** Sentiment and act are judged separately and then patched ("judged rude, but
   the reading shows nothing hostile"), so a line can be a compliment and rude at once.

## The design

### 1. The game keeps the record; the model only phrases it

A memory is a **record** the game writes, not a sentence the model writes:

```
{day, hour, conversation_id, kind: said | did | saw | heard,
 who: "player" | <villager id>, to: <villager id>,
 quote: "You're not real",            # the player's exact words, when kind = said
 event: "gave 3 iron_ore" | "insulted you" | ...,   # from the game's own event, when kind = did
 about: ["name"] | ["origin"] | ...,  # what it tells about the player (see 2)
 importance, valence}
```

The game renders records into the prompt, with names, speakers and times filled in by code:
`Earlier today, Thomas said to you: "You're not real."` The model never paraphrases what the player said into memory, so it
cannot change who said it. Contentless lines ("who", "what?", "hm") store nothing: only lines the reading marks as carrying a
fact about the player, a deed, a treatment (insult, kindness, threat, apology) or a request are kept. Verbatim quotes are
capped at 120 characters (longer lines keep the first sentence and the part the reading points to).

Summaries (E13, later) work on records and must keep names and speakers; they are written by code templates where possible.

### 2. What the villager knows about the player, as fields

A short **acquaintance** per villager and person, kept by the game:

- `met`: never / first met (day) / conversations so far. Updated when a conversation **ends**, so the first reply of the
  first meeting is written as a first meeting.
- `name`: unknown / told by the player (day) / heard from <villager> (day).
- `origin`, `purpose`: the same (told or heard), from the reading's `about` field and the quote.
- `promises`: what each side promised and whether it was kept (the game already tracks jobs and commissions).

Gossip carries these fields, not free text: Maren can tell Garrick the player's name, and Garrick then "heard it from Maren".

### 3. A brief of what is true, written by the game

Every reply prompt starts with a short brief the game writes (not rules, facts):

```
WHAT YOU KNOW RIGHT NOW (true; anything not here, you do not know)
- It is day 1, morning. You are at the tavern terrace, eating.
- The person in front of you: a young traveller. You have never spoken before this conversation. You do not know their name.
- Garrick, the smith, is at his forge, working. You last spoke with him yesterday evening.
- Nobody has told you anything about this traveller.
- What you have with them: nothing promised, no job.
```

The same brief is what the claim check (4) and the test's judge compare replies against, so all three agree on what is
true. A debug command `village.Brief <villager>` prints it.

### 4. One claim check instead of a dozen patches

Revised 2026-11-22 after Antigravity's review: prevention first (sections 1-3, 5), and this check comes last, as a measured
experiment (T-053). Most claims can be checked by code once the game holds acquaintance fields and records (familiarity
words against `met`, names, numbers, places, "heard"). A model call is added only where code cannot check, and kept only if
the suite shows it catches more than it costs: a 3B model may not spot its own invention, and every call adds latency
against P1 (median <= 1.5 s).

After the reply is written, one check asks: does the reply state anything about the past, about a person, about where
someone is, or about the village, that the brief, the records and this conversation do not support? It runs only when the
reply contains such a claim (a cheap pre-filter: past tense about "you"/"we", "again", "back", "remember", "said", "told",
a villager's name, "yesterday", "earlier"), so most replies skip it and the median latency stays near today's.

- Unsupported claim → regenerate once with a note naming it ("you have never met them: do not say 'again'").
- Still unsupported → remove that sentence. If nothing is left, the villager says it doesn't know, **in its own voice**
  (a line from its persona's `unsure` list, not a global canned line).
- The cheap deterministic guards that work (numbers and prices V9/T11, out-of-character words V4) stay. The rest are
  retired once the claim check covers them, after the suite shows it.

### 5. Voice instead of prohibitions

Each villager's persona gains, in `data/life.json` (or a new `data/voices.json`):

- `voice`: 2-4 sample lines in their own words (few-shot beats rules for a small model).
- `curious_about`: what they want to know about a newcomer (name, where from, why here) and ask back when it fits.
- `strange_talk`: how they meet odd or meta talk ("Maren laughs it off and asks what they mean";
  "Garrick grunts that he has no time for riddles"), replacing the global canned confusion lines.
- `unsure`: how they say "I don't know" (for the claim check's last resort).

The RULES paragraph shrinks to what the brief cannot express (speak only your words, 1-3 sentences). "Never invent" moves
from the prompt into the brief ("anything not here, you do not know") and the claim check.

### 6. Things worth saying: callbacks and curiosity (the "wow")

Reliability alone gives a polite, empty villager. The game also picks, per conversation, at most one **hook** from the
records and fields, and the prompt says it plainly ("On your mind: Thomas promised yesterday to bring iron ore."):

- an open promise (theirs or the player's), a job, a debt;
- something the player told them last time (origin, purpose, a worry) — asked after the next day;
- something real that happened in their day (from the life log: a good meal, a quarrel, work that went badly);
- real gossip they heard (only from `heard` records).

Openers and farewells are not canned and not repeated: the last 5 openers and farewells per villager are kept, and a reply
that reuses one is regenerated (cheap: string compare).

### 7. One reading of the player's line

The appraisal returns one `act` from a closed list (greeting, farewell, question, request, answer, smalltalk, compliment,
thanks, insult, threat, apology, gift_claim, promise, meta), a `target` (the villager, someone else, nobody), and `tells`
(name/origin/purpose with the value, or none). Sentiment and the trust change come from a table in data by act and target.
When the model's reading is unsure or contradicts itself, the act is `question` or `smalltalk`: neutral, nothing stored.
An apology only counts when there is something to apologise for (S7, already the rule; now also when trust is 0).

### 8. Then try a stronger model

With the suite in place, run it with the reply model at `llama3.2:3b`, a 4B-class model, `llama3.1:8b` and `qwen3.5:9b`
(judge and appraisal stay as they are), and compare pass rates, latency and GPU memory. The 8 GB minimum spec (ROADMAP §5)
rules out an 8-9B model as the default (3B already peaked at 6.3 GB in the packaged game, T-010): a bigger model can only be
an optional quality tier, so the 4B-class result matters most. This separates "our system" from "the 3B model's ceiling". Earlier
benchmarks (docs/REPLY_MODEL_BENCHMARKS.md) found no clear winner, but on suites that missed these failures.

## The test: `tools/test_conversations.py`

Runs the real game (PIE, the test's own sandbox save, the owner's save backed up) through scenarios in
`tools/conversation_scenarios.json`, each built from a playtest or a realistic player. A scenario is a list of steps: say a
line to a villager, skip time, move the player, end the conversation; with checks on each reply and on game state.

- **Hard checks (reliability), from game state and the log:** memory records hold the player's words and name; trust moves
  the right way or not at all; nothing is stored for contentless lines; replies to a first meeting don't claim familiarity
  (deterministic word check plus the judge); the brief exists.
- **The judge (truth):** a larger local model (`qwen3.5:9b`, temperature 0) gets the villager's brief, its records, the
  transcript and one reply, and lists every claim the reply makes that they don't support. Before trusting it, the suite
  calibrates it on labelled lines from the owner's playtests (`calibration` in the scenarios file): it must flag every
  known lie and pass every known-true line, or the run is marked "judge unreliable" and fails.
- **Wow (scored, reported, with targets):** callbacks (the villager brings up the right hook unprompted when one exists),
  curiosity (asks the player something back in a first meeting), variety (no repeated openers or farewells), and no
  canned replacement lines shown.

The suite replaces the baseline suites as **the** bar for conversation work. The old suites stay runnable as regression
checks for the deterministic parts (trust maths, trade, sentence trimming); their model-scored rows are no longer targets
(owner, 2026-11-22).
