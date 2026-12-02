# Playtest Report: Thornwick Village Prototype

## 1. Verdict

Talking with Garrick and Elder Maren felt surprisingly grounded and consistent across four in-game days—they tracked every trade, remembered my name and goal once told, and carried small conversational threads like the muddy south road and Maren's supper. However, their illusion breaks when they fall back on robotic guardrails ("we've agreed on no plan between us", "Maren hasn't told me anything about you"), dodge multi-part questions, or get confused about who is carrying a message for whom.

- **Tag counts:** `ok`: 38 | `slip`: 12 | `wrong`: 2 (52 villager replies total; 1 wrong in 26 replies)
- **Score:** **8.2 / 10** (between 8 and 9 by the 2/52 wrong rate, tempered slightly by the repeated false message claim and 12 stiff/dodging slips)

## 2. What Felt Real

- **Playful reaction to a real mix-up:** When Garrick mistakenly told Maren he had a message for her, Maren reacted like a real neighbor who had actually seen him:
  > Elder Maren> Ah, that explains why he looked so serious about it! No, I have no work for you today, thank you kindly, though I appreciate the offer.
- **Natural admission of forgetting:** Instead of hallucinating or reciting a database entry, Maren owned up to forgetting why I came to Thornwick:
  > Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. As for what brought you to Thornwick, I'm afraid my old memory fails me - I only recall you arriving the other day.
- **Grounded, in-character personality and small talk:** Garrick's reaction to my declining his 20-coin dagger and Maren's comment about her bread both felt human and unscripted:
  > Garrick> Fair enough. I've got iron to heat anyway. You think folks still care about honest work, or is that just me?
  >
  > Elder Maren> Thank you: 2 loaves of bread for me, and 2 coins (1 each) for you. It'll make a far better supper than the meal I had earlier, I can tell you.
- **Helpful world details:** Both villagers gave consistent, atmospheric advice about the world when asked:
  > Elder Maren> If you take the south road, watch your step on the old rotting bridge over the brook, and keep an eye out for wolves.

## 3. What Felt Wrong (Worst First)

1. **Repeating a false claim about passing my message even after admitting the mistake (Day 4 morning)**
   - **My line:** `Morning, Garrick! Made it over first thing like I promised. Did you happen to talk with Elder Maren, or have any work for me today?`
   - **Reply:** `Garrick> I passed your message to Maren. Maren hasn't told me anything about you. Morning.`
   - **What a real person would have done:** Never claim "I passed your message to Maren" when I never gave him a message—especially after we explicitly cleared up that misunderstanding the day before (and he said "My mistake, then."). A real person would say they hadn't spoken to her since yesterday, or mention that they'd cleared things up.

2. **First instance of the false message claim (Day 3 morning)**
   - **My line:** `Morning, Garrick! I just came from Elder Maren's, and she told me you stopped by looking very serious and told her you had a message for her! What did she say to you?`
   - **Reply:** `Garrick> Morning. I passed your message to Maren, and she didn't say much - nothing about you, at any rate.`
   - **What a real person would have done:** Realized he'd misheard me the night before ("Oh, wait—you *didn't* have a message for her? No wonder she looked confused!"), rather than insisting it was *my* message he passed along.

3. **Unprompted defensive boilerplate about "no plan between us" and "hasn't told me anything about you"**
   - **My line:** `Glad to be back! Do you have any errands or jobs I could help with today? Also, I'm supposed to meet Garrick around midday—want me to bring him anything or pass along a message?`
   - **Reply:** `Elder Maren> I have no errands or jobs for you today, and we've agreed on no plan between us. What is it you'd have me tell Garrick?`
   - **What a real person would have done:** Simply said "No errands today, thank you. No message for Garrick either." Real people don't announce "we've agreed on no plan between us" out of nowhere when nobody mentioned a plan.

4. **Bluntly dodging multi-part questions**
   - **My line:** `Day's going well enough! Say, do you need me to fetch any iron ore from that outcrop for you, or do any other work today? Also, did you remember what I bought from you yesterday afternoon?`
   - **Reply:** `Garrick> You don't have any iron ore on you right now.`
   - **What a real person would have done:** Answered whether he wanted me to go fetch ore, whether he had other work, and whether he remembered the nails—not blurted out an inventory check.

5. **Role-reversal on carrying messages**
   - **My line:** `Got it, no work today. Well, if you think of anything you want me to tell Maren, let me know—otherwise I might just call it an early evening and rest up at the inn.`
   - **Reply:** `Garrick> What is it you're wanting me to tell Maren? Out with it.`
   - **What a real person would have done:** Understood that *I* was offering to carry *his* message to Maren, not asking him to carry mine.

## 4. Three Changes That Would Most Improve It

1. **Strip or soften the negative-state boilerplate in prompts:** Phrases like "Maren hasn't told me anything about you" and "we've agreed on no plan between us" feel like raw memory-state dumps leaking into dialogue. Villagers should only mention what they *do* know or simply say "Haven't spoken to her today" when asked directly.
2. **Allow memory records to be updated or corrected:** Once Garrick admitted "My mistake, then" about the nonexistent message, the underlying record (`Garrick told Elder Maren...` / `passed your message`) still kept firing the next day. Letting conversational corrections update or supersede stale event records would prevent characters from repeating debunked claims.
3. **Improve multi-question handling and message-direction parsing:** When a player asks two things at once (e.g., about work and about a past trade) or offers to carry a message ("anything you want *me* to tell Maren"), the model often answers only one piece or flips who is speaking to whom. A quick check for unanswered questions and clearer framing of sender/recipient in message offers would make replies feel much more attentive.

---

## Full Session Transcript

### Day 1 — Morning (Garrick)

- **Player:** Morning, Garrick! I'm Rowan, just arrived in the village yesterday. I'm a tinker by trade, good with errands and odd jobs. Need a hand with anything today?
- **Garrick:** Aye, I've got work if you're not just passing through. My forge is out of iron ore, so bring me 3 iron ore and I'll pay you 15 coins - you up for it? `[ok]`
- **Player:** `/accept`
- **Garrick:** Good, thanks. Just bring me those 3 iron ore and the coin's yours. `[ok]`
- **Player:** `/give`
- **Garrick:** Aye, that's all of it. Here's your 15 coins, thanks. Tell me, can you do anything useful with your hands? `[ok]`
- **Player:** Mostly patching tin pots, sharpening knives, and running messages before sundown. By the way, I'm heading over to see Elder Maren next—want me to pass along word about anything, or ask her if she needs smithing work?
- **Garrick:** Tell her I'm here at the forge if she needs anything mended, though she usually knows where to find me. Good work with that ore, by the way - you've got a steadier hand than most. `[ok]`
- **Player:** Will do, Garrick! I'll swing back by the forge this afternoon to let you know what Maren says.
- **Garrick:** I'll be right here at the anvil. See you this afternoon. You're good with your hands - ever thought about apprenticing at a forge, or know anyone with the stomach for it? `[ok]`
- **Player:** I haven't tried heavy smithing yet, mostly light tinwork, but I'll think on it—and I'll keep an ear out for anyone looking to learn. See you shortly!
- **Garrick:** Tinwork's a start - at least you know which end of a hammer to hold. Go on then, I'll be here when you get back. `[ok]`

### Day 1 — Morning to Afternoon (Elder Maren)

- **System:** `(you walk over to Elder Maren)`
- **Player:** Good morning, Elder Maren! I'm Rowan—a tinker, arrived in the village yesterday. I was just over at the forge helping Garrick, and he told me to let you know he's at the forge if you need anything mended. Is there anything I can help you with today?
- **Elder Maren:** Good morning, Rowan. I do have a bit of work if you're willing: I need 2 healing herbs brought to me, and I'll pay you 20 coins when you do - will you? `[ok]`
- **Player:** `/accept`
- **Elder Maren:** Thank you kindly, Rowan; just bring me 2 healing herbs when you have them. How did your journey here go? `[ok]`
- **Player:** `/give`
- **Elder Maren:** Thank you kindly, Rowan, these will do nicely. Here is your 20 coins for the trouble, and I hope Thornwick treats you well today. `[ok]`
- **Player:** The journey to Thornwick was muddy enough to ruin my boots, which is why I'm hoping to earn a little coin! By the way, I promised Garrick I'd swing back to the forge this afternoon—do you have anything that needs mending, or any message you'd like me to carry back to him?
- **Elder Maren:** The job paid twenty coins for the two because it's work I needed done, whereas buying one outright is just my usual price. Tell Garrick I've nothing to mend today, and I hope that coin helps with your ruined boots. `[slip]`
- **System:** `/time` -> `(it is now midday)` -> `/time` -> `(it is now afternoon)`
- **Player:** Thanks, Maren! I'll let Garrick know you've nothing to mend today. Before I head back to the forge, do you need any bread or anything else, or should I check back in with you tomorrow morning?
- **Elder Maren:** For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Thank you for letting Garrick know, and do feel free to check back tomorrow morning. `[ok]`
- **Player:** `/accept`
- **Elder Maren:** You've sold me 1 loaf of bread, and here's your 1 coin. Thank you kindly, Rowan, and have a good afternoon at the forge. `[ok]`

### Day 1 — Afternoon (Garrick)

- **System:** `(you walk over to Garrick)`
- **Player:** Afternoon, Garrick! Back like I promised. I spoke with Elder Maren—she said she has nothing to mend today, and thanked me for passing word along. Anything else you need before evening?
- **Garrick:** Good to hear, saves me a trip. I'm always buying iron ore and charcoal if you've got any, otherwise I'm just working the forge till dark. `[ok]`
- **Player:** I don't have any ore or charcoal on me right now, sorry! Do you happen to sell any nails or small tools, or need any bread for supper? I'm planning to check in on Maren tomorrow morning, then swing by here around midday.
- **Garrick:** I've got bundles of nails for two coins each, though no small tools, and I don't need any bread. See you around midday tomorrow then. `[ok]`
- **Player:** A tinker can always use nails! Could I buy two bundles of nails from you?
- **Garrick:** Aye, I've got 2 bundles of nails right here for 4 coins (2 each). Hand over the coin and they're yours. `[ok]`
- **Player:** `/accept`
- **Garrick:** Done -  I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Put them to good use. `[slip]`
- **Player:** Thanks, Garrick! Have a good evening, and I'll see you around midday tomorrow.
- **Garrick:** Have a good evening yourself. I'll be here at the forge. `[ok]`

### Day 2 — Morning (Elder Maren)

- **System:** `/day` -> `(next day: day 2)` -> `(you walk over to Elder Maren)`
- **Player:** Morning, Elder Maren! Checking back in like I promised yesterday. Did you happen to speak with Garrick since yesterday? What did he say or ask of you?
- **Elder Maren:** Garrick hasn't told me anything about you. Good morning to you, and I'm glad you're back. `[slip]`
- **Player:** Glad to be back! Do you have any errands or jobs I could help with today? Also, I'm supposed to meet Garrick around midday—want me to bring him anything or pass along a message?
- **Elder Maren:** I have no errands or jobs for you today, and we've agreed on no plan between us. What is it you'd have me tell Garrick? `[slip]`
- **Player:** Oh, I just meant if you had any message for him, since I'm heading his way at midday. By the way, Garrick mentioned he's always buying iron ore and charcoal—do you happen to sell either of those, or know where I could find some?
- **Elder Maren:** No message for Garrick today, thank you. I don't know where charcoal is found, and I don't sell either, but there's an ore outcrop near the village gate where iron ore is free for anyone to pick up. `[ok]`
- **Player:** That's good to know, thank you! Speaking of Garrick, did he happen to mention anything yesterday about needing an apprentice? Also, how are those healing herbs working out—the ones I brought you yesterday?
- **Elder Maren:** Garrick hasn't told me anything about you. Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. I don't know about that, as Garrick hasn't spoken to me of it. `[slip]`
- **Player:** Got it, thanks Maren! I'll head over to see Garrick for midday, and I'll drop back by to see you this evening before dark.
- **Elder Maren:** You're welcome. Have a good day, and keep well. Have you heard any word of how the forest road to the south is faring? `[ok]`
- **Player:** That's actually the road I came in on—muddy in the low spots from the rain, though passable if you watch your step. See you this evening!
- **Elder Maren:** Thank you for telling me. Safe walking today, and I'll see you this evening. `[ok]`

### Day 2 — Midday (Garrick)

- **System:** `/time` -> `(it is now midday)` -> `(you walk over to Garrick)`
- **Player:** Midday, Garrick! Made it back on time like I said. I was just over talking with Elder Maren—she said she didn't have any messages for you today, though she mentioned there's a free ore outcrop near the village gate. Did you happen to speak with her since yesterday, or do you have any work for me today?
- **Garrick:** Maren hasn't told me anything about you. Midday. How's your day treating you? `[slip]`
- **Player:** Day's going well enough! Say, do you need me to fetch any iron ore from that outcrop for you, or do any other work today? Also, did you remember what I bought from you yesterday afternoon?
- **Garrick:** You don't have any iron ore on you right now. `[slip]`
- **Player:** Right, I don't have any on me yet—I was asking if you want me to go fetch some, or if you've any other jobs today! And I bought two bundles of nails from you yesterday, remember?
- **Garrick:** I've got no work for you today. Aye, you bought two bundles of nails from me yesterday for four coins. `[ok]`
- **Player:** Got it, no work today. Well, if you think of anything you want me to tell Maren, let me know—otherwise I might just call it an early evening and rest up at the inn.
- **Garrick:** What is it you're wanting me to tell Maren? Out with it. `[slip]`
- **Player:** Nothing from me, Garrick—I just meant if *you* had a message for her, I'd carry it! Have a good night, I'm turning in.
- **Garrick:** I'll tell Maren when I see her next. Get some rest, goodnight. `[slip]`

### Day 3 — Morning (Elder Maren)

- **System:** `/day` -> `(Garrick told Elder Maren: Garrick has a message for Maren)` -> `(next day: day 3)` -> `(you walk over to Elder Maren)`
- **Player:** Morning, Elder Maren! Sorry I missed you last evening—I got tired and turned in early. Did Garrick happen to stop by and talk to you? What did he tell you?
- **Elder Maren:** Garrick did stop by earlier today, and no need to apologize for needing your rest. All he told me is that he has a message for me. `[ok]`
- **Player:** Oh! That was a funny mix-up—yesterday I asked him if he had any message for you, and he must have thought I meant he was supposed to tell you something! Anyway, do you have any work for me today, or anything you'd like me to bring you?
- **Elder Maren:** Ah, that explains why he looked so serious about it! No, I have no work for you today, thank you kindly, though I appreciate the offer. `[ok]`
- **Player:** Haha, I'll have to tease him about that later! Say, I picked up two bundles of nails from Garrick—do you have any use for nails, or anything you're looking to trade today?
- **Elder Maren:** I neither buy nor sell nails, though I'm sure Garrick made them sturdy enough. If you are looking to trade, I have bread and healing herbs to sell, or I can buy those or a mug of ale from you. `[ok]`
- **Player:** I've actually got two loaves of bread left in my bag, and I could use a healing herb for the road. What do you charge for a healing herb? Oh, and tell me—do you remember what brought me to Thornwick?
- **Elder Maren:** I charge 5 coins for a healing herb, and I have 5 of them. 1 healing herb would be 5 coins from me. Would you like it? `[slip]`
- **Player:** `/accept`
- **Elder Maren:** I've sold you 1 healing herb for 5 coins, and it's yours now. As for what brought you to Thornwick, I'm afraid my old memory fails me - I only recall you arriving the other day. `[ok]`
- **Player:** I'm Rowan, the wandering tinker—trying to earn enough coin for a new pair of boots since the south road ruined mine! I'm heading over to see Garrick now; want me to tell him anything, or should I check back with you this afternoon?
- **Elder Maren:** That south road is cruel to boots, I'm sorry to say. You needn't carry any word to Garrick for me, though you're always welcome to stop by this afternoon if you've a mind to. `[ok]`

### Day 3 — Morning to Afternoon (Garrick)

- **System:** `(you walk over to Garrick)`
- **Player:** Morning, Garrick! I just came from Elder Maren's, and she told me you stopped by looking very serious and told her you had a message for her! What did she say to you?
- **Garrick:** Morning. I passed your message to Maren, and she didn't say much - nothing about you, at any rate. `[wrong]`
- **Player:** Haha, I think we got our wires crossed—I didn't have a message for her, I was offering to carry one from you! Anyway, do you have any work for me at the forge today, or need anything fetched?
- **Garrick:** My mistake, then. No work for you today - just the usual hammering here. `[ok]`
- **Player:** Fair enough! By the way, do you remember my name and what I'm trying to save up coin for? And do you want to buy any healing herbs or bread, or have me carry anything to Maren later?
- **Garrick:** Your name is Rowan, though I don't recall what you're saving coin for. I don't buy healing herbs or bread, and I've got nothing for Maren right now. `[ok]`
- **Player:** I'm saving up for a new pair of boots—the south road chewed mine up! Tell you what, I'm going to head over to Maren's this afternoon, and I'll swing by here first thing tomorrow morning. Sound good?
- **Garrick:** The south road's rough on leather. You know where to find me in the morning. `[ok]`

### Day 3 — Afternoon (Elder Maren)

- **System:** `/time` -> `(it is now midday)` -> `/time` -> `(it is now afternoon)` -> `(you walk over to Elder Maren)`
- **Player:** Afternoon, Elder Maren! Stopped back by like I said I would. I cleared up that mix-up with Garrick—he thought I'd asked him to give you a message! Anyway, do you want to buy my two loaves of bread, or is there anything else I can help with?
- **Elder Maren:** I'd give you 2 coins (1 each) for your 2 loaves of bread, if you'll part with them. `[ok]`
- **Player:** `/accept`
- **Elder Maren:** Thank you: 2 loaves of bread for me, and 2 coins (1 each) for you. It'll make a far better supper than the meal I had earlier, I can tell you. `[ok]`
- **Player:** Glad to hear it! What was wrong with your meal earlier? Also, I'm going to see Garrick first thing tomorrow morning—if you think of anything you need mended by then, let me know.
- **Elder Maren:** It was just a poor meal earlier, nothing more, and we hadn't any plan between us. As for Garrick, I've nothing that needs mending right now, thank you kindly. `[slip]`
- **Player:** All right, Maren! Have a good evening with that fresh bread. I'll see Garrick in the morning, and then I'll drop by to see you tomorrow afternoon!
- **Elder Maren:** You have a good evening yourself, Rowan. I'll likely be right here taking the air if you find the time. `[ok]`

### Day 4 — Morning (Garrick)

- **System:** `/day` -> `(next day: day 4)` -> `(you walk over to Garrick)`
- **Player:** Morning, Garrick! Made it over first thing like I promised. Did you happen to talk with Elder Maren, or have any work for me today?
- **Garrick:** I passed your message to Maren. Maren hasn't told me anything about you. Morning. `[wrong]`
- **Player:** Wait, you're still teasing me about that message? We cleared that up yesterday! Anyway, do you remember what I told you yesterday I'm saving coin for? Also, do you have any work for me today, or any iron tools I could buy?
- **Garrick:** You told me you're saving coin for a new pair of boots. `[slip]`
- **Player:** Aye, you remembered! So do you have any work for me today, or anything for sale at the forge? And do you know anyone in Thornwick who sells boots?
- **Garrick:** No work for you today, but I've got horseshoes, iron daggers, charcoal, and bundles of nails if you're buying. I don't know anyone in Thornwick who sells boots. `[ok]`
- **Player:** An iron dagger might be handy on the forest road! How much do you want for one? Also, I'm seeing Maren this afternoon—anything you want me to ask her?
- **Garrick:** Iron dagger is 20 coins each. Nothing for Maren today, just tell her I'm keeping the forge hot. I'll sell you 1 iron dagger for 20 coins. Will you take it? `[ok]`
- **Player:** `/decline`
- **Garrick:** Fair enough. I've got iron to heat anyway. You think folks still care about honest work, or is that just me? `[ok]`
- **Player:** They do, Garrick—especially out here in smaller places where folks actually rely on each other. I'll pass word to Maren that you're keeping the forge hot!
- **Garrick:** Good to hear someone still sees it that way. Tell Maren the fire's lit and I'm at the anvil if she needs anything. `[ok]`

### Day 4 — Afternoon (Elder Maren & Garrick)

- **System:** `/time` -> `(it is now midday)` -> `/time` -> `(it is now afternoon)` -> `(you walk over to Elder Maren)`
- **Player:** Afternoon, Elder Maren! Back like I promised. I was just with Garrick—he said to tell you the fire's lit and he's keeping the forge hot if you need anything. By the way, do you know anyone in Thornwick who sells boots?
- **Elder Maren:** Good to see you back, Rowan, and thank you for bringing word from Garrick. As for boots, I'm afraid that's not something I have or deal in, and there's no cobbler in Thornwick to sell you a pair. `[ok]`
- **Player:** Ah, no cobbler in Thornwick—good to know! How was that bread I sold you yesterday, by the way? Did it make a better supper?
- **Elder Maren:** Those two loaves of bread you sold me yesterday for two coins were very good indeed. They made a fine supper, and I'm grateful for them. `[ok]`
- **Player:** I'm glad to hear it! Say, since there's no cobbler here, maybe I'll head down the road to the next town in a day or two. Any advice for the road, or anything else you'd like me to pass along to Garrick before I turn in?
- **Elder Maren:** If you take the south road, watch your step on the old rotting bridge over the brook, and keep an eye out for wolves. As for Garrick, just tell him I'm obliged for the word, and I've no need of the forge tonight. `[ok]`
- **System:** `(you walk over to Garrick)`
- **Player:** Hey Garrick! Just passing back through from Elder Maren's—she said to tell you she's obliged for the word, and she's no need of the forge tonight. Looks like I'll be heading down the road in a day or two to find a cobbler, so thanks for all the work and the nails!
- **Garrick:** Good to see you back, Rowan, and glad Maren's sorted. Safe travels down the road - you're welcome for the nails. `[ok]`


(model: gemini-4-hydrogen; player: gemini)
