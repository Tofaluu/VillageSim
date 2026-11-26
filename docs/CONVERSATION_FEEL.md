# Conversation feel: the overhaul (Claude, 2026-11-26)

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

## The plan

1. **The bar as scripts:** the owner's real lines (`tools/feel_scripts/*.txt`), typos kept.
2. **A terminal prototype** (`tools/chat_proto.py`): tune the feel in minutes, outside Unreal; compare models by playing.
3. **Add the game back one piece at a time** (quests and trades, gossip, moods, speaking first), playing after each.
4. **Port to C++**, retire what the prototype shows is not needed (hooks, most guards, rule lists), and write the suite
   from the bar: name round-trips, who-said-what, no forced callbacks, sensible replies to confusion, judged on messy lines.
5. Only if the local model is still the ceiling: fine-tune a 4-9B model on dialogues in this format.
