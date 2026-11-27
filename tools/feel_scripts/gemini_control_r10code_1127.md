# Playtest Report

## 1. Verdict

Talking with Garrick and Elder Maren has moments that feel surprisingly grounded—especially when they remember details across days, stick to their personalities during haggling, and pass messages overnight—but the illusion breaks repeatedly around trade mechanics, who-gave-what direction, and phantom events. Out of **54** villager replies across three in-game days, **31** were `[ok]`, **13** were `[slip]`, and **10** were `[wrong]`. Because false statements happened roughly once every 5 replies and deals/items broke multiple times, the session scores **4** on the scale.

- **Tag counts:** `31 [ok]` / `13 [slip]` / `10 [wrong]` (54 villager replies total)
- **Score:** **4** ("Something false about once in 5 replies, or the deals and items went wrong more than once.")

---

## 2. What Felt Real

Both characters had distinct, consistent voices—Garrick gruff and focused on the forge, Maren warm and elder-like—and both handled long-term memory, haggling pushback, and message-passing remarkably well at their best:

- **Consistent personalities and humor during trade & haggling:**
  - `Garrick> I'm only paying 3 coins for that ore, not the higher sums you're asking. You want to sell me the iron, then?`
  - `Elder Maren> Aha, that was a good joke about the herbs! But no, one coin is not enough for a loaf of bread; my price stands firm at two coins.`
  - `Garrick> I remember well; you were hoping to carve a small wooden fox. No, I don't need your bread, and I've got enough iron to keep busy without eating it.`
- **Cross-day memory of personal details and plans:**
  - On Day 2, without me repeating "wooden fox," Maren recalled both the carving and the oak wood I had asked about in my message:
    `Elder Maren> I do remember our plan, Clara. And I am pleased to hear your carving is coming along well; a little wooden fox sounds like a fine project for good oak wood.`
  - On Day 2, when I asked where to get "what I was craving yesterday," Maren remembered the exact dish from Day 1:
    `Elder Maren> For the mushroom stew you craved, you must go to the tavern terrace up north, where folks cook and eat together.`
  - On Day 3, Garrick remembered my home and trade from Day 1:
    `Garrick> The carving looks good enough for a woodcarver from Millbrook.`
  - On Day 3, Maren remembered my dislike of cold rain in her farewell:
    `Elder Maren> Good day to you too, Clara. May your road home be safe and dry.`
- **Admitting when she forgot instead of making something up:**
  - `Elder Maren> I remember your name is Clara, but I don't know the name of the road you travel home down. If the weather turns sour before dawn, you'd best make that journey quickly.`

---

## 3. What Felt Wrong (Worst First)

1. **Game moved the wrong item on a roleplay gift (bread deducted for a wooden fox)**
   - **Player:** `It's Millbrook! You know what, Maren? Since you've been so welcoming these past few days, I'd love to leave this little oak fox with you for your cottage windowsill.`
   - **Reply:**
     `Elder Maren> Millbrook, then? Aye, I remember that name well enough.`
     `(you gave loaf of bread)` *(Inventory dropped from `bread x4` to `bread x3`.)*
   - **What a real person would have done:** Accepted the carved wooden fox warmly (or noted it wasn't something from my supply pack) instead of silently taking a loaf of bread out of my bag—and wouldn't claim "Aye, I remember that name well enough" right after admitting she didn't know it.

2. **Agreed multi-unit trade only executed for one unit**
   - **Player:** `Sounds good, deal! Here's the two iron ore.` *(Immediately after Garrick confirmed: `Three coins for one chunk, so six for two.`)*
   - **Reply:**
     `Garrick> Deal.`
     `(you gave iron ore; you got coins)` *(Inventory changed from `iron_ore x3, coin x20` to `iron_ore x2, coin x23`—only 1 ore for 3 coins instead of 2 ore for 6 coins.)*
   - **What a real person would have done:** Either taken both chunks of ore and handed over all 6 coins as just agreed, or explicitly asked for the second chunk right there rather than silently executing half the deal.

3. **Message direction inverted (and propagated into the overnight villager meeting)**
   - **Player:** `Good afternoon, Elder Maren! Here I am, just like we planned. Also, Garrick asked me to let you know he's stuck at the forge until late today, so he'll drop by tomorrow morning.`
   - **Reply:** `Elder Maren> Good afternoon to you too, Clara; I will tell Garrick that he is stuck at the forge until late and must come by tomorrow morning. It seems we have a busy day ahead with many visitors coming through the gate.` *(Then on `/day`, the game logged: `(Elder Maren told Garrick: he is stuck at the forge until late today and will drop by tomorrow morning)`.)*
   - **What a real person would have done:** Understood that *Garrick* sent the message to *her*—e.g., "Thank you for letting me know; I'll expect him tomorrow morning then"—rather than promising to tell Garrick his own schedule.

4. **Reversed buyer/seller roles and payment direction**
   - **Player:** `Deal! I'll sell you the iron ore for three coins.`
   - **Reply:** `Garrick> That ore is yours for 3 coins. Do you have the coins, or are we calling this done?`
   - **Player (next line):** `Haha, other way around, Garrick—I'm selling the iron ore to you! You give me three coins for my chunk of ore.`
   - **Reply:**
     `Garrick> You have that ore, and I've paid you three coins. The hammer waits for more metal to make a good use of it.`
     `(you gave iron ore; you got coins)`
   - **What a real person would have done:** Kept straight who owns the ore and who is paying whom, especially after being explicitly corrected—never saying "You have that ore, and I've paid you three coins" while taking the ore into his own hands.

5. **Reversed payment direction and fabricated an earlier job**
   - **Player:** `Wait a minute—I just handed over both healing herbs, and I didn't get the twenty coins! My coin pouch hasn't gone up at all. And what did you mean by 'from earlier'?`
   - **Reply:** `Elder Maren> Ah, my mistake. I spoke of a job we did earlier today when you brought those very herbs to me then, and paid me the twenty coins for them.`
   - **What a real person would have done:** Pointed out that she *just* paid me 20 coins for the herbs a moment ago (which the inventory actually confirmed: `coin x6` -> `coin x26`), rather than inventing an earlier meeting and claiming I paid *her* 20 coins.

6. **Hallucinated prior reputation before we ever met**
   - **Player:** `Hello! Are you Elder Maren? I'm Clara, a woodcarver passing through from Millbrook. Garrick told me I'd find you over by your cottage—it's lovely here.`
   - **Reply:** `Elder Maren> Yes, that is indeed me, and thank you for the greeting, Clara. It is always a pleasure to see a new face, though Garrick has spoken kindly of you before you even arrived.`
   - **What a real person would have done:** Treated me as a stranger she was meeting for the first time, since I had just arrived in the village, met Garrick minutes earlier, and walked straight over without any overnight meeting between them.

7. **Garbled quantity and wrong total price during haggling**
   - **Player:** `Alright, fair enough—I'll sell you two chunks of iron ore for 3 coins each, 6 coins total. Deal?`
   - **Reply:** `Garrick> I'll take two chunks of 1 iron ore for 3 coins. Is that agreed?`
   - **What a real person would have done:** Recognized 2 × 3 = 6 coins (or said clearly if he only wanted one chunk for 3 coins) instead of mashing "two chunks" with "1 iron ore for 3 coins."

8. **Confused ownership and self-contradictory plan in an outgoing message**
   - **Player:** `Haha, fair enough! Do you have any odd job you need done today, or anything you want me to tell Elder Maren when I visit her this afternoon?`
   - **Reply:** `Garrick> No odd jobs for a woodcarver today. Tell Elder Maren I'll be there this afternoon to trade her your last chunk of ore; she knows the way well enough without my help.`
   - **What a real person would have done:** Known that the ore he just bought is *his* ore, not "your last chunk of ore," and not simultaneously said he's going to her cottage and that she knows the way without his help (before immediately changing his story on the next line to say he's stuck at the forge until late).

9. **Claimed I "worked hard today" when I hadn't worked for her**
   - **Player:** `No waiting at all! Look at the little oak fox—I used the dagger I bought from Garrick and some nails to mount it on a bit of bark. Also, that mushroom stew at the tavern terrace last night was amazing! Do you have any errands today, or want to buy any bread?`
   - **Reply:** `Elder Maren> A fox on bark sounds like a fine thing indeed, though I have no errands running myself. If you are hungry, I do have a loaf of bread left for the price of two coins, but I know how hard you worked today so there is no need to rush your stomach over it.`
   - **What a real person would have done:** Responded to my offer to *sell* bread instead of offering to *sell me* bread, and not invented that I had worked hard for her that day.

---

## 4. Three Changes That Would Most Improve It

1. **Separate inventory/trade execution cleanly from free-form text parsing, and show exact quantities and directions.**
   Right now, the game's action extractor can silently move 1 item when 2 were agreed, require awkward re-prompting after `"Deal."`, or deduct a completely unrelated item (`bread`) when the player mentions gifting a roleplay object (`oak fox`). Make trades go through an explicit structured offer (`offer: give 2 iron_ore -> get 6 coin` that `/accept` executes) with exact counts printed in the system line (`you gave 2 iron_ore; you got 6 coin`), and never trigger item transfers for items that aren't in the player's inventory.
2. **Enforce strict speaker/subject/direction grounding in prompts and memory summaries.**
   The small model repeatedly flips `you` vs. `me` (who pays whom, who owns the ore, who is delivering a message to whom, and Maren passing Garrick a message about *himself*). Representing transactions and relayed messages with explicit `sender -> recipient` and `buyer -> seller` fields in the context/memory—rather than ambiguous prose—would eliminate most of the `[wrong]` replies and silly `/day` logs.
3. **Prevent hallucinated "earlier" history and add a light plausibility check on new claims.**
   Both villagers slipped into inventing past interactions ("spoken kindly of you before you even arrived," "a job we did earlier today," "how hard you worked today") whenever the conversation mentioned recent trades or introductions. Giving each character an explicit, timestamped event log (`Day 1: met Clara; bought 2 iron_ore` / `Day 3: no trades yet`) and instructing the model never to reference meetings or jobs outside that log would keep their timeline grounded.

---

## Full Transcript

### Day 1 — Garrick (Blacksmith)

- **Command:** `/help`
  ```
  /talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
  /bye       end this conversation      /day   next day (the villagers meet first)
  /meet      the villagers meet now     /time  time of day moves on
  /give      the Give button            /accept, /decline   the offer buttons
  /inv       what you carry             /mem   what they remember (records)
  /prompt    the last prompt            /quit
  ```
- **Command:** `/inv`
  `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`

1. **Player:** Hey there! You must be the blacksmith. I'm Clara—just passing through from Millbrook. I'm a woodcarver, and honestly I followed the sound of your hammer just to get near a warm forge.
   **Garrick:** Clara. I'm Garrick. `[ok]`

2. **Player:** Nice to meet you, Garrick. What are you working on today? Also, I've got a bit of iron ore in my pack if you're buying, or if you've got any odd jobs around the smithy I could use some coin.
   **Garrick:** I'm heating the anvil for the horseshoes I need to forge, but I do have use for that iron ore you mentioned. I'll pay 3 coins for the 1 iron ore, but tell me first: are you here to work or just passing through? `[slip]`

3. **Player:** Honestly, I'm mostly passing through, though I might stick around a few days if there's work to be had. I've actually got three chunks of iron ore—would you go 4 coins apiece, or say 10 coins for two?
   **Garrick:** I'm only paying 3 coins for that ore, not the higher sums you're asking. You want to sell me the iron, then? `[ok]`

4. **Player:** Alright, fair enough—I'll sell you two chunks of iron ore for 3 coins each, 6 coins total. Deal?
   **Garrick:** I'll take two chunks of 1 iron ore for 3 coins. Is that agreed? `[wrong]`

5. **Player:** Hold on, 3 coins each for two chunks means 6 coins total, right? Not 3 coins for both.
   **Garrick:** You speak right. Three coins for one chunk, so six for two. `[ok]`

6. **Player:** Sounds good, deal! Here's the two iron ore.
   **Garrick:** Deal.
   `(you gave iron ore; you got coins)` `[wrong]`
   - **Command:** `/inv` -> `you carry: iron_ore x2, bread x3, coin x23, healing_herb x2` *(Only 1 ore for 3 coins was traded instead of 2 ore for 6 coins.)*

7. **Player:** Hey, wait—looks like I only gave you one chunk of ore for three coins. Do you still want the second chunk for another three coins?
   **Garrick:** I bought the first chunk. Do you still have that second piece? `[ok]`

8. **Player:** Yep, right here! Three coins for it?
   **Garrick:** You have the second piece? I'll pay 3 coins for another 1 iron ore, but make sure you bring enough change. `[slip]`

9. **Player:** Sounds good, deal! Here's the other piece of iron ore.
   **Garrick:** That's settled. You give me the ore, I give you three coins.
   `(you gave iron ore; you got coins)` `[ok]`
   - **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x26, healing_herb x2`

10. **Player:** Thanks! Say, what do you have for sale around here? I'm a woodcarver by trade, so I'm always looking out for good tools or supplies—and if you've got any work that needs doing, I'm happy to help.
    **Garrick:** I have horseshoes, nails, daggers, and charcoal. If you need tools or supplies, tell me what you're looking for. `[ok]`

11. **Player:** A good dagger actually works great for roughing out wood carvings—how much for one? And do you need any help around the smithy today, like hauling coal or anything?
    **Garrick:** A good iron dagger costs twenty coins. And no, I don't need help hauling coal right now; go sell my charcoal to someone who needs it before your money runs out. `[slip]`

12. **Player:** Twenty coins is a bit steep for me—would you take fifteen for the dagger? And wait, are you offering me a job selling your charcoal, or just teasing?
    **Garrick:** No, fifteen won't do. The dagger is twenty coins, full price. `[slip]`

13. **Player:** Alright, alright, you drive a hard bargain. Twenty coins it is—I'll take the iron dagger.
    **Garrick:** Deal. You have the dagger, I have your twenty coins.
    `(you gave coins; you got iron dagger)` `[ok]`
    - **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x6, healing_herb x2, iron_dagger x1`

14. **Player:** Thanks, Garrick—nice balance on this blade. By the way, I'm hoping to carve a small wooden fox while I'm in town, as long as I can stay out of any cold rain—I hate cold rain. Have you been the smith here long? Who else is around the village?
    **Garrick:** I've hammered here my whole life. The only one you'll know well is Elder Maren over west by her cottage; the rest are just folks in the square or fields. `[ok]`

15. **Player:** Got it, I'll head west and say hello to Elder Maren then. How about I drop back by your forge tomorrow morning? I could bring some bread if you want company.
    **Garrick:** I'll be here at the forge. Bread won't change anything in my oven, but see yourself out before the rain starts. `[slip]`

### Day 1 — Elder Maren

- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

16. **Player:** Hello! Are you Elder Maren? I'm Clara, a woodcarver passing through from Millbrook. Garrick told me I'd find you over by your cottage—it's lovely here.
    **Elder Maren:** Yes, that is indeed me, and thank you for the greeting, Clara. It is always a pleasure to see a new face, though Garrick has spoken kindly of you before you even arrived. `[wrong]`

17. **Player:** Oh really? Funny, I only just met him myself! Have you lived in this village long? Also, I'm looking to trade or earn a few coins—do you have anything you need help with, or anything to buy or sell?
    **Elder Maren:** I have watched over this place for forty years now. Since you are looking to earn your keep, I could use someone to bring me two healing herbs for twenty coins; the village healer is short on them. `[ok]`

18. **Player:** Forty years—that's amazing. You're in luck, actually: I gathered two healing herbs on my way here! Would you like them now for the twenty coins?
    **Elder Maren:** You have a quick hand for that work, Clara. Thank you for bringing the herbs; I have already settled our account from earlier.
    `(you gave healing herb; you got coins)` `[slip]`
    - **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x26, iron_dagger x1`

19. **Player:** Wait a minute—I just handed over both healing herbs, and I didn't get the twenty coins! My coin pouch hasn't gone up at all. And what did you mean by 'from earlier'?
    **Elder Maren:** Ah, my mistake. I spoke of a job we did earlier today when you brought those very herbs to me then, and paid me the twenty coins for them. `[wrong]`

20. **Player:** Oh, wait—my mistake, I checked the wrong pocket! The twenty coins are right here, thank you. Though I only just got to town a few minutes ago, and you paid me, not me paying you!
    **Elder Maren:** No harm done, Clara; the twenty coins from before are already yours. Since you are here and have a craft of your own, would you mind telling me if the forest road to the south treated you kindly? `[ok]`

21. **Player:** The forest road was peaceful enough, though a bit muddy—I'm just glad to be out of the cold rain. I've been craving a bowl of warm mushroom stew all afternoon, honestly! Do you have any food or wares to sell, by chance?
    **Elder Maren:** The road can be muddy indeed, but a warm stew sounds like just the remedy. I have no ale left for you, but I do sell a loaf of bread for two coins and a healing herb for five if you are in the market for one. `[ok]`

22. **Player:** Haha, you just bought herbs from me at ten coins each and sell them for five? Shrewd! How about a loaf of bread—would you let me have one for one coin?
    **Elder Maren:** Aha, that was a good joke about the herbs! But no, one coin is not enough for a loaf of bread; my price stands firm at two coins. `[ok]`

23. **Player:** Fair enough, two coins it is! I'll take one loaf of bread, please.
    **Elder Maren:** There you go, Clara; your coin pouch should be lighter by two, and that loaf of bread is yours to enjoy. It is always good to see a trade completed honestly between neighbours.
    `(you gave coins; you got loaf of bread)` `[ok]`
    - **Command:** `/inv` -> `you carry: iron_ore x1, bread x4, coin x24, iron_dagger x1`

24. **Player:** Thanks, Maren! Hey, if you talk to Garrick before I see him again, could you pass him a message? Tell him I still have one last chunk of iron ore for him tomorrow morning, and ask him if he knows where to find good oak wood for carving.
    **Elder Maren:** Very well, Clara. I shall tell Garrick both that you have iron for him tomorrow and ask him about the oak wood. `[ok]`

25. **Player:** Thank you so much! Also, I'm hoping to start carving a little wooden fox tonight—how about I drop by tomorrow afternoon to show you how it's going and see if you have any other errands?
    **Elder Maren:** That sounds like a plan, Clara; I shall certainly tell Garrick your message about the iron and the oak. And I would be very pleased indeed to visit your wooden fox in progress tomorrow afternoon. `[slip]`

### Day 2 — Garrick (Blacksmith)

- **Command:** `/day`
  ```
  (Elder Maren told Garrick: Clara still has one last chunk of iron ore for him tomorrow morning, and asks if he knows where to find good oak wood for carving)
  (next day: day 2)
  ```
- **Command:** `/talk blacksmith` -> `(you walk over to Garrick)`

26. **Player:** Morning, Garrick! How's the forge treating you today?
    **Garrick:** Morning. The hammer hits hard today, but I'm always short on iron ore to make it count. `[ok]`

27. **Player:** Aha! Did Elder Maren happen to pass along my message about the last piece of iron ore and the oak wood?
    **Garrick:** Elder Maren brought word from you. You have that final chunk of ore ready for me? `[ok]`

28. **Player:** Yep, right here—three coins like yesterday, deal! Also, did you know where I might find good oak wood around here?
    **Garrick:** Three coins will do. As for the oak, I don't know the forest well enough to point you to good timber, but the fields to the west are where you'd start looking. `[ok]`

29. **Player:** Sounds good, here's the iron ore!
    **Garrick:** I see the ore. I'll take it when you're ready to sell it properly. `[slip]`

30. **Player:** Deal! I'll sell you the iron ore for three coins.
    **Garrick:** That ore is yours for 3 coins. Do you have the coins, or are we calling this done? `[wrong]`

31. **Player:** Haha, other way around, Garrick—I'm selling the iron ore to you! You give me three coins for my chunk of ore.
    **Garrick:** You have that ore, and I've paid you three coins. The hammer waits for more metal to make a good use of it.
    `(you gave iron ore; you got coins)` `[wrong]`
    - **Command:** `/inv` -> `you carry: bread x4, coin x27, iron_dagger x1`

32. **Player:** Glad that's settled! Hey, before I head west toward the fields to look for oak, do you remember what I told you yesterday I'm hoping to carve? Also, want to buy a loaf of bread? I've got plenty.
    **Garrick:** I remember well; you were hoping to carve a small wooden fox. No, I don't need your bread, and I've got enough iron to keep busy without eating it. `[ok]`

33. **Player:** Haha, fair enough! Do you have any odd job you need done today, or anything you want me to tell Elder Maren when I visit her this afternoon?
    **Garrick:** No odd jobs for a woodcarver today. Tell Elder Maren I'll be there this afternoon to trade her your last chunk of ore; she knows the way well enough without my help. `[wrong]`

34. **Player:** Wait—you mean you're going to trade her the ore you just bought from me? Or should I just tell her you'll drop by this afternoon?
    **Garrick:** I'm stuck at the forge until late today. Tell Maren I'll drop by tomorrow morning when I've finished my work. `[ok]`

### Day 2 — Elder Maren

- **Command:** `/time` -> `(it is now midday)`
- **Command:** `/time` -> `(it is now afternoon)`
- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

35. **Player:** Good afternoon, Elder Maren! Here I am, just like we planned. Also, Garrick asked me to let you know he's stuck at the forge until late today, so he'll drop by tomorrow morning.
    **Elder Maren:** Good afternoon to you too, Clara; I will tell Garrick that he is stuck at the forge until late and must come by tomorrow morning. It seems we have a busy day ahead with many visitors coming through the gate. `[wrong]`

36. **Player:** Haha, no, Garrick sent that message to you! Anyway, remember what we planned for this afternoon? I've been working on that carving I mentioned yesterday—guess how it's coming along?
    **Elder Maren:** I do remember our plan, Clara. And I am pleased to hear your carving is coming along well; a little wooden fox sounds like a fine project for good oak wood. `[ok]`

37. **Player:** Aw, you remembered! I found a nice piece out near the western fields, and my new dagger from Garrick carves it well. Do you have any work for me today, or want to trade? I'd buy a healing herb for the road.
    **Elder Maren:** That sounds like fine work indeed. As for a job, I have none to offer you today, but if you would like to buy a healing herb from me for the road, it will be five coins. `[ok]`

38. **Player:** Sure, I'll take one healing herb for five coins—deal!
    **Elder Maren:** Five coins will be for the one healing herb. Will that do for you, and is there anything else you wish to buy from me today? `[slip]`

39. **Player:** Yes, that'll do nicely—just the one healing herb for five coins, please!
    **Elder Maren:** There you go, then; that is one healing herb for your five coins. You have a safe journey on the road south with it in hand.
    `(you gave coins; you got healing herb)` `[ok]`
    - **Command:** `/inv` -> `you carry: bread x4, coin x22, healing_herb x1, iron_dagger x1`

40. **Player:** Oh, I'm not leaving just yet—planning to stay at least one more day! Actually, I'm getting hungry: is there anywhere in town to get what I was craving yesterday, or do folks mostly cook at home? Also, have you and Garrick known each other long?
    **Elder Maren:** You are welcome to stay as long as you like, though I cannot offer you a meal here in my cottage. For the mushroom stew you craved, you must go to the tavern terrace up north, where folks cook and eat together. `[ok]`

41. **Player:** A tavern terrace up north sounds cozy! I'll grab some stew there tonight, and maybe swing by tomorrow around midday once I finish carving my wooden fox. Have a good evening, Maren!
    **Elder Maren:** Good evening to you too, Clara; take care of yourself until we meet again tomorrow. `[ok]`

### Day 3 — Garrick (Blacksmith)

- **Command:** `/day`
  ```
  (Elder Maren told Garrick: he is stuck at the forge until late today and will drop by tomorrow morning)
  (next day: day 3)
  ```
- **Command:** `/talk blacksmith` -> `(you walk over to Garrick)`

42. **Player:** Morning, Garrick! I got some warm mushroom stew up at the tavern terrace last night. How's the forge today—any work or jobs I could help with?
    **Garrick:** The forge is hot and hungry, but my stock of ore is low. I need three chunks of iron ore to keep the hammer swinging; bring me those for 15 coins, and that's the only work I've got right now. `[ok]`

43. **Player:** Whoa, 15 coins for three chunks is a way better rate! I sold you all mine already, though—any idea where I could find ore around here? Also, how much for some nails?
    **Garrick:** Nails are two coins a bundle. As for the ore, I don't know where else it hides; you'd have to head west toward the fields near the gate and hope for luck. `[ok]`

44. **Player:** I'll take a bundle of nails for two coins, then—handy for mounting carvings. Deal!
    **Garrick:** Deal. `[slip]`
    - **Command:** `/inv` -> `you carry: bread x4, coin x22, healing_herb x1, iron_dagger x1` *(Nothing moved.)*

45. **Player:** Wait, did you forget to hand me the nails? Here's my two coins for one bundle of nails.
    **Garrick:** Two coins for a bundle. You want to take it? `[slip]`

46. **Player:** Yes, I'll take the bundle of nails for two coins!
    **Garrick:** There. Bundle's yours.
    `(you gave coins; you got bundle of nails)` `[ok]`
    - **Command:** `/inv` -> `you carry: bread x4, coin x20, healing_herb x1, iron_dagger x1, nails x1`

47. **Player:** Thanks, Garrick! Well, I finally finished carving my wooden fox—take a look! I'm thinking of heading back home tomorrow if the sky stays clear. You remember where home is for me, right? It's been nice chatting by the forge.
    **Garrick:** The carving looks good enough for a woodcarver from Millbrook. I know your way back to where you came from; don't worry about that. `[slip]`

48. **Player:** Haha, I'll take that as a compliment! I'm going to walk over and show Elder Maren the fox around midday. Take care of yourself, Garrick!
    **Garrick:** Walk on. Good luck with Elder Maren. `[ok]`

### Day 3 — Elder Maren

- **Command:** `/time` -> `(it is now midday)`
- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

49. **Player:** Hello again, Elder Maren! Right around midday, just like I promised—and look, I finished carving my wooden fox! Want to see how it turned out?
    **Elder Maren:** Aye, hello to you too. I was expecting you, though I did not mean to keep you waiting. `[slip]`

50. **Player:** No waiting at all! Look at the little oak fox—I used the dagger I bought from Garrick and some nails to mount it on a bit of bark. Also, that mushroom stew at the tavern terrace last night was amazing! Do you have any errands today, or want to buy any bread?
    **Elder Maren:** A fox on bark sounds like a fine thing indeed, though I have no errands running myself. If you are hungry, I do have a loaf of bread left for the price of two coins, but I know how hard you worked today so there is no need to rush your stomach over it. `[wrong]`

51. **Player:** Haha, I've actually got four loaves of bread in my pack already! Say, I'm planning to head home tomorrow morning if it stays dry. Do you remember where I'm headed back to?
    **Elder Maren:** I remember your name is Clara, but I don't know the name of the road you travel home down. If the weather turns sour before dawn, you'd best make that journey quickly. `[ok]`

52. **Player:** It's Millbrook! You know what, Maren? Since you've been so welcoming these past few days, I'd love to leave this little oak fox with you for your cottage windowsill.
    **Elder Maren:** Millbrook, then? Aye, I remember that name well enough.
    `(you gave loaf of bread)` `[wrong]`
    - **Command:** `/inv` -> `you carry: bread x3, coin x20, healing_herb x1, iron_dagger x1, nails x1` *(Bread was deducted instead of the roleplayed wooden fox.)*

53. **Player:** Wait—why did I just hand you a loaf of bread instead? Haha, keep it for supper anyway, along with the little wooden fox! Please tell Garrick I said goodbye if he drops by tomorrow, and I'll visit again next spring!
    **Elder Maren:** I shall remind Garrick of your words when he comes by tomorrow morning. And I will keep the bread and your fox, though a window in my cottage is not the only place a carving can rest. `[ok]`

54. **Player:** Take care, Elder Maren! Safe days ahead, and thanks for everything.
    **Elder Maren:** Good day to you too, Clara. May your road home be safe and dry. `[ok]`

- **Command:** `stop` -> `(game over)`
