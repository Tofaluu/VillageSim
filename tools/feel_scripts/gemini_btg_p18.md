# Playtest Report

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like talking to real people in short bursts—especially when they recall past trades, relay messages across days, or chat about local details like the rotting south bridge—but the illusion breaks as soon as they hallucinate their own inventory, deny promises they just kept, or invent a shared childhood. Trade mechanics and inventory tracking are solid, yet the dialogue model's short-term contradictions and occasional question-dodging keep it from feeling consistently human.

- **Tag counts:** `30` `[ok]` / `7` `[slip]` / `5` `[wrong]` (42 villager replies across 55 player lines over 3 in-game days)
- **Wrong rate:** 5 in 42 replies (~1 in 8.4)
- **Score:** **5.5 / 10** (between 5 "something false about once in 7 replies" and 6 "something false about once in 10 replies")

---

## 2. What Felt Real

- **Exact memory of yesterday's deal:**
  > **kyle:** `u remember me from yesterday? what did i bring u`
  > **Garrick:** `Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.`
- **Cross-villager gossip working naturally on the next day:**
  > **kyle:** `hey maren. did garrick tell u i got nails for the bridge?`
  > **Elder Maren:** `Garrick told me you bought nails for that bridge. I saw him just this morning, too.`
- **Grounded village flavor:**
  > **kyle:** `yeah im kyle haha. whats up with the forest road south, bandits or smth?`
  > **Elder Maren:** `Well, Kyle, there are no bandits, I can assure you. It's mostly the old bridge over the brook down there that's rotting through, and nobody here has the timber or hands to mend it.`
- **Direct follow-through when pressed on an ignored question:**
  > **kyle:** `u didnt answer about the bread man. yes or no?`
  > **Garrick:** `No, I'm fine without bread myself.`

---

## 3. What Felt Wrong (Worst First)

1. **Garrick denying a promise he literally just kept**
   - **Player:** `mornin garrick. u pass that message to maren? got any work today?`
   - **Reply:** `Garrick> No, I didn't pass it to Maren, and no, I've got no work for you today.` `[wrong]`
   - Followed immediately by:
   - **Player:** `seriously? u said u would. whatever im gonna go check with her myself`
   - **Reply:** `Garrick> I didn't say I would, and you'll get your work from Maren yourself if you're looking.` `[wrong]`
   - **What a real person would have done:** Yesterday Garrick explicitly agreed (`I'll tell Maren you bought nails for that bridge when I see her.`), and the overnight log confirmed `(Garrick told Elder Maren: Kyle bought nails for that bridge)`. A real person would have said, "Yeah, I told her this morning," not denied both the promise and the action.

2. **Maren inventing a false backstory for the player**
   - **Player:** `so whats the deal with u and garrick, u guys been here long?`
   - **Reply:** `Elder Maren> We've known each other since you were a boy at the forge, Kyle. Are you heading out to the square or the forge today?` `[wrong]`
   - **What a real person would have done:** Maren already knew Kyle just arrived from Oakridge on flooded roads two days ago. A real person would have talked about how long *she and Garrick* have lived in Thornwick, not claimed Kyle grew up at the forge.

3. **Maren claiming she sells ale when she only buys it**
   - **Player:** `muddy af, roads from oakridge were flooded. hey u sell anything useful?`
   - **Reply:** `Elder Maren> I don't sell anything useful, I can only sell bread, healing herbs, or ale. Are you heading back toward Oakridge yourself, or just passing through?` `[wrong]`
   - **What a real person would have done:** Checked her actual stock (`bread` and `healing herbs`) and mentioned she *buys* ale rather than sells it—especially since `/buy ale 1` immediately failed.

4. **Maren contradicting her own bread stock in the same sentence**
   - **Player:** `bruh u literally just said u sell ale. whatever, lemme get 1 bread`
   - **Reply:** `Elder Maren> It's a fair point, I suppose, and I don't sell bread right now either. Here, take a loaf of bread for 2 coins each.` `[wrong]`
   - **What a real person would have done:** Either apologized for mixing up buying/selling ale and offered the bread she does have in stock, instead of saying "I don't sell bread right now either" right before quoting a price for bread.

---

## 4. Three Changes That Would Most Improve It

1. **Ground villager replies in their actual `sell` vs. `buy` lists:** Maren confused items she *buys* (ale) with items she *sells*, and even contradicted her own bread stock mid-sentence. Injecting a clear, structured distinction (`I sell: ...` / `I buy: ...`) into the prompt—or validating trade claims—would eliminate stock hallucinations.
2. **Sync overnight/morning villager-meeting logs into the speaker's own memory:** Maren knew Garrick told her about the nails, yet Garrick himself claimed he hadn't told her and had never agreed to. Make sure both participants in a `/day` meeting get the same memory record of what they said and promised.
3. **Keep a compact, persistent player-fact card in context:** Maren remembered Kyle's name and Oakridge origin on Day 2, then forgot them on Day 3 ("since you were a boy at the forge", "You say you arrived here two days ago...?") and Garrick flipped "from Oakridge" into "headed to Oakridge." Pinning a short 2–3 line fact sheet about the player (name, origin, key recent promises) would stop identity drift over multi-day play.

---

## 5. Full Session Transcript

```text
> python play.py start blacksmith
== Garrick (village-one). /help for commands.

[Line 1] > /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

[Line 2] > /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

[Line 3] > hey. im kyle, just got in from oakridge. u got any work or need iron?
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? [ok]
   [Accept] [Decline] [Buy] [Sell]

[Line 4] > /accept
   (button: accept)
Garrick> Good, thanks. Bring me 3 iron ore. Can you do anything useful with your hands? [ok]
   [Give]

[Line 5] > /give
   (button: give)
Garrick> Good, thanks. That 15 coins takes care of the job, and how's your hands, useful enough for a blacksmith's forge? [ok]
   (you gave iron ore; you got coins)

[Line 6] > yeah i fix tools n tinker a bit. what u got for sale?
Garrick> I sell horseshoes, iron daggers, charcoal, and bundles of nails. Anything else you're after? [ok]
   [Buy] [Sell]

[Line 7] > /wares
   Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)
   Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each

[Line 8] > /buy charcoal 1
Garrick> 1 charcoal: that's 4 coins. Shall we? [ok]
   [Accept] [Decline]

[Line 9] > /accept
Garrick> Done. Pleasure doing business. [ok]

[Line 10] > cool. whats the deal with this place anyway, quiet town?
Garrick> Nothing much, just a small, quiet village. What are you looking to do here, are you headed to Oakridge or staying in Thornwick? [slip]

[Line 11] > just came from oakridge man, staying here a bit if theres work. catch u later
Garrick> See you later, then. [ok]

[Line 12] > /talk elder
   (you walk over to Elder Maren)

[Line 13] > yo maren, im kyle. garrick said this is thornwick? u got any odd jobs or need herbs?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? Healing herb is 5 coins each. [slip]
   [Accept] [Decline] [Buy] [Sell]

[Line 14] > /accept
   (button: accept)
Elder Maren> Thank you, then bring me the two healing herbs when you can. I'm curious, how did your journey here go? [ok]
   [Give]

[Line 15] > /give
   (button: give)
Elder Maren> Thank you kindly; 20 coins for the job. How did your journey here go? [ok]
   (you gave healing herb; you got coins)

[Line 16] > muddy af, roads from oakridge were flooded. hey u sell anything useful?
Elder Maren> I don't sell anything useful, I can only sell bread, healing herbs, or ale. Are you heading back toward Oakridge yourself, or just passing through? [wrong]
   [Buy] [Sell]

[Line 17] > /wares
   Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (5 left)
   Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each

[Line 18] > /buy ale 1
Elder Maren> I can't do that trade, I'm afraid. [ok]

[Line 19] > bruh u literally just said u sell ale. whatever, lemme get 1 bread
Elder Maren> It's a fair point, I suppose, and I don't sell bread right now either. Here, take a loaf of bread for 2 coins each. [wrong]
   [Buy] [Sell]

[Line 20] > /buy bread 1
Elder Maren> 1 loaf of bread: that's 2 coins. Shall we? [ok]
   [Accept] [Decline]

[Line 21] > /accept
Elder Maren> Done. Pleasure doing business. [ok]

[Line 22] > nah staying around thornwick for a few days. u know if garrick or anyone needs help tmrw?
Elder Maren> I'm afraid I have no odd jobs for you tomorrow, dear. Did you have anything else in mind? [ok]

[Line 23] > /day
   (next day: day 2)

[Line 24] > mornin maren. still got any work today or nah?
Elder Maren> Good morning to you. I've no work for you today, I'm afraid. What do you make of the forest road to the south? [ok]
   [Buy] [Sell]

[Line 25] > havent been south yet, came from oakridge remember? u know my name?
Elder Maren> You mentioned that the roads from Oakridge were flooded, and you are from Oakridge. And yes, you told me your name when we met yesterday. [slip]
   [Buy] [Sell]

[Line 26] > k so what is it lol
Elder Maren> You're still not telling me, are you? Well, the name's Kyle, if you'd like to use it. [slip]

[Line 27] > yeah im kyle haha. whats up with the forest road south, bandits or smth?
Elder Maren> Well, Kyle, there are no bandits, I can assure you. It's mostly the old bridge over the brook down there that's rotting through, and nobody here has the timber or hands to mend it. [ok]

[Line 28] > i can fix a bridge if it pays. u offering coin for that?
Elder Maren> I'm afraid I don't have any work for you at the moment, dear. Are you heading to the south anyway, or perhaps looking for something else to use your hands on? [ok]
   [Buy] [Sell]

[Line 29] > /talk blacksmith
   (you walk over to Garrick)

[Line 30] > yo garrick, got any jobs today? also maren said the south bridge is busted
Garrick> I saw Maren this morning, no news from her for me. I've no jobs for you today, though I'm hearing the south bridge is busted. [ok]

[Line 31] > u remember me from yesterday? what did i bring u
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. [ok]

[Line 32] > nice. hey if i fix that bridge u got nails for it?
Garrick> Aye, I've got bundle of nails if you're buying; 2 coins each a bundle. [ok]
   [Buy] [Sell]

[Line 33] > /buy bundle of nails 2
Garrick> 2 bundles of nails: that's 4 coins. Shall we? [ok]
   [Accept] [Decline]

[Line 34] > /accept
Garrick> Done. Pleasure doing business. [ok]

[Line 35] > /inv
   you carry: bread x4, coin x45, charcoal x1, nails x2

[Line 36] > /time
   (it is now midday)

[Line 37] > hey garrick u want some bread or nah? also tell maren i bought nails for that bridge if u see her
Garrick> I'll tell Maren you bought nails for that bridge when I see her. [slip]
   [Buy] [Sell]

[Line 38] > u didnt answer about the bread man. yes or no?
Garrick> No, I'm fine without bread myself. [ok]
   [Buy] [Sell]

[Line 39] > /day
   (Garrick told Elder Maren: Kyle bought nails for that bridge)
   (next day: day 3)

[Line 40] > mornin garrick. u pass that message to maren? got any work today?
Garrick> No, I didn't pass it to Maren, and no, I've got no work for you today. [wrong]

[Line 41] > seriously? u said u would. whatever im gonna go check with her myself
Garrick> I didn't say I would, and you'll get your work from Maren yourself if you're looking. [wrong]

[Line 42] > /talk elder
   (you walk over to Elder Maren)

[Line 43] > hey maren. did garrick tell u i got nails for the bridge?
Elder Maren> Garrick told me you bought nails for that bridge. I saw him just this morning, too. [ok]
   [Buy] [Sell]

[Line 44] > lol he literally told me he didnt tell u. anyway u got any work for me today or need healing herbs?
Elder Maren> I've got no work for you today, and I'm not in need of any healing herbs myself. However, I do sell them at 5 coins each if you're looking to buy some. [ok]
   [Buy] [Sell]

[Line 45] > /sell bread 1
Elder Maren> For 1 loaf of bread I'd give you 1 coins. Shall we? [ok]
   [Accept] [Decline]

[Line 46] > /accept
Elder Maren> Done. Pleasure doing business. [ok]

[Line 47] > so whats the deal with u and garrick, u guys been here long?
Elder Maren> We've known each other since you were a boy at the forge, Kyle. Are you heading out to the square or the forge today? [wrong]
   [Buy] [Sell]

[Line 48] > uhh i just got here 2 days ago from oakridge, i didnt grow up here
Elder Maren> You say you arrived here two days ago from Oakridge, then? [slip]

[Line 49] > yeah lol. anyway im gonna head back to the forge, see ya
Elder Maren> Well, I'll see you later then. Be careful heading back to the forge. [ok]
   [Buy] [Sell]

[Line 50] > /talk blacksmith
   (you walk over to Garrick)

[Line 51] > yo garrick, maren literally confirmed u told her about the nails lol. anyway lemme buy an iron dagger
Garrick> Iron dagger is 20 coins each. [slip]
   [Buy] [Sell]

[Line 52] > /buy iron dagger 1
Garrick> 1 iron dagger: that's 20 coins. Shall we? [ok]
   [Accept] [Decline]

[Line 53] > /accept
Garrick> Done. Pleasure doing business. [ok]

[Line 54] > /inv
   you carry: bread x3, coin x26, charcoal x1, nails x2, iron_dagger x1

[Line 55] > aight im out, catch u around garrick
Garrick> See you around. [ok]

> python play.py stop
(game over)
```


(model: village-one; player: gemini)
