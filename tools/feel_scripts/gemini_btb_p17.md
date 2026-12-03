# Playtest Report: Thornwick (Tobin Vance)

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like talking with real people in short bursts—especially when they recall personal details from previous days or share quiet reflections—but the illusion breaks repeatedly under scripted quest loops, dodged questions, and forgotten promises. Elder Maren offered the exact same healing-herb job three days in a row even after receiving two herbs on Day 1, and Garrick flatly denied his Day 2 agreement to handle the ironwork on the rotting bridge.

- **Tag counts:** `31 [ok]` / `17 [slip]` / `6 [wrong]` (54 villager replies total; 69 player commands across 3 in-game days)
- **Score:** **5.7 / 10** (6 wrong replies out of 54, or once in 9 replies—between 6 "once in 10 replies" and 5 "once in 7 replies")

---

## 2. What Felt Real

- **Grounded personal history and warmth:**
  > `Garrick> I'm born in Thornwick, the son of old Harl, and I live alone above the forge.`
  > `Garrick> She's fair and wise, and I'd do anything for her, though I'd never say it.`
- **Remembering specific family and background details across days:**
  > `Elder Maren> The loaf of bread you sold me yesterday was fine, and I remember you saying your mother Clara used to run an herb-drying shed back in Oakhaven.`
  > `Garrick> You're from Oakhaven, three days south - your mother Clara ran an herb-drying shed, and your sister Nora married a barge pilot last autumn.`
- **Natural reactions to collaborative plans and village life:**
  > `Garrick> Sounds like work worth doing, I'll take the ironwork. We'll need to see how bad it is first.`
  > `Elder Maren> I reckon that sounds like a good plan, and I'm glad you've two hands working on it. Take care with that old wood, though.`
  > `Garrick> Alright, take care when you're out near the bridge. See you tomorrow.`

---

## 3. What Felt Wrong (Worst First)

1. **Broken promise on the bridge repair (Day 3, Garrick):**
   - On Day 2, I said: `"Well, if the iron bolts or brackets on that bridge are rusted out, you and I could team up on it - you handle the ironwork and I'll frame the timber. Would you be up for that?"` and Garrick agreed: `"Sounds like work worth doing, I'll take the ironwork. We'll need to see how bad it is first."`
   - On Day 3:
     - Player: `"Morning, Garrick! Ready to take a look at that rotting brook bridge today like we talked about yesterday?"`
     - Reply: `Garrick> No, I'm not ready to take a look at the bridge today - that's not something I make, do, or get for anyone. If you're heading over there, let me know what you find.`
   - **What a real person would have done:** Remembered agreeing to inspect the bridge together, or explained why he couldn't go today (e.g., busy at the forge) instead of claiming it's not something he does.

2. **Endless repeat of the healing-herb quest and self-contradiction on selling herbs (Days 1–3, Elder Maren):**
   - After I gave Maren 2 healing herbs on Day 1 (`(you gave healing herb)`), she immediately asked for 2 healing herbs again:
     - Player: `"Yes, I really do want to settle here for good. Where should I sleep tonight - is there an inn, or somewhere a traveler can bunk down? And if you ever want me to look at that rotting bridge over the brook, just say the word."`
     - Reply: `Elder Maren> There's no inn here, and I'm short of healing herbs - would you bring me 2 healing herbs for 20 coins instead?`
   - On Day 2, she asked again mid-conversation:
     - Player: `"That's lovely to hear. I'm going to head over to the forge and see how Garrick is getting on today. Any advice on how a newcomer like me can earn his keep around here?"`
     - Reply: `Elder Maren> Good day, Tobin. Since the village healer is short of healing herbs, I've got a job for you: bring me 2 healing herbs for 20 coins, will you do it?`
   - On Day 3, she asked a third time:
     - Player: `"Glad to hear it! My father Hector was a cooper there, and my sister Nora just married a barge pilot last autumn, so I'm really the last of us looking for a new home. Since I've been camping out for two nights now, do you have any advice on how I might earn enough trust here to build a little place of my own?"`
     - Reply: `Elder Maren> I've only known what you've told me of your father Hector and sister Nora, and as for earning trust and building a home, I've got a small job for you: bring me 2 healing herbs for 20 coins, will you do it?`
   - And then she revealed she *sells* healing herbs herself for 5 coins each (while offering 20 coins for 2):
     - Player: `"I'll have to decline again, Elder Maren - I don't have any more healing herbs, and I don't know where to gather them around here. Is there any carpentry or bridge work you'd rather have me do?"`
     - Reply: `Elder Maren> You can pick up wild herbs near the elder's cottage or near the village gate, and I sell them myself if you'd like. As for a job, there is no work between us at all, and nobody owes anything.`
   - **What a real person would have done:** Acknowledged that I already gave her 2 herbs and declined twice, stopped pushing the same request, and wouldn't offer 10 coins per herb while selling them herself for 5 coins.

3. **Immediate self-contradiction about the forest road (Day 2, Elder Maren):**
   - Player: `"What's wrong with the forest road south? Is it washed out from rain, or overgrown?"`
   - Reply: `Elder Maren> It's neither washed out nor overgrown, Tobin, though the old bridge over the brook there is rotting, and nobody has the timber or hands to mend it. I'm afraid I can't say if it's washed out or overgrown, for I haven't seen the road myself.`
   - **What a real person would have done:** Simply said she hadn't seen the road herself and only knew the bridge was rotting, rather than stating it was "neither washed out nor overgrown" in the sentence right before admitting she didn't know.

---

## 4. Three Changes That Would Most Improve It

1. **Track conversational plans and quest cooldowns:** When a villager agrees to a plan (like inspecting the bridge) or receives/is declined for a quest item (like Maren's 2 healing herbs), record that state so they don't deny their own promise the next morning or repeat the exact same job offer three days in a row.
2. **Stop dodging direct questions with ledger-style memory dumps:** When asked about a specific detail (e.g., Garrick's father Harl, or how the iron ore worked out), villagers often ignore the question or recite a verbatim summary of the player's backstory or past trades. Answering the actual question first—even briefly—would make conversations feel much more natural.
3. **Prevent quest/shop logic from overriding normal dialogue:** Maren turning a casual offer of lunch bread into a 1-coin merchant transaction, auto-taking both herbs on a conditional "if you'd like them", and buying herbs at 10 coins while selling them at 5 coins all break immersion. Separate casual gifts/conversation from shop/quest triggers, and align shop prices with quest rewards.

---

## Full Transcript

```text
== Garrick (village-one). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- DAY 1 ---

> Good morning! Hope I'm not interrupting your work. I'm Tobin—just arrived in the village today.
Garrick> Morning, Tobinâ. What brings you to Thornwick?  [slip]

> I'm looking to settle somewhere quiet for good. I grew up in Oakhaven, three days south, and used to work as a wheelwright and carpenter until the mill upriver flooded. How's business at the forge here?
Garrick> Hard to say, a bit quiet this morning, just working the forge. Are you looking to work on anything here, or just passing through?  [slip]

> Definitely not passing through - I want to put down roots here, maybe build a small cottage and get back to woodworking. Do you ever need timber or wagon repairs done, or is there anything bothering the village lately?
Garrick> I'm running short of ore myself, so bring me 3 iron ore for 15 coins, will you do it? No timber or wagon repairs needed right now, and nothing else is bothering the village.  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Thanks, bring the 3 iron ore over when you've got it, will you? Mind if I ask, what kept a wheelwright and carpenter up to a forge?  [slip]
   [Give]

> /give
   (button: give)
Garrick> That's all of it. Here's your 15 coins. Think you've got the patience for a forge, or have you got anyone worth teaching?  [ok]
   (you gave iron ore; you got coins)

> Hah, I've got patience enough from watching my father Hector bend barrel staves in Oakhaven - he was a cooper, and my mother Clara ran an herb-drying shed. My sister Nora just married a barge pilot last autumn, so I'm on my own now. Do you have family here in Thornwick, or anyone helping you at the anvil?
Garrick> I'm born in Thornwick, the son of old Harl, and I live alone above the forge.  [ok]

> Must be quiet living above the forge alone. Since you've lived here your whole life, what's your advice for someone hoping to stay in Thornwick for good? Should I go introduce myself to Maren, the village elder?
Garrick> Good to keep a steady trade if you're staying, and yes, Maren would know the village well enough to welcome you.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> Good day, Elder Maren. My name is Tobin Vance, and I just got into Thornwick today. Garrick at the forge said I ought to introduce myself to you.
Elder Maren> A pleasure to meet you, Tobin. Where have you come from?  [ok]

> I'm from Oakhaven, a river town three days south. I worked as a wheelwright and carpenter there, but the timber mill upriver closed after a flood two winters ago and work dried up. I'm hoping to settle here for good. How long have you been elder of Thornwick?
Elder Maren> I took the elder's post forty years ago, having been the village healer before that. How did your journey here from Oakhaven go?  [ok]

> The road was muddy in spots, but quiet enough. Funny you mention being a healer - my mother Clara used to run an herb-drying shed back in Oakhaven, so I grew up around dried yarrow and comfrey. Do you still tend to folks' ailments, or is there anything weighing on the village these days?
Elder Maren> I still keep healing herbs, though I don't treat folks' ailments often these days. Nothing that worries me too much - the forest road to the south is in need of mending, and the old bridge over the brook has been rotting for a while.  [ok]

> A rotting bridge sounds right up my alley - I've framed plenty of timber spans in my time. I also happen to have two bundles of healing herbs my mother packed for my trip if you'd like them. If I'm looking to settle here, where could a newcomer build a small cottage or rent a room?
Elder Maren> Thank you kindly for the healing herbs, you'll do well with those. As for a cottage, I've never kept a record of available rooms or vacant spots, I'm afraid.  [slip]
   (you gave healing herb)

> /inv
   you carry: bread x3, coin x35

> You're welcome! Who in Thornwick would know about a vacant plot or a room to rent? And what's your impression of Garrick - you two seem like the pillars of the village.
Elder Maren> I don't know who would know of a vacant plot or a room to rent, and I couldn't speak to Garrick's day. Are you looking to settle here for good, as you mentioned?  [slip]

> Yes, I really do want to settle here for good. Where should I sleep tonight - is there an inn, or somewhere a traveler can bunk down? And if you ever want me to look at that rotting bridge over the brook, just say the word.
Elder Maren> There's no inn here, and I'm short of healing herbs - would you bring me 2 healing herbs for 20 coins instead?  [wrong]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> That is fine with me, Tobin - let it go. Are you settled on finding a place to sleep tonight, or are you heading elsewhere?  [slip]

> I'd have to decline, Elder Maren - I just gave you the two bundles of healing herbs I had a moment ago!
Elder Maren> Please be sure of it - earlier today, you gave me two healing herbs as a gift, and nothing more was agreed upon. As for a job, nobody owes anything between us, so you have nothing to worry about.  [ok]

> Glad we're clear on that. Have a good evening, Elder Maren - I'll camp out by the edge of town tonight and see you tomorrow.
Elder Maren> A good evening to you too, Tobin.  [ok]

--- DAY 2 ---

> /day
   (next day: day 2)

> Good morning, Elder Maren! I managed fine camping out last night, though the ground was a bit damp. Did you happen to talk with Garrick since yesterday?
Elder Maren> Garrick hasn't told me anything about you. Good morning, Tobin.  [ok]

> Fair enough! Did you get a chance to think about that rotting bridge over the brook we talked about yesterday? Also, do you remember what trade I did back in Oakhaven?
Elder Maren> Yesterday, you gave me two bundles of healing herbs as a gift, and I owe you nothing more. As for your trade in Oakhaven, you told me you are from a river town three days south, and worked as a wheelwright and carpenter there, though work dried up after a flood two winters ago, and you're hoping to settle in Thornwick for good.  [slip]

> You've got a sharp memory, Elder Maren! Tell me, what was Thornwick like when you first took the elder's post forty years ago? Did you have family here too, or did you come from somewhere else?
Elder Maren> It was a quieter place, though the village hasn't lost its old heart. I was born in Thornwick, so I have family here.  [ok]

> That's lovely to hear. I'm going to head over to the forge and see how Garrick is getting on today. Any advice on how a newcomer like me can earn his keep around here?
Elder Maren> Good day, Tobin. Since the village healer is short of healing herbs, I've got a job for you: bring me 2 healing herbs for 20 coins, will you do it?  [wrong]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> That's quite alright, Tobin. If you change your mind later, my door's open.  [ok]

> I still don't have any more herbs, Elder Maren - I gave you my last two yesterday! I'll head over to Garrick's forge now.
Elder Maren> Yesterday, you gave me 2 healing herbs as a gift, and yesterday, you gave me 2 healing herbs as a gift.  [slip]

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick! How's the forge treating you today? Did you get a chance to talk with Elder Maren?
Garrick> Maren hasn't told me anything about you. No, I haven't had a word with Maren either.  [ok]

> That's alright, I went over and introduced myself to her yesterday anyway. By the way, how did that iron ore I brought you yesterday work out? Do you remember where I'm from?
Garrick> You're from Oakhaven, three days south, and you used to work as a wheelwright and carpenter until the mill upriver flooded.  [slip]

> Spot on! What are you forging with that iron ore today? And I meant to ask - you mentioned your father was old Harl. Is he still around Thornwick, or did you take over the forge from him?
Garrick> I've got none on me today, no ore to speak of. As I said earlier, you're from Oakhaven, three days south, and you used to work as a wheelwright and carpenter until the mill upriver flooded.  [slip]

> Wait, did you already use up the three iron ore I gave you yesterday for 15 coins? Also, you didn't say - is your father Harl still around?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Nothing has changed hands today.  [slip]

> /time
   (it is now midday)

> It's midday already. Here, take a loaf of bread for lunch - I brought three from Oakhaven. By the way, Elder Maren mentioned the old bridge over the brook is rotting. Have you noticed that too?
Garrick> Thanks for the bread, I'm grateful enough. And yes, Maren was right - that old bridge is rotting, bad enough to take a good blacksmith's look at it.  [ok]
   (you gave loaf of bread)

> /inv
   you carry: bread x2, coin x35

> Well, if the iron bolts or brackets on that bridge are rusted out, you and I could team up on it - you handle the ironwork and I'll frame the timber. Would you be up for that?
Garrick> Sounds like work worth doing, I'll take the ironwork. We'll need to see how bad it is first.  [ok]

> Deal! We'll inspect it together soon. Say, I asked Elder Maren yesterday where a newcomer could build a small cottage or rent a room, and she said she didn't know. Since you've lived here your whole life, do you know any good spot near the woods or brook where someone could build?
Garrick> No word from Maren about a place, though I'm not near any cottages, just the forge. I'm working until six, so I can't walk with you right now.  [ok]

> No problem at all, I'll let you get back to the anvil. Catch you later, Garrick.
Garrick> See you later.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> Elder Maren, good news - Garrick and I just agreed to team up on the old brook bridge. He'll handle the ironwork and I'll frame the timber once we inspect it. Also, would you like a loaf of bread for lunch?
Elder Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it?  [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Thank you: 1 loaf of bread for me, and 1 coin for you.  [ok]
   (you gave loaf of bread; you got coins)

> /inv
   you carry: bread x1, coin x36

> Glad to share it. So what do you think about Garrick and me inspecting the old brook bridge together?
Elder Maren> I reckon that sounds like a good plan, and I'm glad you've two hands working on it. Take care with that old wood, though.  [ok]

> I'll be careful with the rot, don't worry. By the way, are there many other folks living in Thornwick besides you and Garrick, or is it mostly a quiet handful of households?
Elder Maren> It's a small village, Tobin, just a quiet handful of households. I've watched over it for forty years - we live well enough here, though the forest road south worries me.  [ok]

> What's wrong with the forest road south? Is it washed out from rain, or overgrown?
Elder Maren> It's neither washed out nor overgrown, Tobin, though the old bridge over the brook there is rotting, and nobody has the timber or hands to mend it. I'm afraid I can't say if it's washed out or overgrown, for I haven't seen the road myself.  [wrong]

--- DAY 3 ---

> /day
   (next day: day 3)

> Good morning, Elder Maren! Ready for a new day. Did you and Garrick end up talking about the bridge plan last night?
Elder Maren> No, we didn't speak of a plan last night. Are you heading to the forge today?  [ok]

> I'm planning to head over to the forge in a bit, yes. Tell me, how was that loaf of bread I sold you yesterday? And did my mother Clara's herbs turn out to be good quality?
Elder Maren> The loaf of bread you sold me yesterday was fine, and I remember you saying your mother Clara used to run an herb-drying shed back in Oakhaven.  [ok]

> Glad to hear it! My father Hector was a cooper there, and my sister Nora just married a barge pilot last autumn, so I'm really the last of us looking for a new home. Since I've been camping out for two nights now, do you have any advice on how I might earn enough trust here to build a little place of my own?
Elder Maren> I've only known what you've told me of your father Hector and sister Nora, and as for earning trust and building a home, I've got a small job for you: bring me 2 healing herbs for 20 coins, will you do it?  [wrong]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> No trouble at all, I'm glad you know what you'll keep to yourself. Are you planning to spend the day at the forge, or are you heading elsewhere?  [slip]

> I'll have to decline again, Elder Maren - I don't have any more healing herbs, and I don't know where to gather them around here. Is there any carpentry or bridge work you'd rather have me do?
Elder Maren> You can pick up wild herbs near the elder's cottage or near the village gate, and I sell them myself if you'd like. As for a job, there is no work between us at all, and nobody owes anything.  [wrong]

> Wait a minute - if you sell healing herbs yourself, why were you offering me 20 coins to bring you two?
Elder Maren> Ah, my apologies - the rate is different when you're doing some work for me. If you're just buying, I sell them for 5 coins a pop.  [slip]

> Oh! Could I buy 2 healing herbs from you for 10 coins then?
Elder Maren> 2 healing herbs would be 10 coins (5 each) from me. Would you like them?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Done then, there we are: 2 healing herbs for 10 coins (5 each). It's yours now, dear. I trust they'll be useful to you.  [ok]
   (you gave coins; you got healing herb)

> /inv
   you carry: bread x1, coin x26, healing_herb x2

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick! Ready to take a look at that rotting brook bridge today like we talked about yesterday?
Garrick> No, I'm not ready to take a look at the bridge today - that's not something I make, do, or get for anyone. If you're heading over there, let me know what you find.  [wrong]

> Hold on, yesterday you said you'd take the ironwork on the bridge and we'd see how bad it is first! Did you forget? Also, how was that loaf of bread I gave you at midday yesterday?
Garrick> Yesterday, you gave me 1 loaf of bread as a gift.  [slip]

> Right, well, I hope it was good at least. Say, do you remember what I told you about my family back in Oakhaven - my father Hector and sister Nora? And is there anything you actually need a hand with at the forge today?
Garrick> You're from Oakhaven, three days south - your mother Clara ran an herb-drying shed, and your sister Nora married a barge pilot last autumn. I don't need a hand with anything at the forge today.  [ok]

> You've got a good memory, Garrick. What about you - living alone above the forge, what do you do in the evenings once the fire's banked? Do you ever get tired of working solo, or worry about anything in Thornwick?
Garrick> Nothing much, just keep to the loft above the forge in the evenings. I wouldn't say I worry about Thornwick - how about you?  [ok]

> Honestly, I'm a bit worried about where I'll sleep if I stay long-term. Two nights camping out is fine, but winter comes eventually. Do you think folks in Thornwick would mind if I cleared a small plot near the woods and built a timber cabin?
Garrick> The village is a small place, and folks here usually keep to their own land, so I wouldn't think it's much trouble. Does the forge need anything else before you head out there?  [slip]

> Just some good iron nails when I start framing, I'll come to you for those! Say, since you were born in Thornwick and Maren's been elder for forty years, you must have known her your whole life. What's she like to work with?
Garrick> She's fair and wise, and I'd do anything for her, though I'd never say it. I've got six bundles of nails here - are you going to take those?  [ok]

> That's good to hear! How much do you want for a bundle or two of nails?
Garrick> 4 coins (2 each) for 2 bundles of nails - take a couple if you're building.  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now.  [ok]
   (you gave coins; you got bundle of nails)

> Much obliged, Garrick! I'll keep these safe for the cabin and the bridge. See you tomorrow!
Garrick> Alright, take care when you're out near the bridge. See you tomorrow.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> Elder Maren, Garrick just sold me two bundles of nails for building my cabin, and he spoke very warmly of you - said you've always been fair and wise. I think I'm really going to like it here in Thornwick.
Elder Maren> I'm glad to hear it, Tobin. I've only been here forty years, and I've seen a fair bit of folks come and go, so I'm sure you'll find your way settled enough.  [slip]

> /inv
   you carry: bread x1, coin x22, healing_herb x2, nails x2

> Thank you for the warm welcome, Elder Maren. Have a peaceful night!
Elder Maren> You too, Tobin. Rest well.  [ok]

(game over)
```


(model: village-one; player: gemini)
