# Playtest Report: Village Life Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren mostly feels like talking to grounded, distinct people—especially when they stay in character around their crafts, remember your name and past favors, and pass messages during `/meet`—but the illusion breaks whenever a trade triggers a verbatim database-ledger dump or when the small model hallucinates a past deal or mixes up recent events. Across 52 villager replies over four in-game days, the mechanics (inventory, coins, jobs, and `/meet` message-passing) worked cleanly, while conversational memory showed a few noticeable cracks.

- **Tag counts:** `42 [ok]` / `7 [slip]` / `3 [wrong]` (52 villager replies total; 55 player inputs including dialogue and trade/button commands)
- **Score:** **7** (3 wrong replies out of 52 is roughly 1 in 17.3, sitting right at the "Mostly real; something false about once in 15 replies" mark, tempered by the 7 stiff/ledger-style slips).

---

## 2. What Felt Real

- **In-character voice and personal details:** Garrick sounds like a gruff, practical tradesman who takes pride in his family roots, and Maren sounds warm and measured.
  - *"Your name is Rowan. I've been the blacksmith here since I learned the trade from my father, old Harl."* (Garrick, Day 4)
  - *"You can help me with the iron straps when you're over here, I don't mind a pair of hands at all."* (Garrick, Day 4)
  - *"See you around the village tomorrow, then. Get the cart done steady, mind."* (Garrick, Day 4)
- **Remembering favors and world details:** Both villagers remembered Rowan's name, origin, and past jobs across multiple days, and Maren introduced a concrete local concern (the rotting bridge on the south forest road) that carried naturally across conversations.
  - *"Thank you, Rowan, and I've just paid 20 coins for them. How did your journey here from Oakhaven go?"* (Elder Maren, Day 1)
  - *"They're doing just fine, thank you, like the quiet breath after a long day. As for the bridge, I'm still worried about it, and I'd be grateful if you asked Garrick about some nails or iron."* (Elder Maren, Day 3)
- **Actual message-passing via `/meet`:** Asking Garrick to pass a message to Maren worked end-to-end when the villagers met, and Maren repeated it accurately afterward.
  - `(Garrick told Elder Maren: Rowan will take a look at that south forest road bridge once the cart is finished)`
  - *"Garrick told me you will take a look at that south forest road bridge once the cart is finished."* (Elder Maren, Day 4)

---

## 3. What Felt Wrong (Worst First)

1. **Hallucinating an unfulfilled job that was already completed on Day 1 (Day 3 Afternoon, Garrick)**
   - **Player:** `Wait—just to be clear, I bought that first bundle of nails for my cart! Do you mean you'll donate a fresh batch of nails and iron for the bridge, and should I tell Maren you're willing to send them over, or are you going to tell her yourself?`
   - **Reply:** `Garrick> Hand over the ore when you've got it, and I'll send over some nails and a bit of iron for the bridge. You tell Maren I'm good with it, no need for word from me.`
   - **What a real person would have done:** Rowan already delivered the 3 iron ore and got paid 15 coins two days earlier. A real person wouldn't suddenly demand the ore again; they would either confirm they're donating the bridge nails/iron outright or clearly propose a *new* trade/job.

2. **Forgetting where the player is from and conflating it with the blacksmith (Day 4 Midday, Elder Maren)**
   - **Player:** `Thanks for taking the bread off my hands, Elder Maren! By the way, do you remember where I'm from and what I've been working on here? Also, just so I'm sure we're on the same page, what did I tell you Garrick said yesterday about the bridge?`
   - **Reply:** `Elder Maren> Garrick hasn't told me anything about you. You said you're from Garrick's, and I know you've been working on a cart at the edge of town.`
   - **What a real person would have done:** Maren herself had asked about Rowan's journey from Oakhaven on Day 1. A real person would say "You're from Oakhaven" and recall what Rowan told her the previous evening about Garrick's offer of nails and iron.

3. **Claiming not to have seen Garrick immediately after reporting what Garrick just told her (Day 4 Midday, Elder Maren)**
   - **Player:** `Yep, that's right! Tell you what—I've got a bundle of nails and a horseshoe already, and my cart's nearly done. Next time you see Garrick, could you thank him for offering the nails and iron for the bridge? Actually, I'll head over to see him in a bit, too.`
   - **Reply:** `Elder Maren> I haven't seen Garrick since you passed him the word, but I'll thank him for the nails and iron for the bridge next time I see him. I'll be heading over to the square myself when I'm done here.`
   - **What a real person would have done:** Moments earlier, Maren said *"Garrick told me you will take a look at that south forest road bridge once the cart is finished."* A real person wouldn't deny having seen him right after relaying his message.

4. **Notable `[slip]` pattern — Unprompted database-ledger dumps during trade talk:**
   - **Player:** `Well, I asked Garrick to let you know if he saw you first, that I'll take a look at that south forest road bridge once my cart's finished. Also, I noticed I've got more bread than I can eat before it goes stale—would you like to buy a loaf or two off me?`
   - **Reply:** `Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. I pay 1 coin each for loaf of bread.`
   - **What a real person would have done:** Acknowledge the bridge message and simply say "I can give you a coin a loaf for the bread," rather than reciting a timestamped transaction log.

---

## 4. Top Three Changes That Would Most Improve It

1. **Stop injecting raw memory/ledger strings verbatim into trade replies.** When a player mentions buying or selling, the NPC often recites their exact transaction history (`"2 days ago, you brought me..."` / `"For sale, coins each: ..."`). Keep that history in background context for consistency, and instruct/guide the model to answer conversationally.
2. **Track completed jobs and player origin as hard facts in the prompt.** Garrick shouldn't ask for ore from a Day 1 job that's already marked complete, and Maren shouldn't forget Rowan is from Oakhaven. Separating "completed jobs" from "active/open jobs" in the NPC's state would prevent false reminders.
3. **Keep `/meet` state and recent dialogue synchronized.** When `/meet` delivers a message between villagers, mark that they *did* just speak (so Maren doesn't say *"I haven't seen Garrick"* right after saying *"Garrick told me..."*), and include the player's latest relayed news in each villager's short-term memory.

---

## 5. Full Session Transcript

### Day 1 — Morning (Garrick)
- **Player:** `Morning, Garrick! I'm Rowan—used to be a tinker's apprentice over in Oakhaven, now I'm fixing up an old cart by the edge of town. Need any help around the smithy today?`
- `Garrick> Nothing at the smithy today, just got a job for you: bring me 3 iron ore for 15 coins for the work?` `[ok]`
- **Player:** `/accept`
- `Garrick> Good. Bring me 3 iron ore when you've got it. Can you do anything useful with your hands?` `[ok]`
- **Player:** `I can mend pots, sharpen tools, and I'm decent at hauling things. Actually, I've got 3 iron ore right in my pack from the road—want me to hand it over now?`
- `Garrick> Fine, shake on it, then? Let's get the ore out of the way.` `[ok]`
- **Player:** `/give`
- `Garrick> That's all of it. Here's your 15 coins.` `[ok]` *(you gave iron ore; you got coins)*
- **Player:** `Thanks, Garrick! I'm heading over to see Elder Maren next. Anything you want me to tell her or ask her for you? Also, I can swing back here this evening if you need a hand with anything else.`
- `Garrick> No word for Maren today. I'll take you up on that offer later if I get stuck.` `[ok]`

### Day 1 — Morning (Elder Maren)
*(/talk elder — you walk over to Elder Maren)*
- **Player:** `Good morning, Elder Maren! I'm Rowan, a tinker's apprentice from Oakhaven. I'm fixing up a cart at the edge of town and just helped Garrick out with some iron ore. Do you need a hand with anything today, or have any word for Garrick?`
- `Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?` `[ok]`
- **Player:** `/accept`
- `Elder Maren> Thank you, I'll keep my word. I look forward to those two healing herbs when you have a moment.` `[ok]`
- **Player:** `/give`
- `Elder Maren> Thank you, Rowan, and I've just paid 20 coins for them. How did your journey here from Oakhaven go?` `[ok]` *(you gave healing herb; you got coins)*
- **Player:** `The road was muddy near the creek, which is how my cart axle cracked, but folks here have been welcoming. Do you have any message or errand for Garrick? I'm heading back to check on him later today, and I can drop by to see you again tomorrow morning if you need anything.`
- `Elder Maren> No word for Garrick today, and I'm glad the villagers have been welcoming to you. Be careful taking that cart out; I'll look forward to seeing you tomorrow morning.` `[ok]`

### Day 1 — Evening (Garrick)
*(/time -> midday -> afternoon -> evening; /talk blacksmith — you walk over to Garrick)*
- **Player:** `Evening, Garrick! I swung back by like I promised. I saw Elder Maren earlier—she didn't have any message for you, though she warned me to be careful with my cart. Did anything come up at the smithy, or could I buy a bundle of nails off you for my cart repairs?`
- `Garrick> Bundle of nails is 2 coins each. Nothing's come up at the forge, and I'm not sending word to Maren.` `[ok]`
- **Player:** `/buy bundle of nails 1`
- `Garrick> 1 bundle of nails: that's 2 coins. Shall we?` `[ok]`
- **Player:** `/accept`
- `Garrick> Done. Pleasure doing business.` `[ok]`
- **Player:** `Thanks for the nails, Garrick! Have a good night—I'll be visiting Elder Maren tomorrow morning, and I can drop by here tomorrow afternoon to see if you need anything.`
- `Garrick> Alright, see you tomorrow afternoon if you're around. I'm looking for an apprentice, though no one's taken to the forge yet, so what do you think?` `[ok]`
- **Player:** `I'd love to learn a bit of smithing once my cart's patched up—maybe I can start helping out around the forge tomorrow afternoon! See you then.`
- `Garrick> I've got no work for you right now, but if you're looking to learn, keep an eye out. See you tomorrow afternoon.` `[ok]`

### Day 2 — Morning (Elder Maren)
*(/day -> next day: day 2; /talk elder — you walk over to Elder Maren)*
- **Player:** `Good morning, Elder Maren! I'm here just like I promised. Did you happen to speak with Garrick since yesterday? Also, I'm free to run errands or carry messages today if you need anything.`
- `Elder Maren> Garrick hasn't told me anything about you. Good morning to you as well.` `[ok]`
- **Player:** `Oh, Garrick mentioned last night he's looking for an apprentice for the forge, and I might try my hand at it once my cart's fixed. By the way, do you have any chores or messages for Garrick today? I'm supposed to meet him this afternoon.`
- `Elder Maren> I've no chores or messages for him today, and I can't get work for you either. I'm glad to hear you're settling in here, though.` `[ok]`
- **Player:** `Got it! Say, is there anything in the village you're worried about or low on right now—like tools, firewood, or supplies? I've got a bit of coin and time if there's anything I can fetch or pass along.`
- `Elder Maren> I'm only worried about the forest road to the south, as the old bridge is rotting and nobody has the timber or hands to mend it. Anything else, I'm not sure, and I have no message for Garrick.` `[ok]`
- **Player:** `A rotting bridge on the south forest road sounds serious—especially if traders or travelers come through! Should I mention it to Garrick this afternoon to see if he has extra nails or iron braces we could use to shore it up?`
- `Elder Maren> I'm afraid it touches the forest, which I keep to myself. Are you going to the square this morning?` `[slip]`
- **Player:** `I was planning to head through the square on my way back to my cart, yes! If you change your mind about the bridge—or want me to tell Garrick anything—just let me know. I'll check back in with you tomorrow afternoon, alright?`
- `Elder Maren> I have nothing I'd send to Garrick right now, and yes, you're welcome to check back with me tomorrow afternoon.` `[ok]`

### Day 2 — Afternoon (Garrick)
*(/time -> midday -> afternoon; /talk blacksmith — you walk over to Garrick)*
- **Player:** `Afternoon, Garrick! I dropped by just like I said I would. I talked with Elder Maren this morning—she said she didn't have any messages for you, though she did mention the old bridge on the south forest road is rotting. Did she happen to talk to you about that, or do you have any work for me today?`
- `Garrick> No work for you right now, just good work in front of me. You heading off anywhere or just looking to spare the afternoon?` `[slip]`
- **Player:** `I'm mostly sticking around to finish patching my cart, though I was hoping to help out at the forge like we talked about last night. Wait—did Maren mention me or anything else when you two met, or has it been quiet?`
- `Garrick> Maren hasn't told me anything about you. Maren didn't mention you, and I've got no work for you at the forge today.` `[ok]`
- **Player:** `Fair enough! Say, I'm supposed to see Elder Maren tomorrow afternoon. Want me to ask her about anything for you—maybe healing herbs, or timber for that south bridge? Or do you need anything fetched from her?`
- `Garrick> No, I've got no need for herbs or timber right now. I don't know what else Maren might have, though.` `[ok]`
- **Player:** `Got it. Well, I'll swing by here first thing tomorrow morning before I head to Maren's, just in case anything comes up at the forge. Sound good?`
- `Garrick> Fine, swing by when you're ready. I'll be here working the forge.` `[ok]`

### Day 3 — Afternoon (Elder Maren)
*(/day -> next day: day 3; /time -> midday -> afternoon; /talk elder — forgot morning promise to Garrick)*
- **Player:** `Good afternoon, Elder Maren! I made it back this afternoon like I promised yesterday. Did you happen to talk with Garrick last night or this morning? Also, I got a bundle of nails from him for my cart—do you need any help or errands run today?`
- `Elder Maren> Garrick hasn't told me anything about you. I have no chores or errands for you today, thank you.` `[ok]`
- **Player:** `Oh, alright. How are those healing herbs I brought you a couple days ago holding up? And wait—if you're still worried about that south forest road bridge, would you like me to ask Garrick if he'd donate some nails or iron for it?`
- `Elder Maren> They're doing just fine, thank you, like the quiet breath after a long day. As for the bridge, I'm still worried about it, and I'd be grateful if you asked Garrick about some nails or iron.` `[ok]`
- **Player:** `I'll do that right away! I'm actually overdue to see Garrick—I told him I'd swing by this morning and completely lost track of time working on my cart. Should I tell him you sent me, and is there a specific amount of nails or iron you need?`
- `Elder Maren> You don't need to mention it, and I don't have a specific amount I'm asking for - I'm just hoping for some, nothing more. As for the nails, I neither sell nor buy them, just passing by.` `[slip]`
- **Player:** `Got it, I'll ask him gently. Before I go, could I buy a healing herb from you for the road? And I'll come back this evening to let you know what Garrick says!`
- `Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. Healing herb is 5 coins each.` `[slip]`
- **Player:** `/buy healing herb 1`
- `Elder Maren> 1 healing herb: that's 5 coins. Shall we?` `[ok]`
- **Player:** `/accept`
- `Elder Maren> Done. Pleasure doing business.` `[ok]`

### Day 3 — Afternoon (Garrick)
*(/talk blacksmith — you walk over to Garrick)*
- **Player:** `Hey Garrick, sorry I missed you this morning—I got caught up with my cart and lost track of time! I just came from Elder Maren's, though, and she asked me to see if you'd be willing to spare some nails or iron for that rotting bridge on the south forest road.`
- `Garrick> No trouble, and I've got plenty of nails and iron for the bridge.` `[ok]`
- **Player:** `That's great to hear! Are you offering to donate some for the bridge, or would you want Elder Maren or the village to pay for them? Also, I already bought a bundle of nails from you on my first day—should I bring a message back to Maren about what you're willing to spare?`
- `Garrick> I'll send over some nails and a bit of iron for the bridge, and as for that first bundle, I've no use for it now. Just tell her I'm good with it, no need to send word.` `[slip]`
- **Player:** `Wait—just to be clear, I bought that first bundle of nails for my cart! Do you mean you'll donate a fresh batch of nails and iron for the bridge, and should I tell Maren you're willing to send them over, or are you going to tell her yourself?`
- `Garrick> Hand over the ore when you've got it, and I'll send over some nails and a bit of iron for the bridge. You tell Maren I'm good with it, no need for word from me.` `[wrong]`
- **Player:** `Wait a second, Garrick—I already gave you the 3 iron ore on my first day here, remember? You paid me 15 coins for it! Are you asking for *more* iron ore in exchange for the bridge nails, or did you mix that up?`
- `Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. For sale, coins each: horseshoe 8, iron dagger 20, charcoal 4, bundle of nails 2; wanted, coins each you pay: iron ore 3, charcoal 2, horseshoe 4, iron dagger 10. 2 days ago, you bought 1 bundle of nails from me for 2 coins.` `[slip]`
- **Player:** `Right, exactly! So we're square on the iron ore. I'll head back to Elder Maren this evening and let her know you're willing to send over some nails and iron for the bridge. Should I tell her anything else, or ask her anything for you?`
- `Garrick> No need to tell her anything else and I've no need of anything from her.` `[ok]`

### Day 3 — Evening (Elder Maren)
*(/time -> evening; /talk elder — you walk over to Elder Maren)*
- **Player:** `Evening, Elder Maren! I'm back like I promised. I spoke with Garrick about the south forest road bridge, and he said he's got plenty of nails and iron and is willing to send some over for it!`
- `Elder Maren> Why, that's good news indeed, dear. I'm glad to hear Garrick is willing to help mend the bridge.` `[ok]`
- **Player:** `I'm glad to hear it! If you see Garrick tonight or tomorrow morning, you can thank him directly—or if you want, I can haul the nails and iron over to the south bridge for you tomorrow afternoon. Should I check in with you tomorrow midday?`
- `Elder Maren> I'm sorry, I don't have any work for you right now, and I don't need you to bring those nails. A midday chat tomorrow sounds fine, dear.` `[ok]`

### Day 4 — Morning (Garrick)
*(/day -> next day: day 4; /talk blacksmith — you walk over to Garrick)*
- **Player:** `Morning, Garrick! I'm heading to see Elder Maren at midday. Did she happen to talk with you about the bridge nails when you two met? Also, my cart's almost fixed—any chance you've got forge work or an errand for me today?`
- `Garrick> Maren hasn't told me anything about you. I've got no forge work or errands for you today. I've got no word from Maren, either.` `[ok]`
- **Player:** `Gotcha. Hey, do you remember my name and where I'm from? I feel like we've been chatting for four days now and I haven't even asked much about you—how long have you been the blacksmith here?`
- `Garrick> Your name is Rowan. I've been the blacksmith here since I learned the trade from my father, old Harl.` `[ok]`
- **Player:** `Ah, old Harl—sounds like you've got deep roots here! Hey, I'm going to buy a horseshoe off you just in case, and if you see Maren before I do, could you tell her I'll take a look at that south forest road bridge once my cart's finished?`
- `Garrick> Eight coins for a horseshoe will do. I'll tell Maren you'll take a look at that south forest road bridge once your cart is finished, and nothing else.` `[ok]`
- **Player:** `/buy horseshoe 1`
- `Garrick> 1 horseshoe: that's 8 coins. Shall we?` `[ok]`
- **Player:** `/accept`
- `Garrick> Done. Pleasure doing business.` `[ok]`

### Day 4 — Midday (Elder Maren)
*(/time -> midday; /talk elder — you walk over to Elder Maren)*
- **Player:** `Good midday, Elder Maren! Here I am for our midday chat, right on time. I just came from Garrick's—did he happen to get a chance to talk with you yet, or do you need anything from me today?`
- `Elder Maren> Good midday to you, Rowan. No news from Garrick here, and I don't need anything today, thank you.` `[ok]`
- **Player:** `Well, I asked Garrick to let you know if he saw you first, that I'll take a look at that south forest road bridge once my cart's finished. Also, I noticed I've got more bread than I can eat before it goes stale—would you like to buy a loaf or two off me?`
- `Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. I pay 1 coin each for loaf of bread.` `[slip]`
- **Player:** `/sell loaf of bread 2`
- `Elder Maren> For 2 loaves of bread I'd give you 2 coins. Shall we?` `[ok]`
- **Player:** `/accept`
- `Elder Maren> Done. Pleasure doing business.` `[ok]`
- **Player:** `Thanks for taking the bread off my hands, Elder Maren! By the way, do you remember where I'm from and what I've been working on here? Also, just so I'm sure we're on the same page, what did I tell you Garrick said yesterday about the bridge?`
- `Elder Maren> Garrick hasn't told me anything about you. You said you're from Garrick's, and I know you've been working on a cart at the edge of town.` `[wrong]`
- **Player:** `Haha, not from Garrick's—I'm from Oakhaven, remember? And yesterday I told you Garrick said he's got plenty of nails and iron and is willing to send some over for the bridge. Anyway, I'll let you get back to your afternoon! Can I come by tomorrow morning?`
- `Elder Maren> You're from Oakhaven, and I've no plan between us. As for tomorrow morning, I'm not sure if I'll have time to spare.` `[ok]`

*(/meet — Garrick told Elder Maren: Rowan will take a look at that south forest road bridge once the cart is finished)*
- **Player:** `Hello again, Elder Maren! Did Garrick just pass along my message about the bridge?`
- `Elder Maren> Garrick told me you will take a look at that south forest road bridge once the cart is finished.` `[ok]`
- **Player:** `Yep, that's right! Tell you what—I've got a bundle of nails and a horseshoe already, and my cart's nearly done. Next time you see Garrick, could you thank him for offering the nails and iron for the bridge? Actually, I'll head over to see him in a bit, too.`
- `Elder Maren> I haven't seen Garrick since you passed him the word, but I'll thank him for the nails and iron for the bridge next time I see him. I'll be heading over to the square myself when I'm done here.` `[wrong]`

### Day 4 — Midday (Garrick)
*(/talk blacksmith — you walk over to Garrick)*
- **Player:** `Hey Garrick! I just saw Elder Maren—she said she got your message about me looking at the south forest road bridge once my cart is finished! Did she happen to ask you anything else, or do you want me to carry anything back to her?`
- `Garrick> Just news for me, nothing to pass along to her. Are you known for honest work at the forge, or just the tinker's bench?` `[ok]`
- **Player:** `I'm honest at both! Back in Oakhaven I mostly mended pots, riveted kettle handles, and straightened bent latches, though my master let me work the bellows and hammer out iron straps now and then. Tell you what—if you ever do need an extra pair of hands at the forge, I'll be around!`
- `Garrick> I have nothing for you right now, though I'm always looking for good work. You can help me with the iron straps when you're over here, I don't mind a pair of hands at all.` `[ok]`
- **Player:** `Sounds like a plan, Garrick! I'll go finish up my cart and see you around the village tomorrow.`
- `Garrick> See you around the village tomorrow, then. Get the cart done steady, mind.` `[ok]`


(model: village-one; player: gemini)
