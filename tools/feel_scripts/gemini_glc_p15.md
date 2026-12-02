# Playtest Report: Village Life Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren felt real in places—especially when they held firm on prices, tracked inventory cleanly, remembered meetings at the well and forge, and actually passed a goodbye message between each other overnight—but the illusion broke often due to robotic memory recaps, dodged questions, and a stubborn hallucination that I worked at the forge. Over 52 villager replies across 5 in-game days, I tagged **25 `[ok]`**, **21 `[slip]`**, and **6 `[wrong]`** (about 1 false reply every 8.7 replies).

**Score: 5.5 / 10** (between 5 "Real in places; something false about once in 7 replies" and 6 "Often real, but something false about once in 10 replies").

---

## 2. What Felt Real

- **Consistent personalities and remembering small personal details early on:**
  - `Garrick> I'll keep the forge going; I'm not one to work too hard. Take care, Pip, and mind that ankle.`
  - `Elder Maren> You told me your name is Pippa, that you're from Brookside, and that you like honeyed tea. And yes, we'll meet here at the well tomorrow morning.`
- **Standing firm on haggling and explaining job pay vs. normal trade prices:**
  - `Garrick> The pay is 15 coins for the job because it's work I need done; buying ore outright is my usual price.`
  - `Elder Maren> It's 20 coins for the job because it's work I need done; that pays more than my usual 2 healing herbs price.`
- **Partial job delivery and natural follow-up:**
  - `Elder Maren> Thank you for 1 healing herb; then 1 healing herb remains to finish the job, and I'll pay the coins when you bring it. I slept well, thank you.`
- **Message passing between villagers overnight:**
  - `Garrick> I'll tell Maren when I see her. Goodbye, then.`
  - *(Next day)* `Elder Maren> Garrick told me that you say goodbye and will bring that last healing herb next time you pass through.`

---

## 3. What Felt Wrong (Worst First)

1. **Both villagers hallucinated that I worked at the forge, even after being corrected**
   - **Player:** `Afternoon, Garrick! Made it back to the forge just like I said I would! I was over at the well with Elder Maren this morning, and she wanted me to tell you she's still looking for two healing herbs—offering twenty coins for the job! Say, do you happen to have any healing herbs, or any bread you'd like to buy off me? Also, how's your memory—do you remember where I came from and what I'm still dying for a cup of?`
   - **Garrick:** `Garrick> I don't sell or buy healing herbs. You said you were at the well with Maren this morning; from what you told me, you're from Brookside and work at the forge.`
   - **Later, after correcting him:** `Garrick> You said you're from Brookside and work at the forge, and you said your ankle is bad. No work for you today, and I don't need anything bought or sold.`
   - **And Maren picked it up too:** `Elder Maren> You said you passed along my message about the two healing herbs, and that you work with Garrick at the forge.`
   - **What a real person would have done:** A real person would know *they* work at the forge and I'm a traveling peddler—and wouldn't repeat the same mistake right after being corrected, nor claim I told them I work there.

2. **Maren falsely claimed I never told her where I'm from or what I'm craving**
   - **Player:** `Glad you remembered! Say, since you've got such a sharp memory—do you remember where I walked in from, and what I've been craving to drink? Also, did you and Garrick chat about anything at all, or was it all quiet?`
   - **Maren:** `Elder Maren> I can't say where you walked from or what you're craving; you never told me either. I've got my word with you: bring me 2 healing herbs and I'll pay 20 coins for the lot.`
   - **What a real person would have done:** I told her in my very first line to her ("just walked in from Brookside with a sprained left ankle, and I'm hoping to settle in with some honeyed tea soon"). A real person might say "I forgot," not "you never told me either."

3. **Garrick contradicted himself immediately about a secret**
   - *(Line 24)* `Garrick> You can have 1 bundle of nails for 2 coins. Deal? I won't tell you what's going on; I promise to keep it to myself.`
   - **Player (`/accept`):** `(button: accept)`
   - **Garrick:** `Garrick> There. 1 bundle of nails for 2 coins, yours now. There's no secret to keep from me; I've already told you what's going on.`
   - **What a real person would have done:** He had just refused to tell me what was going on; he wouldn't claim he'd already told me one turn later.

4. **Maren contradicted her own agreed job price before clarifying**
   - **Player:** `Oh, you silly thing—I told you yesterday I walked in from Brookside and I've been dying for honeyed tea! Never mind, though. Say, do you happen to have any honeyed tea, or anything you're looking to trade today besides the two healing herbs?`
   - **Maren:** `Elder Maren> Yesterday, you sold me 1 healing herb for 2 coins and you agreed to bring me 2 healing herbs. 2 healing herbs are 10 coins (5 each).`
   - **What a real person would have done:** Since we had an active 20-coin job for 2 herbs (which she had just restated in the previous line), a real person wouldn't abruptly quote "2 healing herbs are 10 coins (5 each)" without explaining she meant her normal buy price rather than the job.

*(Notable `[slip]` issues also worth noting: Maren once leaked `'].` at the end of a line, both villagers frequently responded to multi-part gossip/questions with bare memory-log recaps like `Yesterday, you sold me 1 healing herb for 2 coins...` or `3 days ago, you brought me 3 iron ore...`, and Garrick repeatedly got defensive with `that was settled, and I owe you nothing more` when I wasn't asking for a refund.)*

---

## 4. Three Changes That Would Most Improve It

1. **Stop dumping raw memory records as dialogue.** When villagers have nothing specific to say, they recite past transactions verbatim (*"2 days ago, you came to meet me here at the well as we'd agreed; you've come to meet me here at the well now, as we'd agreed"*). Rewrite or gate memory injection so it informs their answers instead of being parroted back as robotic recaps.
2. **Fix subject/role confusion in stored memories ("work at the forge").** Both NPCs confused *Garrick's* role with *the player's* role and persisted even when corrected. Separately, track personal facts (origin, favorite drink, occupation) reliably so NPCs don't claim "you never told me" on Day 2 and then suddenly recall it on Day 3.
3. **Make villagers actually engage with gossip and multi-part questions, and clean up prompt leaks.** When the player asks about the other villager, trades, or small talk, villagers often ignore 2 of 3 questions or drop non-sequiturs (*"I'd send Maren a bundle of nails instead"*), and Maren once leaked `'].` into her reply. Tightening response formatting and grounding replies in the current conversational topic would make them feel much more human.

---

## Full Session Transcript

*(Persona: Pippa / "Pip", a friendly, chatty traveling peddler from Brookside with a sprained left ankle who loves honeyed tea and village gossip.)*

### Day 1
- **Player:** `Morning, Garrick! I'm Pippa, though folks back in Brookside just call me Pip. Just limped into town with a sprained left ankle—tripped over a tree root—and I'm dying for a cup of honeyed tea. How's the forge treating you today, and what's the word around the village?`
- **Garrick [1]:** `Garrick> Good morning, Pip. The forge's treating me as usual, and the word's just folk going about their day.` **[slip]**

- **Player:** `Oh, come on, nothing juicy at all? What about Maren, the village elder—has she been keeping busy? Also, I noticed I've got three lumps of iron ore in my pack. Do you buy ore, or need an extra pair of hands around the smithy?`
- **Garrick [2]:** `Garrick> Nothing juicy, just hard work to keep the forge running. Here, I need 3 iron ore brought to me for 15 coins - will you do it?` `[Accept] [Decline]` **[ok]**

- **Player:** `Fifteen coins for three lumps of iron ore? That's heavy stuff to haul on a bad ankle, Garrick! How about eighteen coins, and I'll even throw in a bit of news from Brookside?`
- **Garrick [3]:** `Garrick> The pay is 15 coins for the job because it's work I need done; buying ore outright is my usual price. And I don't know the news from Brookside, so don't count on it.` `[Accept] [Decline]` **[slip]**

- **Player:** `/accept`
- **Garrick [4]:** `Garrick> Good. Bring me the 3 iron ore when you can.` `[Give]` **[ok]**

- **Player:** `/give`
- **Garrick [5]:** `Garrick> Thanks. 15 coins paid, and the ore's mine.` *(you gave iron ore; you got coins)* **[ok]**

- **Player:** `Pleasure doing business with you, Garrick! Say, I'm heading over to see Maren now. Anything you want me to tell her, or any message you'd like carried? Also, could we meet back here at your forge tomorrow afternoon? I might have some healing herbs or bread to trade.`
- **Garrick [6]:** `Garrick> Nothing to tell her, I've no news for her. Tomorrow afternoon, maybe; I've no way of knowing if it'll be worth meeting.` **[ok]**

- **Player:** `Fair enough! I'll swing by tomorrow afternoon anyway—maybe I'll have some fresh gossip from Maren by then. Take care of yourself, and don't work too hard!`
- **Garrick [7]:** `Garrick> I'll keep the forge going; I'm not one to work too hard. Take care, Pip, and mind that ankle.` **[ok]**

- *(Command)* `/talk elder` -> *(you walk over to Elder Maren)*

- **Player:** `Good day, Elder Maren! I'm Pippa, or Pip for short—just walked in from Brookside with a sprained left ankle, and I'm hoping to settle in with some honeyed tea soon. I was just over at the forge with Garrick! He's keeping busy—had me haul three lumps of iron ore for him already. How are things on your end, and what's the latest gossip in the village?`
- **Maren [8]:** `Elder Maren> A pleasure to meet you, Pippa. I can't speak of gossip, but the village moves slowly this morning, as it usually does.` **[ok]**

- **Player:** `Oh, a quiet morning has its charms, I suppose. Tell me, Elder Maren, do you ever need healing herbs or fresh bread? I've got a couple of healing herbs and three loaves in my pack. Also, what's Garrick like when he's not hunched over the anvil—does he ever come by to chat?`
- **Maren [9]:** `Elder Maren> I could pay you 2 coins for your 1 healing herb. Would that do? I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do? I know Garrick to be gruff, but honest and the hardest worker here; I was born in Thornwick, and I was the village healer before I became elder forty years ago.` `[Accept] [Decline]` **[slip]**

- **Player:** `Forty years as elder—my goodness, you must know everyone's secrets! Now, two coins for a healing herb and a single coin a loaf for bread? That's a bit steep for a traveler with a sore ankle! How about four coins for the healing herb, or five coins for all three loaves of bread?`
- **Maren [10]:** `Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it? I'll sell you 3 loaves of bread for 6 coins (2 each).` `[Accept] [Decline]` **[slip]**

- **Player:** `Wait a second, Maren—just a moment ago you offered to buy my bread for three coins, and now you're trying to sell me bread for six! Let's just stick to the healing herb for two coins, shall we?`
- **Maren [11]:** `Elder Maren> We've made no deals, you and I. It's 1 healing herb for 2 coins. Do we have a deal? We haven't agreed on any deals, so there's nothing to correct.` `[Accept] [Decline]` **[slip]**

- **Player:** `/accept`
- **Maren [12]:** `Elder Maren> You've sold me 1 healing herb, and here's your 2 coins.` *(you gave healing herb; you got coins)* **[ok]**

- **Player:** `Thank you kindly! Tell me, Elder Maren, do you have any errands or work you need done around the village? And I'm planning to see Garrick tomorrow afternoon—would you like to meet me here tomorrow morning over a cup of tea so I can tell you how my ankle's healing?`
- **Maren [13]:** `Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?` `[Accept] [Decline]` **[slip]**

- **Player:** `/accept`
- **Maren [14]:** `Elder Maren> Thank you, Pippa. Then bring me those two healing herbs, and I'll pay you the twenty coins.` `[Give]` **[ok]**

- **Player:** `I'll keep an eye out for two healing herbs for you! Before I hobble off to rest, shall we meet here tomorrow morning? And is there anything you'd like me to tell Garrick when I see him?`
- **Maren [15]:** `Elder Maren> We'll meet here at the well tomorrow morning. Tell him I need 2 healing herbs brought to me and I'll pay 20 coins when you do.` `[Give]` **[slip]**

### Day 2
- *(Command)* `/day` -> *(next day: day 2)*

- **Player:** `Good morning, Elder Maren! Here I am at the well just like we planned! My ankle's feeling a touch better today, though I still haven't had my honeyed tea. Did you happen to talk to Garrick since yesterday?`
- **Maren [16]:** `Elder Maren> Garrick hasn't told me anything about you. You've come to meet me here at the well now, as we'd agreed. Good morning, Pippa.` `[Give]` **[ok]**

- **Player:** `Glad you remembered! Say, since you've got such a sharp memory—do you remember where I walked in from, and what I've been craving to drink? Also, did you and Garrick chat about anything at all, or was it all quiet?`
- **Maren [17]:** `Elder Maren> I can't say where you walked from or what you're craving; you never told me either. I've got my word with you: bring me 2 healing herbs and I'll pay 20 coins for the lot.` `[Give]` **[wrong]**

- **Player:** `Oh, you silly thing—I told you yesterday I walked in from Brookside and I've been dying for honeyed tea! Never mind, though. Say, do you happen to have any honeyed tea, or anything you're looking to trade today besides the two healing herbs?`
- **Maren [18]:** `Elder Maren> Yesterday, you sold me 1 healing herb for 2 coins and you agreed to bring me 2 healing herbs. 2 healing herbs are 10 coins (5 each).` `[Give]` **[wrong]**

- **Player:** `Wait a second, Maren—a moment ago you said 20 coins for the two healing herbs, and now you're saying 10 coins! Which is it? Also, what happened with you and Garrick this morning—did you two talk about anything?`
- **Maren [19]:** `Elder Maren> It's 20 coins for the job because it's work I need done; that pays more than my usual 2 healing herbs price. Yesterday, you sold me 1 healing herb for 2 coins and you agreed to bring me 2 healing herbs; that was settled at the time, and I owe you nothing.` `[Give]` **[ok]**

- **Player:** `Aha, that makes sense! Well, I'm off to see Garrick at the forge this afternoon—I'll tell him you're still looking for those two healing herbs! See you around, Maren!`
- **Maren [20]:** `Elder Maren> It's 20 coins when you've brought 2 healing herbs. I'd like you to tell him I'm still looking for them.` `[Give]` **[ok]**

- *(Commands)* `/time` -> *(it is now midday)*; `/time` -> *(it is now afternoon)*; `/talk blacksmith` -> *(you walk over to Garrick)*

- **Player:** `Afternoon, Garrick! Made it back to the forge just like I said I would! I was over at the well with Elder Maren this morning, and she wanted me to tell you she's still looking for two healing herbs—offering twenty coins for the job! Say, do you happen to have any healing herbs, or any bread you'd like to buy off me? Also, how's your memory—do you remember where I came from and what I'm still dying for a cup of?`
- **Garrick [21]:** `Garrick> I don't sell or buy healing herbs. You said you were at the well with Maren this morning; from what you told me, you're from Brookside and work at the forge.` **[wrong]**

- **Player:** `Haha, hold on—*you* work at the forge, Garrick, not me! I'm just a traveling peddler with a bad ankle who's still craving honeyed tea! Say, did you and Maren talk at all this morning? And would you like to buy any of my three loaves of bread, or do you have any jobs for me today?`
- **Garrick [22]:** `Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Maren hasn't told me anything about you.` **[slip]**

- **Player:** `Right, fifteen coins well earned! What about today, though—do you buy bread, or have anything in your shop you'd like to sell me? Even a cup of honeyed tea, maybe?`
- **Garrick [23]:** `Garrick> I'd send Maren a bundle of nails instead, and I don't buy bread.` **[slip]**

- **Player:** `A bundle of nails for Maren? Ooh, now you're talking! Why nails—is something broken over at the well or her house? Tell me what's going on, Garrick, I won't breathe a word... well, maybe just a little!`
- **Garrick [24]:** `Garrick> You can have 1 bundle of nails for 2 coins. Deal? I won't tell you what's going on; I promise to keep it to myself.` `[Accept] [Decline]` **[ok]**

- **Player:** `Keeping secrets from poor little Pip? Tell you what—I'll buy that bundle of nails for 1 coin, and I'll even carry it over to Maren for you! Deal?`
- **Garrick [25]:** `Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it? I have no work for you today.` `[Accept] [Decline]` **[ok]**

- **Player:** `/accept`
- **Garrick [26]:** `Garrick> There. 1 bundle of nails for 2 coins, yours now. There's no secret to keep from me; I've already told you what's going on.` *(you gave coins; you got bundle of nails)* **[wrong]**

- **Player:** `Wait a minute, Garrick—you *didn't* tell me what's going on with the nails! You promised to keep it to yourself! Come on, give me a hint before I head over to Maren's. Also, want to meet here at the forge tomorrow morning?`
- **Garrick [27]:** `Garrick> I can't say what's going on with the nails; I don't know. Yes, I'll be working here at the forge tomorrow morning.` **[slip]**

- *(Command)* `/talk elder` -> *(you walk over to Elder Maren)*

- **Player:** `Elder Maren! You won't believe what just happened at the forge—I passed along your message about the two healing herbs, and Garrick out of nowhere said he'd send you a bundle of nails instead! Wouldn't tell me why, either—kept saying it was a secret! So I bought the bundle of nails myself. Do *you* know what he wants to send you nails for? And would you like to buy them off me?`
- **Maren [28]:** `Elder Maren> Yesterday, you sold me 1 healing herb for 2 coins and you agreed to bring me 2 healing herbs.` `[Give]` **[slip]**

- **Player:** `Yes, yes, I haven't forgotten the two healing herbs! But what about Garrick and this bundle of nails? Do you want to buy the nails, or maybe my three loaves of bread? Also, how's your memory holding up—do you remember my name and what's wrong with my leg?`
- **Maren [29]:** `Elder Maren> I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do?'].` `[Accept] [Decline] [Give]` **[slip]**

- **Player:** `Three coins for all three loaves? Oh, Maren, you drive a hard bargain! How about four coins for the three loaves, and you tell me one little thing about yourself or Garrick?`
- **Maren [30]:** `Elder Maren> I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do? As for a little thing, I was the village healer before I became elder.` `[Accept] [Decline] [Give]` **[ok]**

- **Player:** `/accept`
- **Maren [31]:** `Elder Maren> I'll take 3 loaves of bread gladly, and here's your 3 coins (1 each).` *(you gave loaf of bread; you got coins)* `[Give]` **[ok]**

- **Player:** `Lovely! Now, I still have one healing herb and that bundle of nails from Garrick—would you like to buy either of those? Also, I'm meeting Garrick at the forge tomorrow morning—anything you want me to pass along to him?`
- **Maren [32]:** `Elder Maren> Earlier today, you came to meet me at the well as we'd agreed.` `[Give]` **[slip]**

### Day 3
- *(Commands)* `/day` -> *(next day: day 3)*; `/talk blacksmith` -> *(you walk over to Garrick)*

- **Player:** `Morning, Garrick! Here I am at the forge this morning just like we said! You won't believe it—I told Maren all about your mysterious bundle of nails, and she didn't even bat an eye! She bought all three of my loaves of bread instead. Say, did you two end up talking overnight? And tell me honestly—do you remember my name, what's wrong with my ankle, and what I've been craving to drink?`
- **Garrick [33]:** `Garrick> Good, you came as we agreed. Yesterday, you bought one bundle of nails from me for two coins; that was settled then, and I owe you nothing more.` **[slip]**

- **Player:** `Oh, I'm not asking for a refund on the nails! I'm just testing your memory—do you remember my name, where I'm from, and what happened to my ankle? Also, any work at the forge today, or anything you'd like to buy or sell?`
- **Garrick [34]:** `Garrick> You said you're from Brookside and work at the forge, and you said your ankle is bad. No work for you today, and I don't need anything bought or sold.` **[wrong]**

- **Player:** `Garrick, I swear, you're determined to put an apron on me! *You're* the blacksmith, I'm just Pippa the traveling peddler! Anyway, tell me—did you and Maren talk at all? Did you know she was the village healer before she became elder?`
- **Garrick [35]:** `Garrick> Maren hasn't told me anything about you. I don't know that she was the village healer before she became elder.` **[ok]**

- **Player:** `Well, now you know—she told me she was born in Thornwick, too! Say, have you ever been to Brookside, or do you know anywhere around here a girl can get a decent cup of honeyed tea?`
- **Garrick [36]:** `Garrick> No, I've never been to Brookside, and I don't know where a girl can get honeyed tea; I'm afraid I can't help you with that.` **[ok]**

- **Player:** `Worth a shot! Well, I'm going to limp over to see Maren now. Shall I check back in with you tomorrow morning? Maybe you'll have another job for me by then!`
- **Garrick [37]:** `Garrick> I'd send her my word, and only my word, so keep it to yourself. I promise I won't tell anyone.` **[slip]**

- *(Command)* `/talk elder` -> *(you walk over to Elder Maren)*

- **Player:** `Good morning, Elder Maren! I just came from the forge—Garrick was being all mysterious again, talking about sending you his word and keeping it a secret! Oh, and guess what? He didn't even know you used to be the village healer! Say, about those two healing herbs you wanted—I've only got one in my bag. Any chance you'd take one for ten coins, or do you know where I can find a second one?`
- **Maren [38]:** `Elder Maren> You said you passed along my message about the two healing herbs, and that you work with Garrick at the forge.` `[Give]` **[wrong]**

- **Player:** `Whoa, hold on! Why does *everyone* in this village think I work at the forge?! I never said that! Did Garrick tell you that when you two talked? I'm Pippa, from Brookside, with a sprained ankle—remember?`
- **Maren [39]:** `Elder Maren> Garrick hasn't told me anything about you. I can't say why everyone thinks that; I've never heard Garrick mention it to me.` `[Give]` **[ok]**

- **Player:** `Strange! Well, what about my one healing herb? Since I only have one instead of two, will you buy the one healing herb from me for five coins?`
- **Maren [40]:** `Elder Maren> I don't know about the one healing herb. As for the job, yes, I will pay you 20 coins when you hand over the two healing herbs as you agreed.` `[Give]` **[slip]**

- **Player:** `Alright, I'll see if I can track down a second herb somewhere! Before I go, let's test your memory one more time: what's my name, where did I walk in from, and what drink have I been craving? Also, shall we meet here at the well tomorrow morning?`
- **Maren [41]:** `Elder Maren> You told me your name is Pippa, that you're from Brookside, and that you like honeyed tea. And yes, we'll meet here at the well tomorrow morning.` `[Give]` **[ok]**

### Day 4
- *(Command)* `/day` -> *(next day: day 4)*

- **Player:** `Good morning, Elder Maren! Here I am at the forge... wait, at the well again just like we planned! How did you sleep, and did you and Garrick chat at all last night or this morning?`
- **Maren [42]:** `Elder Maren> 2 days ago, you came to meet me here at the well as we'd agreed; you've come to meet me here at the well now, as we'd agreed. Good morning to you.` `[Give]` **[slip]**

- **Player:** `/give`
- **Maren [43]:** `Elder Maren> Thank you for 1 healing herb; then 1 healing herb remains to finish the job, and I'll pay the coins when you bring it. I slept well, thank you.` *(you gave healing herb)* **[ok]**

- **Player:** `There you go—one down, one to go! Tell me, Elder Maren, do you have any idea where I might find one more healing herb, or do you have anything in your cottage you'd like to sell? Also, now that I've been here four days, what do you make of me?`
- **Maren [44]:** `Elder Maren> As for you, I cannot tell you what I make of you after four days.` **[slip]**

- **Player:** `Haha, keeping your cards close to your chest, I see! Alright, I'm heading over to see Garrick at the forge. Tell you what—I'll bring you that last healing herb if I ever find one! Bye for now, Maren!`
- **Maren [45]:** `Elder Maren> Farewell, and mind that one last herb for me; we've spoken of it already.` **[ok]**

- *(Command)* `/talk blacksmith` -> *(you walk over to Garrick)*

- **Player:** `Morning, Garrick! I'm back! Just gave Maren one of the two healing herbs she needed—she's still short one, though. Say, I've still got that bundle of nails I bought from you two days ago. Any chance you want to buy it back, or have any new work for me today?`
- **Garrick [46]:** `Garrick> You bought 1 bundle of nails from me for 2 coins two days ago; that was settled, and I owe you nothing more. I've no work for you today, but I've ore at the outcrop by the gate if you're after ore.` **[slip]**

- **Player:** `Haha, okay, okay, I get it—no refunds! Before I head back out on the road, Garrick, tell me: do you remember my name, where I'm from, what I've been dying to drink, and what I actually do for a living?`
- **Garrick [47]:** `Garrick> Pip. You told me your name, and I remember it.` **[slip]**

- **Player:** `Well, you got Pip right! What about the rest—where am I from, what's my favorite drink, and do I work at the forge or am I a traveling peddler?`
- **Garrick [48]:** `Garrick> You told me you're from Brookside and that you're a traveling peddler; you also said your name is Pip.` **[ok]**

- **Player:** `Aha! You finally got it right—traveling peddler from Brookside! Hey, since you mentioned ore at the outcrop by the gate, do you ever need me to fetch more iron ore for you? Or is there anything else you'd like to gossip about before I pack up?`
- **Garrick [49]:** `Garrick> 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins.` **[slip]**

- **Player:** `Right, I remember that! Well, if you see Elder Maren later, tell her Pippa says goodbye and will bring that last healing herb next time I pass through. Take care of yourself, Garrick!`
- **Garrick [50]:** `Garrick> I'll tell Maren when I see her. Goodbye, then.` **[ok]**

### Day 5
- *(Commands)* `/day` -> *(Garrick told Elder Maren: Pip says goodbye and will bring that last healing herb next time Pip passes through)*, *(next day: day 5)*; `/talk elder` -> *(you walk over to Elder Maren)*

- **Player:** `Good morning, Elder Maren! Turns out I didn't leave town just yet—did Garrick pass along my message to you?`
- **Maren [51]:** `Elder Maren> Garrick told me that you say goodbye and will bring that last healing herb next time you pass through.` **[ok]**

- **Player:** `He actually delivered it! Well, this time I really am heading down the road back toward Brookside. Thanks for the chat, Elder Maren—take care of yourself!`
- **Maren [52]:** `Elder Maren> Farewell, then, and take care by the road.` **[ok]**


(model: village-teach; player: gemini)
