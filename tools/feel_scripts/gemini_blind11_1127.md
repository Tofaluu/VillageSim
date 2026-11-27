# Playtest Report: Thornwick Village Prototype

## 1. Verdict

Talking with Garrick and Elder Maren often feels surprisingly grounded—they have distinct voices, remember personal details across days, pass messages overnight, and execute inventory and coin trades reliably. However, the illusion breaks regularly when they recite raw memory strings verbatim, confuse who said or owns what, fail to update relative dates like "tomorrow," or invent things that never happened.

- **Tag counts:** **32 `[ok]` / 18 `[slip]` / 9 `[wrong]`** (59 villager replies across 53 spoken lines and 6 button actions, over 3 in-game days)
- **Score:** **6** (on the 2 / 4 / 6 / 8 / 10 scale: *Often real, but something false about once in 10 replies*—at ~1 in 6.6 replies, this sits slightly below 6 in frequency of errors, while mechanical deals and item transfers worked cleanly every time.)

---

## 2. What Felt Real

- **Time-of-day awareness and gentle humor:**
  - `Elder Maren> It is morning, not afternoon yet, but thanks for stopping by. My day has been a bit of a stumble with work, so I am glad to see a friendly face.`
- **Distinct personalities and natural callbacks to personal details:**
  - `Garrick> I'll be hammering at the forge until late today and tomorrow afternoon. Go stretch that knee and find your stones by the river; check back when I'm done.`
  - `Elder Maren> I shall tell Garrick that you are still thinking about the twenty-coin dagger and will come to his forge tomorrow afternoon. I would be glad to chat with you again tomorrow, provided you do not find a river stone that weighs more than your left knee can bear by then.`
  - `Garrick> Goodbye, Sam. Keep your knee warm on the road, and swing by tomorrow afternoon if you need more iron or a shoe.`
- **Worldbuilding and grounded village atmosphere:**
  - `Elder Maren> I have watched over Thornwick for forty years now. As for my favorite part, it is simply the quiet morning at this well while the village wakes around me, though I must confess I worry quite a bit about that forest road to the south lately.`
  - `Garrick> I deal in iron, not stones. The river's muddy work, but I'll take that news of your find.`
- **Remembering prior trades naturally (when not using the ledger template):**
  - `Garrick> I sold you that on day one; I don't buy charcoal back, and I've got none left anyway. You'll find no stock here until tomorrow, or sooner if a trader brings ore through with wood.`

---

## 3. What Felt Wrong (Worst First)

1. **Inventing a non-existent interaction with the other villager**
   - **You:** `Hey Maren, good afternoon! Just got back from Garrick's forge—ended up picking up a horseshoe and some nails from him. How's your afternoon treating you?`
   - **Reply:** `Elder Maren> Good afternoon to you, friend. Garrick sends his regards for those nails and shoe.`
   - **What a real person would have done:** Maren hadn't seen Garrick since morning, and Sam had literally just walked over from the forge seconds earlier. A real person would have reacted to Sam's news (e.g., "Glad he took good care of you" or "That ought to keep you supplied"), not claimed Garrick already sent regards for a purchase she just learned about.

2. **Forgetting who the player is mid-day**
   - **You:** `Wait, really? I didn't realize you saw him since I left his forge just a minute ago! Anyway, I'm thinking of taking it easy for a bit and maybe exploring up the road tomorrow. Do you have any advice for a newcomer thinking about hanging around Thornwick a while?`
   - **Reply:** `Elder Maren> Ah, I see the confusion now. You are Sam, yes?`
   - **What a real person would have done:** Earlier that very morning, Maren had called Sam by name and recited eight facts about him. A real person would have either explained why she misspoke about Garrick ("Oh, I must have misspoken!") and answered the question about Thornwick, rather than suddenly forgetting Sam's name and dropping the question entirely.

3. **Confusing the player's name with the other villager's**
   - **You:** `Got it, good to know. Look, my knee's starting to ache a bit from standing around, so I'm going to turn in soon for the evening. Hey—could you actually pass a quick word to Maren if you see her tonight? Let her know Sam said her bread hit the spot and I'll see her tomorrow morning. And how about I swing by your forge tomorrow around midday to check in?`
   - **Reply:** `Garrick> Maren will have your word when I see her, and you're welcome to stop by midday tomorrow if your knee can take it. Sleep well now, Maren.`
   - **What a real person would have done:** Said "Sleep well now, Sam"—not addressed the customer by the elder's name right after promising to pass a message to her.

4. **Hallucinating a false refusal / garbled memory**
   - **You:** `Haha, I think the forge smoke's getting to you, Garrick—I'm Sam, not Maren! Have a good night, see you midday tomorrow.`
   - **Reply:** `Garrick> As I have it: yesterday you asked me to go to somewhere, and I said no. Got it, Sam.`
   - **What a real person would have done:** Chuckled and apologized for mixing up names ("Fair enough—too much smoke today. Night, Sam."), rather than reciting a garbled, inaccurate summary of an earlier message request.

5. **Flipping whose sore knee it is and who is paying whom**
   - **You:** `Good to know! Actually, could I buy 1 healing herb back from you for 5 coins? My left knee gets sore when it's damp, and I like keeping one in my pack just in case.`
   - **Reply:** `Elder Maren> That healing herb is yours for five coins if you wish to take it. Would that be enough payment for the trouble of my damp knee?`
   - **What a real person would have done:** Kept straight that it is *Sam's* damp knee and that Sam is buying an herb for his own ache, not paying Maren for *her* damp knee.

6. **Quoting the wrong price for an item**
   - **You:** `Glad to hear you're all set! Say, I've got 5 loaves of bread in my pack now—probably more than I can eat before they go stale. Would you buy back 2 loaves, or maybe trade 1 healing herb for 2 loaves of mine?`
   - **Reply:** `Elder Maren> That bread looks fine, but I only sell my own herbs for that price of two coins. If you would like to buy one of my healing herbs instead, the price is two coins - would you agree to that?`
   - **What a real person would have done:** Either politely declined buying bread or quoted her actual herb price (5 coins), instead of mixing up bread's 2-coin price with healing herbs and reversing herself one turn later.

7. **False claims about passed messages and remaining stock**
   - **You:** `Haha, it fits right in my pocket. Did you happen to catch Garrick before the day turned? Also, any fresh chores or odd jobs you need help with today, or anything you're looking to buy?`
   - **Reply:** `Elder Maren> Garrick is at his forge on the east side of the square right now, but he has no need for my help in passing on a message. As for odd jobs, I do not have any tasks for you today, nor do I sell anything but bread and herbs; since you already bought one yesterday, there is nothing left to trade from me this morning.`
   - **What a real person would have done:** Told Sam directly that she *had* already delivered his message to Garrick, and still offered her bread and herbs for sale (which she turned out to still have two turns later).

8. **Repeating "tomorrow" verbatim after the day has already arrived**
   - **You:** `Hey Garrick! Right on time for the afternoon, just like I said. Did Maren happen to pass my note along?`
   - **Reply:** `Garrick> Yeah, Maren passed the word along. You're still thinking about that twenty-coin dagger and you'll swing by tomorrow afternoon if you can manage it.`
   - **You:** `Good morning, Maren! Did Garrick happen to pass along my note about your bread?`
   - **Reply:** `Elder Maren> I passed your message to Garrick. Garrick told me you said my bread hit the spot and you will see me tomorrow morning.`
   - **What a real person would have done:** Translated yesterday's "tomorrow" into "today" ("...and said you'd swing by this afternoon—looks like you made it" / "...said you'd see me this morning, and here you are").

*(Note: Beyond those factual `[wrong]` moments, the biggest immersion-breaker among `[slip]`s was raw memory-string dumping—e.g. Maren replying `Of you, I know: your name is Sam; you're from Saltmere on the coast; you like patient with fiddly chores...` and both villagers outputting `As I have it: yesterday, you sold me 3 iron ore...`.)*

---

## 4. Three Changes That Would Most Improve It

1. **Hide or rewrite raw memory templates so NPCs never dump bullet-style logs (`As I have it:` / `Of you, I know:`).**
   When the model is fed structured memory records in the prompt, it occasionally echoes those exact prefixes and broken grammar fragments verbatim. Converting memory lines into natural, private context—or instructing/filtering out `As I have it:` / `Of you, I know:` phrasing—would eliminate the most robotic slips immediately.

2. **Anchor relative dates and passed messages to concrete day numbers and morning/midday/afternoon state.**
   Messages carried overnight currently preserve raw phrases like `"tomorrow afternoon"` or `"tomorrow morning"`, so the recipient repeats `"tomorrow"` even after the next day has arrived. Normalizing scheduled/relayed dates to the target day (e.g., `"Day 2 afternoon"` -> `"this afternoon"` when Day 2 arrives) and marking relayed messages as already delivered would prevent both the `"tomorrow"` bugs and Maren's `"he has no need for my help"` confusion.

3. **Keep active speaker/subject pronouns and trade state tightly scoped per turn.**
   Several errors came from role reversals (`my damp knee`, `there are two coins for the nails`, calling Sam `Maren`) and hallucinated cross-village gossip (`Garrick sends his regards for those nails and shoe` before they met). Grounding the prompt with explicit `You are <NPC>; you are talking to <Player>` tags, keeping each NPC's price list consistent in structured state (so herbs don't become 2 coins), and forbidding NPCs from claiming unlogged off-screen interactions would cut `[wrong]` replies dramatically.

---

## Full Session Transcript

*(Starting inventory: `iron_ore x3, bread x3, coin x20, healing_herb x2`. Commands like `/help`, `/inv`, `/talk`, `/time`, `/day` are shown in context; every villager reply is tagged.)*

### Day 1 — Morning (Garrick)

- **Player:** `/help`
  > `/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)`
  > `/bye       end this conversation      /day   next day (the villagers meet first)`
  > `/meet      the villagers meet now     /time  time of day moves on`
  > `/give      the Give button            /accept, /decline   the offer buttons`
  > `/inv       what you carry             /mem   what they remember (records)`
  > `/prompt    the last prompt            /quit`
- **Player:** `/inv`
  > `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`
- **Player [1]:** Hey there! Hope I'm not interrupting. I'm Sam—just wandered into town from Saltmere.
  **Garrick [1]:** Sam from Saltmere? Don't stand in my way while the fire's hot. `[ok]`
- **Player [2]:** Fair enough, I'll stay clear of the sparks. I'm taking it slow anyway—my left knee acts up when the weather turns damp. Say, I've got some iron ore in my pack from the road. You buying?
  **Garrick [2]:** Iron ore? I'll give you 3 coins for it. `[ok]`
- **Player [3]:** 3 coins each, or for all three? Tell you what, I've got three lumps of it—how about 12 coins for the lot?
  **Garrick [3]:** 9 coins for 3 iron ore is what I'd pay. `[ok]`
- **Player [4]:** Alright, 9 coins for the 3 iron ore works for me. Deal!
  **Garrick [4]:** Nine coins for the three iron ore is done. Hand over that stuff and I'll pay you now. `[ok]`
  > `(you gave iron ore; you got coins)`
- **Player:** `/inv`
  > `you carry: bread x3, coin x29, healing_herb x2`
- **Player [5]:** Thanks! By the way, do you have anything for sale—maybe a sturdy walking stick, tools, or something useful? Also, if you've got any odd jobs around the smithy, I'm good with my hands—used to mend fishing nets and weave rope back in Saltmere.
  **Garrick [5]:** I don't sell iron ore, but I have horseshoes, nails, daggers, and charcoal on the rack. As for work, I need someone strong enough to hammer at my forge, not mend nets or weave rope. `[slip]`
- **Player [6]:** Haha, fair enough—I've got decent upper-body strength from hauling wet nets, even if my knee's creaky. How much for a dagger, and what would you pay if I helped hammer at the forge for an hour or two?
  **Garrick [6]:** A dagger is twenty coins, and I don't pay for labor here - you earn your place by hammering as hard as I do. If you want that blade, hand over the coins now. `[ok]`
- **Player [7]:** Twenty coins is a bit steep for me right now—would you take 15 coins for the dagger, or maybe 14 coins and a fresh loaf of bread?
  **Garrick [7]:** Twenty coins is the price for the dagger, and I don't take bread or half-coins for my work. You want that iron blade? `[slip]`
- **Player [8]:** Alright, a little too rich for my purse today—maybe after I earn a few coins. How much are nails or a bit of charcoal? And what's the village elder like? I haven't met Maren yet.
  **Garrick [8]:** Charcoal is 4 coins each. As for Maren, she's the village elder who keeps order; her cottage is on the west side of town. `[slip]`
- **Player [9]:** I'll take one piece of charcoal for 4 coins, thanks. By the way, if you see Maren before I run into her again, could you let her know that Sam from Saltmere is hoping to trade for some herbal tea later?
  **Garrick [9]:** You want that charcoal for four coins? Hand over the cash and I'll give you the bag. `[slip]`
- **Player [button]:** `/give`
  > `(button: give)`
  **Garrick [10]:** There: 1 charcoal for 4 coins. It's yours. Now get to work at the hammer or go find Maren yourself. `[ok]`
  > `(you gave coins; you got charcoal)`
- **Player:** `/inv`
  > `you carry: bread x3, coin x25, healing_herb x2, charcoal x1`
- **Player [10]:** Got it, thanks! I'll leave you to your forge for now—my knee could use a stretch, and I want to look by the river for smooth stones anyway, I love collecting them. How about I check back in with you tomorrow afternoon?
  **Garrick [11]:** I'll be hammering at the forge until late today and tomorrow afternoon. Go stretch that knee and find your stones by the river; check back when I'm done. `[ok]`

### Day 1 — Morning (Elder Maren)

- **Player:** `/talk elder`
  > `(you walk over to Elder Maren)`
- **Player [11]:** Good afternoon, Elder Maren! I'm Sam—I just walked in from Saltmere on the coast. Garrick pointed me toward your cottage. How's your day going?
  **Elder Maren [12]:** It is morning, not afternoon yet, but thanks for stopping by. My day has been a bit of a stumble with work, so I am glad to see a friendly face. `[ok]`
- **Player [12]:** Oh, morning—sorry, lost track of the sun on the road! What's been giving you trouble with work? I've got some free time if you need an extra pair of hands. I used to mend fishing nets back in Saltmere, so I'm patient with fiddly chores.
  **Elder Maren [13]:** No need to apologize, my good friend; the sun does play tricks on those who travel long roads. The trouble is that the village healer is short of healing herbs, and I could use someone patient like you to bring me 2 healing herbs for 20 coins. `[ok]`
- **Player [13]:** Wait, really? Lucky day—I actually picked up 2 healing herbs along the road before I got here! Would you want them right now? Any chance you'd throw in a little cup of chamomile tea or an extra coin or two?
  **Elder Maren [14]:** That's all of it. Here's your 20 coins. You are too kind, Sam. `[slip]`
  > `(you gave healing herb; you got coins)`
- **Player:** `/inv`
  > `you carry: bread x3, coin x45, charcoal x1`
- **Player [14]:** Glad to help! Do you happen to sell anything here—tea, herbs, or food—or have any other chores around the village? Also, I'm trying to get to know the town a little. What's Garrick usually like? He seemed pretty grumpy at the forge.
  **Elder Maren [15]:** I sell loaves of bread for two coins and healing herbs for five, but I do not brew tea nor offer other chores. As for your friend Garrick, he is a sturdy man at the forge who grumbles about his work until it is done well. `[ok]`
- **Player [15]:** Good to know! Actually, could I buy 1 healing herb back from you for 5 coins? My left knee gets sore when it's damp, and I like keeping one in my pack just in case.
  **Elder Maren [16]:** That healing herb is yours for five coins if you wish to take it. Would that be enough payment for the trouble of my damp knee? `[wrong]`
- **Player [button]:** `/give`
  > `(button: give)`
  **Elder Maren [17]:** There you are, that is the herb for five coins, and please keep it close to ease your knee. Now, tell me more of Saltmere while I go about my morning tasks at the well. `[ok]`
  > `(you gave coins; you got healing herb)`
- **Player:** `/inv`
  > `you carry: bread x3, coin x40, healing_herb x1, charcoal x1`
- **Player [16]:** Thanks! Saltmere's a quiet little harbor—mostly fishing boats, salty fog, and folks mending nets on the dock. I left after my older brother took over our family's boatyard, figured it was time to see some green hills. Oh, could you pass a message to Garrick if you see him today? Tell him Sam says I'm still thinking about that 20-coin dagger and I'll swing by his forge tomorrow afternoon.
  **Elder Maren [18]:** I will pass that word to Garrick when I next see him; tell your brother he may now rest easy at the boatyard. Now, off to the well I must go, though my head is full of Saltmere while I work. `[ok]`
- **Player [17]:** Haha, I'll send him a letter one of these days! Hey, let's chat again tomorrow morning—if I find a really smooth stone by the river today, I'll show you. Have a good rest of your day!
  **Elder Maren [19]:** I shall tell Garrick that you are still thinking about the twenty-coin dagger and will come to his forge tomorrow afternoon. I would be glad to chat with you again tomorrow, provided you do not find a river stone that weighs more than your left knee can bear by then. `[ok]`
- **Player:** `/time`
  > `(it is now midday)`

### Day 2 — Morning (Elder Maren)

- **Player:** `/day`
  > `(Elder Maren told Garrick: Sam says he is still thinking about a 20-coin dagger and will swing by his forge tomorrow afternoon)`
  > `(next day: day 2)`
- **Player [18]:** Morning, Maren! Kept my word and came back—knee held up okay, and I found a super smooth slate-blue stone down by the river yesterday. How's your morning going?
  **Elder Maren [20]:** Good morning to you, Sam. Your knee seems to be holding up quite well, which is a relief, though I hope that river stone isn't too heavy for your bag. `[ok]`
- **Player [19]:** Haha, it fits right in my pocket. Did you happen to catch Garrick before the day turned? Also, any fresh chores or odd jobs you need help with today, or anything you're looking to buy?
  **Elder Maren [21]:** Garrick is at his forge on the east side of the square right now, but he has no need for my help in passing on a message. As for odd jobs, I do not have any tasks for you today, nor do I sell anything but bread and herbs; since you already bought one yesterday, there is nothing left to trade from me this morning. `[wrong]`
- **Player [20]:** Oh, I thought you were going to let him know I'd be by his forge this afternoon about that dagger? Wait—and do you mean you're completely out of bread and herbs today, or can I still buy a loaf of bread for the road?
  **Elder Maren [22]:** I have already told Garrick for you, so there is no need to repeat the message. `[slip]`
- **Player [21]:** Oh gotcha, thanks so much for telling him! Hey, what about the bread—do you have 2 loaves I could buy? Would you take 3 coins for a pair of loaves, or is it firm at 4?
  **Elder Maren [23]:** I do have two loaves of bread for you, but the price remains firm at four coins. Will that amount please you, or should I keep them for those who come after? `[ok]`
- **Player [22]:** Four coins is totally fair—I'll take the two loaves, thanks!
  **Elder Maren [24]:** There you are with your two loaves of bread for 4 coins in all, 2 each, and they shall keep you well on the road. `[ok]`
  > `(you gave coins; you got loaf of bread)`
- **Player:** `/inv`
  > `you carry: bread x5, coin x36, healing_herb x1, charcoal x1`
- **Player [23]:** Thanks, Maren! By the way, I've talked your ear off about Saltmere, but I don't know much about you yet. Have you been village elder here long? What's your favorite part of living out here?
  **Elder Maren [25]:** I have watched over Thornwick for forty years now. As for my favorite part, it is simply the quiet morning at this well while the village wakes around me, though I must confess I worry quite a bit about that forest road to the south lately. `[ok]`
- **Player [24]:** Forty years—wow, you must know every pebble in Thornwick by heart. Why are you worried about the forest road to the south? Is something going on down there?
  **Elder Maren [26]:** Forty years is a long time to watch the same village grow and change. As for that road to the south, I worry because the forest has grown thick since I first stepped here, and it feels like fewer travelers pass through than used to. `[ok]`
- **Player [25]:** Yeah, I can imagine it feels lonely when the road gets quieter. Well, I'm glad I wandered through! I'll let you get on with your day—I'm going to head over to Garrick's forge this afternoon like I promised. Catch you tomorrow!
  **Elder Maren [27]:** Goodbye, Sam, and take care of that knee on the way. Come find me again when your visit to Garrick is done. `[ok]`

### Day 2 — Afternoon (Garrick)

- **Player:** `/time`
  > `(it is now midday)`
- **Player:** `/time`
  > `(it is now afternoon)`
- **Player:** `/talk blacksmith`
  > `(you walk over to Garrick)`
- **Player [26]:** Hey Garrick! Right on time for the afternoon, just like I said. Did Maren happen to pass my note along?
  **Garrick [28]:** Yeah, Maren passed the word along. You're still thinking about that twenty-coin dagger and you'll swing by tomorrow afternoon if you can manage it. `[wrong]`
- **Player [27]:** Haha, that *was* yesterday's message—here I am, today's afternoon! By the way, I actually sold some herbs to Maren, so I've got the coins now. Any chance you'd take 18 coins for the dagger, or is it still 20? Or do you have any forge chores I can do to earn a couple coins off?
  **Garrick [29]:** Price stands at twenty coins for the dagger; I don't pay out extra just to watch you work. You want that iron? `[ok]`
- **Player [28]:** Fair enough, you're a tough bargainer! Alright, 20 coins it is—I'll take the dagger.
  **Garrick [30]:** There you go, that's the dagger for twenty coins. You're welcome to keep working at the forge when you've got time, but don't expect me to owe you anything just because you helped out. `[ok]`
  > `(you gave coins; you got iron dagger)`
- **Player:** `/inv`
  > `you carry: bread x5, coin x16, healing_herb x1, charcoal x1, iron_dagger x1`
- **Player [29]:** Nice, solid balance on this blade! Say, how long have you been running the forge here in Thornwick? And do you ever need someone to fetch iron ore or haul charcoal from outside town, or do you handle all that yourself?
  **Garrick [31]:** I've run this forge long enough to know the difference between good steel and junk. And no, I handle the ore and charcoal myself; there's too much work for one man to ask for help unless he has something useful to trade. `[slip]`
- **Player [30]:** Haha, fair enough—you're a proud craftsman, I respect that. Hey, speaking of work, remember how I mentioned what I used to do back in Saltmere? Sometimes I miss the coast, though this quiet town is growing on me. Also, you wouldn't happen to have any use for bread or healing herbs, would you?
  **Garrick [32]:** I don't want bread or herbs right now, but I need three pieces of iron ore at that door. Bring me what you got for 15 coins and you'll have a place to earn your keep. `[slip]`
- **Player [31]:** Wait—I already sold you my 3 pieces of iron ore yesterday for 9 coins, remember? Unless you know where I can dig up or find more ore around Thornwick? If there's a spot nearby, I'll gladly go grab 3 more for 15 coins.
  **Garrick [33]:** As I have it: yesterday, you sold me 3 iron ore for 9 coins; earlier today, you bought 1 iron dagger from me for 20 coins. `[slip]`
- **Player [32]:** Haha, good memory on the ledger, Garrick! So I'm fresh out of ore—do miners bring it down from the hills, or do you get it from traders? Also, how much are horseshoes or nails?
  **Garrick [34]:** Horseshoe is 8 coins each. `[slip]`
- **Player [33]:** Got it, good to know. Look, my knee's starting to ache a bit from standing around, so I'm going to turn in soon for the evening. Hey—could you actually pass a quick word to Maren if you see her tonight? Let her know Sam said her bread hit the spot and I'll see her tomorrow morning. And how about I swing by your forge tomorrow around midday to check in?
  **Garrick [35]:** Maren will have your word when I see her, and you're welcome to stop by midday tomorrow if your knee can take it. Sleep well now, Maren. `[wrong]`
- **Player [34]:** Haha, I think the forge smoke's getting to you, Garrick—I'm Sam, not Maren! Have a good night, see you midday tomorrow.
  **Garrick [36]:** As I have it: yesterday you asked me to go to somewhere, and I said no. Got it, Sam. `[wrong]`

### Day 3 — Morning (Elder Maren)

- **Player:** `/day`
  > `(Garrick told Elder Maren: Sam said Maren's bread hit the spot and Sam will see Maren tomorrow morning)`
  > `(next day: day 3)`
- **Player:** `/talk elder`
  > `(you walk over to Elder Maren)`
- **Player [35]:** Good morning, Maren! Did Garrick happen to pass along my note about your bread?
  **Elder Maren [37]:** I passed your message to Garrick. Garrick told me you said my bread hit the spot and you will see me tomorrow morning. `[wrong]`
- **Player [36]:** Yep, and here I am! Hey, I've still got a piece of charcoal in my bag—do you ever need charcoal for cooking or anything? Also, I'm thinking of writing a letter back to my brother at the boatyard in Saltmere today, have you ever been out toward the coast?
  **Elder Maren [38]:** Garrick did pass along your note. As for that charcoal, I don't need any for cooking; the village gets its heat from the hearth and I have plenty of dried wood. `[slip]`
- **Player [37]:** Makes sense, dried wood smells nicer than charcoal anyway. By the way, do you have any errands or chores I could help you with today—carrying water from the well or anything? Or are you short on anything else like healing herbs were on my first day?
  **Elder Maren [39]:** No, I have no errands for you to run today, Sam, nor do I need any more of those healing herbs. You've already done enough for me since you brought the last ones over. `[ok]`
- **Player [38]:** Glad to hear you're all set! Say, I've got 5 loaves of bread in my pack now—probably more than I can eat before they go stale. Would you buy back 2 loaves, or maybe trade 1 healing herb for 2 loaves of mine?
  **Elder Maren [40]:** That bread looks fine, but I only sell my own herbs for that price of two coins. If you would like to buy one of my healing herbs instead, the price is two coins - would you agree to that? `[wrong]`
- **Player [39]:** Wait, didn't I pay 5 coins for a healing herb on my first day? Haha, if you're letting one go for 2 coins today, sure, I'll take one!
  **Elder Maren [41]:** That's 5 coins for 1 healing herb. Will you take it? As I have it: 2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it; 2 days ago, you bought 1 healing herb from me for 5 coins. `[slip]`
- **Player [button]:** `/decline`
  > `(button: decline)`
  **Elder Maren [42]:** That is perfectly fine, Sam. I shall just keep my herbs and your coin for later. `[slip]`
- **Player [40]:** Yeah, better save my coins for now! Oh, before I head over to Garrick's forge for midday—remember I mentioned I was thinking of settling somewhere quiet after my brother took over our old place? Have you ever seen folks from the coast settle in Thornwick?
  **Elder Maren [43]:** Of you, I know: your name is Sam; you're from Saltmere on the coast; you like patient with fiddly chores; you like keeping a healing herb in your pack; knee held up okay; found a super smooth slate-blue stone down by the river yesterday; has 5 loaves of bread in your pack; your family: older brother took over family's boatyard. No, I have never seen anyone from the coast settle here before. `[slip]`
- **Player [41]:** Haha, you've got quite a sharp memory! Well, I might be the first coastal folk to stick around for a bit. Talk to you later, Maren!
  **Elder Maren [44]:** Good day to you, Sam. Go on your way and see Garrick when the light is right; I shall be at my cottage later should you need anything else. `[ok]`

### Day 3 — Midday (Garrick)

- **Player:** `/time`
  > `(it is now midday)`
- **Player:** `/talk blacksmith`
  > `(you walk over to Garrick)`
- **Player [42]:** Hey Garrick! Dropped by right around midday like I said I would. How's the forge treating you today?
  **Garrick [45]:** Well met, Sam. The fire's hot enough to keep a man honest, though I'm low on ore right now. `[ok]`
- **Player [43]:** Haha, good line. Wish I had more ore to sell you, I'm still clean out! Say, how much are nails—and if I buy a horseshoe and a handful of nails together, could you do 10 coins for the pair?
  **Garrick [46]:** It comes to 8 coins for 1 horseshoe. `[slip]`
- **Player [44]:** Alright, 8 coins for 1 horseshoe works—I'll take one! Out of nails today, or just don't want to sell them separately?
  **Garrick [47]:** You got the deal on the shoe. That bundle of nails is two coins; I won't mix prices, so that's separate. `[ok]`
- **Player:** `/inv`
  > `you carry: bread x5, coin x16, healing_herb x1, charcoal x1, iron_dagger x1`
- **Player [button]:** `/give`
  > `(button: give)`
  **Garrick [48]:** There: 1 horseshoe for 8 coins. It's yours. The shoe is yours to keep. `[ok]`
  > `(you gave coins; you got horseshoe)`
- **Player:** `/inv`
  > `you carry: bread x5, coin x8, healing_herb x1, charcoal x1, iron_dagger x1, horseshoe x1`
- **Player [45]:** Thanks! I'll grab a bundle of nails for 2 coins too, if that's cool. By the way, we've been chatting three days now and I still don't know—have you lived in Thornwick your whole life, or did you come from somewhere else like I did from Saltmere?
  **Garrick [49]:** Take that bundle of nails for 2 coins. I was born and raised in Thornwick, so I've never known the coast you miss back home. `[ok]`
- **Player [button]:** `/give`
  > `(button: give)`
  **Garrick [50]:** You got them, and there are two coins for the nails. I'm born and raised here in Thornwick, unlike you from the coast. `[slip]`
  > `(you gave coins; you got bundle of nails)`
- **Player:** `/inv`
  > `you carry: bread x5, coin x6, healing_herb x1, charcoal x1, iron_dagger x1, horseshoe x1, nails x1`
- **Player [46]:** Yeah, salt air takes some getting used to—though Maren mentioned she's been worried lately about the forest road to the south getting overgrown and quiet. Have you noticed fewer travelers coming through Thornwick too?
  **Garrick [51]:** Two coins, taken. No, I've lived here all my life; Maren's worried about the road too, but I've not seen fewer travelers yet. `[slip]`
- **Player [47]:** Well, that's reassuring at least! Hey, by the way—I found a really smooth slate-blue stone down by the river the other day for my collection. You ever find neat stuff down by the water, or are you strictly a forge-and-iron guy?
  **Garrick [52]:** I deal in iron, not stones. The river's muddy work, but I'll take that news of your find. `[ok]`
- **Player [48]:** Haha, fair enough! Say, I bought this piece of charcoal from you on my first day, and I realized I don't really have a forge to burn it in. Any chance you'd buy that charcoal back from me for 3 coins?
  **Garrick [53]:** I sold you that on day one; I don't buy charcoal back, and I've got none left anyway. You'll find no stock here until tomorrow, or sooner if a trader brings ore through with wood. `[ok]`
- **Player [49]:** Haha, fair enough—I'll keep it for a campfire on the road! I'll let you get back to your anvil. Have a good rest of the day, Garrick!
  **Garrick [54]:** Goodbye, Sam. Keep your knee warm on the road, and swing by tomorrow afternoon if you need more iron or a shoe. `[ok]`

### Day 3 — Afternoon (Elder Maren)

- **Player:** `/time`
  > `(it is now afternoon)`
- **Player:** `/talk elder`
  > `(you walk over to Elder Maren)`
- **Player [50]:** Hey Maren, good afternoon! Just got back from Garrick's forge—ended up picking up a horseshoe and some nails from him. How's your afternoon treating you?
  **Elder Maren [55]:** Good afternoon to you, friend. Garrick sends his regards for those nails and shoe. `[wrong]`
- **Player [51]:** Wait, really? I didn't realize you saw him since I left his forge just a minute ago! Anyway, I'm thinking of taking it easy for a bit and maybe exploring up the road tomorrow. Do you have any advice for a newcomer thinking about hanging around Thornwick a while?
  **Elder Maren [56]:** Ah, I see the confusion now. You are Sam, yes? `[wrong]`
- **Player [52]:** Haha, yes, Sam from Saltmere! Still the same traveler with the sore knee and the pocket full of river stones. Hey, could I grab one more loaf of bread for 2 coins to top off my pack before tomorrow morning?
  **Elder Maren [57]:** Ah, Sam from Saltmere, the same patient man with the sore knee and his stones. One loaf of bread costs two coins, will that fetch you for now? `[slip]`
- **Player [button]:** `/accept`
  > `(button: accept)`
  **Elder Maren [58]:** There you are then, Sam; that is one loaf of bread for two coins. Now rest your legs and see if the road to the south calls to you tomorrow. `[ok]`
  > `(you gave coins; you got loaf of bread)`
- **Player:** `/inv`
  > `you carry: bread x6, coin x4, healing_herb x1, charcoal x1, iron_dagger x1, horseshoe x1, nails x1`
- **Player [53]:** Thanks a bunch, Maren! I'll check out that southern forest road in the morning, and I'll swing by to say hello again soon. Take care of yourself!
  **Elder Maren [59]:** Goodbye, Sam. Safe travels on that forest road, and do look after that knee of yours before you go too far. `[ok]`
- **Player:** `stop`
  > `(game over)`
