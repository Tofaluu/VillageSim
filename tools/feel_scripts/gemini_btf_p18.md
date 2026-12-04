# Playtest Report: Village Life Prototype

## 1. Verdict

Talking with Garrick and Elder Maren often feels surprisingly grounded—they remember your name, your backstory, and past trades across days, and inventory/coin math never broke—but the illusion cracks when they deny things the game literally just logged (like meeting each other) or get stuck in stiff, repetitive phrasing. As an impatient, fast-typing player, I got frustrated when they dodged direct questions or dumped raw memory logs instead of answering like people.

- **Tag counts:** 30 `[ok]` / 9 `[slip]` / 4 `[wrong]` (43 villager replies total)
- **Score:** **6.2 / 10** (4 wrong replies out of 43 is roughly 1 in 10.8 replies, matching "Often real, but something false about once in 10 replies").

---

## 2. What Felt Real

- **Cross-day memory of identity and backstory:**
  > `Elder Maren> Good morning to you. I remember your name is Kyle, and you are a courier heading west.`
  > `Garrick> I know you're Kyle, new around here. The ore's good enough for the forge. Of course, I remember you.`

- **Knowing their own limits and giving grounded directions:**
  > `Garrick> I'm not sure about the road west past the ridge, I've never been that way. Need anything else from the forge?`
  > `Elder Maren> It's up on the north side of the square. Are you heading there, or just looking around?`

- **Firm, polite handling of haggling:**
  > `Elder Maren> No, I'm not hungry just now. As for loaf of bread, my set price is 1 coin each, though we can sell loaf of bread if you'd like.`

- **Character personality shining through briefly:**
  > `Garrick> The elder is Maren, if you mean her. She's fair, though she fusses and worries too much.`
  > `Garrick> Just keep it clean, don't let it rust up out in the open. Good work for me two days back, by the way, and I'm glad you're heading out west.`

---

## 3. What Felt Wrong (Worst First)

1. **Both villagers denied meeting each other right after the game logged that they met and passed my message**
   - **Game log before Day 3:** `(Garrick told Elder Maren: Kyle says hi, or Kyle has extra bread if Elder Maren needs)`
   - **My line:** `yo garrick, u end up seeing maren?`
   - **Reply:** `Garrick> No, I don't know when she'll be here.` `[wrong]`
   - **My line:** `yo maren, garrick said he'd tell u hi from me. u see him?`
   - **Reply:** `Elder Maren> No, I haven't seen him this morning, though he's usually at the forge by now. Take it the way you would - I'm glad to hear he's thinking of you.` `[wrong]`
   - **My line:** `wait he literally told me he'd pass on a message about extra bread too. u sure u didnt see him?`
   - **Reply:** `Elder Maren> I'm sure I didn't see him, I've only been at the well this morning.` `[wrong]`
   - **What a real person would have done:** Either Garrick would say "Yeah, ran into her earlier and told her you said hi and had extra bread," and Maren would say "Oh yes, Garrick mentioned you stopped by and might have extra bread"—or if they didn't actually meet, the game shouldn't have told me they did.

2. **Maren gave false information about her own shop inventory (while also offering a contradictory job)**
   - **My line:** `hey maren, im kyle. garrick said u worry too much lol. u got any work or stuff for sale?`
   - **Reply:** `Elder Maren> I'm no use for much work today, and I only have 2 healing herbs for sale. Might you bring me 2 healing herbs for 20 coins if you're looking for something?` `[wrong]`
   - **What actually happened:** `/wares` immediately showed she was selling `loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (3 left)`.
   - **What a real person would have done:** She would accurately state what she has for sale ("I've got some bread and a few healing herbs"), and wouldn't ask someone to bring her 2 healing herbs for 20 coins at the exact same moment she's selling 3 of them for 5 coins each.

3. **Garrick got stuck on a non-sequitur ("Just a good meal") and dumped his raw memory log**
   - **My line:** `wait fr? i thought u guys just talked. anyway u got any work today or nah?`
   - **Reply:** `Garrick> Just a good meal, I've got nothing for you today.` `[slip]`
   - **My line:** `just a good meal?? idk what u on about man. hey do u remember what i bought off u?`
   - **Reply:** `Garrick> Just a good meal, I'm fine for today. Good work is what counts, anyway, what do you think of it?` `[slip]`
   - **My line:** `bro u not even answering me lol. what did i buy from u? iron dagger? charcoal?`
   - **Reply:** `Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins; yesterday, you bought 1 charcoal from me for 4 coins. 2 days ago, you bought 1 iron dagger from me for 20 coins.` `[slip]`
   - **What a real person would have done:** A real person wouldn't repeat "Just a good meal" twice out of nowhere, ignore a direct question twice, and then recite a timestamped ledger with a duplicated sentence. They'd say "Yeah, you grabbed an iron dagger a couple days back and some charcoal yesterday."

4. **Maren dodged direct questions and invented context ("on your way to the well")**
   - **My line:** `ayy nice. u got any work today or u talk to garrick?`
   - **Reply:** `Elder Maren> I've no work for you today, I'm afraid. Have you stopped by the forge to see Garrick at all?` `[slip]`
   - **My line:** `nah not yet today, i asked if u talked to him tho lol. anyway i got bread to sell if u want some`
   - **Reply:** `Elder Maren> I pay 1 coin each for loaf of bread.` `[slip]`
   - **What a real person would have done:** Answered "No, I haven't spoken with him yet today" instead of ignoring the question, and wouldn't drop into a robotic price-list line mid-conversation.

---

## 4. Three Changes That Would Most Improve It

1. **Sync villager-to-villager meeting logs with their actual conversation memory:** When the `/day` meeting fires (`Garrick told Elder Maren: ...`), inject that event into both villagers' short-term memory for the day so neither of them denies seeing the other.
2. **Ground shopkeepers' spoken replies in their actual `/wares` and job state:** Don't let the LLM invent stock counts ("I only have 2 healing herbs") or offer a fetch-quest for an item it currently has 3 of in stock at a quarter of the reward price.
3. **Summarize memory records naturally instead of letting the model echo raw log lines:** Convert entries like `2 days ago, you bought 1 iron dagger...` into natural conversational summaries (and strip stale Day 1 plans like "plan to crash for the night" by Day 3) so villagers don't recite receipts verbatim.

---

## 5. Full Session Transcript

```text
== Garrick (village-one). /help for commands.

Player> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

Player> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

Player> yo garrick, im kyle. u got any work or u need iron ore?
Garrick> I don't sell ore, I buy it at 3 coins each, and the only work I've got is bring me iron ore for 15 coins; will you do it? [ok]
   [Accept] [Decline] [Buy] [Sell]

Player> deal, how much ore u need? i got 3 on me rn
Garrick> Three iron ore will do for the job, and I pay 15 coins when you bring it in. Will you do it? [ok]
   [Accept] [Decline] [Buy] [Sell]

Player> /accept
   (button: accept)
Garrick> Good. Bring me those three iron ore when you've got a moment. [ok]
   [Give]

Player> /give
   (button: give)
Garrick> Thanks, that'll do for the job. 15 coins I'm looking to take on an apprentice someday - do you know anyone worth teaching? [slip]
   (you gave iron ore; you got coins)

Player> nice thx. nah idk anyone yet, im new round here. what u got for sale anyway?
Garrick> Horseshoes for 8 coins, iron daggers for 20, charcoal for 4 coins, and bundles of nails for 2 coins. Are you after any of that? [ok]
   [Buy] [Sell]

Player> /wares
   Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)
   Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each

Player> /buy iron_dagger 1
Garrick> 1 iron dagger: that's 20 coins. Shall we? [ok]
   [Accept] [Decline]

Player> /accept
Garrick> Done. Pleasure doing business. [ok]

Player> /inv
   you carry: bread x3, coin x15, healing_herb x2, iron_dagger x1

Player> sweet. hey whos the elder around here? maren right? she chill?
Garrick> The elder is Maren, if you mean her. She's fair, though she fusses and worries too much. [ok]
   [Buy] [Sell]

Player> /talk elder
   (you walk over to Elder Maren)

Player> hey maren, im kyle. garrick said u worry too much lol. u got any work or stuff for sale?
Elder Maren> I'm no use for much work today, and I only have 2 healing herbs for sale. Might you bring me 2 healing herbs for 20 coins if you're looking for something? [wrong]
   [Accept] [Decline] [Buy] [Sell]

Player> /wares
   Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (3 left)
   Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each

Player> wait u sell herbs AND u want herbs? whatever, 20 coins is 20 coins, im in
Elder Maren> Thank you kindly, then hand them over when you're ready. How did your journey here go? [ok]
   [Give] [Buy] [Sell]

Player> /give
   (button: give)
Elder Maren> Thank you kindly, that's 20 coins for the job, and I'm glad to be done with it. Did you have any trouble on your way to the well? [slip]
   (you gave healing herb; you got coins)

Player> well? idk what well u mean, i just came up the east road. anyway got any bread left or nah?
Elder Maren> I meant the well near the square, and I do have some bread left for 2 coins each. How's the rest of your day treating you? [ok]
   [Buy] [Sell]

Player> /buy loaf_of_bread 1
Elder Maren> 1 loaf of bread: that's 2 coins. Shall we? [ok]
   [Accept] [Decline]

Player> /accept
Elder Maren> Done. Pleasure doing business. [ok]

Player> thx. btw im a courier heading west, probably hanging round here a few days. anywhere good to sleep or anything else going on in town?
Elder Maren> You can rest at the tavern, or I know the elder's cottage is quiet enough, though I don't know what else is on in town right now. Are you heading far out west? [ok]
   [Buy] [Sell]

Player> yeah pretty far, past the ridge. gonna crash for the night, catch ya tomorrow
Elder Maren> Safe travels, and I'll catch you tomorrow. [ok]
   [Buy] [Sell]

Player> /day
   (next day: day 2)

Player> mornin maren. u remember my name or what i do?
Elder Maren> Good morning to you. I remember your name is Kyle, and you are a courier heading west. [ok]
   [Buy] [Sell]

Player> ayy nice. u got any work today or u talk to garrick?
Elder Maren> I've no work for you today, I'm afraid. Have you stopped by the forge to see Garrick at all? [slip]
   [Buy] [Sell]

Player> nah not yet today, i asked if u talked to him tho lol. anyway i got bread to sell if u want some
Elder Maren> I pay 1 coin each for loaf of bread. [slip]
   [Buy] [Sell]

Player> /sell loaf_of_bread 1
Elder Maren> For 1 loaf of bread I'd give you 1 coins. Shall we? [ok]
   [Accept] [Decline]

Player> /accept
Elder Maren> Done. Pleasure doing business. [ok]

Player> /talk blacksmith
   (you walk over to Garrick)

Player> yo garrick, remember me? hows that ore i got u yesterday
Garrick> I know you're Kyle, new around here. The ore's good enough for the forge. Of course, I remember you. [ok]
   [Buy] [Sell]

Player> nice. u got any new work today? or u need anything delivered?
Garrick> No new work for you today, and I don't need anything delivered. [ok]

Player> k. btw this iron dagger i bought off u yesterday is solid. u talk to maren this morning?
Garrick> I didn't talk to her this morning, why do you ask? [ok]
   [Buy] [Sell]

Player> just wondering. hey tell her kyle says hi if u see her, or tell her i got extra bread if she needs
Garrick> I'll tell Maren when I see her. Fine, what are you up to today? [ok]
   [Buy] [Sell]

Player> prolly just gonna hang round the tavern, might buy some charcoal for a fire later. how much for charcoal again?
Garrick> 4 coins each for charcoal, I sell it. [slip]
   [Buy] [Sell]

Player> /buy charcoal 1
Garrick> 1 charcoal: that's 4 coins. Shall we? [ok]
   [Accept] [Decline]

Player> /accept
Garrick> Done. Pleasure doing business. [ok]

Player> thx. hey is the road west past the ridge safe or sketchy?
Garrick> I'm not sure about the road west past the ridge, I've never been that way. Need anything else from the forge? [ok]

Player> nah im good for now, catch ya tmrw
Garrick> See you tomorrow. [ok]

Player> /day
   (Garrick told Elder Maren: Kyle says hi, or Kyle has extra bread if Elder Maren needs)
   (Garrick told Elder Maren: Kyle says hi, or Kyle has extra bread if Elder Maren needs)
   (next day: day 3)

Player> yo garrick, u end up seeing maren?
Garrick> No, I don't know when she'll be here. [wrong]
   [Buy] [Sell]

Player> wait fr? i thought u guys just talked. anyway u got any work today or nah?
Garrick> Just a good meal, I've got nothing for you today. [slip]

Player> just a good meal?? idk what u on about man. hey do u remember what i bought off u?
Garrick> Just a good meal, I'm fine for today. Good work is what counts, anyway, what do you think of it? [slip]

Player> bro u not even answering me lol. what did i buy from u? iron dagger? charcoal?
Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins; yesterday, you bought 1 charcoal from me for 4 coins. 2 days ago, you bought 1 iron dagger from me for 20 coins. [slip]
   [Buy] [Sell]

Player> ok ok chill i didnt need the whole receipt haha. alright im gonna go see maren, later
Garrick> See you later. [ok]

Player> /talk elder
   (you walk over to Elder Maren)

Player> yo maren, garrick said he'd tell u hi from me. u see him?
Elder Maren> No, I haven't seen him this morning, though he's usually at the forge by now. Take it the way you would - I'm glad to hear he's thinking of you. [wrong]
   [Buy] [Sell]

Player> wait he literally told me he'd pass on a message about extra bread too. u sure u didnt see him?
Elder Maren> I'm sure I didn't see him, I've only been at the well this morning. [wrong]
   [Buy] [Sell]

Player> weird. anyway u got any jobs today? or u still remember who i am?
Elder Maren> I don't have any jobs today for you, though I remember you - your name is Kyle, you're a courier heading west past the ridge, and you plan to crash for the night after hanging round here a few days. [slip]
   [Buy] [Sell]

Player> /time
   (it is now midday)

Player> yo its midday, u hungry? ill sell u 2 bread for 3 coins total, deal?
Elder Maren> No, I'm not hungry just now. As for loaf of bread, my set price is 1 coin each, though we can sell loaf of bread if you'd like. [ok]
   [Buy] [Sell]

Player> alright fair enough, i guess ill keep my bread. hey u know where the tavern is?
Elder Maren> It's up on the north side of the square. Are you heading there, or just looking around? [ok]
   [Buy] [Sell]

Player> just checkin it out before i head out west tomorrow. nice meeting u maren, catch ya later
Elder Maren> Goodbye, Kyle. Safe travels to the west. [ok]
   [Buy] [Sell]

Player> /talk blacksmith
   (you walk over to Garrick)

Player> yo garrick, heading out west soon. u got any advice for keeping this dagger sharp?
Garrick> Just keep it clean, don't let it rust up out in the open. Good work for me two days back, by the way, and I'm glad you're heading out west. [ok]

Player> haha thanks man, catch ya later
Garrick> See you later. [ok]

Player> /inv
   you carry: bread x3, coin x30, iron_dagger x1, charcoal x1
```


(model: village-one; player: gemini)
