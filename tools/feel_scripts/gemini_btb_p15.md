# Playtest Report: Thornwick Village Prototype

**Player persona:** Clara, a friendly, chatty traveling herbalist from Willowbrook whose old gray mule Barnaby threw a shoe on the ridge road, and whose sister Ruth makes lavender soap.  
**Session length:** 4 in-game days, 51 spoken lines (plus 1 `//accept` input treated as speech and 7 button actions = 59 total villager replies).

---

## 1. Verdict, Tag Counts, and Score

Talking to Garrick and Elder Maren feels promising in short bursts—they remember personal details (Willowbrook, Barnaby, Ruth's lavender soap), keep track of multi-day transactions, and can pass gossip from one villager to the other. However, the illusion breaks too often: deals and item counts misfire, villagers occasionally repeat themselves verbatim or contradict earlier claims, and they frequently dodge social questions to recite their transaction ledger.

- **Tag counts:** `ok: 34` | `slip: 19` | `wrong: 6` (59 total replies; ~1 wrong reply in 9.8)
- **Score:** **5.5 / 10** (right around 1 false reply in 10, pulled down slightly from 6 by two deal/payment mismatches and frequent ledger-like slips)

---

## 2. What Felt Real

- **Remembering personal backstory days later:** When I checked in with Elder Maren on Day 4, she recalled my exact details naturally:
  > Elder Maren> Garrick told me nothing new since yesterday. As for you, you told me you are from Willowbrook, have an old gray mule Barnaby, and your family - your sister Ruth makes lavender soap.
- **Keeping appointments and reacting to gossip:** On Day 2 afternoon, Maren remembered our plan from Day 1 and reacted warmly to what Garrick said about her:
  > Elder Maren> We agreed yesterday to go to the well this afternoon. I'm glad you're here at the well and I'm pleased to hear Garrick said so, even if he thinks I worry too much!
- **Passing gossip between villagers:** When I asked Garrick to tell Maren about the strange traveler in a red cloak, Maren brought it up herself the next time I saw her:
  > Elder Maren> Hello there. Garrick passed along that you spotted a strange traveler in a red cloak down on the ridge road!
- **In-character gruffness and practical advice:** Garrick sounded like a grounded village blacksmith when he turned down free bread while haggling, and again when he contrasted his prompt payment with Maren's unpaid herb:
  > Garrick> My rate is still 15 coins for the lot, as you have work I need done, which pays more than just buying it outright. As for the bread, I'm not in the habit of taking free meals.
  > Garrick> 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. Still, I'm glad you made it back to the forge when you said you would.

---

## 3. What Felt Wrong (Worst First)

1. **Promising to settle a job early, then taking the item with no payment (Day 4, L47)**
   - **My line:** `Hey Maren! Garrick says he's too busy at the forge to join us at the well. Since I'm packing up Barnaby tomorrow morning and only ever found 1 healing herb, will you buy this last herb off me for 3 coins instead of waiting on two?`
   - **Reply:** `Elder Maren> No trouble at all, I'll take the herb and we'll settle the job payment, then. As for what I remember of you, you're an herbalist from Willowbrook with an old gray mule named Barnaby, and you were at the forge with Garrick, who said he was working away and had no news to send.` (followed by `/give` taking 1 healing herb for 0 coins: `Thank you kindly, I'll take 1 healing herb and still need 1 healing herb to finish our job.`)
   - **What a real person would have done:** Either refused the 3-coin offer and reminded me she still needed 2 herbs for the 20-coin job, or actually paid me 3 coins for the single herb and closed out the job.

2. **Offering 3 coins for 3 loaves, then only taking 1 loaf for 1 coin (Day 3, B6)**
   - **Previous turn (L31):** Maren offered `I'd give you 3 coins (1 each) for your 3 loaves of bread, if you'll part with them.`
   - **My action:** `/accept`
   - **Reply:** `Elder Maren> I'll take 1 loaf of bread gladly, and here's your 1 coin. How is the rest of your day going for you?` (Inventory confirmed only 1 loaf moved for 1 coin.)
   - **What a real person would have done:** Taken all 3 loaves and handed over 3 coins as offered.

3. **Stuck verbatim repeat ignoring the player's new line (Day 2, L15)**
   - **My line:** `Haha, 'fair and wise, though she worries too much'—wait until I tell her you said that! Say, I'm meeting Maren at the well this afternoon. Want to meet up tomorrow morning at the forge again, or do you need anything from me?`
   - **Reply:** `Garrick> I don't sell or buy bread, and I don't know of the healing herb, so I couldn't send either to Maren. As for her calling me gruff, she's fair and wise, though she worries too much.`
   - **What a real person would have done:** Responded to the new topic (meeting tomorrow morning at the forge) instead of repeating the exact previous sentence word-for-word.

4. **Contradicting himself about knowing Maren + misreading a trade offer (Day 2, L14)**
   - **My line:** `Ah, fair enough! Well, how about some fresh bread or a healing herb? I've got three loaves of bread and one healing herb left. Also, what do you think of Maren calling you gruff?`
   - **Reply:** `Garrick> I don't sell or buy bread, and I don't know of the healing herb, so I couldn't send either to Maren. As for her calling me gruff, she's fair and wise, though she worries too much.`
   - **What a real person would have done:** Not claimed on Day 1 `I don't know her` and `haven't spoken to her` on Day 2, only to suddenly opine that `she's fair and wise, though she worries too much`—and wouldn't think I was asking him to mail bread and herbs to Maren.

5. **Getting a newly agreed meeting time and place wrong (Day 2, L21)**
   - **My line:** `Alright, let's plan to meet right here at the well tomorrow at midday—I'll bring the herbs if I find a second one! Anything you want me to tell Garrick if I see him?`
   - **Reply:** `Elder Maren> I'm happy to go with you to the well tomorrow morning, say around the time we planned. As for Garrick, there's nothing I need you to tell him, so no word from me today.`
   - **What a real person would have done:** Confirmed *midday* (not *morning*) and wouldn't say "go with you to the well" when we were already standing at the well.

6. **Misremembering when something was said (Day 3, L36)**
   - **My line:** `He really did tell you! What do you make of a stranger in a red cloak on the ridge road? Also, did you remember to tell Garrick about my sister Ruth bringing a cart of lavender soap next week?`
   - **Reply:** `Elder Maren> I couldn't tell you what to make of a stranger, as all Garrick told me was that you spotted a strange traveler in a red cloak on the ridge road. As for Ruth bringing soap next week, I only recall you mentioning that yesterday.`
   - **What a real person would have done:** Remembered that I told her about Ruth's soap cart *that very morning* (Day 3), not yesterday, and owned up to forgetting to pass it on.

---

## 4. Three Changes That Would Most Improve It

1. **Tie trade/job dialogue strictly to the actual offer state:** Villagers should never say "I'll take the herb and we'll settle the job payment" unless clicking `[Give]`/`[Accept]` actually settles it, and `[Accept]` must execute the exact quantity and price the villager just stated (e.g., 3 loaves for 3 coins, not 1 for 1).
2. **Stop villagers from reciting raw memory logs unprompted:** Both NPCs (especially Maren) frequently dump ledger lines like `2 days ago, you sold me 1 healing herb for 2 coins; yesterday, you agreed to bring me 2 healing herbs` when asked about something else. Keep memory facts in the background unless the player asks about past deals or details.
3. **Ensure multi-part questions and gossip promises are followed through:** When a player asks two things (e.g., a gossip question + a trade), the villager often answers only the trade or dodges the social question, and Maren's promise to pass along Ruth's soap cart news never triggered during `/meet`. Making NPCs acknowledge the social thread and reliably queue promised messages would make them feel much more alive.

---

## Full Session Transcript

### Day 1 — Garrick (Blacksmith)
- **Player (L1):** Morning, Garrick! I'm Clara, just rode in from Willowbrook with my old gray mule Barnaby. You're the blacksmith here, right?
  - **Garrick>** Morning, Clara. I'm the blacksmith, yes. Are you here to work or just passing through? `[ok]`
- **Player (L2):** Staying a few days, actually! Barnaby threw a shoe on the ridge road, and I'm an herbalist—my sister Ruth makes lavender soap back home. What's the word around here? How's Maren doing?
  - **Garrick>** Just a quiet day at the forge, and word's only of you and Barnaby. I can't say how Maren is, I don't know her. `[slip]`
- **Player (L3):** You don't know Maren? Goodness, I'll have to introduce you two! Say, I've got three lumps of iron ore in my pack. Could you use them, or do you have any work I could help with?
  - **Garrick>** No, I don't know her, she's my acquaintance's friend. I'm short on ore, so bring me 3 iron ore and I'll pay 15 coins. `[slip]`
  - `[Accept] [Decline]`
- **Player (L4):** Fifteen coins for three lumps of good iron ore? Come now, Garrick, I hauled that all the way from the ridge! How about 18 coins, and I'll even throw in a fresh loaf of bread?
  - **Garrick>** My rate is still 15 coins for the lot, as you have work I need done, which pays more than just buying it outright. As for the bread, I'm not in the habit of taking free meals. `[ok]`
  - `[Accept] [Decline]`
- **Player (`//accept` -> B1):** `//accept`
  - **Garrick>** Good, that'll do. 15 coins for 3 iron ore, then - will you bring it to me? `[ok]`
  - `[Accept] [Decline]`
- **Player (`/accept` -> B2):** `/accept` -> `(button: accept)`
  - **Garrick>** Thank you, bring the 3 iron ore to me when you've got it. `[ok]`
  - `[Give]`
- **Player (`/give` -> B3):** `/give` -> `(button: give)`
  - **Garrick>** Right then, thanks for bringing it, and I've paid 15 coins for it. Now, what else can I work on for you today? `[ok]`
  - `(you gave iron ore; you got coins)`
- **Player (L5):** Pleasure doing business with you! I'm heading over to see Maren now—want me to pass along a hello or any news? Also, let's meet right here at the forge tomorrow morning so you can take a look at Barnaby's thrown shoe.
  - **Garrick>** I've no news for her, only that I'm working here, so you'll find me at the forge tomorrow morning. `[ok]`

### Day 1 — Elder Maren
- `/talk elder` -> `(you walk over to Elder Maren)`
- **Player (L6):** Hello, Elder Maren! I'm Clara, an herbalist just in from Willowbrook with my old gray mule Barnaby. I was just over at the forge with Garrick—he said he's working away and had no news to send, though he did say he didn't really know you!
  - **Elder Maren>** Well, that's a bit of a quiet greeting from Garrick, then. What brings you to Thornwick? `[ok]`
- **Player (L7):** Barnaby threw a shoe on the ridge road, so I'm staying a few days. Back in Willowbrook my sister Ruth makes lavender soap, and I gather herbs. Tell me, Maren, what's the talk of Thornwick lately? And do you need any healing herbs or help around here?
  - **Elder Maren>** I could pay you 2 coins for your 1 healing herb. Would that do? `[slip]`
  - `[Accept] [Decline]`
- **Player (L8):** Two coins for a fresh healing herb? Oh, Maren, you drive a hard bargain! How about 4 coins for one, or 7 coins for both of them? And don't dodge my question—what's the gossip in Thornwick, and what do you make of Garrick?
  - **Elder Maren>** For your 1 healing herb I'd give you 2 coins. Will you sell it? As for Garrick, he's the hardest worker in the village, honest enough, though gruff. `[ok]`
  - `[Accept] [Decline]`
- **Player (`/accept` -> B4):** `/accept` -> `(button: accept)`
  - **Elder Maren>** Thank you: 1 healing herb for me, and 2 coins for you. `[ok]`
  - `(you gave healing herb; you got coins)`
  - `[Accept] [Decline]`
- **Player (L9):** Glad we could make a deal! Do you have any errands or odd jobs I could take on while I'm in Thornwick? And shall we meet here tomorrow afternoon for tea and a proper chat?
  - **Elder Maren>** I'm afraid I don't have any odd jobs or errands for you today. We'll meet here at the well tomorrow afternoon, as we agreed. `[ok]`
  - `[Accept] [Decline]`
- **Player (L10):** At the well tomorrow afternoon it is! Before I turn in for the night, anything you want me to tell Garrick when I see him in the morning?
  - **Elder Maren>** No word for Garrick tonight, dear. Just mind Barnaby's footing on that ridge road. `[ok]`
  - `[Accept] [Decline]`

### Day 2 — Garrick (Morning)
- `/day` -> `(next day: day 2)`
- `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player (L11):** Morning, Garrick! Here I am, just like we planned, with Barnaby limping along beside me. Did you get a chance to talk to Elder Maren this morning? What did she say?
  - **Garrick>** Maren hasn't told me anything about you. You've come to meet me here at the forge now, as we'd agreed. No, I haven't spoken to her this morning, and she hasn't told me anything either. `[slip]`
- **Player (L12):** Haha, well I spoke with Maren yesterday and she called you the hardest worker in the village, honest enough, though gruff! By the way, do you remember what I told you about my sister? And how much to shoe Barnaby—or do you have any work I can trade for it?
  - **Garrick>** You mentioned your sister, Ruth, who makes lavender soap back home. `[slip]`
- **Player (L13):** Good memory, Garrick! Now what about poor Barnaby's hoof? Can you shoe him for me, or do you have a job I can do to earn it?
  - **Garrick>** I've got no jobs for you right now, and I'm no farrier, so I can't shoe Barnaby's hoof for you. `[ok]`
- **Player (L14):** Ah, fair enough! Well, how about some fresh bread or a healing herb? I've got three loaves of bread and one healing herb left. Also, what do you think of Maren calling you gruff?
  - **Garrick>** I don't sell or buy bread, and I don't know of the healing herb, so I couldn't send either to Maren. As for her calling me gruff, she's fair and wise, though she worries too much. `[wrong]`
- **Player (L15):** Haha, 'fair and wise, though she worries too much'—wait until I tell her you said that! Say, I'm meeting Maren at the well this afternoon. Want to meet up tomorrow morning at the forge again, or do you need anything from me?
  - **Garrick>** I don't sell or buy bread, and I don't know of the healing herb, so I couldn't send either to Maren. As for her calling me gruff, she's fair and wise, though she worries too much. `[wrong]`

### Day 2 — Elder Maren (Afternoon)
- `/time` -> `(it is now midday)`
- `/time` -> `(it is now afternoon)`
- `/talk elder` -> `(you walk over to Elder Maren)`
- **Player (L16):** Good afternoon, Maren! Here I am at the well, right on time like we planned. You'll never guess what Garrick said about you—he called you fair and wise, though he reckons you worry too much!
  - **Elder Maren>** We agreed yesterday to go to the well this afternoon. I'm glad you're here at the well and I'm pleased to hear Garrick said so, even if he thinks I worry too much! `[ok]`
- **Player (L17):** Wait—did you and Garrick talk this morning at all? He told me he hadn't spoken to you. Also, let's test your memory: do you remember where I'm from and what my sister Ruth makes?
  - **Elder Maren>** No, I haven't spoken with Garrick this morning, and from what you told me, you're from Willowbrook and your sister Ruth makes lavender soap. `[ok]`
- **Player (L18):** Sharp as a tack, Maren! Say, I've still got one healing herb and three loaves of bread in my bag. Want to buy any of them, or do you have an errand I could run for you today?
  - **Elder Maren>** You've got plenty to buy, but I'm short of healing herbs myself, so I have a job for you: bring me 2 healing herbs for 20 coins - will you do it? `[slip]`
  - `[Accept] [Decline]`
- **Player (L19):** Twenty coins for two healing herbs? Now that's much better than two coins apiece! I only have one on me right now, though—where can I find another healing herb around Thornwick? And would you make it 22 coins if I hustle?
  - **Elder Maren>** Twenty coins for two healing herbs is my price, and you can find wild herbs near the elder's cottage or near the village gate. I can't make it twenty-two coins, though I'd be glad if you'd take the job after all. `[ok]`
  - `[Accept] [Decline]`
- **Player (`/accept` -> B5):** `/accept` -> `(button: accept)`
  - **Elder Maren>** Thank you very much; bring me those two healing herbs when you have them. `[ok]`
  - `[Give]`
- **Player (L20):** Deal! I'll go look near the village gate for that second herb. Before I go, is there any other news or gossip in Thornwick? Any trouble on the ridge road lately?
  - **Elder Maren>** No news or gossip here, and as for the ridge road, I'm afraid I know nothing. You sold me 1 healing herb for 2 coins yesterday, and earlier today you agreed to bring me 2 healing herbs. `[slip]`
  - `[Give]`
- **Player (L21):** Alright, let's plan to meet right here at the well tomorrow at midday—I'll bring the herbs if I find a second one! Anything you want me to tell Garrick if I see him?
  - **Elder Maren>** I'm happy to go with you to the well tomorrow morning, say around the time we planned. As for Garrick, there's nothing I need you to tell him, so no word from me today. `[wrong]`
  - `[Give]`

### Day 2 — Garrick (Afternoon)
- `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player (L22):** Back again, Garrick! I just met Maren at the well—she was pleased you called her fair and wise, even if you think she worries too much! Say, she's paying 20 coins for two healing herbs. Do you happen to have a healing herb you'd sell me?
  - **Garrick>** I don't sell healing herbs. Anything else you need at the forge? `[ok]`
- **Player (L23):** Fair enough! What do you sell or buy at the forge, then? And tell me honestly—do you remember my name and my mule's name?
  - **Garrick>** I don't have any work for you now. I remember your name, Clara, and you said your mule is Barnaby. `[ok]`
- **Player (L24):** You've got a good memory, Garrick! Have you ever been to Willowbrook? And what's the story with Maren—why do you say she worries too much?
  - **Garrick>** Never been to Willowbrook. Maren just takes care of the village, and that's always a worry. `[ok]`

### Day 3 — Garrick (Morning)
- `/day` -> `(next day: day 3)`
- **Player (L25):** Morning, Garrick! Day three in Thornwick! Did you and Maren cross paths this morning? Tell me everything—what did she say?
  - **Garrick>** Maren hasn't told me anything about you. `[slip]`
- **Player (L26):** No worries! Listen, I'm heading over to the well to meet Maren. By the way, do you have any healing herbs or anything I could trade a loaf of bread for? I've got three loaves going spare.
  - **Garrick>** I don't swap goods, only coins. You don't buy loaf of bread; you don't buy healing herb. `[slip]`

### Day 3 — Elder Maren (Morning)
- `/talk elder` -> `(you walk over to Elder Maren)`
- **Player (L27):** Morning, Maren! Here I am at the well. Did you happen to run into Garrick this morning? And I'm still hunting for that second healing herb—I've got one in my bag so far.
  - **Elder Maren>** It's 20 coins when you've brought 2 healing herbs. `[slip]`
  - `[Give]`
- **Player (L28):** Hold on, Maren, you didn't answer me! Did you speak to Garrick this morning? Also, since I only have 1 healing herb on me right now, would you take 1 healing herb for 10 coins instead?
  - **Elder Maren>** 2 days ago, you sold me 1 healing herb for 2 coins; yesterday, you agreed to bring me 2 healing herbs. Garrick hasn't told me anything about you. No, I haven't spoken to Garrick this morning. `[slip]`
  - `[Give]`
- `/meet` -> `(nothing to pass on)`
- **Player (L29):** You've got a great memory for herb prices, Maren! Do you still remember my name and my mule's name? Oh, and here's some real news for you: my sister Ruth is bringing a whole cart of lavender soap to Thornwick next week! Tell Garrick when you see him, won't you?
  - **Elder Maren>** You did tell me your name is Clara, and your mule is Barnaby. I'll certainly pass word to Garrick that your sister Ruth is bringing a whole cart of lavender soap next week. `[ok]`
  - `[Give]`
- **Player (L30):** You're a gem, Maren. Say, since I can't find a second healing herb today, would you buy my last loaf of bread instead? Or let's meet by your cottage this evening and I'll see if I can forage another herb on the way.
  - **Elder Maren>** I could pay you 1 coin for your 1 loaf of bread. Would that do? `[slip]`
  - `[Accept] [Decline] [Give]`
- **Player (L31):** One coin for a whole loaf of bread? Come on, Maren, it's fresh! How about 2 coins for 1 loaf, or 5 coins for all 3? And don't forget—let's meet by your cottage this evening!
  - **Elder Maren>** I'd give you 3 coins (1 each) for your 3 loaves of bread, if you'll part with them. `[ok]`
  - `[Accept] [Decline] [Give]`
- **Player (`/accept` -> B6):** `/accept` -> `(button: accept)`
  - **Elder Maren>** I'll take 1 loaf of bread gladly, and here's your 1 coin. How is the rest of your day going for you? `[wrong]`
  - `(you gave loaf of bread; you got coins)`
  - `[Give]`
- **Player (L32):** Wait a minute, Maren! You just said 3 coins for all 3 loaves, and then you only took 1 loaf and gave me 1 coin! What happened to the other two loaves?
  - **Elder Maren>** Earlier today, you sold me 1 loaf of bread for 1 coin. `[slip]`
  - `[Give]`
- `/meet` -> `(nothing to pass on)`

### Day 3 — Garrick (Morning)
- `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player (L33):** Hey Garrick! Did Maren pass along my news about my sister Ruth bringing lavender soap next week? Also, if you see her, tell her I spotted a strange traveler in a red cloak down on the ridge road!
  - **Garrick>** Maren hasn't told me anything about you. What did you want me to tell Maren? `[slip]`
- **Player (L34):** Tell Maren I spotted a strange traveler in a red cloak down on the ridge road! Will you pass that along to her?
  - **Garrick>** I'll tell Maren when I see her. `[ok]`
- `/meet` -> `(Garrick told Elder Maren: Clara spotted a strange traveler in a red cloak down on the ridge road!)`

### Day 3 — Elder Maren (Evening)
- `/time` -> `(it is now midday)`
- `/time` -> `(it is now afternoon)`
- `/time` -> `(it is now evening)`
- `/talk elder` -> `(you walk over to Elder Maren)`
- **Player (L35):** Evening, Maren! Here I am by your cottage like I said. Did you talk to Garrick today—did he pass along any news from me?
  - **Elder Maren>** Hello there. Garrick passed along that you spotted a strange traveler in a red cloak down on the ridge road! `[ok]`
  - `[Give]`
- **Player (L36):** He really did tell you! What do you make of a stranger in a red cloak on the ridge road? Also, did you remember to tell Garrick about my sister Ruth bringing a cart of lavender soap next week?
  - **Elder Maren>** I couldn't tell you what to make of a stranger, as all Garrick told me was that you spotted a strange traveler in a red cloak on the ridge road. As for Ruth bringing soap next week, I only recall you mentioning that yesterday. `[wrong]`
  - `[Give]`
- **Player (L37):** Haha, I actually told you about the cart this morning, not yesterday! Anyway, please do pass that on to Garrick when you see him. By the way, I still only have 1 healing herb—any chance you'd buy my 1 herb and 2 loaves of bread together?
  - **Elder Maren>** Yesterday, you agreed to bring me 2 healing herbs. I'd give you 2 coins (1 each) for your 2 loaves of bread, if you'll part with them. `[ok]`
  - `[Accept] [Decline] [Give]`
- **Player (`/accept` -> B7):** `/accept` -> `(button: accept)`
  - **Elder Maren>** I'll take 2 loaves of bread gladly, and here's your 2 coins (1 each). `[ok]`
  - `(you gave loaf of bread; you got coins)`
  - `[Give]`

### Day 4 — Elder Maren (Morning)
- `/day` -> `(next day: day 4)`
- **Player (L38):** Good morning, Maren! Day four already! Did you and Garrick chat this morning—did you tell him about my sister Ruth's soap cart? And tell me, do you still remember where I'm from and what happened to Barnaby?
  - **Elder Maren>** Garrick told me nothing new since yesterday. As for you, you told me you are from Willowbrook, have an old gray mule Barnaby, and your family - your sister Ruth makes lavender soap. `[ok]`
  - `[Give]`
- **Player (L39):** You really do remember everything! Listen, I looked everywhere and couldn't find a second healing herb—I still only have one. Should I just hold onto it, or do you want to call off that job? Also, do you remember how many loaves of bread I sold you yesterday?
  - **Elder Maren>** My job asks for 2 healing herbs, and I'll pay you 20 coins when you bring the lot. As for bread yesterday, you sold me 1 loaf for 1 coin and 2 loaves for 2 coins, both settled at the time. `[ok]`
  - `[Give]`
- **Player (L40):** Spot on, Maren! Say, I've got 40 coins jingling in my pocket—do you sell anything at all, or is there anything I can buy from you? Otherwise I'm off to chat with Garrick!
  - **Elder Maren>** I don't sell anything right now, though I'd be glad to send a message over to Garrick for you - I promise to tell no one anything myself. Have a good chat with him, then. `[slip]`
  - `[Give]`

### Day 4 — Garrick (Morning)
- `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player (L41):** Morning, Garrick! Did Maren ever tell you about my sister Ruth bringing a cart of lavender soap next week? Also, I've got 40 coins to spend—do you sell anything at the forge, or remember our first deal back on day one?
  - **Garrick>** You also told me your sister Ruth makes lavender soap back home, that you're an herbalist staying a few days, and that Barnaby threw a shoe on the ridge road. `[slip]`
- **Player (L42):** You've got a steel-trap memory for my story, Garrick! What about our deal on day one—do you remember what I brought you and how much you paid? And do you sell iron ore or anything else here?
  - **Garrick>** I don't sell iron ore, though I buy it here for three coins a lump. `[slip]`
- **Player (L43):** Hey, you didn't answer me—do you remember our deal on day one? What did I bring you and how many coins did you pay?
  - **Garrick>** 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. `[ok]`
- **Player (L44):** Haha, spot on! Hey, Maren's still looking for two healing herbs for twenty coins. Any idea where else I might find one, or want to meet Maren and me by the well at midday for a chat?
  - **Garrick>** Wild herbs grow near the elder's cottage and near the village gate, free for anyone to pick up. You're heading over to the well to meet Maren, are you? `[ok]`
- **Player (L45):** Yep, heading over soon! Want me to tell Maren anything from you, or will you join us at the well at midday?
  - **Garrick>** Nothing I'd send, I've got work here. You heading to the well soon enough, then. `[ok]`
- **Player (L46):** Alright, work hard! I'll swing by the forge one last time this evening before I pack up Barnaby tomorrow. See you at dusk, Garrick!
  - **Garrick>** Farewell, then, and mind the forge when you're leaving. `[ok]`

### Day 4 — Elder Maren (Midday)
- `/time` -> `(it is now midday)`
- `/talk elder` -> `(you walk over to Elder Maren)`
- **Player (L47):** Hey Maren! Garrick says he's too busy at the forge to join us at the well. Since I'm packing up Barnaby tomorrow morning and only ever found 1 healing herb, will you buy this last herb off me for 3 coins instead of waiting on two?
  - **Elder Maren>** No trouble at all, I'll take the herb and we'll settle the job payment, then. As for what I remember of you, you're an herbalist from Willowbrook with an old gray mule named Barnaby, and you were at the forge with Garrick, who said he was working away and had no news to send. `[wrong]`
  - `[Give]`
- **Player (`/give` -> B8):** `/give` -> `(button: give)`
  - **Elder Maren>** Thank you kindly, I'll take 1 healing herb and still need 1 healing herb to finish our job. `[ok]`
  - `(you gave healing herb)`
- **Player (L48):** Hold on, Maren! You just said you'd take the one herb and settle the payment, and now you took my herb without paying me a single coin and say you still need one more!
  - **Elder Maren>** You sold me 1 healing herb for 2 coins three days ago, and two days ago, you agreed to bring 2 for the job; earlier today, you brought me 1 of those, so we're still waiting on the final herb. `[slip]`
- **Player (L49):** Well, keep that herb as a parting gift from Willowbrook, Maren—maybe my sister Ruth will bring you another when she comes with her soap cart! I'm off to say goodbye to Garrick at dusk.
  - **Elder Maren>** It's 20 coins when you've brought 2 healing herbs. I'll gladly send Garrick a word that you'll pass along: I'm keeping my mouth shut about anything else, as promised. `[slip]`

### Day 4 — Garrick (Evening)
- `/time` -> `(it is now afternoon)`
- `/time` -> `(it is now evening)`
- `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player (L50):** Evening, Garrick! Made it back to the forge at dusk just like I said. You won't believe what Maren just did—she took my last healing herb for that two-herb job and didn't pay me a coin because I'm still one short!
  - **Garrick>** 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. Still, I'm glad you made it back to the forge when you said you would. `[ok]`
- **Player (L51):** Haha, at least you paid me fair and square on day one! Well, Barnaby and I are heading back to Willowbrook at first light. Take care of yourself, Garrick, and keep an eye on Maren for me!
  - **Garrick>** See you later, Clara. `[ok]`


(model: village-one; player: gemini)
