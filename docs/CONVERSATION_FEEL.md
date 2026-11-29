# Conversation feel: the overhaul (Claude, 2026-11-26)

> **Status (2026-11-28 night).** Goal: blind Gemini rounds at 8/10 twice in a row (about 5% wrong, small).
> - **Blind rounds:** 4/10 for rounds 3-10; 6/10 in round 11; 4/10 in rounds 12-14 and the control (the round-10 code).
>   Round 15 runs next on today's code, with the finer scale (`tools/blind_playtest/prompt14.txt`).
> - **Replays (all 15 rounds, 813 replies, Gemini judge, Qwen3 4B 2507):** 14.4% wrong (2026-11-27 code) -> about
>   10% now (11.7% after one voice + deal clauses + invitations; 9.8-10.6% after clean facts, diet, the late fixes).
> - **What moved it:** the game owning a fact's wording (deal terms as one blank) and clean, one-voice input. What
>   didn't: bigger models (14B, Qwen3.5 9B, Qwen3 8B, Qwen3.5 4B), a small dose of training, the record told in the
>   game's sentence, self-rereading, a topic gate.
> - **Left, by cause:** the past retold with who did what turned round; inventions; misread lines. About a third of
>   judged-wrong replies were the system's own bugs (fixed as found); about an eighth were the judge's.
> - **Next:** does training help (hard-moments test, tonight); then full training (pairs of good and bad replies) or
>   more bug-hunting from judged samples; a light cite-or-drop only for deals, messages and the past if those fall
>   short; the code simplified where a feature never earned its place. The sections below are the history, newest last.

**Why.** The owner's playtest on 2026-11-26 (logs in Saved/Logs, lines in `tools/feel_scripts/`) felt "worse than fixed
dialogue trees: forced, random, confusing", while the suite reported truth going up. Garrick answered "hi my name's thomas
btw" with "My name's Thomas, then", forgot the name two lines later, and fixated for five turns on a stored "yes". The
cause was mostly structure: the model was handed jobs small models do badly (long rule-heavy briefs, tracking speakers in
a pasted transcript, deciding which memory matters), the hook system forced memories into replies, guards replaced lines
with canned ones, and the suite measured lies, not whether a reply makes sense.

**Owner's goal (2026-11-26):** "All I want is actually feeling like I'm talking with someone rather than forcing memory
callbacks or answering in confusing manners." Local models only; up to 16 GB VRAM is fine for now, as long as an 8 GB
setup still works (a model tier, not a different game).

## The bar: what a real person does (in order)

1. **Answers what you said.** Every reply makes sense as the next line after yours.
2. **Keeps who's who.** Your name once told, who said what, what just happened. One mix-up breaks it.
3. **Remembers what matters, when it matters.** Brings a memory up because the talk came near it; never forces one in;
   never remembers filler ("yes", "what?").
4. **Is a person with a life.** A mood, a want, something on their mind, shown lightly, mostly when they speak first.
5. **Sounds like talk.** Short, playing off you; when confused, asks the way a person would, never a canned line.

## The principle

**Code chooses what is true and relevant; the model only says it.** The model never has to work out a fact, track a
speaker or decide what matters: the prompt is small enough that it doesn't need to.

- A short prompt: who they are, how they sound, what is true right now (time, place, whether they've met, the player's
  name if known, what just happened), at most 3 memories relevant to what was just said.
- The conversation as real chat turns (user / assistant messages), not a transcript pasted into the system prompt.
- Memories: only meaningful things, each with an importance, picked by meaning (a local embedding model, `bge-m3`,
  multilingual for the campus), recency and importance. Never forced in.
- Hard game facts (names, deals, prices, items, time) are decided by code and stated plainly. The player's name is found
  by code ("my name's X", "call me X", "I'm X" capitalised), never left to the model.
- Plain-text replies; no canned replacements. Speaking first comes from one thing on their mind.
- The game still decides trust, trades and quests, as now.

## The system: memory and requests (owner, 2026-11-26)

**Why.** The playtest of 2026-11-26 14:06 showed every part handling the raw text on its own, with nothing working out
what a line meant. "Could you also let the blacksmith know?" (meaning: my name) was stored and passed on word for word,
"no, tell him my name's thomas" was read as buying, a stored "yes" was forced into a greeting, and the regex guard
deleted true lines ("you brought me three iron ore for fifteen coins"). The owner: memory is the heart of the game
(relationships that feel real), and villagers must actually *do* what they are asked, or say no, in a way small local
models can't get wrong.

**One path for every player line:**

1. **Understand** (one short model call, fixed fields, checked by code). The line rewritten as a self-contained meaning
   using the last turns, plus: kind (question / request / statement / answer / reaction / greeting / farewell), what it
   refers back to, facts told about the speaker, and a request with its content ("asks Maren to tell Garrick: my name is
   Thomas"). Code validates each field against the line (a told name must be in it, a message must have content); if it
   does not hold, the meaning is "unclear" and the villager asks what they mean.
2. **Decide** (code). Requests and events act on that meaning, never on keywords: jobs, trades, messages, trust.
3. **Remember** (code writes, the model never parses). Memory is structured records the game owns:
   - **What I know about you**: slots (name, from, family, looking for, work, likes), replaced when corrected
     ("call me Tom") and never guessed.
   - **What happened between us**: episodes (gave, helped, insulted, apologised, asked, refused, promised) with the day
     and how it made the villager feel. Details fade over days; the feeling lasts longer.
   - **Promises**, both ways, with a state (open / kept / broken): "I said I'd tell Garrick your name" is carried out by
     the game when they meet, and a player's "I'll bring it tomorrow" is checked.
   - **The relationship**: trust, warmth and familiarity, moved by episodes through the villager's own traits (the same
     insult hurts Maren more than Garrick), with a plain label (stranger, acquaintance, friend, wary).
   - **Heard from others**: with who said it.
   Overnight, a background call tidies them: merges repeats, drops trivia, folds old episodes into one line.
4. **Recall** (code). Everything shown to the model is a few short plain sentences, grouped: "What you know about
   Thomas: ...", "Between you: ...", "You promised: ...". The slots and the relationship are always there; episodes
   only when the talk comes near them (embedding relevance) or they are news (a message to pass, a promise due).
5. **Reply, then verify.** The persona, what is true now, the recalled lines and one line saying what just happened.
   The check compares the reply with what the villager knows (records, not regexes), so true things are never cut.

**Requests are real decisions.** A request from step 1 (pass a message, tell me about X, keep a secret, meet me
somewhere, give or lend, help with something) goes to code: *can* they (do they know it, have it, could they be there)
and *will* they (their traits, mood and relationship with the asker, and the cost to them, with some chance so no two
players get the same village). The outcome is concrete, and the game carries it out: Maren agrees, and when she meets
Garrick he learns "the traveller's name is Thomas", so next time he greets him by name. Or she says no, with her
reason, and she has to keep to that refusal. The model only voices a decision that was already made.

**Tested in parts, from the playtests.** Each step has its own local test (no API cost): every logged line labelled
with its correct meaning for step 1; record and recall tests for steps 3-4; and scenario tests across days for the
whole path (the name passed to Garrick arrives; "yes" is never stored; an insult cools the relationship and the apology
is recalled; a promise is kept or broken and remembered).

## The plan

1. **The bar as scripts:** the owner's real lines (`tools/feel_scripts/*.txt`), typos kept.
2. **A terminal prototype** (`tools/chat_proto.py`): tune the feel in minutes, outside Unreal; compare models by playing.
3. **Add the game back one piece at a time** (quests and trades, gossip, moods, speaking first), playing after each.
   Jobs are in (3a). Next, the system above, in the prototype, in order: 3b understand (with the labelled log lines),
   3c records and recall, 3d requests and promises (two villagers, a message passed between them), 3e relationship.
4. **Port to C++**, retire what the prototype shows is not needed (hooks, most guards, rule lists), and write the suite
   from the bar: name round-trips, who-said-what, no forced callbacks, sensible replies to confusion, judged on messy lines.
5. Only if the local model is still the ceiling: fine-tune a 4-9B model on dialogues in this format.

## Where it stands (2026-11-26, end of day)

Steps 3a-3e are built in the prototype; owner checkpoint **PTC** (docs/PLAYTESTS.md) comes before step 4.

- **Files:** `tools/understand.py` (step 1), `tools/memory.py` (records, recall, the relationship),
  `tools/chat_proto.py` (decide, reply, the check, a village of two with `/talk`, `/meet`, `/day`).
- **Models:** the 16 GB tier is `qwen3.5:9b-q4_K_M` for both steps, with `bge-m3` for recall (about 6 GB of VRAM;
  11.6 GB in use with the editor open). The 8 GB tier is `qwen3:4b-instruct-2507` (`--tier 8gb`): same system, a little
  less understanding and plainer talk. As the speaker, the 9B is clearly more of a person: it asks back, recalls exactly,
  and is far less poetic. The 4B and 9B together (9 GB) left too little room beside the editor. A turn takes about
  2-3 s on the 9B and 1-2 s on the 4B.
- **Tests (local, no API cost):**
  - `tools/test_understand.py`: step 1 on 103 logged lines (tuned on), `understand_heldout.json` (50; looked at and tuned
    against since) and `understand_heldout2.json` (30, fresh: run once at 26/30 for the 9B, 25/30 for the 4B; general
    fixes after that one look, never tuned on line by line).
  - `tools/test_feel.py`: whole-system scenarios, several runs each. `feel_cases.json` holds the owner's playtests and
    `feel_heldout.json` holds new situations; both have been tuned on by now, so new scenarios go in a new file.
  - The regex checks only catch the plain failures. Reading whole runs (`--show`, `tools/feel_scripts/long_week.txt`)
    is what found most problems.
- **Lessons:**
  - Code may add a sure sign or reject what isn't grounded in the words. It must never overrule the model because a word
    list lacks a word: that cost 13 points on held-out lines.
  - When a field is wrong, the model's own meaning sentence is usually right, so content is recovered from it.
  - The tone of the talk bleeds into reading a line, so an insult or a compliment is checked again on the line alone.
  - Say who did what to whom with names, never "you paid them".
  - Persona and manner text drives tics: "a small remark about the day" became weather in every greeting.
- **Data changed for the feel:**
  - `data/voices.json`: Maren's manner, which was "a small remark about the day or your old bones".
  - `tools/personas.json`: Maren was "a little long-winded... calm, old-fashioned phrases"; she is now "speaks plainly in
    a calm, old-fashioned way". The game picks this up after `set_personas.py` is run.
- **Known weak spots:** a small invented detail now and then ("you look a great deal like him"); greetings are plain;
  walking somewhere together is only a decision here (the game has the movement); gossip beyond promised messages, moods
  and speaking first are still the game's, not yet joined to this.

## Blind playtest by Gemini (2026-11-26, late): 4.5/10, not ready yet

Agy (Gemini) played the prototype with no repo context (`tools/blind_playtest/`: `play.py` is a one-line-at-a-time
bridge, `prompt.txt` the brief; run `agy -p` from a copy of that folder outside the repo so it sees only the game).
Report and full transcript: `tools/feel_scripts/gemini_blind_1126.md`. It played messier than our scripts (three or four
things per line, buttons at "wrong" moments) and found real faults. Fix list (general fixes, not these lines):

1. **Offers and buttons drift from the game's state.** "yep thats right" (answering Garrick's question about a message)
   closed an open ore sale; `/give` did not complete an agreed sale; `/give` before `/accept` on a job did nothing;
   Maren said "you've earned your twenty coins" before paying; Garrick spoke of a "job, three lumps of ore" that was
   never offered or accepted, and on later days. `agrees` must refer to the offer, not to any question; an open,
   agreed trade completes on Give; Give with the job's items before accepting accepts and completes it; the reply may
   never claim a payment or handover the game did not make; no job talk without a job record.
2. **Messages keep "I/him/her".** "tell Garrick i owe him a loaf" stored as "the traveller owes him a loaf" and
   arrived as "a traveller owes her"; "tell Maren my name is Pip and I brought bread" kept only the name. Store
   messages with names resolved ("Pip owes Garrick a loaf of sourdough") and keep every part. The sender must know a
   message was delivered (Maren said she hadn't told Garrick).
3. **Who's who in the reply.** Garrick spoke of Pip in the third person to Pip ("that bread Pip brought me"); both
   villagers took on the player's sore knee as their own.
4. **Plans are not records.** "come with me to the creek tomorrow morning" was agreed, then forgotten (and what for)
   the next day. Agreed plans need a record (what, where, when, with whom) recalled when due.
5. **Smaller:** `*stage directions*`; a reply cut to a stub when the check dropped a sentence ("As for room for an old
   baker here?"); Garrick re-introducing himself; doing sums in character (wrong); modern words from Maren ("flaking",
   "short-term memory"); "I heard that. But forget it." as a refusal.

After fixing: turn the session into a scenario file (new, not tuned on), run the old suites, then a **second blind run
with a fresh brief and a different player style** before telling the owner it is ready. PTC stays blocked until then.

### The fixes (Claude, 2026-11-26 night)

The session became `tools/feel_blind1126.json` (9 scenarios, written before the fixes; `test_feel.py` now also checks
`inv`, what the player really carries, and `nonote`). Before the fixes: 42/51. Each fix is a general rule:

1. **Offers follow the game's state.** An open offer is *eclipsed* once the player moves on to another ask; a later
   "yep" counts for it only if the line points back at it (its thing, its price, "the deal", "the job"), and step 1 is
   no longer told about it. Give (button or "here's the two lumps", "I brought those herbs") completes whatever is open:
   a quoted sale, an accepted job, or an offered job not yet accepted (taken and finished at once). A reply may not say
   anything changed hands unless the game moved it this line, and may not speak of a job or debt when there is none
   (the prompt says so too: "There is no job between you and them, and they owe you nothing"). A declined job is let go.
2. **Messages are stored with no one's pronouns.** The player's "I/my" becomes the traveller (their name on delivery),
   and the player's own "him/her/his" is the person it is for: "tell Garrick i owe him a loaf" arrives as "Pip owes you a
   loaf". A name message keeps everything else it said ("my name is Pip and I brought bread"). The sender remembers
   passing it on ("did you tell him?" is a question about that, not a new message, and is answered from the record).
3. **Who's who.** The prompt names the person in front of them ("speak to them as you"); a reply that speaks of them by
   name in the third person, or calls their sore knee its own (anything the player called "my X"), is retried.
4. **Plans are records.** "Come with me to the creek tomorrow morning" is decided now (work hours, traits, mood) and kept
   as a plan (what, where, day, time of day), recalled until it is due and as missed after; a refusal is recalled too.
   Villagers no longer make plans or promises of their own.
5. **Smaller:** stage directions stripped; a sentence cut off by the length limit dropped; a lead-in ("As for room for a
   baker here?") never left as the whole answer; calling the villager by name means they know it (no re-introduction);
   no big sums; modern words (`MODERN` in chat_proto.py) retried unless quoted back; a refusal says why. "lump(s)"
   is iron ore in `data/items.json`.

Results (qwen3.5 9B both steps): blind scenarios 42/51 before -> 152/153 (3 runs) and 100/102 (2 runs, final code;
the two misses are wording: "near my cottage" about where herbs grow, "the one from yesterday" without the name).
Old suites: feel_cases back to its level (herb job 18/18 after "20 coins?" on a job offer stopped counting as a new
trade; "name passed to Garrick" 16/18 and "memory that matters" 18/18 on the final code), feel_heldout 66/66; step 1
97/103 tuned (98 before), 48/50 held-out (47), 28/30 fresh (26).

## Second blind run (2026-11-26 night): 5/10

Brief `tools/blind_playtest/prompt2.txt` (a patient player in character, over three days); report and transcript
`tools/feel_scripts/gemini_blind2_1126.md`. Agy's sandbox cannot start the game server itself, so the host starts it and
leaves `prestarted_<villager>` for `play.py start` to pick up. Better than the first run: the job and its pay, a secret
kept across days, the player's life recalled right. Faults found, each traced in the code, and the general fix:

1. **Long lines lost.** Step 1's JSON was cut off at 220 tokens, so a long line with a message in it read as
   "confused" and the message was never stored. Room for 600 tokens; a cut reading is noted, never passed off as a kind.
2. **The wrong thing, the wrong count.** The longest item name won, and the first number anywhere was the count
   ("three loaves ... would you like one" gave all three; "one bundle ... for two coins" sold two; "nails before ... a
   horseshoe now" sold nails). `World.item_in` now takes the thing after the last buy/sell/give word (else the last
   named) and the number standing with it, or one said about it later. A gift offered as a question is the villager's to
   take or refuse (no if they have plenty of it), and nothing moves on a no.
3. **Who has what.** Trade notes spell out who now has what, and a reply giving back what the villager just received
   ("nine coins and three chunks of ore are yours") is retried. Trades are now memories with their day (Garrick called
   a two-day-old sale "yesterday" and forgot the nails).
4. **Messages.** "Did you happen to ... pass along my message?" is a question about a message, not a new one; a message
   with no real content ("the traveller's message") is not stored; when nothing is understood it stays a question.
5. **Made up.** Directions to places come from the map (each place's way from the well); a villager says nothing done
   elsewhere that no record backs ("I've already asked Garrick to check the boards") and offers only its wares and its job
   (Maren gave away a cottage, rent-free); "you owe me" is checked even while a job is on offer; "from Thornwick" is
   not where a traveller comes from. If they ask two things, answer both.

New scenarios `tools/feel_blind2_1126.json` (written after the fixes, so a guard, not evidence): 52/52 over 2 runs.

## The bar, and round 3 (2026-11-26 night): 4/10 on the fixed scale

**Bar for PTC (owner, 2026-11-26):** two fresh blind runs in a row at 8+ with different player styles, no fault about
what happened (deals, items, coins, messages, promises, who is who) in either transcript as Claude reads it, and the
held-out suites holding. From brief 3 on, every brief carries the same score scale (8 = "mostly real people; a few small
slips in wording, none about what happened"), so rounds compare. Briefs: 3 terse trader, 4 curious gossip
(`tools/blind_playtest/prompt3.txt`, `prompt4.txt`). Stop and hand over as is if three rounds don't move the score.

Round 3 (`tools/feel_scripts/gemini_blind3_1126.md`, a terse trader): faults and general fixes:
1. "got 3 right here. 18 coins" gave the ore away as a gift. A price named is an offer to sell (quoted at the game's
   price) or a haggle on a job's pay (the pay stands), never a gift; a price that matches the deal on the table is its yes.
2. Prices made up by the reply model ("a single loaf is one coin, so two loaves require four"). Every "N coins" in a
   reply must be one of the game's prices, the deal on the table, a job's pay, the player's purse or a number in the
   decision; quote notes give each and total, and say the player's own figure doesn't change the price.
3. A trade read in an impossible direction (selling charcoal they don't carry) is turned round.
4. "maren give you my message?" (no "did") is a question about a message; "debt", "once you bring" without a job are
   claims the game has no record for; "they has" after a name became "they" is mended.
New scenarios `tools/feel_blind3_1126.json`: 46/46 over 2 runs (written after the fixes).

Round 4 (`gemini_blind4_1126.md`, a curious gossip): 4/10. Faults were real (none taste), each traced:
1. "only 3 coins for 3 loaves?! how about 6" closed the 3-coin sale: the player's figure is the *last* coin amount.
2. Counts: "want any bread? i got 3 loaves" counted one (a count with another mention of the same thing now counts);
   "1 iron ore for 3 coins?" was a price question (a price named with a thing is an offer, its way set by who has what).
3. The reply model offered to buy what the villager doesn't buy, and made up prices beside things: each price is now
   checked against the thing it is said with, and "I'll buy X" only for what the villager buys.
4. "You don't owe me anything, keep your things" right after Give moved them: a denial after a move is retried, and
   the game now shows what moved under the reply ("(you gave 1 iron ore; you got coins)"), as a game would.
5. "his cousin Lena": a fact's his/her is the player's; "Maren already knows" with nothing heard from Maren is retried;
   a player's claim about past deals ("didn't you pay 10 each?") is answered from the records and the real price.
6. Facts per slot kept to 8 (Barnaby the goat fell out of "other" after four newer facts).
New scenarios `tools/feel_blind4_1126.json`: 41/42 over 2 runs (the miss was the test, fixed). Brief 5: an ordinary
first-time player (`prompt5.txt`).

Round 5 (`gemini_blind5_1126.md`, an ordinary first-time player): 4/10, the third 4 in a row on the fixed scale. The
fallback check (is the judge grading taste?): every fault it listed was a real fault of the game's state, and each
round's player found different ones, so the flat score is new gaps found by new styles, not the model's ceiling; fixing
goes on (a bigger reply model only once the transcripts show the faults are the reply model's alone). Faults and fixes:
"I have some ore" given as a gift ("have some" is owning; a gift needs a sign of giving); a job's hand-in shown as
"(you gave nothing)"; "your debt of three lumps" during a job (no debts, ever); a name heard only inside a message not
learned; "do you remember what I told you about my grandfather?" answered with inventions (now the records word for
word, or "I don't remember"); "want to buy a loaf?" from the player read as buying; "here is a bundle of nails" claimed.
New scenarios `tools/feel_blind5_1126.json`: 32/32 over 2 runs (after the fixes). Brief 6: a sceptic setting traps.

Round 6 (`gemini_blind6_1126.md`, a sceptic): 4/10. More of what is left is now the reply model saying the game's facts
wrong (who has what, a price, what the other said) and fewer are the code's; fixes: an objection ("now it's two coins?")
is not a yes; prices are checked by the way they go (what you charge is your selling price, what you pay your buying
price, "a coin" too); more ways of reporting the other villager need a record; "you took my ... ore" after receiving it.
`feel_blind6_1126.json` 29/30. A side test of `gemma4:12b` for both steps: step 1 as good as the 9B (fresh 28/30,
held-out 49/50); its reply run was stopped for low memory (with the 9B loaded too, gemma ran mostly from system RAM),
so no verdict; it needs the 9B unloaded first (owner's call: it was not restarted).

Round 7 (`gemini_blind7_1127.md`, a chaotic joker): 4/10, the fifth 4. Faults were the game's again, from new gaps:
Give completed whatever deal was open whatever was handed ("take these 2 ore" bought the quoted dagger); a yes named
another thing ("deal for one herb" closed a bread quote); swaps ("3 ore and 5 coins for the dagger") read as a sale;
jobs took only all at once (now a part at a time, recorded, paid when complete); Garrick called Maren "he" (life.json
now has `pronouns` for the two villagers in play, shown in the prompt and used to resolve a message's pronouns:
"Sir Blorp says she owes him" for Maren is "Maren owes him"); the morning meeting was dated the night before (now
the day turns, then they meet, so it is "earlier today"). `feel_blind7_1127.json` 40/40 (after the fixes).

## Rounds 8-10 on the new method, and where it stands (2026-11-27)

Method since round 8: the game's facts reach the reply as named blanks the model places and code fills (deals, jobs,
wares, stock, messages passed on); one decision per part of a line; what changed hands and prices read back in any
wording (`tools/claims.py`, those two kinds); replays of past sessions (`tools/replay_session.py`) counted line by
line. Replay of round 3's 64 lines: about 9 false statements before, 2-3 after, every deal right.

Fresh blind runs stayed at 4/10 on the fixed scale (8 routine player, 9 patient player in character, 10 terse trader;
reports `tools/feel_scripts/gemini_blind{8,9,10}_1127.md`). Faults left, in order of weight:
1. Typed haggling still moves goods wrongly at times (a refusal with a counter-price read as agreement; a second
   trade run while the player argues): the reading of free-form deal talk by the understand step.
2. The reply model in free talk (no fact attached): who passed what to whom, a price stated wrong despite the blanks,
   small inventions about the past.
3. Every Gemini tester plays adversarially (traps, three asks per line), and the scale puts any wrong deal at 4.
Owner decision pending (see the session summary): narrow typed deals to the buttons and a plain yes to the quote on
the table, owner playtest now, or keep looping.

## Root causes, not patches (2026-11-27)

Rounds 3-10 were each fixed line by line and the score stayed at 4. So every fault reported in the ten blind runs
was sorted by cause (reports in `tools/feel_scripts/gemini_blind*_11*.md`):

| Cause | Faults | Rounds | What it is |
|---|---|---|---|
| A. Typed negotiation moved goods without consent | ~15 | 1-7, 9, 10 | A haggle, a question about the terms or a complaint was read as a yes, or re-quoted into a new deal. Plus a "numbers match = yes" shortcut. |
| B. History told wrong | ~20 | every round | Who paid whom, who passed what message, invented or merged personal details. Mostly in answer to **pointed** questions and challenges. |
| C. Unasked claims about state | ~6 | 5, 8, 9 | "Make sure you bring those nails", "you've got work if you want it". The model volunteers state it doesn't have. |
| D. A second question in a line dropped | ~4 | 8, 9 | One decision per line. |
| E. Wording and arithmetic slips | ~8 | most | Small. |

**Investigating B** (`tools/eval_recall.py`: same records, free talk, judged by code). Three hypotheses about the
prompt were tested and refuted:
- records in the villager's frame make the model swap pronouns;
- unlabelled personal facts make it guess;
- a temperature of 0.7 adds errors.

The current rendering scored best (42/48); first-person diary wording, slot labels and a temperature of 0.3 were all
equal or worse. The real split is the kind of question. Asked openly ("what did we trade?"), the model was right 8/8.
Asked pointedly ("who paid who for that ore?"), it answered from its priors (smiths sell) and flipped about half the
time. Gemini testers ask pointed questions all the time, and so would a real player checking up on a deal.

**Design change for B:** the understanding step now has a `recall` field: what the line asks the villager to recall
or settle about the shared past (deals, message, traveller, plan, job). It reads the 232 player questions from the
transcripts well, catching the many pointed ones the old keyword regexes missed. Each part it names is answered from the records
as facts (DEALS, ABOUT, PLANS, NEWS, job), checked by the blanks validator (numbers and the way round must be the
game's). A live action in the same line (a trade, a new plan) comes first; talk about the deal in hand is never
taken as a question about the past.

**Design change for A:** consent. Typed words move goods only on a plain yes to the terms on the table, with no
objection in the line. A counter keeps the deal open at the game's price. A question about the terms gets them
restated. A complaint is answered from the records. Totals are said as totals.

**Measurement change:** brief 10 tags every reply ok, slip or wrong, and scores by how often something is false,
so a round's fault rate can move even when the anchor score doesn't. The tally above is kept up to date each round:
a fix counts only if its cause's count falls in the next round.

### Round 11 (brief 10, casual player): 6/10, tags 32 ok / 18 slip / 9 wrong (15% wrong)

The first move off 4 in eight rounds. Gemini: "mechanical deals and item transfers worked cleanly every time", so
cause A did not appear. The 9 wrong and the main slip, by cause:

| Cause | Round 11 | Fix (general, not for the line) |
|---|---|---|
| R1 (part of B) the other villager's words or deeds made up ("Garrick sends his regards") | 2 | Any report of what they said or did needs a fresh record (today or yesterday); a broad report pattern, checked per sentence. |
| R2 the other villager's name said to the player ("Sleep well now, Maren") | 1 | A vocative check for the absent villager's name. |
| R3 recall false positive: a new plan read as an old one, plus a junk plan record ("somewhere") | 1 | The recall guide says a new plan is not a recall; plan records with no real place are dropped. |
| R4 a note asking for a fact without its value (a swap: "say what each costs") | 1 | The note carries the game's prices. Audit: every note that asks for a fact now carries it. |
| R5 a relayed "tomorrow" repeated on the day itself | 2 | Messages keep the day they were said; told later, their days are said from today. |
| R6 the plain-fact fallback reads as a ledger ("As I have it:", "Of you, I know:") | slip | One more try in the model's own words before the fallback; fallbacks without ledger prefixes; at most five things about the player. |
| R7 the player's "my left knee" became "my damp knee" | 1 | The possession check reads the line being answered and any adjectives. |
| C a past record read as still open | (round 8-9) | Each record in the prompt says whether it is over: settled, declined, done and paid. Measured in eval_recall (with vs without). |
| matching: "loaves of my bread" was not bread | under R4 | Item names are found with a possessive inside them. |

### Round 12 (brief 11, chatty gossip-lover): 4/10, tags 14 ok / 20 slip / 16 wrong (32% wrong)

A step back. Most of it was **regressions from the round-11 fixes**, which only showed on long, chatty lines with
several topics:
- the plain-fact fallback printed raw records ("you're from moved from (unknown); your work: testing neighbors");
- the swap rule, widened in round 11, fired on any two things and a "for" ("I don't swap goods, only coins");
- the "tell <villager> ..." rule took the message raw, unresolved ("Garrick told me warn me about a bold fox");
- recall answers came back on every line, and a new plan was read as an old one;
- the work backup stored "testing neighbors" as the player's work.

One fault was older: a gift of "one" loaf took all three.

**The cause behind the regressions was the testing.** The scenarios are short lines with one intent each; the blind
players write long lines with three topics, and routing that passes the scenarios misfires on those. From now on,
before any blind round, the real player lines of the last rounds are replayed through the code
(`tools/replay_session.py`), and misfire signs are counted by code (a swap note without a swap, raw record text, a
sentence repeated in one conversation, goods moved by typed words that aren't a plain yes or a handover). The code
Gemini played is the baseline.

Fixes:
- a swap needs goods set against goods, two different things;
- a told fact (what is known of them, the past deals, plans, news) is never printed raw: if the model's own words
  fail, the ordinary checked reply stands, with the note;
- recall answers need a sign that the line looks back, are given once per conversation, and a plan proposal is not a recall;
- a gift takes the count offered;
- the "tell" message goes through the same resolving as any message;
- the work backup takes only plain forms of work;
- slot values that say nothing are dropped.

A control round (the round-10 code on brief 10) is queued, to separate the brief's effect from the code's.

### Control round: the round-10 code on brief 10 (the round-11 brief and player): 4/10, 31 ok / 13 slip / 10 wrong (18.5%)

Report: `tools/feel_scripts/gemini_control_r10code_1127.md`.

What it separates:
- **Wrong replies:** 18.5% on the old code against 15% on the new, the same brief and player. Most of the drop from
  rounds 3-10 was the brief (a gentler player, and a scale by frequency), not the code.
- **The score:** 4 against 6. The difference is deals and items: the old code still broke them (half of a two-ore
  deal moved; a gift of a carved fox took a loaf of bread; a sale turned round), and the new code had none.

So the honest reading of round 11's 6: the code fixed deals; free talk improved only a little. Its faults (a message
from the other villager read as one to pass on; an event before they ever met; a job "done earlier" invented) are a
test set the fixes have not seen: replayed through the current code, they say whether the causes are fixed.

### Round 13 (brief 12, casual texter with typos): 4/10, 19 ok / 20 slip / 13 wrong (25%)

Gemini: "the underlying inventory and coin system handled every transaction accurately". What failed was narration:
- **Direction in narration** (3-4): a mixed account of two deals ("you gave me two herbs and paid me twenty coins,
  while buying a loaf from me") went unchecked, because the direction check gave up when the facts held deals both
  ways; "there are the three lumps of ore for you" after buying them.
  **Fix:** one general check against the deal records on every reply, clause by clause. The deal a clause speaks of is
  the one its numbers fit, or the thing's only way; it also holds "that ore is mine" against who carries it.
- **Plan records garbage at the source** (3): the place was the model's target even when it was a time ("go to
  tomorrow morning this morning"), the purpose was the model's whole sentence, a refusal was listed beside the plan
  agreed after it, and a meeting at the villager's own workplace during work hours was refused.
  **Fix:** the place is one of the village's places; the purpose is short words or nothing; a refusal superseded by a
  plan is dropped; a meeting at one's own workplace while working is a yes; "you said no" is held to who said it.
- **The counter-price from the wrong item**: "2 ore for 6 and the nails for 2" read 2 as the ore's price.
  **Fix:** with several things priced, the figure said with the deal's own thing.
- **Own name as a greeting** ("Garrick, that's a hard job"), and **narration of oneself** ("Garrick grunts, wiping
  soot..."): voice checks.
- **Recall answers dropped**: a correct account of one deal was rejected because the check wanted every number of every
  deal, and the plain fallback then went to the claim reader. **Fix:** one deal said whole is an answer; the game's own
  sentence skips the claim reader.

Running tally since the code took over deals (rounds 11-13 and the control): deals and items moved right in every
round; the wrong replies are almost all narration of state (who did what, plans, what was said), which is now checked
against the records rather than left to the model.

### Round 14 (brief 13, curious newcomer): 4/10, 28 ok / 25 slip / 10 wrong (16%)

The wrong rate fell (25% -> 16%), but deals went wrong more than once, which the scale puts at 4. By cause:
- **The persona advertised goods the game doesn't have** ("You sell horseshoes, tools and plain iron weapons"):
  Garrick quoted a hammer, then denied selling one. **Fix:** the persona's "You sell ..." is rewritten from the
  game's own stock at load, so the two can't disagree.
- **"iron hammer" read as iron ore** (the alias "iron"), and the model then filled in a horseshoe from earlier talk.
  **Fix:** a one-word name followed by another noun describes it; a line that names its own uncarried thing is not
  given a thing from earlier talk.
- **A message for Garrick arrived with his own pronouns** ("one of his horseshoes ... meet him") and **was told again
  on later lines** that only mentioned Maren. **Fix:** delivery says the listener's own he/she as "you"; news once
  told to the player isn't news again unless asked outright.
- **"Anything you want me to tell her?" became a garbled message.** **Fix:** an offer to carry word is a question.
- **"could you tell him I'd like to buy one of his horseshoes?"** was read as buying. **Fix:** a polite ask to tell
  someone is a message wherever it sits in the line, "him/her" resolved to the one named.
- **Direction:** "paying me twenty coins", and "You have the ore" right after taking it, are added to the general
  direction check.

Round 15 repeats brief 10 (the round-11 and control brief), for a like-for-like measure: the round-10 code scored 4,
round 11 scored 6.

## Fine-tuning, and what the fair test showed (2026-11-28)

**The pipeline works end to end and is repeatable** (`tools/finetune/`): judged replays become examples
(`build_dataset.py`), QLoRA trains an add-on on the 16 GB card (`train_lora.py`, about 35 minutes for the 4B, ~20 s a
step), and `merge_and_export.py` folds it in, converts it to GGUF (llama.cpp's converter: Ollama on Windows can't import
safetensors) and compresses it to q4_K_M with `tools/finetune/quantize` (a small program on llama.cpp's own quantizer,
since its `llama-quantize` doesn't build with VS 2022), then imports it into Ollama under a new name. Same size as the
stock model (2.5 GB for the 4B).

**The fair test** (trained on rounds 1-10 only, 246 examples; rounds 11-13 replayed, 156 replies, Gemini judge):
plain 4B 12.2% wrong, trained 4B writing replies 11.5%, trained 4B doing both 9.6%, the 14B 12.8%. Every gap is
inside the noise of a 156-reply test (about +/-3 points). Replies were not shorter (15.1 words on average against
14.8). So a small dose of examples neither helps nor hurts clearly; and the plain 4B scoring like the 14B says that on
these rounds model size was not what decided a wrong reply.

**What decided it, by cause** (the wrong replies of all setups, read one by one): about a third who did what turned
round ("Here's your 2 iron ore" when the villager received it), a third whose fact is whose ("Garrick is from
Thornfield" of the player's Thornfield), a third inventions. The first two are system causes, not model strength:
- **Two voices in one prompt.** The model read "you" as itself in the prompt and as the player inside notes
  ("All you have on it: you're from the millpond"), its own records named it as a stranger ("hung Garrick's
  horseshoe"), and the player's facts were bare fragments ("has a cottage"). **Fix:** one frame for all the model
  reads: "you" is the villager, the player and everyone else by name, every fact with its subject ("Tessa is from
  Thornfield"), the villager's own name turned to "you" in records and in the reading of the line; only the plain
  fallback sentence is in the spoken voice (`named`, `spoken`, `about_facts`, `Memory.fact_of`).
- **The deal restated by the model.** Even with a correct note ("you gave them the nails, they gave you 2 coins") the
  4B wrote "Nails taken. Two coins yours." **Fix:** as numbers are blanks the game fills, the whole clause is now one
  ([TERMS]: "you've sold me 3 iron ore, and here's your 9 coins (3 each)"), with its closing question; any other
  sentence of the reply on the deal is dropped (the deal is said once, by the game); a deal turned down says who
  keeps what.
- **Plans nobody decided.** A second ask in a line ("tell Maren the herb helped! wanna meet here tomorrow?") was left
  to the model, which said yes. **Fix:** an invitation anywhere in a line is decided like any plan ("here" is where
  the villager is), and a reply promising to meet is held to a plan agreed now or still open.
- **Whose thing / whose home**: "her cottage door" of the player's door, and the player's home town given to someone
  else, are checked like "my sore knee" already was; a "from" that names a house or a spot in the village is not
  stored as where they come from.

**Measurement change:** 156 replies can't show a 2-point gain. The gate is now all 15 rounds (about 800 replies, about
+/-1.2 points), old code against new on the same model, both judged.

**Measured on all 15 rounds** (813 replies a side, plain 4B, same player lines, Gemini judge; judged as each round
finishes, `Saved/eval/full/judge_as_we_go.py`):
- last commit 14.4% wrong -> the fixes above 11.7% (ok 44% -> 43%): about a fifth fewer wrong replies. Invented meetings,
  the player's home town on others, and the deal told backwards are gone from the replays.
- -> **9.8%** (ok 44%) with three more: **the fact store kept to real facts** (the reading step had stored questions, other
  people's news and bag contents as facts about the player: "Tessa: Maren saw you earlier", "Tessa is from talking to
  Maren"; now dropped at the source), **the context diet** (places only when the talk is about where; the player's facts
  only those the line touches, all of them when asked what you know), and small checks (whose door, who keeps what when a
  deal is off, deal words in the plain fallback). The diet alone looked even at 12 of 15 rounds; the package won over all
  15. Not yet separated.
- Seen in passing: the claim reader "corrected" a job's 15 coins to the ore's shop price when the villager turned down the
  player's 17; a figure the player named is now theirs, and a job's things are held to the job's pay.

What this says: a bigger model (14B) and a small dose of training changed nothing; the game owning a fact's wording
(deal terms) or the model's input being clean and consistent (one voice, real facts) did. The wrong replies left are
mostly the past retold with who did what turned round, then inventions.

## Which model, on today's code (2026-11-28 night)

The same 15 rounds and player lines, the same code, one model doing both steps (Gemini judge; a run cut short once
it was clearly behind, compared on the same rounds):

| Model | Wrong | Note |
|---|---|---|
| **Qwen3 4B Instruct 2507** (q4_K_M) | **10.6%** over 15 rounds (5.5% on rounds 10-13) | tuned only to answer without thinking |
| Qwen3 8B | 10.6% over rounds 10-13, where the 4B had 5.5% | the original Qwen3 release |
| Qwen3.5 9B (the 16 GB default until now) | 15.7% over rounds 10-12 (4B: 6.6%) | a think-first, image-reading model run with thinking off |
| Qwen3.5 4B | 15.7% over rounds 10-12 (4B on the same code: 8.4%) | haggles over the game's terms ("I'll pay you seventeen") |

Newer and bigger is not better here: the task is to keep to a script and sound natural, and the model tuned to answer
plainly does it best. All 2-3 s a turn. A judged sample of 30 "wrong" (4B) read against the records: about 4 the
judge's own, about 10 the system's (four causes, fixed and merged: a message's asking left in, a counter-offer
without the deal's clause, a tail on the terms' sentence, a like read off "allergic to"), about 16 the model's.
De-hardcoding (this game's names, titles, roles, places and trades from its data) measured 10.2% against 10.6%.

## The night of 2026-11-28/29: live baseline, the judge audited, and a change of shape

**Blind rounds on the pinned 4B (the finer scale):** round 15 (round 11's brief) **5.5/10**, 6 of 51 wrong (11.8%):
the best strictly scored round (round 11's 6 was on the looser scale; by its own count about 4.8); "item and coin
transfers always executed accurately"; what remained: stiff, evasive, reciting logs. Round 16 (round 12's brief)
**4.5/10**, 6 of 43 wrong, capped by jobs: the job's herbs handed in were paid as a sale, a plan kept read "it didn't
happen", a question about a past plan made a new one. Both rounds' causes are fixed on the r15 branch.

**The judge, audited both ways** (30 of its "wrong", 30 of its "ok", read against the records): about an eighth of its
"wrong" are its own mistakes, and it passes small inventions (a "village gatekeeper", "your map") and dodges; the
true wrong rate is about the measured one, 10-12%. With the kinds now tagged, the 4B baseline on the 15 rounds is
wrong 10.5% (state 5.4%, false 5.0%), **dodge 33.6%**, stiff 13.7%, ok 42%: a third of replies leave part of the line
unanswered, the largest thing between this and "real people".

**Tried and dropped:** the narrow recall answer (the one event asked about, in a clause the game words): on the 16
turns it touched, 0 ok / 5 wrong against 3 ok / 3 wrong; the game's record sentences read badly, and the model still
invents around them. Deciding each side ask with a rule (work, wares, a second price): wrong 12.6% against 9.3% after
6 rounds, dodges unchanged; cut. Both say the same: more facts handed in is not the lever for retellings or dodges.

**Training check** (226 judged-ok examples in today's format, 4B, the moments of held-out rounds the plain 4B got
wrong and as many it got right): ok 47% -> 57%, wrong 26% -> 23%; the hard moments still wrong 12 -> 12. Training
makes replies better rather than truer; a larger run waits for the decision point.

**Models, quick screens on today's code:** the Qwen3 4B Instruct 2507 beat Qwen3 8B, Qwen3.5 9B and Qwen3.5 4B with
thinking off (the 9B with thinking took about 45 s a reply); both tiers default to it. Gemma 4 E4B, Ministral 3 8B and
Nemotron 3.5 Bolt E4B are queued for the same screen.

**A change of shape: the reply plan.** The pipeline was built for one request a line; players ask two or three. A
line is now split into its asks, each matched to the game's answer to it or left the villager's own to answer, given
the model as a short numbered list; a part still unanswered gets its own short sentence, asked for alone and checked
like any reply. On round 13's lines: "got any work? also what do u think of maren?" -> "Got a job: bring me 3 iron ore
for 15 coins. Will you do it? Maren's a solid woman, keeps the village running smooth." Measured next on all 15 rounds.
