# Village Prototype Playtest Report

**Player Persona:** Rowan Vale, a wheelwright and woodworker from Millford (parents Thomas the cooper and Clara the seamstress; younger sister Maeve) hoping to settle in Thornwick for good after a flood wrecked Millford's lower workshops and his master retired.
**Duration:** 4 in-game days (50 spoken lines + 6 button interactions = 56 villager replies).

---

## 1. Verdict, Tag Counts, and Score

Talking with the villagers feels **mostly grounded in facts and memory, but noticeably robotic in phrasing and conversational flow**: they remember names, family details, gifts, and trades across days, yet nearly half of their replies dodge questions, parrot system records verbatim, or obsessively deflect into "I have no work for you right now." When they aren't slipping into ledger-speak or defensive job refusals, though, they have genuinely warm, characterful moments—especially Elder Maren talking about her late husband and daughter, and Garrick talking about his father's forge.

**Tag Counts (56 total villager replies):**
- `[ok]`: **30**
- `[slip]`: **24**
- `[wrong]`: **2**

**Score: 8.5 / 10**
*(By the scale's wrong-reply count, 2 wrong replies in 56 total replies is 1 in 28—falling between 8 ["once in 20 replies or less"] and 9 ["once in 30 replies or less"]. One of the two errors was a clear identity contradiction rather than tiny, and the 24 slips kept the conversation from feeling like "real people throughout," making 8.5 the fairest fit.)*

---

## 2. What Felt Real

- **Garrick sharing his personal history and grief naturally (Day 1, Line 2):**
  > **Garrick>** No, I've only been running it for three years, since my old man Harl passed. You've got the hands for work, have you?
- **Garrick sizing up Thornwick's local economy and giving gruff encouragement (Day 2, Line 24 & Day 4, Line 44):**
  > **Garrick>** We had a cooper, and a wheelwright back in the day, though most folk here mend their own barrels and carts now.
  > **Garrick>** Need to work your way into it, no magic footings here. Keep that wood and iron steady, and you'll earn your keep before you know it.
- **Maren remembering specific personal details across multiple days (Day 3, Line 31):**
  > **Elder Maren>** I'm doing fine today, thank you for asking. Your father Thomas is a cooper and your mother Clara is a seamstress in Millford, and you came here looking for a quiet place to work timber and wheels after a flood wrecked the lower workshops and the master retired.
- **Maren opening up about her late husband and her daughter (Day 2, Line 16 & Day 3, Line 34):**
  > **Elder Maren>** We've had many newcomers over the years, though Thornwick does have its old families, and as for my own, I was born here, and my husband Aldric, a carpenter, passed away eleven winters ago.
  > **Elder Maren>** I've been tending to my herbs and keeping up with village matters, though my only daughter Bess is two days' walk north in Harrowfield, and I'm glad to hear you're finding your feet here.
- **Maren's parting perspective on village life (Day 4, Line 49):**
  > **Elder Maren>** As for fitting in, I've watched over this village for forty years and found the folk here to be good, though we move a bit slower than the market town. I'm glad you're set on staying, and I trust you'll find your place.

---

## 3. What Felt Wrong (Worst First)

1. **Maren's gender contradiction (Day 1, Line 9):**
   - **Player:** `"The road to the south? I just came up from Millford that way—what's been troubling you about it? And how long have you been looking after Thornwick as elder?"`
   - **Elder Maren>** `I've been here since I was a boy, and I've watched over Thornwick for forty years now. The road to the south is troubling because the old bridge over the brook is rotting, and it's been a dangerous enough time with wolves coming close two winters ago.`
   - **What a real person would have done:** Garrick had just referred to Maren as "she" twice (`"she'll know"`, `"She's fair and wise"`), and Maren later refers to `"my husband Aldric"`. A real person wouldn't suddenly say `"since I was a boy"` about themselves.

2. **Garrick directly contradicting his own earlier refusal (Day 4, Line 46):**
   - **Player:** `"Wait—didn't you say you didn't have work for a woodworker right now? If you actually have a day's work I can help with at the forge, I'd gladly take it! What do you need done?"`
   - **Garrick>** `I didn't say I had no work for a woodworker, just that I don't need one right now. For the forge, I'm just heading out to the gate outcrop to dig ore.`
   - **What a real person would have done:** On Day 2 (Line 21), Garrick explicitly said `"I've no work for a wheelwright or woodworker at the forge right now."` A real person would either stand by what they said ("I told you I don't have woodwork for you—I meant if you've got ironwork or ore to trade") rather than falsely denying their own words.

3. **Robotic database-ledger recall of past deals and gifts (Day 2, Lines 15 & 19; Day 4, Line 38):**
   - **Player (Line 38):** `"Not yet, I'm afraid. Since I'm planning to stay here through the seasons for good, what should a newcomer know about Thornwick's winters or harvests? And by the way, how was that loaf of bread I gave you a couple days ago?"`
   - **Elder Maren>** `2 days ago, you gave me 1 loaf of bread as a gift.`
   - **What a real person would have done:** Both villagers recited identical template lines (`"Yesterday, you brought me [X] for my job, and I paid you [Y] coins"` / `"2 days ago, you gave me 1 loaf of bread as a gift"`). A real person would say `"That bread was lovely, thank you again"` and actually answer the question about winters and harvests.

4. **Non-sequitur quest pivot and bizarre deflection (Day 1, Line 10; Day 4, Line 39):**
   - **Player (Line 10):** `"A rotting bridge is no small matter—I crossed that brook coming up, and timber work is right in my line. Do you have anyone looking after repairs like that, or is that one of the things keeping you up at night?"`
   - **Elder Maren>** `I don't have anyone looking after it, and it keeps me up at night, which is why I was hoping you might help: bring me 2 healing herbs for 20 coins when you've got a moment.`
   - **What a real person would have done:** Healing herbs have nothing to do with repairing a rotting wooden bridge. A real person would either ask for help with timber/inspection, or clearly change the subject ("On a different note, I'm running low on healing herbs...").

5. **Over-eager "no work for you" reflexes and repetitive stock phrases (Day 2, Line 22; Day 3, Line 33):**
   - **Player (Line 22):** `"Oh, I'm not asking for a job right now—just trying to get a feel for the place. What do you do when you're not at the forge, Garrick? Do you ever head over to the tavern in the evenings?"`
   - **Garrick>** `Nothing much, I've got no work for you right now. I don't head to the tavern in the evenings.`
   - **What a real person would have done:** Once the player explicitly says they aren't asking for a job, a real person drops the topic instead of repeating the refusal again.

---

## 4. Three Changes That Would Most Improve It

1. **Paraphrase memory records into natural speech instead of injecting raw templates:**
   Right now, memories of trades, gifts, and villager-to-villager messages come out word-for-word (`"Yesterday, you brought me 3 iron ore for my job..."`, `"2 days ago, you gave me 1 loaf of bread as a gift."`, or Garrick repeating Maren's relay verbatim including `"and ask if I am still short on ore"`). Summarizing or instructing the model to weave those facts naturally into conversation—and answer embedded questions—would immediately make replies feel twice as human.
2. **Ensure all questions in a player's turn are actually addressed (and curb repetitive refusal/stock lines):**
   Villagers frequently ignore the second half of a message, repeat the exact same opening sentence from the previous turn (`"I've no word from Garrick today, and I don't know about building a hut..."`), or inject `"I have no work for you right now"` even when the player is asking about hobbies or family. Toning down the "no work / no ore to sell" guardrails so they only trigger when the player actually asks for work or items would stop the villagers from sounding defensive and scripted.
3. **Lock down core character identity facts and tie quest offers to the actual conversation topic:**
   A simple character sheet check (e.g., Maren is an older woman, widow of Aldric; Garrick already said he has no woodwork) would prevent jarring contradictions like Maren saying `"since I was a boy"`. Likewise, quest offers shouldn't be bolted onto an unrelated topic like a rotting bridge (`"which is why I was hoping you might help: bring me 2 healing herbs"`).

---

## Full Session Transcript

### Day 1 — Garrick (Blacksmith)

- **Player (Line 1):** Good morning! I'm Rowan Vale—just arrived in the village. Hope I'm not interrupting your work. What are you hammering out today?
  - **Garrick>** Rowan. What are you looking to do while you're here? `[slip]`

- **Player (Line 2):** Actually, I'm hoping to settle here for good. Back in Millford I spent six years as a wheelwright and woodworker, fixing carts and shaping spokes. Have you been running this forge long?
  - **Garrick>** No, I've only been running it for three years, since my old man Harl passed. You've got the hands for work, have you? `[ok]`

- **Player (Line 3):** I'm sorry to hear about your father. Yes, I'm no stranger to hard work—my father Thomas was a cooper, so I grew up around shavings and iron hoops. What keeps your forge busiest here, and is there enough work to go around?
  - **Garrick>** Work's kept steady enough, though I'm short of ore myself. Bring me 3 iron ore for 15 coins if you're looking for something to do right now. [Accept] [Decline] `[ok]`

- **Player (/accept):** *(button: accept)*
  - **Garrick>** Good, bring me those 3 iron ore when you get a chance. Anything else you need today? [Give] `[ok]`

- **Player (/give):** *(button: give)*
  - **Garrick>** Thanks, Rowan - 15 coins is yours. Need anything else today? *(you gave iron ore; you got coins)* `[ok]`

- **Player (Line 4):** Glad to help. I left Millford after a bad flood ruined the lower workshops and my old master retired to live with his son. Since I'm hoping to stay for good, do you have any advice on settling in here—maybe an empty shed or cottage I could rent?
  - **Garrick>** I'm no landlord and keep my head down at the forge, so I don't know any empty sheds or cottages to rent. You talk to Maren, she'll know the people who keep track of those things. `[ok]`

- **Player (Line 5):** I'll go see Maren, then. What's she like, and is there anything in particular folk here worry about—or anything you've been fretting over yourself?
  - **Garrick>** She's fair and wise, though she fusses and worries a bit too much. Nothing's troubling the village much, and I'm just always looking for an apprentice worth teaching, if you're interested in that. `[ok]`

- **Player (Line 6):** That's good to hear—I'd be glad to lend a hand at the forge or learn some proper smithing once I've sorted out a roof over my head. I'll go introduce myself to Maren now and catch you later, Garrick.
  - **Garrick>** I can't give you work right now, and I've no meeting planned either. Go on by all means and see Maren - I'm just working the forge here. `[slip]`

### Day 1 — Elder Maren

*(you walk over to Elder Maren)*

- **Player (Line 7):** Good day, Elder Maren. I'm Rowan Vale, newly arrived from Millford. I just stopped by the forge and Garrick suggested I come introduce myself. How are you faring today?
  - **Elder Maren>** Good day to you, Rowan. I'm faring just fine this morning at the well - what brings you to Thornwick? `[ok]`

- **Player (Line 8):** I'm hoping to settle in Thornwick for good. My family's still in Millford—my father Thomas is a cooper, my mother Clara is a seamstress, and my sister Maeve lives there with her husband—but after a flood wrecked the lower workshops and my master retired, I came looking for a quiet place to work timber and wheels. Is there any empty cottage or shed here, and what's life like in Thornwick?
  - **Elder Maren>** I'm afraid I have no spare cottage or shed to offer you, nor can I help you find one. As for life in Thornwick, it's quiet enough, though the road to the south has been troubling us lately. `[ok]`

- **Player (Line 9):** The road to the south? I just came up from Millford that way—what's been troubling you about it? And how long have you been looking after Thornwick as elder?
  - **Elder Maren>** I've been here since I was a boy, and I've watched over Thornwick for forty years now. The road to the south is troubling because the old bridge over the brook is rotting, and it's been a dangerous enough time with wolves coming close two winters ago. `[wrong]`

- **Player (Line 10):** A rotting bridge is no small matter—I crossed that brook coming up, and timber work is right in my line. Do you have anyone looking after repairs like that, or is that one of the things keeping you up at night?
  - **Elder Maren>** I don't have anyone looking after it, and it keeps me up at night, which is why I was hoping you might help: bring me 2 healing herbs for 20 coins when you've got a moment. [Accept] [Decline] `[slip]`

- **Player (/accept):** *(button: accept)*
  - **Elder Maren>** Thank you, Rowan, I appreciate your help. Just bring me two healing herbs when you've gathered them. [Give] `[ok]`

- **Player (/give):** *(button: give)*
  - **Elder Maren>** Thank you, Rowan - I'm grateful for your help. 20 coins for your time today. *(you gave healing herb; you got coins)* `[ok]`

- **Player (Line 11):** Glad I had those herbs on me. Is someone in the village unwell? And Garrick mentioned he's been running the forge on his own since his father passed three years ago—how has he been holding up?
  - **Elder Maren>** No one in the village is unwell that I know of, and Garrick has been holding up quite well, though he's always been the hardest worker here. How did your journey to Thornwick go? `[ok]`

- **Player (Line 12):** It took two days on foot from Millford along the river road, and the mud was thick after the rains—that bridge over the brook certainly creaked under my boots. Where could a traveler put up for the night around here, and what's the best way for a newcomer to earn folk's trust in Thornwick?
  - **Elder Maren>** You'll have to stay at the tavern if you're staying the night, and earning trust here is best done by being honest and useful to your neighbours. `[ok]`

- **Player (Line 13):** That's fair advice, Maren. I'll head over to the tavern for the night and get some rest. Have a peaceful evening!
  - **Elder Maren>** Good night to you, Rowan. `[ok]`

---

### Day 2 — Elder Maren

*(next day: day 2)*

- **Player (Line 14):** Good morning, Elder Maren! The tavern was warm enough last night. How did you sleep, and have you spoken with Garrick yet today?
  - **Elder Maren>** Good morning, Rowan. I slept fine, thank you for asking. Were you thinking about the old road to the south, too? `[slip]`

- **Player (Line 15):** I was, actually—since I worked with timber and carts back home, I'd love to take a proper look at that bridge if you'll let me. Did Garrick happen to mention anything to you about me or the iron ore I brought him yesterday?
  - **Elder Maren>** Garrick hasn't told me anything about you. Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. `[slip]`

- **Player (Line 16):** I'm glad those herbs came in handy! Have many newcomers settled in Thornwick over the years, or is it mostly families who've been here for generations? What about your own family?
  - **Elder Maren>** We've had many newcomers over the years, though Thornwick does have its old families, and as for my own, I was born here, and my husband Aldric, a carpenter, passed away eleven winters ago. `[ok]`

- **Player (Line 17):** I'm sorry for your loss, Maren. A carpenter—so we share a love of good timber. Has anyone been keeping up the village's carpentry and repairs since Aldric passed, or is that part of why the south bridge has gone neglected?
  - **Elder Maren>** I'm glad we share a love for good timber, but I have no carpentry work for you at the moment. How are you settling in here? `[slip]`

- **Player (Line 18):** I'm settling in bit by bit—still hoping to find a cottage and earn my keep. I've got some fresh bread in my pack if you'd like a loaf, or anything else you need today? Otherwise I'll head over to see Garrick.
  - **Elder Maren>** Thank you kindly for the bread, and no, I have no work for you right now. I hope you find a cottage soon, and do head over and see Garrick when you're done here. [Give] `[ok]`

- **Player (/give):** *(button: give)*
  - **Elder Maren>** I'm grateful for the gift, Rowan; you have a kind heart. I hope you'll take it easy settling in and still hoping to find a cottage and earn a keep. *(you gave loaf of bread)* `[slip]`

### Day 2 — Garrick (Blacksmith)

*(you walk over to Garrick)*

- **Player (Line 19):** Morning, Garrick! How's the forge treating you today? Did that iron ore I brought you yesterday come in handy?
  - **Garrick>** Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. The forge's working fine, though my ore stash is running low. `[slip]`

- **Player (Line 20):** I'm sorry your ore is running low again. I was just talking with Maren—did she mention anything to you about the rotting bridge to the south? Also, do you have any family left here in Thornwick? My mother Clara and sister Maeve are still back in Millford.
  - **Garrick>** No, Maren didn't mention the bridge, and no, I don't have any family left in Thornwick. `[ok]`

- **Player (Line 21):** Must be lonely sometimes without family around. By the way, do you think a wheelwright and woodworker like me could actually make an honest living here in Thornwick? I'd love your honest advice.
  - **Garrick>** I've no work for a wheelwright or woodworker at the forge right now. As for honest advice, I couldn't tell you anything better than what you can find out yourself. `[slip]`

- **Player (Line 22):** Oh, I'm not asking for a job right now—just trying to get a feel for the place. What do you do when you're not at the forge, Garrick? Do you ever head over to the tavern in the evenings?
  - **Garrick>** Nothing much, I've got no work for you right now. I don't head to the tavern in the evenings. `[slip]`

*(/time -> it is now midday)*

- **Player (Line 23):** Fair enough—you're a man who likes his quiet. Since it's midday, have you eaten yet? I've got an extra loaf of bread in my pack if you'd like one.
  - **Garrick>** Thank you, I'd gladly take it. [Give] `[ok]`

- **Player (/give):** *(button: give)*
  - **Garrick>** Thanks, I'm grateful for it. Hand me something else you're working on, and we can talk shop. *(you gave loaf of bread)* `[slip]`

- **Player (Line 24):** You're welcome! By the way, since you mentioned talking shop—did Thornwick ever have a cooper or a wheelwright, or do folk around here just mend their own barrels and carts?
  - **Garrick>** We had a cooper, and a wheelwright back in the day, though most folk here mend their own barrels and carts now. You keep to yourself enough in this village for any trade to take hold. `[slip]`

- **Player (Line 25):** I see—good to know what I'd be up against. I'll leave you to your forge for the rest of the day, Garrick. See you tomorrow!
  - **Garrick>** See you tomorrow. `[ok]`

---

### Day 3 — Garrick (Blacksmith)

*(next day: day 3)*

- **Player (Line 26):** Good morning, Garrick! How are you faring today? Did you happen to speak with Maren this morning?
  - **Garrick>** Maren hasn't told me anything about you. Good morning to you, how are you faring? `[slip]`

- **Player (Line 27):** I'm doing well, thanks—still sleeping at the tavern while I figure things out. Say, we've talked a bit over the last couple days—do you remember where I came from and why I left home?
  - **Garrick>** You're from Millford. Why did you leave, I couldn't say, but you'll be glad to lend a hand at the forge or learn some proper smithing once you have a roof over your head. `[slip]`

- **Player (Line 28):** A river flood wrecked our lower workshops and my master retired—that's why I left. What about you, Garrick? Did your father Harl teach you everything you know at the forge, and do you ever worry about keeping it running all on your own?
  - **Garrick>** Harl taught me the trade, though I worry about keeping the forge running alone and wanting an apprentice. `[ok]`

- **Player (Line 29):** If I actually managed to find a place to stay in Thornwick, would you consider taking me on as an apprentice, even though my training is in woodwork and wheelwrighting rather than iron?
  - **Garrick>** My forge isn't full of wood or wheels, I can't take you on as an apprentice right now. If you find a place to stay, keep your word about that work you need. `[slip]`

- **Player (Line 30):** Fair enough. Still, Maren mentioned the old bridge on the south road is rotting. If the village ever decided to mend it, you'd need iron brackets and bolts while someone like me could shape the timber. Has anyone ever talked about fixing it up?
  - **Garrick>** No, no one's spoken of fixing it up yet. We've got no word of that, have we? `[ok]`

### Day 3 — Elder Maren

*(you walk over to Elder Maren)*

- **Player (Line 31):** Good morning, Elder Maren! How are you today? I've been chatting with Garrick—and I know I threw a lot of my life story at you the other day. Do you remember what my parents did back in Millford, or what brought me to Thornwick?
  - **Elder Maren>** I'm doing fine today, thank you for asking. Your father Thomas is a cooper and your mother Clara is a seamstress in Millford, and you came here looking for a quiet place to work timber and wheels after a flood wrecked the lower workshops and the master retired. `[ok]`

- **Player (Line 32):** You've got a sharp memory, Maren—that's the whole truth of it! Since Garrick said he can't take a woodworker on as an apprentice and there's no empty cottage, what's your advice? Could a newcomer build a small hut on the edge of Thornwick, or is there someone else I should ask?
  - **Elder Maren>** I've no word from Garrick today, and I don't know about building a hut on the edge of Thornwick. If you're looking to rent, I'd suggest checking with the farmer or perhaps the tavern keeper, though I'm afraid I don't know of any empty cottages myself. `[ok]`

- **Player (Line 33):** I'll ask the tavern keeper tonight, then. Earlier you mentioned wolves coming close two winters ago—how did Thornwick handle that, and what worries you most these days? Also, is there any message you'd like me to pass along to Garrick when I see him?
  - **Elder Maren>** I've no word from Garrick today, and I don't know about building a hut on the edge of Thornwick. As for a message to Garrick, there's nothing I'd send. `[slip]`

- **Player (Line 34):** Understood! What about you, Maren—when you're not watching over the village, how do you spend your evenings? Do you have any children or kin left around here?
  - **Elder Maren>** I've been tending to my herbs and keeping up with village matters, though my only daughter Bess is two days' walk north in Harrowfield, and I'm glad to hear you're finding your feet here. `[ok]`

- **Player (Line 35):** It must be hard having Bess so far north, though it's good you've got your herbs and the village to keep you company. I'll wish you a good evening, Maren, and see you tomorrow!
  - **Elder Maren>** Goodbye, then - I'll see you tomorrow. `[ok]`

---

### Day 4 — Elder Maren

*(next day: day 4)*

- **Player (Line 36):** Good morning, Maren! I asked around at the tavern last night about a spare cottage, though no luck yet. Have you heard from Garrick today, or been thinking any more about the south bridge?
  - **Elder Maren>** Garrick hasn't told me anything about you. I haven't heard from Garrick, no, and the south bridge still looks rotten and out of reach. `[slip]`

*(/meet -> nothing to pass on)*

- **Player (Line 37):** Speaking of family, does Bess ever make the walk down from Harrowfield to visit you? My younger sister Maeve wanted to come visit once I'm settled, though I suppose I ought to find a proper roof first.
  - **Elder Maren>** Bess writes each spring from Harrowfield, but I haven't seen her down here, nor do I know if Maeve can make the trip until you're settled. Are you having any luck with finding a cottage? `[slip]`

- **Player (Line 38):** Not yet, I'm afraid. Since I'm planning to stay here through the seasons for good, what should a newcomer know about Thornwick's winters or harvests? And by the way, how was that loaf of bread I gave you a couple days ago?
  - **Elder Maren>** 2 days ago, you gave me 1 loaf of bread as a gift. `[slip]`

- **Player (Line 39):** Glad you remembered! What about Thornwick's winters and harvests, though—what should a newcomer prepare for if he's staying here for good?
  - **Elder Maren>** As for winters and harvests, I'd be glad to tell you if you'd like me to pass a word or a small item to Garrick for you? I'll keep my own bits of knowledge to myself, I promise. `[slip]`

- **Player (Line 40):** Actually, yes—if you see Garrick, could you pass a word to him for me? Tell him Rowan is still looking for a cottage and would gladly help with any timber or ironwork once he's settled, and ask if he's still short on ore.
  - **Elder Maren>** I'll tell Garrick when I see him. What are you planning to do today, now that you've got your word in? `[ok]`

- **Player (Line 41):** Thank you, Maren! I think I'll take a walk down toward the south brook to get a closer look at that bridge, and maybe check in on Garrick later. Have a good day!
  - **Elder Maren>** Good day to you, Rowan. `[ok]`

*(/meet -> Elder Maren told Garrick: Rowan is still looking for a cottage and would gladly help with any timber or ironwork once Rowan is settled, and ask if Garrick is still short on ore)*

### Day 4 — Garrick (Blacksmith)

*(you walk over to Garrick)*

- **Player (Line 42):** Afternoon, Garrick! Did Maren happen to stop by and pass along my message?
  - **Garrick>** Maren told me you are still looking for a cottage and would gladly help with any timber or ironwork once you are settled, and ask if I am still short on ore. `[slip]`

- **Player (Line 43):** That's the one—so are you still short on iron ore? Also, we've talked a few times now: do you remember what my father Thomas did for a living, or anything about my family back in Millford?
  - **Garrick>** No, I'm still short of ore, and I have no ore on me to sell you. Your father Thomas was a cooper, and your mother is Clara from Millford. `[slip]`

- **Player (Line 44):** You've got a good memory too, Garrick. Look, I'm determined to settle in Thornwick for good—what's your honest advice on how a newcomer like me can earn a proper footing here, since the forge doesn't need a woodworker right now?
  - **Garrick>** Need to work your way into it, no magic footings here. Keep that wood and iron steady, and you'll earn your keep before you know it. `[ok]`

- **Player (Line 45):** I appreciate that, Garrick. By the way, Maren mentioned her late husband Aldric was a carpenter—did you know him well, or did your father Harl ever work alongside him?
  - **Garrick>** Have you got a day's work for me before you settle in, or are you just looking to talk? `[slip]`

- **Player (Line 46):** Wait—didn't you say you didn't have work for a woodworker right now? If you actually have a day's work I can help with at the forge, I'd gladly take it! What do you need done?
  - **Garrick>** I didn't say I had no work for a woodworker, just that I don't need one right now. For the forge, I'm just heading out to the gate outcrop to dig ore. `[wrong]`

- **Player (Line 47):** Ah, heading out to dig ore at the gate outcrop—want a hand hauling it back, or do you prefer working alone? Also, what's the best timber around Thornwick if I ever start shaping wheels again?
  - **Garrick>** I'm fine working alone today, and I don't sell ore - I can buy it for 3 coins each if you need it. As for timber for wheels, I don't know the best wood around here. `[slip]`

- **Player (Line 48):** Fair enough, Garrick—have a good dig at the outcrop, and I'll catch you around the village.
  - **Garrick>** See you around. `[ok]`

### Day 4 — Elder Maren

*(you walk over to Elder Maren)*

- **Player (Line 49):** I just came from Garrick's—he did get the message you passed along, thank you for that! Since I'm still set on making Thornwick my home, do you think a newcomer like me can truly fit in here over time?
  - **Elder Maren>** As for fitting in, I've watched over this village for forty years and found the folk here to be good, though we move a bit slower than the market town. I'm glad you're set on staying, and I trust you'll find your place. `[ok]`

- **Player (Line 50):** Thank you, Elder Maren. That means a lot coming from you—I'll take my time, earn my keep, and hope to be a good neighbor here in Thornwick. Have a peaceful evening!
  - **Elder Maren>** Take care now, and I hope you have a peaceful evening too. `[ok]`


(model: village-one; player: gemini)
