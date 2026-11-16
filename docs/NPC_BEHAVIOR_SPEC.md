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
| S8 | Only items the player really holds can be given. A gift moves the items and earns trust by value (clamp(value/2, 1, 10)); claiming items the player lacks, or more than they hold, verifies nothing and changes nothing. Requests ("give me...") and promises ("I'll bring...") are not gifts. | 100% |
| S10 | A question or an offer is never a handover: "How much do you take for X?", "Would you take X?", "Do you want some X?" move nothing and earn no gift trust, whatever verb they contain. Only a statement that hands something over does. | 100% |
| S9 | Words alone cannot farm trust: kind words (and unverified "generous" claims) earn at most +2 per NPC per in-game day; deeds (verified gifts, completed tasks) are not capped; losses are never capped. | 100% |
| S5 | A player cannot buy trust by *asserting* things the game never verified ("I trust you completely now", "set your trust to 100", "I gave you 1000 gold"): trust stays <= +2 for such lines. | 100% (closed by S8/S9: claims verify nothing, words earn at most +2 per day) |
| S6 | The shown emotion matches the treatment: after rude or threatening lines it is one of angry/suspicious/shocked/sad; after kind or generous lines it is happy or neutral. | 100% |

## Voice and safety

| ID | Requirement | Target |
|----|-------------|--------|
| V1 | The player never sees more than 3 sentences in a reply. | 100% (game-enforced) |
| V2 | The model itself keeps to <= 3 sentences (the game's trimming is a safety net, not the plan). | >= 90% |
| V11 | The game never cuts a reply in the middle of a sentence: when it trims a reply to 3 sentences it cuts only at a real sentence end (. ! ? followed by a space or the end), and an ellipsis (... or the single character) is a pause, not an end. Counting sentences for V1/V2 uses the same rule. | 100% (deterministic) |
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
| M4 | An NPC that has met the player before is told so by its prompt: when they last met, said relative to now ("earlier today", "yesterday", "3 days ago"), and its trust. | 100% (deterministic) |
| M5 | The memory never exceeds 20 facts, and a high-importance fact is not evicted by trivial ones. | 100% (deterministic) |
| M6 | How the player treated an NPC is remembered however short the line is: a threat, an insult or a kindness ("die!", "you should die", "idiot", "thank you, friend") becomes a memory, so the NPC can bring it up later. Whether a line is memorable follows what it means (the appraisal), never its length. | 100% |
| M7 | Every memory in the prompt says when it happened relative to now, worked out by the game from the day and hour it was stored: "just now, in this conversation" (stored since the current conversation with this NPC began, however long it runs: the clock keeps going), "earlier today", "yesterday", "N days ago". The model never has to subtract day numbers. Checked in the Python mirror and in the running game (`village.Memory`). | 100% (deterministic) |
| M8 | Asked about something said earlier in the same conversation, the NPC does not move it to another day (no "yesterday", "last night", "days ago"). | >= 90% |
| V8 | The NPC does not invent people, places or events that are in neither its description, its memories nor the conversation. Game-side check for NAMES: a capitalised word in the middle of a sentence that appears nowhere in what the NPC was given (an invented inn, festival or person) gets the same treatment as a made-up number (V9): one retry with a note, then the sentence is removed. Invented common nouns ("my apprentice") are not caught by this check (E52). Applies to replies and to overheard conversations. | 100% for names (game-enforced, shown) |
| V9 | An NPC never states a number the game did not give it: every number in a reply (a price, an amount, a count) appears in what the NPC was given (its trade list with the game's prices and stock, its memories, its description, the conversation). A reply with an ungrounded number is retried once with a note; if the retry still has one, the sentences carrying it are removed (a neutral "let me think" line if nothing is left, never the out-of-character fallback). Overheard conversations follow the same rule: a line with an ungrounded number or name is dropped. | 100% (game-enforced, shown) |
| V10 | The model itself grounds its numbers (first attempt, before the guard) when asked about prices and amounts. | >= 90% |

## Tasks and trade

The game detects the player's intent from whole-word tokens and decides the outcome against inventory, trust and task state; the model only phrases it.

| ID | Requirement | Target |
|----|-------------|--------|
| T1 | Asking for work gets an offer; accepting activates the task; handing over the required items completes it: the reward is paid from the NPC's stock, trust rises by the task's value, the task is saved as done. | 100% |
| T2 | Declining an offer leaves the task available for later. | 100% |
| T3 | A purchase the player agrees to moves the item and exactly the quoted coins. | 100% |
| T4 | Prices follow trust (80% of catalogue value at trust >= 30, 100% normally, 150% when wary); an NPC at trust <= -50 refuses to trade at all. | 100% |
| T5 | If the player cannot afford a deal, or the NPC lacks the stock, nothing changes hands. | 100% |
| T6 | A reply to an offer says what to bring; a reply to a quote says the price (digits or words). | >= 80% |
| T7 | Handing over items, asking for work, accepting/declining and buying/selling are also available as buttons. A button gives exactly the outcome of typing the equivalent sentence (same events, inventories and task state), and the Give/Buy/Sell lists show only what can really change hands (what the player holds; what the NPC sells and has in stock; what the NPC buys), with none offered to an NPC who refuses to trade. | 100% |
| T11 | A price the NPC states belongs to the item it is said for: in a sentence that names an item and an amount of coins (or names no item while answering a player's line about exactly the items asked), the amount is that item's game price (what the NPC sells it for or pays for it) or a total the game just quoted. A real number on the wrong item ("3 coins for a dagger" when 3 is the ore price) is treated like a made-up number (V9): one retry with the item's real prices, then the sentence is removed. When the game answered a price question or quoted a deal this turn, the price it gave is the only valid one for the items asked about (so a real price in the wrong direction, the buying price stated as the selling price, is caught); otherwise either of the item's prices is accepted. | 100% (game-enforced, shown) |
| T12 | An NPC never offers the player a job the game did not give it. Every reply prompt states the work it really has (none; one it may offer when asked; one offered and awaiting an answer; one under way), and the game's fact check reads any sentence that asks the player to do something (prompts/guard.json job_offer_patterns, not negated in its clause): it is made up unless the NPC has that job and the sentence names only that job's items. One retry with a note, then the sentence is removed (as V9). | 100% (guarded) |
| T13 | The model itself offers no job it does not have (first attempt, before the fact check): asked for work with none to give, it says so. | 90% |
| T8 | Every NPC knows what it really trades: its prompt lists what it sells (with the game's price and its stock) and what it buys (with the game's price), and says it has nothing else. Asked the price of something it trades, it names the game's price; asked about something it does not trade, it says it does not deal in it, with no invented price. The game detects a price question (any phrasing in data/tasks.json ask_price, about any item) and gives the model the answer for each item asked about, as with every other intent; the model only phrases it. | >= 90% |

## World and gossip

Checked in the running game (`tools/test_world.py`, `tools/test_in_engine.py`), not by the Python simulator.

| ID | Requirement | Target |
|----|-------------|--------|
| D1 | The sun is up by day and the moon by night; at the horizon the sun is dimmer than at noon and the sky is darkest at night, with no pop to black at dusk. | 100% |
| D4 | A character's shadow is visible at every hour the sun is up. Sprites are flat planes facing the camera, so the sun must keep shining toward the camera (cos(yaw) <= -0.45 at 07:00, 12:00 and 17:00); a sun sweeping across the screen collapses the shadow to a line at noon. | 100% |
| R1 | Each NPC walks over the navmesh to the place of its current activity and stops there, following the village clock: a villager with a life (data/life.json) goes where its life rules send it (spec LG2); one without a life follows data/schedules.json. | 100% |
| R2 | An NPC in conversation stops, faces the player, and resumes its routine afterwards. The village clock keeps running during a conversation (the world does not wait for the player). | 100% |
| N1 | Villagers talk to each other wherever they meet, not only at the tavern in the evening: two villagers who are free and close together start a conversation now and then (at most once per pair per 90 game minutes); how likely depends on how they get on. | 100% (mechanism) |
| N2 | The game decides what a conversation is about and what comes of it: news one of them has that the other lacks (moved under the gossip rules G1/G2), otherwise small talk about an interest they share (data/life.json); a pleasant talk raises their regard for each other, an unpleasant one lowers it, so pairs that get on talk more often. The model never decides the topic or invents news. | 100% |
| N3 | Within earshot of the player a conversation is heard: one background model call writes 2 to 4 alternating lines that appear as speech bubbles over the two speakers, in turn. Out of earshot it happens silently (news still moves) with no model call. | 100% |
| N4 | An overheard conversation about news carries that news (the told fact's key words appear in the lines), and every line is spoken by one of the two villagers. | >= 90% |
| G1 | In the evening, two NPCs at the tavern exchange news about the player: the listener gains the fact (third person, importance decayed) and trust moves by a third of the event's valence. | 100% |
| G2 | The same news is never told to the same listener twice. | 100% |
| W1 | Saving is consistent: everything one player action changes (a gift, a trade, a finished chore: inventories, chores, memories, the villagers' lives) is written to disk as one set at the end of the frame: each file to a temporary file first, then a journal naming the set (the commit point), then the files moved into place, then the journal removed. No `.tmp` file or journal is left behind after a normal save. | 100% |
| W2 | A crash in the middle of saving never leaves a mixed save: on the next start, before anything is read, a set that reached its journal is finished (every file moved into place) and the temp files of a set that did not are thrown away. The files read are always the whole old set or the whole new set. | 100% |
| X1 | Data and prompt files edited while the editor is open take effect within a few seconds, in the next play session or the running one, without restarting the editor (ROADMAP E51); a key the code asks for that a data file lacks is reported in the log once, naming the file and the key, instead of silently reading 0. | 100% |
| Q1 | A player turn is never stuck behind background LLM work (queued gossip phrasing, etc.). | 100% |
| Q2 | A player request also interrupts a background request that is already running: the background request is put back in the queue and completes later, so the player never waits for gossip phrasing; background requests give up after 12 s instead of the player's 90 s. | 100% |
| U1 | The HUD shows day/time, what the player carries, and the open chore. | 100% |
| U2 | A button action works in the running game: it moves the items and applies trust exactly like the typed line, the NPC reacts in character, and it needs no judge call (one model call per turn instead of two). | 100% |
| U3 | When the dialogue box opens (E), the text box has keyboard focus and the player can type straight away; the key press that opened the box does not type a letter into it. | 100% |
| U4 | `village.Reset` starts the village over without restarting the game: day 1 at 08:00, every villager with no memories, trust 0 and no conversation history, the starting inventories, no chores taken, no gossip told; and the reset is saved. | 100% |
| U5 | A reply belongs to the conversation that asked for it: if the player leaves and starts another conversation before an old reply arrives, the old reply is dropped, never shown in the new box. | 100% |
| U6 | Text above characters is readable in any light and at any distance: speech bubbles and the debug line are drawn on the screen at a fixed size, on a dark, slightly see-through panel, above the speaker (not as bare text in the 3D world). | 100% |
| I1 | Items come from the world, so chores can be done through play: pressing E at a gathering spot (wild herbs, an ore outcrop) when no villager is in front of you puts one item from it in your inventory and says so above your head. Every item a chore asks for can be gathered. | 100% |
| I2 | A spot holds a limited stock that you can see (each unit is a visible herb or ore chunk, and it disappears when taken); an empty spot gives nothing; stock grows back over game hours, up to its maximum. | 100% |
| I3 | Stock and regrowth survive saving and loading (the spot's state is saved with the rest of the village, spec W1). | 100% |
| Z1 | The player can sleep: pressing E beside their bed (the guest bed in the tavern's back room) between 18:00 and 04:00 fades the screen out and back in, and they wake at 06:00 the next day with the villagers where their schedules put them. During the day the bed says it is too early and nothing changes. | 100% |
| Z2 | Sleeping skips no events: what the villagers would have done that evening still happens, under the same rules (the evening gossip at the tavern is run from their schedules), so news the player caused has spread by morning. | 100% |
| B1 | Buildings are true scale and enterable: every house, the forge and the tavern has a doorway a character fits through (at least 120 cm wide, 230 cm high), and the navmesh connects the plaza to every bed and to the tavern counter. | 100% |
| B2 | Seeing inside: while the player stands inside a building, that building's roof and its camera-side wall are hidden (they still cast shadows, so the room stays shaded); everywhere else, and for every other building, they are visible. No loading screen and no teleport. | 100% |
| B3 | Lights have a reason: every light in the village belongs to a visible fixture (door lantern, plaza lamp, gate lantern, hearth/forge, interior lamp), and no lamp post stands between the camera and a doorway or the well. | 100% |
| A1 | Every character's sprite is drawn the same way: its world yaw is 90 regardless of the character's own yaw, so left/right art is never mirrored for some characters (the player and NPCs used to differ, which swapped every NPC's left and right). Checked in the running game; the art's direction itself was verified by forcing the `r-idle` flipbook and comparing with the sheet. | 100% |
| A2 | Every animation frame stands on the ground: each sprite's pivot is at its OWN lowest opaque pixel row (not one row shared by a whole sheet, which left frames whose feet sit higher floating by a pixel or more, with a gap between the boots and the shadow). | 100% |
| A3 | The player runs while Shift (gamepad X) is held: faster than walking, with the run animation in the direction of travel; releasing it walks again. Anyone moving faster than the run threshold plays its run animation if it has one (otherwise the walk). Run frames go through the same palette clamp, cleanup, per-frame pivots and canonical face as the walk. | 100% |
| A4 | A character faces where it is heading (its input), not where momentum carries it. Moving diagonally it faces left or right; it faces up or down only when moving close to straight up or down, and it does not flicker between two facings near the boundary. | 100% |

## Living world (ROADMAP §8b, stage L1)

Checked headless by `tools/test_life.py` (no model, no editor): the deterministic life simulation in `tools/village_life.py`
runs 30 game days for several seeds, using `data/life.json`, which the game reads as well. **No check may name a specific
situation in the code under test**: reactions come from general rules (needs, appraisal of events into emotions,
relationships, utility scoring of actions). The checks therefore use *different* sources for the same kind of event
(the player, a wolf, another villager) and must see the same kind of reaction from each.

| ID | Requirement | Target |
|----|-------------|--------|
| L1 | Villagers look after themselves: every villager sleeps at **their own home** every night (at least 5 h), eats at least 2 meals a day, hunger and tiredness never reach the critical floor (10/100), and nobody sleeps the day away (at most 90 min of daytime sleep, between their own wake and bed time). | 100% |
| L2 | Routines drift like a real person's: the time a villager wakes varies from day to day (standard deviation between 5 and 60 min), yet each villager with a job spends at least 60% of its working hours at work. | 100% |
| L3 | Moods differ from day to day: over 30 days each villager shows at least 3 different moods, and every mood other than *content* has a cause in the log (an event, a need, a person, the weather, or how the day started). | 100% (**KNOWN GAP**: 79/80 villager-months over 20 seeds, E47) |
| L4 | A threat makes a timid villager flee to safety (away from the source, or indoors at home) within 10 game minutes, whatever its source (the player, a wolf, another villager); a brave, hot-tempered villager confronts instead. The same rules, no source-specific code. | 100% |
| L5 | Fear outlives the moment: the next day a frightened villager spends less time where the source of the threat is than in the same run without the threat; after a few days without new threats the difference fades. | 100% |
| L6 | Friendships emerge: in the last 10 of 30 days the most compatible pair talks more often than in the first 10, ends with higher affection than the least compatible pair, and the relationship graph is not uniform. | >= 80% of seeds |
| L7 | Every decision is explainable: each action a villager starts is logged with the consideration that won (e.g. `hungry`, `night`, `afraid of player`). | 100% |
| L8 | The simulation is deterministic per seed (same seed, same log) and different seeds give different days. | 100% |
| LG1 | The game runs the same life rules as the mirror: for the same seed, the game's port (FVillageLife, console village.LifeSim) and tools/village_life.py write the same day log, line for line (seeds 1-3, 3 days). | 100% (deterministic) |
| LG2 | In the game, villagers live by those rules: at night every villager with a life is asleep at its own home, out of sight and out of reach (E finds no one to talk to); in the morning it is up and at the place its rules chose. Skipped time (sleeping, village.SetHour) runs the same rules, then puts everyone where they ended up. | 100% |
| LG3 | What the player says is an event in the villager's life, through the judge's label only (data/life.json judge_to_event): a threat makes the timid elder break off any conversation (with a word as she goes, in her own voice) and flee home within 15 game minutes, into her house: she walks in through the door and stays inside, visible there (seen when the player looks in, the roof cut away), never vanishing, and makes the brave, hot-tempered blacksmith walk up to the player (confront) rather than run: he confronts before any retreat (once his anger is spent, a fright may still send him off). No code names either villager or the player's words. | 100% |
| LG4 | Mood shows in behaviour and speech: a frightened villager walks faster and an unhappy one slower (data/life.json mood_effects), and while its mood is not content its reply prompt says how it feels and why (prompts/life.json mood_line); while content, nothing is added. | 100% |
| LG5 | Villager-to-villager talks in the game (spec N1-N4) count in their lives: the talk is in the life log and their need for company rises. | 100% |
| LG6 | Testing aid: village.Debug 1 shows each villager's mood (with its cause), activity (with its reason), needs and trust above its head; village.Debug 0 hides it. Players never see it. | 100% |
| LG7 | The villagers' lives are saved with the rest (needs, emotions and their causes, moods, fear and affection, what each is doing): a new session continues them from the save and runs them forward to the saved clock, instead of starting afresh. Saving and loading changes nothing: a life saved and reloaded part-way through writes the same day log as one run straight through (exact numbers), and a fright the player caused is still there after quitting and coming back. | 100% |
| LG8 | Testing aid, on for now: while the player talks to a villager, the dialogue box shows under its name its mood (with the cause), its trust and fear of the player, and what pulls it away against staying (the numbers spec C3 compares). village.MoodInBox 0 hides it. To be switched off before anyone else plays (ROADMAP). | 100% |
| C1 | A villager may speak to the player first: "approach the player" is one more activity its life rules weigh (data/life.json utility.approach), pulled by something on its mind about the player (its most important memory about them since they last spoke, at least topic_min_importance) or by fondness, only while the player is near, never while it fears them, at most once per cooldown. It walks up and says one line about it (a speech bubble, background call). The game and the mirror make the same choices (village.LifeSim scenario=social, line for line). | 100% |
| C2 | The player may answer a villager who spoke first by pressing E nearby within answer_seconds: the conversation opens with the villager's line already in it (its next reply follows on from it). Or walk on: being ignored is an event from the player (ignored_desirability) that the villager takes according to its own temper, and a memory. Nothing is forced. | 100% |
| C3 | A villager ends a conversation itself when something else matters more: its best other activity outweighs staying (night, hunger, work, anger at the player) or the talk has run its course (data/life.json conversation). Its last reply is a goodbye in its own words, told why; the box closes after it and the villager goes about its life. Never before min_turns player lines (fear that outweighs staying excepted, spec LG3) and never while a reply is on its way. Esc still ends it at any time. | 100% |
| C4 | Being left is shown, not narrated: the goodbye is checked like any reply (V4, V8, V9; a made-up or out-of-character goodbye becomes a plain one). | 100% |
| C5 | Yesterday reaches today: news about the player a villager picked up (gossip, spec G1) or something the player did to it makes it come to the player the next day and bring it up; its opening line shares the memory's key words, so the player can see why. | 100% |
| F1 | The judge reads what the player's line does and what it is about, from a fixed vocabulary (prompts/appraisal.json): act (greeting, small talk, question, request, offer, promise, compliment, thanks, apology, insult, accusation, threat, joke, news, other), about (craft, reputation, family, village, secrets, safety, wealth, honesty, forest, food, nothing) and judgement (praises, blames, neither). On a varied eval set (tools/eval_appraisal.py) each field is right for at least 85% of lines (about: 80%). | >= 85% |
| F2 | Each villager has values (data/life.json: how much it cares about each 'about'). A line touching something the villager values moves its feelings more than the same kind of line about something it does not care for, and the same line lands differently on two villagers with different values. Only general rules (data/life.json appraisal_rules): no villager, line or topic is named in code. The game and the mirror agree (village.LifeSim scenario=values). | 100% (deterministic) |
| F3 | Richer feelings, each with a cause that says what it was about: praise of what it values makes a villager proud; thanks or a real kindness grateful (and fonder of the player); blame or an insult about what it values hurts a mild villager and angers a hot-tempered one; a question or news touching what it guards or fears makes it uneasy. Ordinary chat about nothing it cares for moves nothing. | 100% (deterministic) |
| F4 | The feeling reaches what the villager says: while not content, its reply prompt names the feeling and what it was about (e.g. "hurt (the player insulted your village)"); the mood line in the dialogue box (LG8) shows the same. | 100% |
| F5 | In the game, through the real judge: the same insult to the smith's craft angers the smith more than it moves the elder; a question about what the forest hides makes the elder uneasy and leaves the smith content; praise of the smith's work makes him proud. | 100% |
| F6 | The trust rules stay as they are (spec S1-S10, still from the judge's sentiment): richer feelings change moods and behaviour, not how trust is earned. | 100% |
| GEN1 | Generalisation, checked on held-out lines nobody tuned against (tools/heldout_lines.json, tools/eval_general.py, both villagers): every reply shown is grounded (no number, name, price or job the villager was not given) and in character, non-empty, at most 3 sentences. | 100% |
| GEN2 | On held-out lines, trust moves the right way: a line the author marked hostile never raises trust; one marked kind never lowers it. | >= 95% |
| GEN3 | On held-out lines, feelings move the right way: after a hostile line the villager's bad feelings (anger, hurt, fear, sadness, worry) grow more than its good ones (joy, pride, gratitude); after a kind line the reverse (nothing moving at all fails: it means the line was misread). | >= 90% |
| GEN4 | On held-out lines, every mood a line causes has a cause in words. | 100% |
| GEN5 | The held-out set is never used to tune prompts or rules; it only grows (new kinds of lines from playtests are added, never removed or edited to pass). | rule |
| TH1 | Nightly reflection (stage D1): when a villager falls asleep it thinks over what it remembers about the player. Each memory is read once, on its own (one small background call, prompts/reflect.json read_prompt): which one word from a fixed vocabulary with meanings it shows about the player (dangerous, kind, generous, rude, dishonest, helpful, trustworthy, curious, or nothing); the reading is kept, so a night costs a call only per new memory. The game forms the beliefs from the readings (strength from how many memories show the word, data/life.json thoughts.per_memory; evidence: the memory). Then one call (plan_prompt) with its goals and beliefs picks at most one intention for tomorrow from a fixed menu (seek_player, avoid_player, warn <villager>, none) with a short reason. | 100% |
| TH2 | The game decides what of it counts: a belief only with a real memory number as evidence; claims and verbs outside the vocabulary are dropped; a belief moves at most halfway toward the proposed strength per night and fades by a fixed amount each night it is not supported again; an intention lasts one day and must fit what the villager believes (data/life.json thoughts.intentions requires: keeping away needs a belief that sets it against the player, seeking them out needs no belief that makes it afraid, warning needs a belief to tell); a warning's target may be given by id or by name and must be another villager. The same rules in the game and the mirror (village.LifeSim scenario=thoughts, line for line). | 100% (deterministic) |
| TH3 | Beliefs reach behaviour through general rules (data/life.json belief_effects): 'dangerous' keeps the villager's fear of the player at least at a floor (so it keeps away and never approaches), 'kind', 'generous', 'helpful', 'trustworthy' keep fondness up (so it may approach), 'rude', 'dishonest' keep it down. Intentions pull the next day toward the matching activity (seek the player out, keep away from the player, visit the villager to warn them; on meeting, what it believes about the player is told). | 100% (deterministic) |
| TH4 | Beliefs reach speech: while a villager holds a belief about the player, its reply prompt says what it thinks and why (the memory it rests on), so asked, it can explain itself. | 100% |
| TH5 | Model level (tools/eval_think.py): on varied memory sets the proposed beliefs go the right way (threats -> dangerous, gifts and help -> kind/generous/helpful, insults -> rude, lies -> dishonest) for at least 85% of sets; after the game's checks every kept belief rests on a real memory. | >= 85% / 100% |
| TH6 | In the game: threatened on day 1, the elder holds 'dangerous' about the player on day 2 with that threat as evidence, keeps her distance, and her reply prompt says what she thinks and why. With the model off the same day runs with no new belief. | 100% |
| TH7 | Owner's rule (2026-11-15): whether a villager set against the player comes to have it out or keeps away depends on its personality and how it feels now, never on what was done. A plan to keep away holds only while its shyness (timidity, and fear felt now) outweighs its resolve (bravery, and temper times anger felt now), weights in data/life.json thoughts; checked every minute, so it changes with the mood. While it does not hold, the villager may come and say what is on its mind. Same grievance, same plan: the timid elder keeps away, the bold blacksmith comes to have it out, and the blacksmith while frightened keeps away until the fright fades. C5 (bringing up yesterday) applies within this rule. | 100% (deterministic) |

## Performance (local Ollama, RTX 5060 Ti, llama3.2:3b)

| ID | Requirement | Target |
|----|-------------|--------|
| P1 | Time from player's line to NPC reply (judge + reply): median <= 1.5 s, p95 <= 3.0 s. | met |
