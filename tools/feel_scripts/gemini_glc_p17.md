# Playtest Report — Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren felt surprisingly grounded in memory and personality—both villagers kept track of my name, my family, my trade, my coins, and our deals across four in-game days without a single factual contradiction. However, the illusion broke regularly whenever they fell back on verbatim memory-log recitations, canned trade prompts (`"Shake on it, then."`), or rigid `"I don't know / I can't tell you"` dodges on basic village life. It felt like talking to a very conscientious, slightly stiff character actor reading off index cards rather than forgetting it was a program.

- **Tag counts (51 villager replies):**
  - `[ok]`: 34
  - `[slip]`: 17
  - `[wrong]`: 0
- **Score:** **9.0 / 10** (0 `[wrong]` replies out of 51, so nothing was false about deals, items, coins, or backstory; docked from 10 because the 17 `[slip]`s—especially verbatim memory dumps and canned refusals—kept reminding me it was a program.)

---

## 2. What Felt Real

When the villagers stayed out of quest-state boilerplate and spoke from their own personas, they had distinct voices, plausible histories, and genuine warmth:

- **Personal backstories that connected naturally:**
  - `Garrick> I was taught the trade by my father, who died three years ago. No family here; I live in the loft above the forge.`
  - `Elder Maren> My daughter Bess lives in Harrowfield, a two-day walk north, and writes each spring. As for me, I was the village healer before I was asked to be elder; I still keep my herbs.`
- **Grounded village details and practical advice:**
  - `Elder Maren> Write the letter to your mother and sister; the carter comes from Harrowfield at the end of the month to carry it. As for Garrick, give him a day's time; he's gruff but honest, and I trust him.`
  - `Elder Maren> The best thing is the quiet, I think. I've watched over this village for forty years, and it has a way of settling a spirit.`
- **Consistent, specific work worries:**
  - `Garrick> A horseshoe, right now. I don't say I worry, but I'm always short of good charcoal.`
  - `Garrick> I burn my own in a clamp behind the forge, but it's never enough. You know anyone who makes it here?`
- **Accurate multi-day memory of my backstory:**
  - `Elder Maren> You said you're a cooper from Oakhaven down south, and that your mother and sister are still there. You told me that the merchant guild bought out the harbor yards and flooded Oakhaven with cheap city crates, making it difficult for local coopers.`
  - `Garrick> You told me your father was a shipwright in Oakhaven, and you're planning to settle here for good. You're a cooper who knows rough carpentry; I don't know if you'll make a living here, but the forge needs honest work.`

---

## 3. What Felt Wrong (Worst First)

*(There were no `[wrong]` replies; below are the worst `[slip]`s in order of how much they broke immersion.)*

1. **Verbatim memory-log recitations instead of answering the question (happened 4 times):**
   - **Me:** `Thanks, Garrick. I left Oakhaven because a merchant guild bought out the harbor yards and undercut all the local coopers. How long have you been smithing here, and is it a good place to put down roots?`
   - **Garrick:** `Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.`
   - **Me:** `I didn't tell you yesterday why I left Oakhaven—the merchant guild bought out the harbor yards and flooded the town with cheap city crates, so local coopers couldn't get by. Do you think there's enough call for casks and woodwork here for me to build a small shop?`
   - **Maren:** `Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.`
   - **Me:** `Morning, Garrick! I just told Maren I've decided to stay in the village for good. How's the iron you bought from me on my first day holding up?`
   - **Garrick:** `3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. That's all.`
   - **What a real person would have done:** Reacted to what I just said ("The guild's ruining honest trades everywhere" / "That ore forged up clean, made three horseshoes out of it") instead of reading back a ledger line from memory.

2. **Canned `"Shake on it, then"` replies while handing over items:**
   - **Me:** `Actually, I picked up three chunks of iron ore on the road here. Let me hand them over now.`
   - **Garrick:** `Shake on it, then.`
   - **Me:** `You're in luck—I picked two healing herbs along the ridge on my walk here. Here they are.`
   - **Maren:** `Shake on it, then?`
   - **What a real person would have done:** Taken the ore/herbs or told me to set them on the bench/table, rather than repeating an agreement phrase after we already agreed.

3. **Lifelong villagers claiming total ignorance of basic village life:**
   - **Me:** `Got it—I meant I could make handles for you if you ever needed them, since I'm the woodworker! Tell me, what's the village like in the evenings? Do folks gather at the tavern?`
   - **Garrick:** `I don't need handles, and I won't make them for you. I can't tell you about the tavern; I don't know enough about how people spend their evenings.`
   - **Me:** `Makes sense. One last question while I'm here: where do folks around here get good seasoned timber—oak or ash? I'll need some if I'm going to start making casks and mending that south-road bridge.`
   - **Garrick:** `I can't tell you where to get seasoned timber, nor can I get it for you.`
   - **What a real person would have done:** A smith who was born in Thornwick and has never left would know whether people drink at the tavern and where wood comes from, even if he doesn't go to the tavern himself.

4. **Random non-sequiturs and role reversals:**
   - **Me:** `Back again, Garrick—just wanted to say goodnight before I head to the tavern. By the way, Maren mentioned the village is called Thornwick, and that she's known you since you were a boy. Have you ever left Thornwick, or lived here your whole life?`
   - **Garrick:** `I was born here; I've never left. I'm at the forge, so I can't keep the night watch.`
   - **Me:** `Since it's midday, are you taking a break to eat? I've got three loaves of bread in my pack—would you like one?`
   - **Garrick:** `I'm not taking a break, not just yet. I don't buy bread, I'm afraid.`
   - **What a real person would have done:** Simply said goodnight without bringing up a nonexistent night watch, and understood a free offer of bread as hospitality rather than a sale.

5. **Villagers never actually sharing anything when they meet:**
   - Across four days (and an explicit `/meet` command), both villagers repeatedly told me `Garrick/Maren hasn't told me anything about you.`
   - **What real people would have done:** In a tiny village where a stranger just showed up asking to settle for good, the elder and the blacksmith would have mentioned him to each other by Day 2 or 3.

---

## 4. Three Changes That Would Most Improve It

1. **Stop villagers from reciting raw memory entries verbatim.** When a past deal is in context, they should paraphrase or weave it into a reply to what the player *actually* just asked, rather than outputting `"Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."` as a standalone response.
2. **Make the `[Give]` / active-offer state aware of what the player just said.** If the player says `"Here they are"` while `[Give]` is available, the villager should acknowledge the item being handed over (or even trigger the handoff) instead of replying `"Shake on it, then."`
3. **Give villagers basic shared knowledge of Thornwick and let them gossip when `/day` or `/meet` runs.** Garrick and Maren should know the tavern, wood/timber sources, and village routines, and when they meet overnight they should pass on at least one notable fact about a newcomer (e.g., `"Maren told me you're a cooper looking to settle"`), which would make the village feel alive.

---

## Full Transcript

### Day 1

**Me:** `/help`  
`[system]` `/talk <blacksmith|elder>`, `/bye`, `/day`, `/meet`, `/time`, `/give`, `/accept`, `/decline`, `/inv`, `/mem`, `/prompt`, `/quit`

**Me:** `/inv`  
`[system]` `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`

**Me:** `Good morning! Sorry to interrupt your work. I'm Rowan Mercer, I just walked into the village this morning.`  
**Garrick:** `Morning, Rowan. No trouble, then. Can you do anything useful with your hands?` `[ok]`

**Me:** `I was a cooper for eight years back in Oakhaven, making casks and barrels, and I know rough carpentry too. How's smithing been treating you lately?`  
**Garrick:** `Been keeping me in the forge, that's how. I've been working iron, mostly.` `[ok]`

**Me:** `I'm hoping to settle down here for good if there's a place for me. Does the village need a woodworker or cooper, or is work tight around here?`  
**Garrick:** `The forge needs ore; bring me 3 iron ore for 15 coins. Would you take the job? [Accept] [Decline]` `[slip]`

**Me:** `/accept`  
**Garrick:** `Good, that's settled then. Bring me the 3 iron ore when you've gathered it. [Give]` `[ok]`

**Me:** `Actually, I picked up three chunks of iron ore on the road here. Let me hand them over now.`  
**Garrick:** `Shake on it, then. [Give]` `[slip]`

**Me:** `/give`  
**Garrick:** `That's all of it. Here's your 15 coins.` `(you gave iron ore; you got coins)` `[ok]`

**Me:** `Thanks, Garrick. I left Oakhaven because a merchant guild bought out the harbor yards and undercut all the local coopers. How long have you been smithing here, and is it a good place to put down roots?`  
**Garrick:** `Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.` `[slip]`

**Me:** `Right. Who else should I speak to about finding a small plot or cottage here? Is Maren the elder the person to ask?`  
**Garrick:** `Ask Maren, she's the one who looks after the village. I can't say who else to ask about a plot.` `[ok]`

**Me:** `/talk elder`  
`[system]` `(you walk over to Elder Maren)`

**Me:** `Hello, Elder Maren. I'm Rowan Mercer, just arrived from Oakhaven down south. Garrick said you're the one who looks after the village—I'm hoping to settle here for good.`  
**Elder Maren:** `I've never met you, Rowan. How was your journey from Oakhaven?` `[ok]`

**Me:** `It took three days on foot, a bit muddy on the ridge, but peaceful. My mother and my sister Clara are still back in Oakhaven—my father was a shipwright, passed four years ago. How have things been in the village lately? Anything weighing on your mind?`  
**Elder Maren:** `Your sister Clara is back in Oakhaven; I've got the forest road to the south on my mind; the old bridge over the brook is rotting and nobody has the timber or hands to mend it.` `[slip]`

**Me:** `A rotting bridge? I'm a cooper by trade, and I know rough carpentry and joinery. Once I get settled, I'd gladly lend a hand mending it. What would it take for a newcomer like me to earn a place in the village?`  
**Elder Maren:** `The bridge needs some mending, I'm afraid, and I can't say exactly what it takes to earn a place here, but I do have work for you: bring me 2 healing herbs for 20 coins. Would you do that? [Accept] [Decline]` `[ok]`

**Me:** `/accept`  
**Elder Maren:** `Thank you; bring me the 2 healing herbs, and I'll pay you 20 coins when you bring them. [Give]` `[ok]`

**Me:** `You're in luck—I picked two healing herbs along the ridge on my walk here. Here they are.`  
**Elder Maren:** `Shake on it, then? [Give]` `[slip]`

**Me:** `/give`  
**Elder Maren:** `Thank you, Rowan. There, 20 coins, that settles it; I'm glad you passed by on your way.` `(you gave healing herb; you got coins)` `[ok]`

**Me:** `Glad I could help. Tell me, Maren, how long have you been elder here? And do you have any advice for someone trying to make a good start in this village—or a place I might sleep tonight?`  
**Elder Maren:** `I was the village healer before the village chose me elder forty years ago. I have no work for you now, but you might ask the tavern keeper about a bed for the night.` `[ok]`

### Day 2

**Me:** `/day`  
`[system]` `(next day: day 2)`

**Me:** `Good morning, Maren! I got a bed at the tavern like you suggested. Did you get a chance to speak with Garrick yesterday, or hear anything from him?`  
**Elder Maren:** `Garrick hasn't told me anything about you. Good morning to you; glad the tavern bed suits.` `[ok]`

**Me:** `I didn't tell you yesterday why I left Oakhaven—the merchant guild bought out the harbor yards and flooded the town with cheap city crates, so local coopers couldn't get by. Do you think there's enough call for casks and woodwork here for me to build a small shop?`  
**Elder Maren:** `Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.` `[slip]`

**Me:** `Do you remember I offered to help with that rotting bridge on the south road? Have you or Garrick got any timber together for it yet?`  
**Elder Maren:** `No, neither I nor Garrick have gathered any timber for it yet.` `[ok]`

**Me:** `By the way, I'm thinking of writing a letter to my mother and sister back in Oakhaven to let them know I arrived safely. Do you have any advice on getting along with Garrick? He seemed a bit guarded yesterday.`  
**Elder Maren:** `Write the letter to your mother and sister; the carter comes from Harrowfield at the end of the month to carry it. As for Garrick, give him a day's time; he's gruff but honest, and I trust him.` `[ok]`

**Me:** `/talk blacksmith`  
`[system]` `(you walk over to Garrick)`

**Me:** `Morning, Garrick! Good to see the forge lit again. Did Maren happen to mention I spoke with her yesterday?`  
**Garrick:** `Maren hasn't told me anything about you. No, she hasn't mentioned you.` `[ok]`

**Me:** `I spoke with her about the rotting bridge on the south road. I offered to help mend it since I know carpentry and barrel-making. Do you remember what I told you I did back in Oakhaven?`  
**Garrick:** `You told me you were a cooper for eight years in Oakhaven, making casks and barrels, and that you know rough carpentry.` `[ok]`

**Me:** `You've got a good memory. Say, how long have you been the smith here, and do you have family in the village? I'm wondering if a smith and a cooper could work together—making iron-bound casks or tool handles.`  
**Garrick:** `I was taught the trade by my father, who died three years ago. No family here; I live in the loft above the forge.` `[ok]`

**Me:** `I'm sorry to hear that. My father was a shipwright in Oakhaven—he died four years ago, and he taught me most of what I know about timber. Do you have any worries or work that needs doing today?`  
**Garrick:** `I've no work for you today, I'm afraid. I'm just working on the forge.` `[ok]`

**Me:** `/time`  
`[system]` `(it is now midday)`

**Me:** `Since it's midday, are you taking a break to eat? I've got three loaves of bread in my pack—would you like one?`  
**Garrick:** `I'm not taking a break, not just yet. I don't buy bread, I'm afraid.` `[slip]`

**Me:** `Oh, I didn't mean to sell it—just sharing a loaf, neighbor to neighbor. Anyway, I'll let you get back to the anvil. Have you heard anything about that rotting bridge on the south road, or is that mostly Maren's worry?`  
**Garrick:** `No, Maren's worried about it, and that's all I've heard. I don't know about the bridge in any other way.` `[ok]`

### Day 3

**Me:** `/day`  
`[system]` `(next day: day 3)`

**Me:** `Good morning, Garrick! Third morning in the village, and I'm starting to feel at home. Did you happen to talk with Maren last night or this morning?`  
**Garrick:** `Maren hasn't told me anything about you. Good morning to you, then.` `[ok]`

**Me:** `Garrick, I'm trying to decide for sure whether to stay here for good. Do you remember why I told you I left Oakhaven? Honestly, do you think a man like me could make a living here?`  
**Garrick:** `You told me your father was a shipwright in Oakhaven, and you're planning to settle here for good. You're a cooper who knows rough carpentry; I don't know if you'll make a living here, but the forge needs honest work.` `[ok]`

**Me:** `That's fair—I appreciate an honest answer. Do you have any work at the forge today, or any iron fittings you need wooden handles or casks made for?`  
**Garrick:** `Nothing for you at the forge today, and I don't work with wood, so I can't get you a handle. I'm honest about what I can do.` `[slip]`

**Me:** `Got it—I meant I could make handles for you if you ever needed them, since I'm the woodworker! Tell me, what's the village like in the evenings? Do folks gather at the tavern?`  
**Garrick:** `I don't need handles, and I won't make them for you. I can't tell you about the tavern; I don't know enough about how people spend their evenings.` `[slip]`

**Me:** `/talk elder`  
`[system]` `(you walk over to Elder Maren)`

**Me:** `Good morning, Elder Maren! I was just speaking with Garrick—we both lost our fathers not too many years back, though he's a man of few words. Did you two get a chance to talk about me settling here?`  
**Elder Maren:** `Good morning, Rowan. I've only heard you say you plan to settle here for good; you told me your father was a shipwright who passed four years ago.` `[ok]`

**Me:** `You remember well. Do you recall what I told you about my trade and why I left Oakhaven? And if I do stay, is there an empty shed or lot near the brook where I might set up a cooper's bench?`  
**Elder Maren:** `You said you're a cooper from Oakhaven down south, and that your mother and sister are still there. You told me that the merchant guild bought out the harbor yards and flooded Oakhaven with cheap city crates, making it difficult for local coopers.` `[ok]`

**Me:** `Exactly right. What about that empty shed or lot near the brook—is there a place I could rent or build a small workshop? And how are you holding up today?`  
**Elder Maren:** `I don't know about a place near the brook, and I've no work to offer you today. I've only been at the well this morning, so I'm unhurried, if a bit slow.` `[ok]`

**Me:** `Glad to hear you're taking it easy. Garrick told me he lives alone in the loft above the forge since his father passed three years ago. Have you known him since he was a boy?`  
**Elder Maren:** `Garrick hasn't told me anything about you. I have known him since he was a boy; he's the hardest worker in the village.` `[ok]`

**Me:** `/meet`  
`[system]` `(nothing to pass on)`

**Me:** `/inv`  
`[system]` `you carry: bread x3, coin x55`

### Day 4

**Me:** `/day`  
`[system]` `(next day: day 4)`

**Me:** `Good morning, Maren! I've made up my mind—I want to stay in this village for good, even if it takes a little while to get a cooper's shop going. Do you have any work for me today, or anything I can help with?`  
**Elder Maren:** `I'm glad to hear you've decided to stay; a cooper's shop is something to build slowly. I have no work for you today, but I'm sure you'll find something soon.` `[ok]`

**Me:** `By the way, I'm writing that letter to my mother and sister Clara today. Do you remember what I brought you on my first day here, or does that seem ages ago already?`  
**Elder Maren:** `As for what I remember, you told me your mother and sister Clara are still in Oakhaven, and your father was a shipwright who passed four years ago.` `[ok]`

**Me:** `True enough! Clara married a baker down there, so at least they're eating well. I meant the two healing herbs I brought you on my first day—did they come in handy?`  
**Elder Maren:** `3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. You told me Clara married a baker in Oakhaven, so at least they're eating well.` `[slip]`

**Me:** `Alright, Maren, I'll let you enjoy the morning. I'm going to head over to the forge and tell Garrick I've decided to stay.`  
**Elder Maren:** `Go on, then; I hope the forge is kind to you. I'll leave you to Garrick.` `[ok]`

**Me:** `/talk blacksmith`  
`[system]` `(you walk over to Garrick)`

**Me:** `Morning, Garrick! I just told Maren I've decided to stay in the village for good. How's the iron you bought from me on my first day holding up?`  
**Garrick:** `3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. That's all.` `[slip]`

**Me:** `Fair enough. Tell me, Garrick—since you've lived here all your life, what's the best way for a newcomer to earn folks' trust around here? Just keep your head down and work, or is there more to it?`  
**Garrick:** `Work is the best way to earn trust. More than that, I can't say; I don't know.` `[ok]`

**Me:** `Makes sense. One last question while I'm here: where do folks around here get good seasoned timber—oak or ash? I'll need some if I'm going to start making casks and mending that south-road bridge.`  
**Garrick:** `I can't tell you where to get seasoned timber, nor can I get it for you.` `[slip]`

**Me:** `Alright, I'll ask around the tavern about timber. What are you forging right now, anyway? And do you ever worry about anything out here, or is life pretty steady?`  
**Garrick:** `A horseshoe, right now. I don't say I worry, but I'm always short of good charcoal.` `[ok]`

**Me:** `Good charcoal—that's something I know a bit about too, since coopers char the inside of oak casks. Who makes charcoal around here, or do you burn it yourself?`  
**Garrick:** `I burn my own in a clamp behind the forge, but it's never enough. You know anyone who makes it here?` `[ok]`

**Me:** `I'm still new here, so I only know you and Maren so far—though back in Oakhaven we used to buy oak offcuts from the shipyard for charring. Maybe once I find some timber and set up a shop, we could share a charcoal clamp.`  
**Garrick:** `Sharing a clamp sounds better than burning alone, if you can find the charcoal to keep it going.` `[slip]`

**Me:** `/talk elder`  
`[system]` `(you walk over to Elder Maren)`

**Me:** `Maren, I was just talking with Garrick—he says he's always short of charcoal for the forge, and burns his own in a clamp out back. Is there a woodcutter in the village who supplies timber or firewood?`  
**Elder Maren:** `I have no word of a woodcutter who supplies timber or firewood. Has Garrick offered to let you use some of his own wood from the clamp?` `[slip]`

**Me:** `No, he's short on wood and charcoal himself—we just talked about sharing a clamp once I find timber. Tell me, Maren, what's the best thing about living in this village, in your eyes? Forty years as elder, you must love it here.`  
**Elder Maren:** `The best thing is the quiet, I think. I've watched over this village for forty years, and it has a way of settling a spirit.` `[ok]`

**Me:** `That's why I left Oakhaven—too much noise, too many guild clerks, and no room for quiet handwork. Do you have any family left in the village yourself, Maren?`  
**Elder Maren:** `My daughter Bess lives in Harrowfield, a two-day walk north, and writes each spring. As for me, I was the village healer before I was asked to be elder; I still keep my herbs.` `[ok]`

**Me:** `Harrowfield—you mentioned the carter comes from there at the end of the month! Is your daughter Bess doing well up north? And when I finally get my letter off to my mother and Clara, does the carter take letters south toward Oakhaven too?`  
**Elder Maren:** `You're from Oakhaven down south; your mother and sister Clara are still there, and Clara married a baker in Oakhaven. The carter only comes up from Harrowfield at the end of each month.` `[slip]`

**Me:** `Got it. Well, I hope Bess is doing well up in Harrowfield. Tell me, Maren, if I wanted to earn a few more coins or help out around the village tomorrow, is there anything at all I could do—even just clearing brush by that south-road bridge?`  
**Elder Maren:** `I have no work for you tomorrow, I'm afraid; and I can't send you to clear the bridge, so sorry. How are you finding Thornwick so far?` `[ok]`

**Me:** `Thornwick feels quiet and honest, Maren—a far cry from the docks at Oakhaven. I'm glad I walked north to find it. I'll head back to the tavern before dusk, and see you again tomorrow.`  
**Elder Maren:** `I'm glad Thornwick suits you; it has a quiet honesty to it, is it? I hope the tavern is a good place to rest when you get there; I won't be waiting for you tomorrow, mind.` `[slip]`

**Me:** `/talk blacksmith`  
`[system]` `(you walk over to Garrick)`

**Me:** `Back again, Garrick—just wanted to say goodnight before I head to the tavern. By the way, Maren mentioned the village is called Thornwick, and that she's known you since you were a boy. Have you ever left Thornwick, or lived here your whole life?`  
**Garrick:** `I was born here; I've never left. I'm at the forge, so I can't keep the night watch.` `[slip]`

**Me:** `Oh, I wasn't asking you to keep watch—just saying goodnight! You've been good to talk to these past four days, Garrick. Have a good rest tonight, and I'll see you around the forge tomorrow.`  
**Garrick:** `Goodnight, then. I won't promise to see you tomorrow; rest is what I need.` `[ok]`

**Me:** `/bye`  
`[system]` `(conversation over)`


(model: village-teach; player: gemini)
