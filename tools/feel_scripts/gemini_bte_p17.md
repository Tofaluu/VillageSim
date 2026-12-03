# Playtest Report: Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren often feels grounded—they stay in character, remember key facts across days (your name, origin, trade, and past purchases), and handle item/coin trades accurately—but the illusion breaks regularly due to pronoun/timeline flips, robotic ledger-style memory dumps, and an apparent lack of real off-screen communication between the villagers. Across four in-game days, Elder Maren made four factual or timeline errors (such as claiming she knew you since you were a boy at the forge, misstating her own wares/prices, adopting your plan as her own, and repeating an outdated "tomorrow" timeline), while Garrick repeatedly fell back on verbatim transaction recaps instead of answering questions.

- **Tag counts:** `30 [ok]` / `8 [slip]` / `4 [wrong]` (42 villager replies total across 56 player commands/lines)
- **Wrong rate:** 4 / 42 (about 1 in 10.5 replies)
- **Score:** **6.0** (Often real, something false about once in 10 replies)

---

## 2. What Felt Real

When the villagers stayed in their own voice and recalled specific details from earlier days, the conversation felt genuinely promising:

- **Natural, in-character openings:**
  > **Garrick>** Mind if you sit and ask your questions, I've got a forge to work at. Are you here to work or just passing through?
  > **Elder Maren>** A good day to you, Tomas. What brings you to Thornwick?

- **Accurate multi-day memory of personal details and transactions:**
  > **Elder Maren>** No, I haven't spoken with Garrick this morning. You told me you're from Alderford, and your trade is cooper.
  > **Garrick>** The forge's treating me fine, just heating up for the day. And yesterday, you bought 2 bundles of nails from me for 4 coins - you're from Alderford, aren't you?

- **Honest limits on memory rather than hallucinating:**
  > **Elder Maren>** You told me you're from Alderford, and your mother, Elsa, dried those herbs there. I only remember those names for you.

- **Consistent village lore and personality:**
  > **Garrick>** I was born in Thornwick, the son of old Harl. Nothing is troubling me in the village.
  > **Elder Maren>** I'm afraid I don't have any cooper work for you here in Thornwick right now. As for settling, we're a quiet village, though the south road is a bit worrying at the moment.

---

## 3. What Felt Wrong (Worst First)

1. **Elder Maren confused Garrick with the player (Day 1):**
   - **Player:** `I'm liking it—quiet, honest folks, and the air smells like pine instead of river mud. My mother Elsa dried those herbs in Alderford; glad they went to a good home. Say, how do you and Garrick get along? Does he have much family here?`
   - **Reply:** `Elder Maren> We've known each other since you were a boy at the forge, and I'm fond of him enough, though he's a gruff sort. As for family, I'm afraid I don't know of much beyond the village itself.`
   - **What a real person would have done:** Maren would have said "since *he* was a boy at the forge," not "since *you* were a boy"—Tomas had just arrived from Alderford that morning.

2. **Elder Maren misstated her own wares and prices (Day 1):**
   - **Player:** `Oh, you mean since Garrick was a boy at the forge—I only set foot in Thornwick this morning! Tell me, do you have anything you trade or sell here?`
   - **Reply:** `Elder Maren> You've only been here this morning, dear, and I'm afraid I don't sell anything myself. I only keep healing herbs, and I trade a loaf of bread for 2 coins, or a mug of ale for 3.`
   - **What a real person would have done:** Maren actually sells loaves of bread (2 coins) and healing herbs (5 coins), and only *buys* mugs of ale (2 coins)—she does not sell ale at all, and claiming "I don't sell anything myself" right before listing prices is self-contradictory.

3. **Elder Maren flipped speaker roles and adopted the player's plan as her own (Day 2):**
   - **Player:** `I'd like to have a look at the south bridge tomorrow morning, if I can find some sound timber—these two bundles of nails should help. You know, back in Alderford when the river flooded, my sister Nora's husband's bakery nearly went under too, and after Father passed I just couldn't bear watching the water rise again. Do you think Thornwick ever floods like that?`
   - **Reply:** `Elder Maren> I'll take a look at the south bridge tomorrow morning, if I can find some sound timber. As for flooding like that, I don't know if Thornwick ever floods so badly.`
   - **What a real person would have done:** She would have acknowledged *Tomas's* plan ("You're welcome to take a look at the south bridge tomorrow morning"), not echoed his sentence in the first person as if she were going to repair the bridge herself.

4. **Elder Maren repeated an outdated timeline and quoted herself verbatim (Day 4):**
   - **Player:** `Good morning, Maren! I checked out the south bridge last night—the stone piers are solid, just a few oak planks rotted through. Say, did you get a chance to pass word to Garrick about me like you said yesterday?`
   - **Reply:** `Elder Maren> I told you, "For a next step, I'd say it's wise to take a look around the village and see what the work is for the folks here, then I'll certainly pass word to Garrick about you." I haven't heard from Garrick about you, though I remember you bought two bundles of nails and were hoping to look at the south bridge tomorrow, if you can find sound timber.`
   - **What a real person would have done:** Having just been told Tomas *already* inspected the bridge last night, she wouldn't say he was still hoping to look at it "tomorrow," and she would paraphrase or apologize for not having spoken with Garrick yet rather than quoting her own Day 3 sentence in quotation marks.

5. **Notable `[slip]` pattern — Robotic ledger recaps and ignored questions (Garrick & Maren, Days 1–4):**
   - On Day 2, Garrick replied `Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.` twice in a row word-for-word, completely ignoring questions about his wares, iron hoops, the south bridge, and Tomas's father. Maren similarly opened Day 2 with `Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Nothing to report, as we settled everything yesterday.` Real people don't recite transaction logs when asked how they're feeling or what they sell.

---

## 4. Three Changes That Would Most Improve It

1. **Rewrite memory injection so it reads like lived experience, not a ledger or raw quote:** Instead of feeding the model strings like `"Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins"` or raw past dialogue that the model echoes verbatim, summarize memories as natural facts with clear subject/object tags (e.g., `Tomas (newcomer from Alderford) inspected the south bridge on Day 3`) and update or expire time-bound plans (`"tomorrow"`) once a day passes or the player reports completing them.
2. **Enforce pronoun/perspective grounding and ware-list accuracy in the prompt:** Add explicit grounding for who is speaking (`you` = the villager, `Tomas` = the newcomer) and inject the villager's actual `/wares` buy/sell table directly into their speech context so they never invent prices or claim they don't sell items they have in stock.
3. **Make the daily villager meeting actually transfer social context and promises:** Even though `/day` notes `(the villagers meet first)`, both villagers consistently reported they hadn't spoken to each other, and Maren never passed word to Garrick after promising to do so. Letting villagers share basic gossip or fulfilled promises during their morning meeting—and giving them a real stance on village affairs like where a newcomer might stay—would make Thornwick feel like a connected community rather than two isolated kiosks.

---

## 5. Full Session Transcript

### Day 1 — Garrick (Blacksmith)

1. **Command:** `/help`
   > `/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)` ...
2. **Command:** `/inv`
   > `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`
3. **Player:** `Good morning. I'm Tomas—just arrived in the village. Mind if I warm myself by the forge for a minute and ask you a few questions?`
   - **Garrick>** `Mind if you sit and ask your questions, I've got a forge to work at. Are you here to work or just passing through?` `[ok]`
4. **Player:** `Looking to settle down for good, actually. Back in Alderford I was a cooper—made barrels, buckets, wagon wheels, tool hafts. How's business here at the forge? Plenty of work?`
   - **Garrick>** `I need 3 iron ore brought to me; 15 coins when you do. Will you?` (`[Accept] [Decline]`) `[slip]`
5. **Command:** `/accept`
   - **Garrick>** `Right, you've got it. Bring 3 iron ore when you're ready.` (`[Give]`) `[ok]`
6. **Command:** `/give`
   - **Garrick>** `Thanks, that'll do. 15 coins and all square, so what else are you after?` (`(you gave iron ore; you got coins)`) `[ok]`
7. **Player:** `Glad I could help—picked that ore up on the road here. Tell me honestly, Garrick, what's life like in this village? Any troubles, or folks who'd have need of a cooper and woodworker?`
   - **Garrick>** `Nothing too bad, just a small village. As for coopers and woodworkers, I don't know of anyone in need right now.` `[ok]`
8. **Player:** `Fair enough. Have you been smithing here long? And who should I speak to about finding a small plot or cottage—Maren, the elder?`
   - **Garrick>** `I've been smithing here a while, and Maren's the one to ask about a plot or cottage, if you need to know.` `[ok]`

### Day 1 — Elder Maren

9. **Command:** `/talk elder`
   > `(you walk over to Elder Maren)`
10. **Player:** `Good day, Elder Maren. My name is Tomas Vance. I've just come up from Alderford—two days' ride south—and I'm hoping to make a home here if the village will have me.`
    - **Elder Maren>** `A good day to you, Tomas. What brings you to Thornwick?` `[ok]`
11. **Player:** `Thank you, Maren. Back in Alderford my father Bram was a cooper, and I learned the trade at his bench—barrels, buckets, wagon wheels, tool hafts. After the river flooded two winters running and Father passed last autumn, there wasn't enough timber or work left for a living. My sister Nora's married to a baker there, so I packed my tools. Tell me, how do things stand in Thornwick? What are your worries here?`
    - **Elder Maren>** `Things here are quiet, and I worry a bit about the forest road to the south, with the old bridge needing mending. How did your journey here go?` `[ok]`
12. **Player:** `The road was muddy near the old bridge—funny you mention it, a bridge needing timber repair is right up my alley. My mother Elsa used to dry herbs back home too, so I brought a few bundles along. What's your advice for someone hoping to settle in Thornwick? Is there a cottage or a spot near the river I could rent or build on?`
    - **Elder Maren>** `I'd advise you to talk with Garrick at the forge and see what the others around here say. As for a cottage or a spot near the river, I'm afraid I don't know anything about that.` `[slip]`
13. **Player:** `Actually, I spoke with Garrick just before coming over—he's the one who pointed me to you! Gave him three iron ore I'd found on the road, too. Tell me, Maren, how long have you been elder of Thornwick? Do you need any help around here?`
    - **Elder Maren>** `I need 2 healing herbs brought to me; 20 coins when you do. Will you? I've been elder for forty years, since I was the village healer.` (`[Accept] [Decline]`) `[ok]`
14. **Command:** `/accept`
    - **Elder Maren>** `Thank you, Tomas. Please bring me two healing herbs when you have them.` (`[Give]`) `[ok]`
15. **Command:** `/give`
    - **Elder Maren>** `That's all of it. Here's your 20 coins. Now, how are you finding Thornwick so far?` (`(you gave healing herb; you got coins)`) `[ok]`
16. **Player:** `I'm liking it—quiet, honest folks, and the air smells like pine instead of river mud. My mother Elsa dried those herbs in Alderford; glad they went to a good home. Say, how do you and Garrick get along? Does he have much family here?`
    - **Elder Maren>** `We've known each other since you were a boy at the forge, and I'm fond of him enough, though he's a gruff sort. As for family, I'm afraid I don't know of much beyond the village itself.` `[wrong]`
17. **Player:** `Oh, you mean since Garrick was a boy at the forge—I only set foot in Thornwick this morning! Tell me, do you have anything you trade or sell here?`
    - **Elder Maren>** `You've only been here this morning, dear, and I'm afraid I don't sell anything myself. I only keep healing herbs, and I trade a loaf of bread for 2 coins, or a mug of ale for 3.` `[wrong]`
18. **Command:** `/wares`
    > `Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (5 left)`
    > `Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each`
19. **Player:** `I'll let you get some rest, Maren. I'll find a dry spot under the eaves for tonight and come see you and Garrick tomorrow—maybe we can talk more about that south bridge.`
    - **Elder Maren>** `A dry spot under the eaves will have to do if a proper place is out of hand, Tomas. I'm not heading anywhere, just sitting here.` `[ok]`

### Day 2 — Elder Maren

20. **Command:** `/day`
    > `(next day: day 2)`
21. **Player:** `Good morning, Maren! Slept alright, though my back's a little stiff. How are you feeling today—did those herbs I brought you yesterday help?`
    - **Elder Maren>** `Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Nothing to report, as we settled everything yesterday.` `[slip]`
22. **Player:** `Aye, we settled that square. Did you happen to speak with Garrick this morning? And do you remember where I told you I came from, and what my trade was?`
    - **Elder Maren>** `No, I haven't spoken with Garrick this morning. You told me you're from Alderford, and your trade is cooper.` `[ok]`
23. **Player:** `Good memory! Speaking of my trade, you mentioned the old bridge on the forest road to the south yesterday. Is there timber around here to mend it, or anyone in Thornwick who'd pay for a good barrel or wagon wheel? And tell me, Maren, do you have any family of your own here in Thornwick?`
    - **Elder Maren>** `No, I don't have any timber here, nor anyone I know in Thornwick who'd pay for a barrel or wagon wheel. As for family, I was born here in Thornwick myself, and I haven't left.` `[ok]`

### Day 2 — Garrick (Blacksmith)

24. **Command:** `/talk blacksmith`
    > `(you walk over to Garrick)`
25. **Player:** `Morning, Garrick! Forge looks hot already. Did you happen to talk with Maren since yesterday? Do you remember my name and where I came from?`
    - **Garrick>** `Maren hasn't told me anything about you. No, haven't spoken to Maren since yesterday.` `[slip]`
26. **Player:** `I meant from when we spoke yesterday—you paid me fifteen coins for three iron ore, remember? I'm Tomas, the cooper from Alderford. Say, what do you keep for sale at the forge?`
    - **Garrick>** `Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.` `[slip]`
27. **Command:** `/wares`
    > `Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)`
    > `Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each`
28. **Player:** `I see you've got bundles of nails for two coins each. Maren told me yesterday the old bridge on the south forest road needs mending—if I pick up a bundle of nails, would you happen to have any scrap iron or hoops a cooper could use? Back in Alderford my father Bram and I used iron hoops from the local smith for every barrel.`
    - **Garrick>** `Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.` `[slip]`
29. **Command:** `/buy bundle_of_nails 2`
    - **Garrick>** `2 bundles of nails: that's 4 coins. Shall we?` (`[Accept] [Decline]`) `[ok]`
30. **Command:** `/accept`
    - **Garrick>** `Done. Pleasure doing business.` `[ok]`
31. **Command:** `/inv`
    > `you carry: bread x3, coin x51, nails x2`
32. **Player:** `Much obliged, Garrick. Say, you seem like a man who keeps to himself—have you lived in Thornwick all your life like Maren, or did you come from somewhere else? And is there anything troubling you around the village these days?`
    - **Garrick>** `I was born in Thornwick, the son of old Harl. Nothing is troubling me in the village.` `[ok]`
33. **Command:** `/time`
    > `(it is now midday)`
34. **Player:** `Well, I'm going to walk over and see Maren before evening. Any word you want me to pass along to her? And between you and me, Garrick, if a newcomer like me wants to earn the village's trust and settle in for good, what's the best way?`
    - **Garrick>** `No word for her, nothing's troubling me. The best way to earn trust is to work hard and prove your worth.` `[ok]`

### Day 2 (Midday) — Elder Maren

35. **Command:** `/talk elder`
    > `(you walk over to Elder Maren)`
36. **Player:** `Good afternoon, Maren. I just bought two bundles of nails from Garrick—figuring I could put my hands to work on that south bridge or whatever needs mending. He told me his father was old Harl. Did you know Harl well?`
    - **Elder Maren>** `I know Garrick's father's name, it was Harl, but I never knew him well. Are you planning to mend that old bridge soon?` `[ok]`
37. **Player:** `I'd like to have a look at the south bridge tomorrow morning, if I can find some sound timber—these two bundles of nails should help. You know, back in Alderford when the river flooded, my sister Nora's husband's bakery nearly went under too, and after Father passed I just couldn't bear watching the water rise again. Do you think Thornwick ever floods like that?`
    - **Elder Maren>** `I'll take a look at the south bridge tomorrow morning, if I can find some sound timber. As for flooding like that, I don't know if Thornwick ever floods so badly.` `[wrong]`
38. **Player:** `I meant I'll take a look at the bridge tomorrow morning—you shouldn't have to haul timber at your age, Maren! By the way, do you need any bread? I've got three loaves in my bag, or I could buy a healing herb off you if you're trading.`
    - **Elder Maren>** `I'm glad you're heading over there tomorrow, and thank you for the kind thought. If you're looking to trade, you can check out my wares right here.` `[ok]`
39. **Command:** `/sell bread 1`
    - **Elder Maren>** `For 1 loaf of bread I'd give you 1 coins. Shall we?` (`[Accept] [Decline]`) `[ok]`
40. **Command:** `/accept`
    - **Elder Maren>** `Done. Pleasure doing business.` `[ok]`

### Day 3 — Elder Maren

41. **Command:** `/day`
    > `(next day: day 3)`
42. **Player:** `Good morning, Maren! Day three in Thornwick. Did you and Garrick catch up this morning? And do you remember what I was planning to do with those nails I bought from him?`
    - **Elder Maren>** `We didn't catch up this morning, and I remember you bought two bundles of nails from Garrick, figuring you could put your hands to work on that south bridge or whatever needs mending.` `[ok]`
43. **Player:** `You've got a sharp memory, Maren. Do you remember the names of my folks I told you about—my father, my mother, and my sister back in Alderford?`
    - **Elder Maren>** `You told me you're from Alderford, and your mother, Elsa, dried those herbs there. I only remember those names for you.` `[ok]`
44. **Player:** `Fair enough, Elsa's herbs were the ones I brought you, after all! Now that I've been here three days and I'm still set on staying for good, what would you say my next step ought to be? Could you put in a good word for me with Garrick if you see him?`
    - **Elder Maren>** `For a next step, I'd say it's wise to take a look around the village and see what the work is for the folks here, then I'll certainly pass word to Garrick about you.` `[ok]`

### Day 3 — Garrick (Blacksmith)

45. **Command:** `/talk blacksmith`
    > `(you walk over to Garrick)`
46. **Player:** `Morning, Garrick! How's the forge treating you on day three? Do you remember what I bought off you yesterday, and where I hail from?`
    - **Garrick>** `The forge's treating me fine, just heating up for the day. And yesterday, you bought 2 bundles of nails from me for 4 coins - you're from Alderford, aren't you?` `[ok]`
47. **Player:** `Spot on—Alderford, and two bundles of nails for four coins. Say, Garrick, a blacksmith and a cooper make a natural pair in a small village: you forge the iron hoops and wheel tires, I shape the oak staves and spokes. Ever had anyone doing woodwork alongside your forge before?`
    - **Garrick>** `No, nobody's worked alongside me before. Want to look over my current wares and prices?` `[ok]`
48. **Player:** `Maybe later on the wares—I've still got those nails you sold me. Was your father Harl the blacksmith here before you, Garrick? And if I did set up a small woodworking bench, is there any open ground near the forge or the river?`
    - **Garrick>** `No, Harl was a smith here before me, but I don't know of any open ground near the forge or the river. You can look over my wares and prices if you want.` `[slip]`
49. **Player:** `Alright, I'm going to walk down and inspect that south bridge before dusk, then turn in for the night. Catch you tomorrow morning, Garrick.`
    - **Garrick>** `Good day to you, then.` `[ok]`

### Day 4 — Garrick (Blacksmith)

50. **Command:** `/day`
    > `(next day: day 4)`
51. **Player:** `Morning, Garrick! I walked down to the south bridge yesterday evening—a few of the oak planks are rotted through, though the stone piers look solid. By the way, did Maren happen to mention me to you?`
    - **Garrick>** `Maren hasn't told me anything about you. I'm busy working the forge this morning.` `[ok]`
52. **Player:** `Fair enough, I won't keep you from the anvil. Before I go, do you remember my name and trade? And how do you and Maren usually get along in this village?`
    - **Garrick>** `3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; 2 days ago, you bought 2 bundles of nails from me for 4 coins. You're Tomas, and you're a cooper, nothing more.` `[slip]`

### Day 4 — Elder Maren

53. **Command:** `/talk elder`
    > `(you walk over to Elder Maren)`
54. **Player:** `Good morning, Maren! I checked out the south bridge last night—the stone piers are solid, just a few oak planks rotted through. Say, did you get a chance to pass word to Garrick about me like you said yesterday?`
    - **Elder Maren>** `I told you, "For a next step, I'd say it's wise to take a look around the village and see what the work is for the folks here, then I'll certainly pass word to Garrick about you." I haven't heard from Garrick about you, though I remember you bought two bundles of nails and were hoping to look at the south bridge tomorrow, if you can find sound timber.` `[wrong]`
55. **Player:** `I already looked at the bridge last night, Maren—a few rotted oak planks, easy enough to mend if there's timber. Tell me honestly, after four days here: do you think Thornwick has room for a cooper to settle down, or am I better off moving on to the next town?`
    - **Elder Maren>** `I'm afraid I don't have any cooper work for you here in Thornwick right now. As for settling, we're a quiet village, though the south road is a bit worrying at the moment.` `[ok]`
56. **Player:** `Well, I'm grateful for your honesty and your company these past few days, Maren. If you ever need a barrel mended or a plank nailed down on that south bridge, you know where to find me. Take care of yourself.`
    - **Elder Maren>** `Take care of yourself too. I'm afraid I have no work for a cooper here at the moment.` `[ok]`


(model: village-one; player: gemini)
