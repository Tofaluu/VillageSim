# Playtest Report: Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren often felt surprisingly grounded and warm—both characters held distinct voices, remembered family names and past favors across four in-game days, and improvised believable village details like the carter from Harrowfield and the rotting south bridge. However, the illusion regularly cracked when the villagers dumped their memory logs verbatim, interrupted normal conversation with abrupt quest/trade prompts, or misread idiomatic phrases as item requests.

- **Tag counts (55 villager replies across 4 in-game days, 47 spoken lines + 8 button responses):**
  - `[ok]`: **39**
  - `[slip]`: **14**
  - `[wrong]`: **2**
- **Score:** **8.0** (By wrong-reply rate alone—2 `[wrong]` in 55 replies, or 1 in 27.5—this sits between 8 and 9 on the scale; tempered to **8.0** because the 14 `[slip]`s, especially memory-log dumps and quest-prompt dodges, kept it from feeling like real people throughout.)

---

## 2. What Felt Real

- **Distinct, consistent voices and grounded village lore:**
  - *Garrick:* `"Born and raised right here in Thornwick, learned the trade from my father Harl. Lately I've been trying to find an apprentice worth teaching so the forge outlives me, but nobody here has the arms or the patience for it."`
  - *Elder Maren:* `"As for my worries, it's the forest road to the south - the old bridge over the brook is rotting, wolves came close two winters ago, and we've neither the timber nor the hands to mend it."`
  - *Elder Maren (Day 4):* `"My husband Aldric passed eleven winters ago, and my daughter Bess married and moved north to Harrowfield, so it's mostly just the village I look after now."`
- **Natural multi-day memory woven into advice:**
  - *Elder Maren (Day 3):* `"A wheelwright with willing hands certainly has a future here, especially with that south bridge needing mending, and you have already shown your kindness by giving me 2 healing herbs two days ago and 3 loaves of bread yesterday as gifts. Tell Nell and your parents that Thornwick is a good place for a hard worker, and remember the carter comes up from Harrowfield at the end of the month if you want to send that letter."`
- **Graceful in-character recovery when corrected:**
  - *Elder Maren (Day 4):* `"Forgive an old woman's muddled head, Rowan. Of course Bess is mine, and your own are Nell, Thomas, and Clara back in Oakhollow - I'm quite alright, just a bit slow to wake this morning."`
- **Garrick's gruff consistency and parting advice:**
  - *Garrick (Day 4):* `"Don't make a promise you don't intend to keep, and don't try to pass off sloppy work as honest. Folks around here remember."`

---

## 3. What Felt Wrong (Worst First)

1. **Identity mix-up (`[wrong]`) — Maren claimed *her* daughter Bess was *mine*:**
   - **Player:** `"I'm sorry to hear about Aldric—eleven winters is a long time to keep a cottage by yourself. At least Bess isn't too far off in Harrowfield, if the carter comes up from there at the end of the month. Does he usually bring ale too, or do folks brew their own here?"`
   - **Elder Maren:** `"I still have no ale left to sell you, I'm afraid. I do remember you offering sympathy for Aldric and speaking of your daughter Bess in Harrowfield, as well as your quiet three-day journey along the east road with twenty coins saved, hoping for a cottage and asking how newcomers settle and what worries me."`
   - **What a real person would have done:** Maren had literally just told me one turn earlier that Bess was *her* daughter. A real person would never attribute their own daughter to a newcomer, nor would they recite a bullet-list summary of everything I told them on Day 1.

2. **Item quantity bug (`[wrong]`) — Offering 1 loaf of bread gave all 3:**
   - **Player:** `"No empty cottage, I see—would there be a plot near the edge of the village where a carpenter could raise a small timber cabin, or do folks usually board at the tavern to the north? Oh, and I have three loaves of bread in my pack if you'd like one."`
   - **Elder Maren:** `"Thank you kindly, I will gladly take that bread when you hand it over. Newcomers usually board at the tavern to the north at first, though we could certainly look at a plot near the edge of the village once you're ready to settle. [Give]"`
   - **Button `/give`:** `Elder Maren> Well now, you are too kind - a fresh loaf is always a welcome sight at my table. (you gave loaf of bread)` — yet `/inv` afterward showed all 3 loaves were gone, and Maren later said `"Earlier today, you gave me three loaves of bread as a gift."`
   - **What a real person would have done:** Taken the single loaf offered, leaving me with two loaves in my pack.

3. **Literal misreading of idioms as item/trade requests (`[slip]`):**
   - **Player:** `"You've got a good memory for Thomas and Nell! Tell me, when you're not swinging a hammer at the forge, what do you do to unwind in Thornwick? Any advice for someone used to a busier river town?"`
   - **Garrick:** `"I don't have or do any unwinding for anyone, and I'm not getting it for you. I don't know river towns, so my only advice is to keep your hands busy."`
   - Similarly, when I offered Garrick bread (`"I've got three loaves of bread in my pack—want to share one while you take a breather?"`), he replied: `"No idea where bread is found around here."`
   - **What a real person would have done:** Treated "unwind" as relaxing after work, and answered yes/no to sharing a loaf of bread rather than treating both as item-lookup queries.

4. **Abrupt quest/trade prompts hijacking normal conversation (`[slip]`):**
   - **Player:** `"He did seem a bit stubborn when I talked to him yesterday. Do you think he'd let me lend a hand at the forge part-time—making wagon fittings or tool handles—while I wait to see about timber for that south bridge? Also, did you manage to restock your ale yet?"`
   - **Elder Maren:** `"I need 2 healing herbs brought to me; 20 coins when you do. Will you? [Accept] [Decline]"`
   - **What a real person would have done:** Answered the questions about Garrick and ale instead of ignoring both to recite a fetch-quest template.

5. **Verbatim memory-log dumps and reflexive "hasn't told me anything about you" (`[slip]`):**
   - **Player:** `"Good morning, Elder Maren! I looked over the south bridge before dark yesterday—the stone abutments are solid, it just needs fresh oak planks and iron spikes. I also got a room at the tavern for the night. Did you get a chance to speak with Garrick?"`
   - **Elder Maren:** `"Garrick hasn't told me anything about you. Good morning, Rowan. How are you finding our little village so far?"`
   - **What a real person would have done:** Reacted to my report on the south bridge (which she had asked me to inspect) and said simply whether she'd seen Garrick, rather than firing a canned "Garrick hasn't told me anything about you" check and ignoring the bridge.

---

## 4. Three Changes That Would Most Improve It

1. **Separate "memory facts" from spoken dialogue:** Instead of letting the villager recite their internal memory summary verbatim (e.g., *"Yesterday, you gave me 2 healing herbs... You told me you grew up around timber and water..."*), instruct the model to only surface remembered facts naturally when relevant to the current topic—and clearly tag who each fact belongs to (player vs. villager) so a villager never confuses their own family with the player's.
2. **Never let quest/trade prompts swallow the player's question:** When a villager triggers `[Accept] [Decline]` or `[Give]`, ensure they still respond to what the player actually just asked (e.g., about Garrick, ale, or the south bridge) before or alongside the offer, rather than replacing the entire reply with a bare quest template.
3. **Fix `/give` quantity matching and item-intent detection:** Match the quantity offered in dialogue (giving 1 loaf when the player offers one, not all 3 in the bag), and tighten the intent classifier so ordinary verbs and offers ("unwind", "want to share one [loaf]?") aren't parsed as "where do I find item X?".

---

## 5. Full Session Transcript

*(Player: **Rowan Thorne**, wheelwright and carpenter from **Oakhollow**; father **Thomas** is a cooper, mother **Clara** sells herbs, sister **Nell** married a ferryman; left Oakhollow because the upriver bridge washed out and river trade dried up.)*

```text
== Garrick (gemini-4-hydrogen). /help for commands.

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

> Good morning! I'm Rowan Thorne. Just arrived in the village and hoping to settle here for good. How's business at the forge?
Garrick> Morning, Rowan - business keeps me busy enough, though I'm always short on ore. You're hoping to settle here, so tell me: can you do anything useful with your hands?  [ok]

> I trained six years as a wheelwright and carpenter back in Oakhollow—mostly wagon axles, spokes, and timber framing. I actually have three chunks of iron ore in my pack if you need them. Is ore the main worry, or is there more going on?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Fair enough, good. 3 iron ore for me, 9 coins (3 each) for you.  [ok]
   (you gave iron ore; you got coins)

> Glad we could help each other out. Back in Oakhollow, the big bridge upriver washed out and wasn't rebuilt, so the river trade dried up and there wasn't enough work for two wheelwrights. How about you—have you lived in this village long? What's been weighing on you lately besides ore?
Garrick> Born and raised right here in Thornwick, learned the trade from my father Harl. Lately I've been trying to find an apprentice worth teaching so the forge outlives me, but nobody here has the arms or the patience for it.  [ok]

> That sounds familiar. My father Thomas was a cooper in Oakhollow—taught me half what I know before he hurt his back two winters ago. My mother Clara still sells herbs there, and my sister Nell married a ferryman. Tell me, if someone like me wants to put down roots in Thornwick for good, what's the best way to go about it?
Garrick> Work hard, keep your head down, and show folks you're useful. If you want to stay for good, go see Elder Maren at her cottage west of the well.  [ok]

> I'll head over to see Elder Maren now, then. What's she like—anything I should know before knocking on her door? And if you ever need woodwork for wagon wheels or tool handles, just say the word.
Garrick> Maren hasn't told me anything about you. I need 3 iron ore brought to me; 15 coins when you do. Will you? Maren fusses too much, but she's fair and wise - and if you want me to tell her something, you'll have to say what.  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Garrick> Suit yourself. Now get on over to Maren's - I've got iron to heat.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> Good day, Elder Maren. I'm Rowan Thorne—just arrived in Thornwick today. Garrick at the forge suggested I come introduce myself, since I'm hoping to settle here for good. How are you keeping, and how are things in the village?
Elder Maren> Good day to you, Rowan, and welcome to Thornwick; I'm well enough, though the morning's brought a small setback with my work. Where have you come from, if you don't mind an old woman asking?  [ok]

> I'm from Oakhollow, about three days' ride east by the river. The big bridge upriver washed out a while back and was never rebuilt, so the river trade dried up and there wasn't enough work left for a wheelwright like me. What's the setback with your work this morning, if you don't mind my asking?
Elder Maren> That's hard luck about the bridge, though a wheelwright is always welcome where carts still roll. As for my setback, I've run out of ale to sell and my herbs are running low, so I'll have to see about restocking before the day's out.  [ok]

> Funny you should mention herbs—my mother Clara sells herbs at the market back in Oakhollow, and she packed me two bundles of healing herbs for the road. You're welcome to them if they'd help! Have you been elder here long, and what would it take for a newcomer like me to earn a place and maybe a cottage in Thornwick?
Elder Maren> I'd gladly take those herbs, thank you kindly - and I've been elder here for forty years now.  [ok]
   [Give]

> /give
   (button: give)
Elder Maren> My thanks to you, Rowan, and to your mother Clara as well - these will do nicely. How did your journey here go, by the way?  [ok]
   (you gave healing herb)

> The journey was quiet enough—three days along the east road, sleeping under my wagon when the rain came down. I saved up twenty coins before leaving, and I'm hoping to find a modest cottage or a spot to build one. What's the usual way for a newcomer to settle here, and what's the biggest worry on your mind as elder these days?
Elder Maren> A newcomer settles here by doing honest work and pulling their weight, and a wheelwright with twenty coins is off to a fair start. As for my worries, it's the forest road to the south - the old bridge over the brook is rotting, wolves came close two winters ago, and we've neither the timber nor the hands to mend it.  [ok]

> A rotting bridge is right in my line of work—I helped my master Bram shore up two river crossings back in Oakhollow before the big one went. My father Thomas was a cooper until he hurt his back two winters ago, and my sister Nell married a ferryman, so I grew up around timber and water. Is there anyone else in Thornwick besides you and Garrick I ought to meet, or any way I can start helping with that south bridge?
Elder Maren> Aside from Garrick, you'll find the folk at the tavern to the north and the farmer's cottage to the north-west, though we're a quiet lot. If you've a mind to look at that south bridge, it's down past the village gate - just don't go falling through the rotting planks.  [ok]

> I'll be careful, I promise. I'd better let you rest for the evening—I'll go have a look at the south bridge first thing tomorrow and check back in with you. Goodnight, Elder Maren.
Elder Maren> Goodnight to you, Rowan, and sleep well.  [ok]

> /inv
   you carry: bread x3, coin x29

--- DAY 2 ---

> /day
   (next day: day 2)

> Good morning, Elder Maren! Slept well under the wagon, though the dew was heavy. Have you spoken with Garrick this morning? I'm about to walk down past the gate to inspect that bridge you mentioned.
Elder Maren> Good morning, Rowan. I haven't seen Garrick yet today, though I'm sure he's already at the forge - will you be needing timber or tools if you're looking at that bridge?  [ok]

> I'll need to see how bad the stringers and planks are first, though I expect I'll need iron spikes from Garrick and some sound timber. Speaking of Garrick, he mentioned yesterday he's worried about finding an apprentice before he gets too old. Has he been looking long? Oh, and did those herbs from my mother come in handy?
Elder Maren> Yesterday, you gave me 2 healing herbs as a gift, and healing herb is 5 coins each - I have 5. You told me you grew up around timber and water, that your mother is Clara, and that you slept well under the wagon, though the dew was heavy. I can let you have 1 healing herb for 5 coins, dear. Shall we?  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> Suit yourself, dear, and thank you again for the herbs - I've put them by for when they're needed. As for Garrick, he's been grumbling about needing a pair of young hands at the forge for a couple of winters now, though he's too proud to ask around.  [ok]

> He did seem a bit stubborn when I talked to him yesterday. Do you think he'd let me lend a hand at the forge part-time—making wagon fittings or tool handles—while I wait to see about timber for that south bridge? Also, did you manage to restock your ale yet?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> That's quite alright, dear. If you show up at the forge ready to work and don't mind Garrick's gruffness, I doubt he'd turn away a good pair of hands.  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick! How's the forge treating you today? I spoke with Elder Maren yesterday and again this morning—she mentioned the south bridge over the brook is rotting, and she thought you might not turn away a spare pair of hands here if I'm handy with tool handles and wagon fittings.
Garrick> Morning, Rowan. My tongs snapped first thing, so it's been a slow start - what kind of work are you looking to do?  [ok]

> Sorry to hear about your tongs. I can turn new ash handles for hammers, fit wagon wheels, or help mend that south bridge once there's timber. Do you remember I told you yesterday my father Thomas was a cooper back in Oakhollow? Did your father Harl ever make barrels or hoops for coopers around here?
Garrick> I never met your father Thomas, I only know what you told me - that you're from Oakhollow and handy with tool handles and wagon fittings. Harl made hoops now and then, but right now my forge is out of iron ore, so bring me 3 iron ore for 15 coins - will you do it?  [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good. Thank you - just get me 3 iron ore, and I'll have your coin ready.  [ok]

> I'll keep an eye out for three chunks of iron ore, though since I'm new to Thornwick, where do folks usually dig or trade for ore around here? Also, did you know Maren's been elder here for forty years? She seemed pretty worried about that rotting south bridge and wolves.
Garrick> It's 15 coins when you've brought 3 iron ore. Maren hasn't told me anything about you.  [slip]

> Fair enough. Say, do you have any family left here in Thornwick, or is it just you at the forge? Back in Oakhollow I've still got my mother Clara and my younger sister Nell—she married a ferryman, so at least she's got family close by. Is there any empty cottage in Thornwick I could rent or fix up if I stay?
Garrick> I don't know of any empty cottage here, so you'd best ask Maren about that.  [slip]

> /time
   (it is now midday)

> Midday already. I've got three loaves of bread in my pack—want to share one while you take a breather? Also, I'm still wondering where folks around here buy or mine iron ore, since I'd like to get those three chunks for you.
Garrick> No idea where bread is found around here. As for iron ore, there's an ore outcrop near the village gate, free for anyone to pick up.  [slip]

> /talk elder
   (you walk over to Elder Maren)

> Hello again, Elder Maren. Garrick mentioned I should ask you if there's an empty cottage in Thornwick I could fix up or rent if I settle here. He also told me there's an iron ore outcrop near the village gate, so I can grab some ore for him while I'm down looking at the south bridge. Did you grow up in Thornwick yourself?
Elder Maren> Garrick hasn't told me anything about you. Good day to you; yes, I was born right here in Thornwick, though I'm afraid we have no empty cottage standing ready at the moment.  [slip]

> No empty cottage, I see—would there be a plot near the edge of the village where a carpenter could raise a small timber cabin, or do folks usually board at the tavern to the north? Oh, and I have three loaves of bread in my pack if you'd like one.
Elder Maren> Thank you kindly, I will gladly take that bread when you hand it over. Newcomers usually board at the tavern to the north at first, though we could certainly look at a plot near the edge of the village once you're ready to settle.  [ok]
   [Give]

> /give
   (button: give)
Elder Maren> Well now, you are too kind - a fresh loaf is always a welcome sight at my table.  [wrong]
   (you gave loaf of bread)

> /inv
   you carry: coin x29

> Enjoy the loaf, Elder Maren. I'm heading down to look over that south bridge and the ore outcrop by the gate before dusk, then I'll see about a room at the tavern. If you cross paths with Garrick tonight, put in a good word for me—I'd really like to work alongside him and earn a plot here.
Elder Maren> Earlier today, you gave me three loaves of bread as a gift. When you look at that old bridge, do you think a good carpenter could still save it?  [slip]

> As long as the stone abutments and main beams aren't rotted through, a good carpenter can definitely save it—just needs sound oak planks and heavy iron spikes. Anyway, I'll let you get on with your afternoon. Please do mention me to Garrick if you see him later!
Elder Maren> That is good to hear - we've needed a pair of hands like yours for a long time. Mind your step down by the brook, and let me know what you find when you're back.  [ok]

--- DAY 3 ---

> /day
   (next day: day 3)

> Good morning, Elder Maren! I looked over the south bridge before dark yesterday—the stone abutments are solid, it just needs fresh oak planks and iron spikes. I also got a room at the tavern for the night. Did you get a chance to speak with Garrick?
Elder Maren> Garrick hasn't told me anything about you. Good morning, Rowan. How are you finding our little village so far?  [slip]

> It's quiet and folks are hardworking, which suits me just fine—reminds me a bit of Oakhollow before the river trade dried up. Speaking of home, I'm thinking of writing a letter to my sister Nell and my parents. Tell me honestly, after three days here, do you think a wheelwright like me has a real future in Thornwick?
Elder Maren> A wheelwright with willing hands certainly has a future here, especially with that south bridge needing mending, and you have already shown your kindness by giving me 2 healing herbs two days ago and 3 loaves of bread yesterday as gifts. Tell Nell and your parents that Thornwick is a good place for a hard worker, and remember the carter comes up from Harrowfield at the end of the month if you want to send that letter.  [ok]

> That's good to know about the carter from Harrowfield—I'll have a letter ready for Nell and my parents. Before I head over to the forge, do you know where the village gets its timber for big repairs like the south bridge? And do you think Garrick would be willing to forge the iron spikes if I help him out?
Elder Maren> We don't have any timber to spare for big repairs right now, and I couldn't rightly say where we'd fetch it from. As for Garrick, he's a fair man beneath that gruff manner of his, so he might well forge the spikes if you lend him a hand, though you'll have to ask him yourself.  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick! Did you manage to mend your tongs yesterday? I checked the south bridge—stone abutments are solid, just needs oak planks and heavy iron spikes. If I help you out here at the forge, would you be willing to forge those spikes once we get timber?
Garrick> Aye, I got the tongs mended before dark. If you pull your weight at the forge and we have the iron, I'll make those spikes.  [ok]

> That's a deal. Say, you and Maren must have known each other for ages—did you two happen to talk last night? And by the way, I've been chatting with both of you for three days now: do you even remember where I came from or why I left?
Garrick> Two days ago you sold me three iron ore for nine coins, and yesterday you agreed to bring me three iron ore. You told me you're from Oakhollow.  [slip]

> Right—the big bridge upriver washed out back home, so river trade dried up and there wasn't enough wheelwright work left. Anyway, I'm ready to earn my keep today. Do you have any small jobs around the forge I can start on right now, or anything you're looking to sell or trade?
Garrick> You already have a job from me - bring me those three iron ore you promised yesterday. Once that's done, we can talk about more work or trading.  [ok]

> Fair enough—first things first. Which way is the village gate from your forge? And while I'm thinking of it, you mentioned your father Harl taught you the trade: how did he treat newcomers who wanted to settle in Thornwick?
Garrick> The gate is south - bring me 3 iron ore from the outcrop there, and I'll pay you 15 coins. As for Harl, he judged newcomers by how hard they worked, same as me.  [ok]

> Makes sense to me. Say, Maren mentioned yesterday that wolves came close to the south road two winters ago—was that bad around the village, or mostly out by the forest?
Garrick> The wolves stayed mostly out by the forest, though it was a hard winter. Bring me 3 iron ore and I'll pay you 15 coins.  [ok]

> I'll head south toward the gate and see what I can find, then get some rest at the tavern. Have a good evening, Garrick.
Garrick> Good evening, then. Don't forget that ore.  [ok]

--- DAY 4 ---

> /day
   (next day: day 4)

> Morning, Garrick! I walked down to the south gate this morning, but the outcrop looked pretty picked over and I didn't have a pickaxe on me. Do you happen to have a spare pickaxe, or does the carter from Harrowfield ever bring ore up?
Garrick> Morning - no spare pickaxe here, and the carter from Harrowfield doesn't bring ore. I don't sell iron ore, I buy it for 3 coins each, and that job for the lot still stands.  [ok]

> Got it. Say, we've been talking for four days now—do you remember my father's name, or my mother's? Also, Maren mentioned she might look at a plot near the edge of the village for me to build a small cabin. Have you two talked about that at all?
Garrick> I don't know. All I remember is what you told me, that your father Thomas is a cooper in Oakhollow and your younger sister Nell married a ferryman.  [slip]

> You've got a good memory for Thomas and Nell! Tell me, when you're not swinging a hammer at the forge, what do you do to unwind in Thornwick? Any advice for someone used to a busier river town?
Garrick> I don't have or do any unwinding for anyone, and I'm not getting it for you. I don't know river towns, so my only advice is to keep your hands busy.  [slip]

> /talk elder
   (you walk over to Elder Maren)

> Good morning, Elder Maren! Still finding my feet here at the tavern. Garrick's still waiting on three chunks of iron ore before we can do much at the forge. Have you given any more thought to that plot near the edge of the village where I might build a small cabin?
Elder Maren> Good morning, Rowan. You can find an ore outcrop near the village gate to the south if you're looking to help Garrick, and as for a cabin, we'll find you a dry bit of ground near the edge once you've got your feet under you.  [ok]

> That sounds fair to me. Say, you've been elder here for forty years—did you ever have family of your own in Thornwick, or was it the whole village you looked after? Also, did you ever get your ale restocked?
Elder Maren> My husband Aldric passed eleven winters ago, and my daughter Bess married and moved north to Harrowfield, so it's mostly just the village I look after now. As for the ale, I'm afraid I'm still completely out.  [ok]

> I'm sorry to hear about Aldric—eleven winters is a long time to keep a cottage by yourself. At least Bess isn't too far off in Harrowfield, if the carter comes up from there at the end of the month. Does he usually bring ale too, or do folks brew their own here?
Elder Maren> I still have no ale left to sell you, I'm afraid. I do remember you offering sympathy for Aldric and speaking of your daughter Bess in Harrowfield, as well as your quiet three-day journey along the east road with twenty coins saved, hoping for a cottage and asking how newcomers settle and what worries me.  [wrong]

> Wait a moment, Elder Maren—Bess is your daughter, not mine! My younger sister is Nell, back in Oakhollow with my parents Thomas and Clara. Are you feeling alright today?
Elder Maren> Forgive an old woman's muddled head, Rowan. Of course Bess is mine, and your own are Nell, Thomas, and Clara back in Oakhollow - I'm quite alright, just a bit slow to wake this morning.  [ok]

> No harm done at all—mornings are like that. Since I'm handy with carpentry, do you have a sticking door or a loose shutter around your cottage I could fix up for you today while I'm in town?
Elder Maren> That is very kind of you, though my doors and shutters are holding fast for now. However, I am short on healing herbs - would you bring me 2 healing herbs for 20 coins?  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> That's quite alright, Rowan. I'm sure you've plenty to keep you busy today without me adding to your list.  [ok]

> I'm going to walk back over to Garrick's forge and see if we can't work out a plan for some wagon repairs or that south bridge. Thank you for making me feel welcome in Thornwick, Elder Maren—I'll check in on you tomorrow.
Elder Maren> You're very welcome here, Rowan. Go on and see what you can sort out at the forge, and I'll look forward to our chat tomorrow.  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> Back again, Garrick. Elder Maren says she'll help me find a dry plot near the edge of the village for a cabin once I've got my feet under me. While we're waiting on ore and timber, are there any broken wagon wheels or farm carts in Thornwick that need a wheelwright's hand?
Garrick> I remember you're handy with tool handles and wagon fittings, so I'm sure there's work for you around here. But you still owe me three iron ore before we talk about any more jobs.  [ok]

> You're a stubborn one, Garrick, I'll give you that. Maren mentioned there's a farmer's cottage to the north-west—do you know the farmer? Maybe he's got an old pickaxe I could borrow to clear that outcrop by the south gate.
Garrick> Stubborn keeps the iron straight. I don't know if the farmer's got a spare pickaxe, so you'll have to walk north-west and ask him yourself.  [ok]

> I'll do that. You know, when I write that letter to my sister Nell and my parents Thomas and Clara back in Oakhollow, I'll tell them Thornwick's blacksmith is a tough nut to crack—but fair. Have you ever travelled down to Harrowfield or Oakhollow yourself?
Garrick> I've been to Harrowfield to see my mother Ilse, though I've never made it as far as Oakhollow. Tell your family I'm fair enough to pay 15 coins when you bring me 3 iron ore.  [ok]

> Your mother Ilse lives in Harrowfield too? Funny coincidence—Maren told me her daughter Bess married and moved to Harrowfield as well. Do they know each other, or does the carter bring you news from Ilse at the end of the month?
Garrick> It's 15 coins when you've brought 3 iron ore. I didn't know Maren's girl was out in Harrowfield, though I've no idea if she and my mother cross paths.  [ok]

> One last question before I head up to the farmer's cottage: if I really do settle in Thornwick for good, what's the one mistake a newcomer should be sure not to make?
Garrick> Don't make a promise you don't intend to keep, and don't try to pass off sloppy work as honest. Folks around here remember.  [ok]

> Words to live by. I'll keep my word on that ore as soon as I track down a pickaxe, and I'll see you around the village, Garrick.
Garrick> Good. Bring me 3 iron ore and I'll pay you 15 coins when it's all here.  [ok]

> /quit (play.py stop)
(game over)
```


(model: gemini-4-hydrogen; player: gemini)
