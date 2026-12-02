# Village Prototype Playtest Report

## 1. Verdict & Score

**Verdict:** Talking with Garrick and Elder Maren often feels surprisingly grounded—their voices are distinct, trades and inventory math work cleanly, and they genuinely pass messages between each other overnight. However, the illusion breaks regularly under sustained conversation: both villagers frequently dodge questions, recite past transaction logs like a ledger, repeat earlier replies verbatim, and by Day 4–6 start mixing up who promised what to whom and who passed which message. It feels like a promising prototype with real social memory underneath, but not yet like talking to real people for more than a few turns at a time.

**Tag counts (56 villager replies):**
- `[ok]`: 30
- `[slip]`: 20
- `[wrong]`: 6

**Score:** **5.8 / 10** (6 `[wrong]` replies out of 56 is about 1 in 9.3 replies—just shy of the "once in 10 replies" mark for 6, with deals and items working reliably).

---

## 2. What Felt Real

- **Distinct voices and warm social moments:**
  - `Elder Maren> Good, Lina; I'll be here. Until then.`
  - `Elder Maren> Goodnight, Lina. May the road treat you kindly.`
  - `Elder Maren> No word for him today, dear one. Mind your journey to Millhaven, and take care of yourself.`
  - `Garrick> No, I won't buy it. Are you hungry, then?`
  - `Garrick> Nothing for you today. Get that axle fixed, and head up to Millhaven.`
- **World-building and character continuity:**
  - `Elder Maren> I'll tell Garrick when I see him. Forty years I've been elder of Thornwick; I was the village healer before that.`
  - `Garrick> I need a bit more ore, then, but you have none on hand. See Maren, then come by when you can.`
- **Actual overnight message passing:** When I asked Maren to tell Garrick I was still hunting for iron ore, or asked Garrick to ask Maren about spare iron, they actually exchanged those messages overnight and reported them back the next day.
- **Clean, accurate trades:** Every `/accept` and `/give` moved the exact right items and coins (20 -> 35 -> 55 -> 53 -> 45 -> 46 coins; 3 ore out, 2 herbs out, 1 bread bought, 1 horseshoe bought, 1 bread sold).

---

## 3. What Felt Wrong (Worst First)

1. **Reversing a completed deal and inventing a promise (Day 4 midday)**
   - **Player:** `Hello Elder Maren! Back at midday like I promised. How's your day going? By any chance do you have any spare rope or leather straps I could buy, or any errands you need run today?`
   - **Reply:** `Elder Maren> I can't get rope or leather straps for you; I don't have them to sell or run errands for. You told me you'd let Garrick know you'd swing by the forge this afternoon, and that I needed two healing herbs brought to me with twenty coins when you did.`
   - **What a real person would have done:** Maren had asked *me* for 2 healing herbs for 20 coins on Day 1, and I had already delivered them and been paid. A real person would never say "you told me... that I needed two healing herbs brought to me with twenty coins," nor bring up yesterday's afternoon forge visit as a current plan.

2. **Repeating a stale, cancelled reply verbatim on a later day (Day 5 afternoon)**
   - **Player:** `Wait, I'm Lina! You told me two days ago to head up to Millhaven once my axle's fixed! And I promised Maren I'd swing by her place this evening. Forge keeping you busy today?`
   - **Reply:** `Garrick> Aye, I'll tell Maren about the rope and leather straps. No meeting tomorrow afternoon; just tell me what you need to ask her.`
   - **What a real person would have done:** This was a word-for-word repeat of his Day 4 evening reply—even though I had already told him on Day 4 evening not to bother asking Maren about rope and straps, and I had just asked him if the forge was keeping him busy today. A real blacksmith would answer about his day at the forge and wouldn't bring up a cancelled errand from yesterday.

3. **Denying everything he knew about me and misattributing a promise (Day 5 afternoon)**
   - **Player:** `Afternoon, Garrick! Maren told me she's been elder of Thornwick for forty years. How long have you been running the forge here? Oh, and do you remember my name and where I'm headed once my cart's fixed?`
   - **Reply:** `Garrick> I only know that you plan to swing by this evening.`
   - **What a real person would have done:** Garrick knew my name (Lina), my broken axle, my destination (Millhaven—he told me to head up there on Day 3), and our past trades. Moreover, I had promised *Maren* I'd visit *her* this evening, not Garrick. A real person would answer how long they'd run the forge and say "You're Lina, heading to Millhaven once that axle's sorted."

4. **Getting backwards who passed the message to whom (Day 6 morning)**
   - **Player:** `Morning, Garrick! I'm hitting the road for Millhaven today—the horseshoe splint held up! Thanks for the ore job and the horseshoe. Did Maren pass along my message to you?`
   - **Reply:** `Garrick> Morning, Lina. I passed your message to Maren, and she knows you're going to try patching the cart axle yesterday afternoon so you can head for Millhaven today.`
   - **What a real person would have done:** Maren was the one who told Garrick that message overnight, not the other way around. A real person would say, "Aye, Maren told me you were patching the axle yesterday so you could head out today."

5. **Flipping a question into a statement (Day 4 evening)**
   - **Player:** `Actually, since I already asked her about the rope and straps, you don't need to bother! Instead, if you see her tonight, could you ask her if there's a wainwright in the next village over?`
   - **Reply:** `Garrick> All right, I'll tell Maren there is a wainwright in the next village over when I see her.`
   - **What a real person would have done:** A real person would say "I'll ask her if there's a wainwright in the next village over," not "I'll tell Maren there is a wainwright." (Interestingly, the overnight log showed the system itself stored it as a question, so only Garrick's spoken reply got it backwards.)

6. **Citing a fulfilled promise as still pending (Day 4 evening)**
   - **Player:** `Evening, Garrick! Back like I promised. I asked Maren myself at midday, and she doesn't have any spare rope or leather straps either. Anything else you need from me tonight, or any word you want me to take her tomorrow morning?`
   - **Reply:** `Garrick> Nothing from me, and no work for you tonight. You told me you'd swing by tomorrow morning when the forge is hot.`
   - **What a real person would have done:** I made that "tomorrow morning" promise on Day 3 afternoon, fulfilled it on Day 4 morning, and was now visiting on Day 4 evening as promised that morning. A real person wouldn't quote yesterday's already-fulfilled morning promise back to me as if it were for Day 5.

---

## 4. Three Changes That Would Most Improve It

1. **Prune or resolve old promises and messages once they're fulfilled or expired.** Both villagers kept quoting Day 2/3 messages ("still hunting for iron ore," "spare iron or old tools," "swing by tomorrow morning") days after they were resolved. Marking promises and relayed messages as `done`/`expired` once the time passes or the player follows up would stop the uncanny time-warp repeats.
2. **Stop villagers from dumping raw transaction logs and verbatim message strings.** Replies like *"2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 loaf of bread from me for 2 coins"* or *"Garrick told me is there a wainwright..."* immediately expose the underlying database. Prompting or formatting memory into natural summaries—and only referencing past trades when relevant—would make them sound human.
3. **Require the villager to actually answer the player's current question before triggering trade offers or memory recaps.** On Day 1, both villagers completely ignored my introduction and jumped straight to quest buttons, and throughout the week they often ignored direct questions (about work, the forge, or apologies for missed visits) to recite old state. Also, don't show `[Accept] [Decline]` buttons unless the villager's text actually states an offer (like Maren's silent bread offer on Day 5 evening).

---

## 5. Full Session Transcript

```text
> python play.py start blacksmith
== Garrick (village-teach). /help for commands.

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

Player> Morning! I'm Lina, a tinker's apprentice passing through. My cart's axle cracked on the north road, so I'm stuck here a few days. Need any extra hands around the forge, or any errands run?
Garrick> 3 iron ore for 15 coins will do for the ore. Will you bring it?
   [Accept] [Decline]
[slip]

Player> /accept
   (button: accept)
Garrick> Good. Bring me the 3 iron ore when you can.
   [Give]
[ok]

Player> /give
   (button: give)
Garrick> That's all of it. Here's your 15 coins. Useful with your hands?
   (you gave iron ore; you got coins)
[ok]

Player> Pretty handy, yeah! I'm Lina, by the way. I'm heading over to see Maren the elder in a bit. Do you have any message you want me to pass along to her? I can come back here this evening with her answer.
Garrick> No message, mind. See Maren, and mind the ore outcrop by the gate when you pass.
[ok]

Player> Alright, I'll keep an eye out for the outcrop. I'll swing back by this evening before dark to check in, in case you think of anything.
Garrick> Good. Mind the ore outcrop by the gate when you pass.
[slip]

> /talk elder
   (you walk over to Elder Maren)

Player> Hello Elder Maren! I'm Lina, a tinker's apprentice. My cart's axle broke on the north road, so I'm staying in the village a few days. I just helped Garrick with some iron ore. Do you need any errands run, or any word sent back to him?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?
   [Accept] [Decline]
[slip]

Player> /accept
   (button: accept)
Elder Maren> Thank you, Lina. Bring me the 2 healing herbs when you have them.
   [Give]
[ok]

Player> /give
   (button: give)
Elder Maren> Here's your 20 coins. That's all of it; thank you, Lina.
   (you gave healing herb; you got coins)
[ok]

Player> Glad to help! I promised Garrick I'd swing back by his forge this evening before dark. Is there anything you'd like me to tell him, or anything you two are working on?
Elder Maren> No word for him, thank you. How did your journey here go, by the road you came?
[ok]

Player> Rough! Hit a deep rut on the north road and cracked my cart's axle. Do you think Garrick could forge a new iron bracket for it? Also, I'll check back in with you tomorrow morning to see if you need anything else.
Elder Maren> The iron bracket is not something I can forge for you, I'm afraid. How about the river, then?
[slip]

> /time
   (it is now midday)
> /time
   (it is now afternoon)
> /time
   (it is now evening)
> /talk blacksmith
   (you walk over to Garrick)

Player> Evening, Garrick! Came back like I promised. Maren didn't have any word for you, though she was glad for some herbs I brought her. By the way, could you forge an iron bracket for my cart's cracked axle, and what would you charge?
Garrick> Nothing to send Maren. I neither sell nor buy healing herbs, and they have no price.
[slip]

Player> Oh, no, I meant the iron bracket for my cart's axle! Can you forge one of those, or do you need more iron ore first?
Garrick> I don't sell iron ore, but I buy it for 3 coins each. I can forge the bracket if I have the ore.
[ok]

Player> How much ore do you need for the bracket? I'm going to see Maren in the morning, and then I'll come back here around midday to check in with you.
Garrick> I need a bit more ore, then, but you have none on hand. See Maren, then come by when you can.
[ok]

--- DAY 2 ---

> /day
   (next day: day 2)
> /talk elder
   (you walk over to Elder Maren)

Player> Good morning, Elder Maren! Back like I promised. Did you happen to talk with Garrick since yesterday? I'm curious what he told you or if you two need any help today.
Elder Maren> Morning, Lina. I have no work for you today, I'm afraid.
[slip]

Player> No worries! Did Garrick mention anything to you about my cart, or about needing more iron ore? I'm heading over to see him at midday.
Elder Maren> Garrick hasn't told me anything about you. No, he has not mentioned either to me.
[ok]

Player> Got it. Well, if you run into him, tell him I'm still hunting for iron ore for my cart's axle! Want me to bring you anything from the forge, or should I just check back with you this evening?
Elder Maren> I'll tell Garrick when I see him. As for the forge, you've nothing to give me; I think you should check back with me this evening.
[ok]

Player> Sounds good, I'll swing back by this evening!
Elder Maren> Good, Lina; I'll be here. Until then.
[ok]

> /time
   (it is now midday)
> /talk blacksmith
   (you walk over to Garrick)

Player> Hey Garrick, it's midday—here like I promised! Just came from Maren's. Have you talked with her lately, or do you have any work for me today? Still trying to figure out how to get ore for that cart bracket.
Garrick> Maren hasn't told me anything about you. Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. No word from Maren; I haven't spoken to her about you.
[slip]

Player> Gotcha. Well, do you have any jobs for me today? Or anything you need carried over to Maren? I've got some fresh bread in my pack too if you're hungry.
Garrick> No work for you today.
   [Give]
[ok]

Player> Fair enough. Want to buy a loaf of bread for a couple coins? I've got three in my pack.
Garrick> No, I won't buy it. Are you hungry, then?
   [Give]
[ok]

Player> A little, yeah! Hey, if you see Maren tonight, could you ask her if there's any spare iron or old tools lying around the village I could buy for my cart? I'll swing by your forge again tomorrow afternoon.
Garrick> I'll tell Maren when I see her. Swing by tomorrow afternoon.
   [Give]
[ok]

--- DAY 3 ---

> /day
   (Elder Maren told Garrick: Lina is still hunting for iron ore for the cart's axle)
   (Garrick told Elder Maren: Lina asks if there is any spare iron or old tools lying around the village that Lina could buy for the cart)
   (next day: day 3)
> /talk elder
   (you walk over to Elder Maren)

Player> Morning, Elder Maren! Oh gosh, I'm so sorry—I promised I'd come back yesterday evening and I completely lost track of time and slept right through. Did you get a chance to talk with Garrick? What did he tell you?
Elder Maren> I passed your message to Garrick. He told me you ask if there is any spare iron or old tools lying around the village that you could buy for the cart.
[slip]

Player> Thanks for passing that along! So, do you know of any spare iron or old tools around the village? And did Garrick ask anything of you, or have you got any errands for me today?
Elder Maren> I passed your message to Garrick; he told me you ask if there is any spare iron or old tools lying around the village that you could buy for the cart. I neither sell nor buy ore, so I can't ask you to run an errand today.
[slip]

Player> Fair enough! Do you need any bread or other supplies today? Also, I promised Garrick I'd swing by his forge this afternoon—anything you want me to tell him?
Elder Maren> Loaf of bread is 2 coins each. I wouldn't ask you to tell him anything; go and tell him how the ore went with the cart's axle.
   [Accept] [Decline]
[ok]

Player> /accept
   (button: accept)
Elder Maren> You've bought 1 loaf of bread from me for 2 coins. Use it well.
   (you gave coins; you got loaf of bread)
[ok]

Player> Thanks, Elder Maren! I'll check in with you tomorrow morning. Have a good rest of the day!
Elder Maren> Goodbye, Lina. Rest well this evening.
[ok]

> /time
   (it is now midday)
> /time
   (it is now afternoon)
> /talk blacksmith
   (you walk over to Garrick)

Player> Afternoon, Garrick! Made it back when I said I would. I just saw Maren earlier—did you two talk about my cart's axle, and what did she tell you?
Garrick> I passed your message to Maren. Maren told me you are still hunting for iron ore for the cart's axle.
[ok]

Player> Yeah, I haven't had much luck finding ore yet. Do you happen to have any scrap iron or an old horseshoe around the forge I could buy to patch the axle, or any odd jobs I could do for you today?
Garrick> I don't sell iron ore, but I buy it for 8 coins each. I have horseshoe of horseshoes, each for 8 coins each; I can't promise any jobs or scrap iron.
   [Accept] [Decline]
[slip]

Player> /accept
   (button: accept)
Garrick> I've sold you 1 horseshoe for 8 coins, and it's yours now.
   (you gave coins; you got horseshoe)
[ok]

Player> Awesome, thanks! Think you could hammer this horseshoe flat into a bracket for my axle tomorrow morning? Once my cart is fixed, I'm heading north to Millhaven to deliver some pots for my master.
Garrick> Nothing for you today. Get that axle fixed, and head up to Millhaven.
[ok]

Player> Will do! I'll swing by tomorrow morning when your forge is hot, just in case. Want me to pass any word to Maren? I might stop by her place this evening.
Garrick> Nothing for Maren. Go get that axle sorted, and I'll be at the forge when you come by.
[ok]

> /time
   (it is now evening)
> /talk elder
   (you walk over to Elder Maren)

Player> Evening, Elder Maren! Good news—Garrick sold me a horseshoe for 8 coins, so I think I can use it to splint my cart's axle! Once it's fixed, I'm heading north to Millhaven. Do you have any message for Garrick, or anything you need me to carry for you?
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 loaf of bread from me for 2 coins. No message for Garrick, and nothing I need you to carry.
[slip]

Player> Haha, you've got a good memory for numbers! Any advice for the north road to Millhaven? Oh, and I'm seeing Garrick tomorrow morning—sure you don't want me to tell him anything?
Elder Maren> Be careful on the north road; I will keep your secret to myself. I wouldn't mind, but I can't say for sure what Garrick would think.
[slip]

Player> Wait, what secret? I just meant my trip to Millhaven! Anyway, I'll check back in with you tomorrow around midday. Goodnight, Elder Maren!
Elder Maren> Goodnight, Lina. May the road treat you kindly.
[ok]

--- DAY 4 ---

> /day
   (next day: day 4)
> /talk blacksmith
   (you walk over to Garrick)

Player> Morning, Garrick! Here like I promised. Did you see Maren at all, and do you have any work for me today? Also, could we hammer out that horseshoe I bought yesterday so it fits my cart's axle?
Garrick> Horseshoe is 8 coins each. I passed your message to Maren. Maren told me you are still hunting for iron ore for the cart's axle. Yesterday, you bought 1 horseshoe from me for 8 coins.
   [Accept] [Decline]
[slip]

Player> /decline
   (button: decline)
Garrick> Fine, keep your coins. I've still got the forge running, and the ore is still low.
[ok]

Player> Oh, if your ore is still low, do you want me to go look for some? How many iron ore do you need, and what'll you pay? Also, I'm seeing Maren at midday—anything I should tell her?
Garrick> No work for you now. I need a bit more ore, but I don't know how much I need, so I can't say.
[slip]

Player> Alright! If you see Maren tonight, could you ask her if she has any spare rope or leather straps? I'm going to try strapping this horseshoe onto my cart's axle today. I'll swing back by your forge this evening!
Garrick> I'll tell Maren Maren has any spare rope or leather straps when I see her. Aye, I will ask her about spare rope or leather straps when I see her.
[slip]

> /time
   (it is now midday)
> /talk elder
   (you walk over to Elder Maren)

Player> Hello Elder Maren! Back at midday like I promised. How's your day going? By any chance do you have any spare rope or leather straps I could buy, or any errands you need run today?
Elder Maren> I can't get rope or leather straps for you; I don't have them to sell or run errands for. You told me you'd let Garrick know you'd swing by the forge this afternoon, and that I needed two healing herbs brought to me with twenty coins when you did.
[wrong]

Player> Wait, I already brought you those two healing herbs on my first day here, remember? You paid me 20 coins for them! And I did visit Garrick yesterday afternoon. Did he mention anything to you about me?
Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. I passed your message to Garrick. Garrick told me you ask if there is any spare iron or old tools lying around the village that you could buy for the cart.
[slip]

Player> Right, glad we're on the same page! Well, I'm going to head back to Garrick's forge this evening. Talk to you tomorrow morning!
Elder Maren> Goodbye, Lina. I hope your evening at the forge goes well.
[ok]

> /time
   (it is now afternoon)
> /time
   (it is now evening)
> /talk blacksmith
   (you walk over to Garrick)

Player> Evening, Garrick! Back like I promised. I asked Maren myself at midday, and she doesn't have any spare rope or leather straps either. Anything else you need from me tonight, or any word you want me to take her tomorrow morning?
Garrick> Nothing from me, and no work for you tonight. You told me you'd swing by tomorrow morning when the forge is hot.
[wrong]

Player> Oh, that was yesterday when I said that—I did come by this morning, and then tonight! Do you want me to check in with you tomorrow afternoon instead, after I see Maren?
Garrick> Aye, I'll tell Maren about the rope and leather straps. No meeting tomorrow afternoon; just tell me what you need to ask her.
[ok]

Player> Actually, since I already asked her about the rope and straps, you don't need to bother! Instead, if you see her tonight, could you ask her if there's a wainwright in the next village over?
Garrick> All right, I'll tell Maren there is a wainwright in the next village over when I see her.
[wrong]

--- DAY 5 ---

> /day
   (Garrick told Elder Maren: is there a wainwright in the next village over)
   (next day: day 5)
> /talk elder
   (you walk over to Elder Maren)

Player> Good morning, Elder Maren! Back like I promised. Did Garrick pass along my question about a wainwright in the next village over? And do you have any work for me today?
Elder Maren> I passed your message to Garrick. Garrick told me is there a wainwright in the next village over; and you ask if there is any spare iron or old tools lying around the village that you could buy for the cart.
[slip]

Player> Right, but do you actually know if there's a wainwright in the next village over? And do you have any errands for me today?
Elder Maren> I cannot say whether there is a wainwright in the next village over. I have no errands for you today.
[ok]

Player> Okay, no problem. How long have you been elder of this village, by the way? Also, if you see Garrick, tell him I'm going to try patching my cart axle this afternoon so I can head for Millhaven tomorrow. I'll swing by this evening!
Elder Maren> I'll tell Garrick when I see him. Forty years I've been elder of Thornwick; I was the village healer before that.
[ok]

> /time
   (it is now midday)
> /time
   (it is now afternoon)
> /talk blacksmith
   (you walk over to Garrick)

Player> Afternoon, Garrick! Maren told me she's been elder of Thornwick for forty years. How long have you been running the forge here? Oh, and do you remember my name and where I'm headed once my cart's fixed?
Garrick> I only know that you plan to swing by this evening.
[wrong]

Player> Wait, I'm Lina! You told me two days ago to head up to Millhaven once my axle's fixed! And I promised Maren I'd swing by her place this evening. Forge keeping you busy today?
Garrick> Aye, I'll tell Maren about the rope and leather straps. No meeting tomorrow afternoon; just tell me what you need to ask her.
[wrong]

Player> Alright, Garrick, I'm heading over to Maren's for the evening. Take care!
Garrick> Take care, Lina.
[ok]

> /time
   (it is now evening)
> /talk elder
   (you walk over to Elder Maren)

Player> Evening, Elder Maren! Back like I promised. I was just over at Garrick's—he seemed a bit distracted today, kept talking about rope and straps. How are you doing this evening? Still have any need for a fresh loaf of bread, or anything else before I turn in?
Elder Maren> Evening, Lina. I'm well, thank you; how has your day treated you?
   [Accept] [Decline]
[slip]

Player> Not bad! I got the horseshoe strapped onto my cart's axle as best I could, so I think it'll hold to Millhaven. Oh, did you have an offer for me, or were you just asking how my day went?
Elder Maren> I offered to buy 1 loaf of bread from you for 1 coin. Will you take it?
   [Accept] [Decline]
[slip]

Player> /accept
   (button: accept)
Elder Maren> There, thank you: 1 loaf of bread for me, and 1 coin for you. I'm glad the axle will hold for Millhaven; rest now.
   (you gave loaf of bread; you got coins)
[ok]

--- DAY 6 ---

> /day
   (Elder Maren told Garrick: Lina is going to try patching the cart axle this afternoon so Lina can head for Millhaven tomorrow)
   (next day: day 6)

Player> Morning, Elder Maren! Today's the day—I'm hitching up the cart and heading north to Millhaven. Thank you for all your help in Thornwick! Any last message you want me to pass along to Garrick before I go?
Elder Maren> No word for him today, dear one. Mind your journey to Millhaven, and take care of yourself.
[ok]

> /talk blacksmith
   (you walk over to Garrick)

Player> Morning, Garrick! I'm hitting the road for Millhaven today—the horseshoe splint held up! Thanks for the ore job and the horseshoe. Did Maren pass along my message to you?
Garrick> Morning, Lina. I passed your message to Maren, and she knows you're going to try patching the cart axle yesterday afternoon so you can head for Millhaven today.
[wrong]

Player> Haha, I think Maren was the one who told you! Either way, take care of yourself, Garrick. Maybe I'll pass through Thornwick again on my way back south!
Garrick> No, I won't send that. I'll tell her you're heading for Millhaven and may pass through again; I won't mention anything myself.
[slip]

> /inv
   you carry: bread x3, coin x46, horseshoe x1
> python play.py stop
(game over)
```


(model: village-teach; player: gemini)
