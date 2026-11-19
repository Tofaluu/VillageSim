# Game loop options (for the owner to choose; drafted 2026-11-18, revised the same day)

## Revised 2026-11-18: a continuous life, not a run

The owner: the game is played continuously, like a life sim; you live in the village and the world changes around you over
time. So the structure has three layers, and Options A-D below are no longer whole games: they are **chapters** (story arcs)
that happen inside the continuous life. A chapter's outcome never ends the game. It changes the village for good.

**1. Everyday life (always there).** Each day you have something of your own to do, people to talk to, and things that need
doing. The villagers live their own lives (that exists: needs, moods, work, meals, sleep, talking to each other, gossip,
beliefs about you). What is missing is **your own livelihood**: the daily thing you do, as farming is in the genre. Candidates
that fit a conversation-led game:
- **A trade you take up:** apprentice at the forge, help at the inn, work a plot of the farm. Who teaches you depends on who
  trusts you. Income, skills, and a reason to see people daily.
- **The village's go-between:** carrying messages, goods and news (pass_message, trade and gossip exist). Your work *is*
  talking. It is the most original choice and the most AI-native, but it needs care so it doesn't become fetch quests.
- **A place of your own:** you arrive, are given a run-down cottage, and fix it up and furnish it. That's a long goal, and
  it gives you somewhere for villagers to visit.
These combine: a home of your own, plus one trade.

**2. Chapters (story arcs, days to a season long).** Situations that start from the village's state and run their course:
- *The Stranger's Verdict* (Option B) as **the opening chapter**: you arrive, something burns, you're suspected. How it
  resolves decides how the village first sees you, and has lasting effects: who trusts you, who was blamed and holds a
  grudge, whether the mill is rebuilt.
- *The Festival and the secret* (Option A) as a seasonal chapter, once you are trusted.
- *The Mender* (Option C) when a quarrel breaks out between villagers.
- Later chapters come from an event director picking from the village's state (stage D5): a storm, a shortage, a stranger,
  someone falling ill, a romance.
Each chapter's outcome is decided by the game from trust, beliefs, knowledge and relationships, and it leaves a mark.

**3. The world changing (seasons and years).** Seasons with festivals; relationships that develop between villagers (D4:
friends, quarrels, courting, marriage); villagers' lives moving on (an apprentice grows up, someone moves away, a newcomer
arrives, a building is built or lost); your standing, and roles you can take (council seat, master smith). The village after
a year of play differs from another player's, because it came from how each of you treated people.

**What this means for the work order.** The vertical slice becomes **the first weeks of a life**: arrival, the opening chapter,
one livelihood, a home, the four villagers, and one seasonal change. The depth stages D2-D5 become the engine of layers 2 and 3,
so after the slice they are central, not optional. The Python mirror retirement (step 4) matters even more, since a
long-running world is built on many more rules.

**Decided 2026-11-18:** the livelihood is **the go-between with a home of their own** (docs/OWNER_DIRECTION.md).

**Owner decisions still open:**
1. ~~The player's livelihood~~ (decided: the go-between, plus a home).
2. The opening chapter: The Stranger's Verdict (recommended: tension from minute one, the best showcase and pitch), or a
   gentler arrival?
3. Time scale: how long is a season in play (for example 28 days at 17 real minutes = about 8 hours of play per season)?

---

## The original options (now: chapters inside the continuous life)

The owner's brief: you have to talk to the villagers, and how those conversations go, and how the villagers come to feel,
leads to different endings. AI stays central. It should become a sellable game and a portfolio piece.

What every option shares, because it is what the game already does well:
- **Talking is the main verb.** Free text, judged by the game, remembered, passed on as gossip, turned overnight into
  beliefs about you (TH1-TH8), and shown in moods, in who comes up to you, and in prices and jobs.
- **The game decides the ending, the model only phrases it.** An ending is a rule over game state: trust per villager,
  beliefs and the memories they rest on, what each villager knows, relationships, deeds done. The model writes the
  epilogue lines from that state, with the same grounding guards as today. Two players with different conversations get
  different endings for reasons the epilogue can name ("You told Maren the truth about the mill; she remembered").
- **A short, bounded run** (about 5-7 in-game days, at 17 real minutes per day: roughly 1.5-2 hours) with a clear end, so
  a stranger can finish it, and so it can be replayed with a different approach. Replays differ because the villagers'
  temper, values and relationships vary per save (stage D5, in a small form).
- **Four villagers:** the blacksmith, the elder, the innkeeper and the farmer (the last two exist as data).

---

## Option A: The Festival (the existing proposal, sharpened)

**Premise.** You arrive a week before the village's harvest festival. On festival night the elder decides whether to trust
you with the village's secret: what lies in the forest, and why nobody goes there.

**Each day.** Talk, help (chores, trades, passing messages), and be talked about. The secret is held in pieces: each villager
knows part of it and shares a part only with someone it trusts and believes kind or trustworthy (an extension of the gossip
share rule G6). The elder watches what the others say about you.

**Endings (from game state on day 7):**
- **Trusted:** the elder's trust and beliefs pass a threshold, and enough villagers vouch for you. You are told the secret
  and shown the forest. The best ending.
- **Welcome guest:** liked but not trusted. You enjoy the festival and leave the next morning, still an outsider.
- **Unwelcome:** feared or disliked by most. The festival goes on without you; the epilogue says why, naming the deeds.
- **Found it yourself:** you pieced the secret together from what you heard, without the elder's blessing. The village
  reacts according to each villager's values (the elder is hurt, the blacksmith is impressed...).

**Strength:** simple, warm, and fits the cosy HD-2D look. **Weakness:** the goal is passive ("be liked"), so the middle days
can feel like grinding favour. **Needs:** secret fragments as data, knowledge sharing gated by trust and belief (a light D2),
ending rules, epilogue writing.

---

## Option B: The Stranger's Verdict (a social mystery)

**Premise.** The night you arrive, something happens: the mill burns, or the tithe box goes missing. You are the stranger, so
you are suspected. In seven days the village meets and decides what happens to you.

**Each day.** Talk to clear your name, find what really happened, or turn the village against someone else. The truth is a
set of facts held by villagers who saw things: the farmer saw a light at the mill, the innkeeper knows who left late. Each
one shares only when its own personality, mood and trust allow it. People lie to protect a friend or a secret, and the game
knows when, so a lie can be caught. Gossip works for and against you: what you say about someone reaches them.

**Endings (the meeting on day 7: each villager's voice comes from its beliefs about you and what it now knows):**
- **Cleared, and the truth told:** you found the real cause, with evidence the villagers hold. They believe it because of
  who told them.
- **Cleared, the truth buried:** they like you enough to let it go. The cause stays hidden.
- **Scapegoat:** you turned them against someone innocent. You stay, and the epilogue shows what it cost that villager.
- **Exiled:** the village believes you did it.
- **Run off:** you leave before the meeting. The epilogue says what they think of you afterwards.

**Strength:** conversation has real stakes from minute one: questioning, persuasion, alibis, lies. It shows off what the AI
does best, beliefs formed from what villagers hear and passed on. It replays well (the cause and the witnesses vary per save),
and it is the easiest of the four to sell in a trailer ("convince a village you're innocent, in your own words"). **Weakness:**
the most design work: an authored mystery structure with variations, plus knowing who knows what and lying (D2). The 3B
model must keep a lie consistent; the game owns the lie's content, and the model only voices it. **Needs:** D2 (knowledge and
lies), an event generator for the incident (a small D5), meeting and verdict rules, evidence as data.

---

## Option C: The Mender (relationships)

**Premise.** The village is split by an old quarrel: the blacksmith and the farmer haven't spoken since the flood, and the
innkeeper takes sides. The elder asks you to help before the festival, or the village won't hold it together.

**Each day.** Carry messages (pass_message already exists), meddle, tell truths or convenient lies, and set up meetings. Every
villager's feelings about the others change from what you do and say (D4 relationships). You can make things better or much
worse.

**Endings (from the relationship graph on festival day):** reconciled (everyone at one table); a fragile truce; the quarrel
deepened (two festivals); or the village unites against you, the meddler, when they compare notes on what you told each
of them.

**Strength:** warm, personal, and uses relationships between villagers, which is visibly alive (who sits with whom). **Weakness:**
it depends on D4 being deep and readable, and the player's goal is indirect. **Needs:** D4, comparing notes (gossip about what
you said), ending rules over the graph.

---

## Option D: Settle (open-ended)

**Premise.** You arrive with nothing. Over a season of about 20 days, find a place: an apprenticeship at the forge, a room at
the inn, a share of the farm, or a seat at the elder's council.

**Endings:** who takes you in, decided by trust and beliefs, what you did for them and what they heard about you. Several
can be reached. A farewell ending if nobody does.

**Strength:** the least authored content and the most sandbox, close to what exists today. **Weakness:** weak pacing and
little tension. It is the hardest to make a stranger finish, or to show in two minutes.

---

## Recommendation

**B, The Stranger's Verdict, set in the festival week from A.** The festival gives the setting and the clock (the meeting is
on festival eve), and the mystery gives every conversation a purpose. It is the strongest match to "your conversations and
their feelings decide the ending": the verdict is literally the villagers' beliefs about you, formed from what you said and
what they heard. It is also the best showcase of the AI, and the best pitch.

**Cost, honestly:** B needs D2 (who knows what, lies) and a small incident generator. Those are the depth stages the new order
pauses, but here the loop would choose them (step 6 of the order). For the vertical slice, a **fixed mystery** (one incident,
one cause, four witnesses) is enough. Variation per save comes later.

If B is too much for a first slice: **A** is the safe choice, and B can grow out of it later (the secret becomes a
mystery).

**Owner decisions needed:**
1. Which option (or a mix).
2. Run length: 5 or 7 days.
3. Tone: cosy (A, C), or cosy with tension (B).
