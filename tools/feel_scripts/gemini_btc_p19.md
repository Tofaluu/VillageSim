# Village Life Prototype Playtest Report

**Player Persona:** Rowan, a traveling tinker from Brookhaven staying at the inn in Thornwick for a few days while waiting on a cracked wagon axle.
**Session Scope:** 58 player turns/commands across 4 in-game days (Day 1 morning through Day 4 morning), 36 villager replies.

---

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren mostly felt like talking with real, grounded village characters—they remembered my name, my hometown, my broken axle, and even a broken promise from the previous day, and item/coin trades worked cleanly. What broke the illusion were occasional stock-phrase dodges, awkward echoes of my phrasing, and two clear factual/logical errors (one price contradiction and one immediate self-contradiction after a villager meeting).

- **Tag counts:** `[ok]` 23 / `[slip]` 11 / `[wrong]` 2 (36 villager replies total; 2 wrong out of 36 = 1 in 18).
- **Score:** **7.5 / 10** (between 7 "Mostly real; something false about once in 15 replies" and 8 "It felt like real people; something false about once in 20 replies or less, and small").

---

## 2. What Felt Real

- **Remembering personal details and character voice:**
  - Garrick picked up on my trade after I delivered the ore:
    > `Garrick> Thanks, that's what I needed. 15 coins Can you do anything useful with your hands, or are you just a tinker?`
  - Later, he checked back on my wagon unprompted when I gave him bread:
    > `Garrick> Thanks, that'll do nicely. Now, about that wagon axle - did you get it fixed?`
  - On Day 4, his farewell matched his gruff, practical personality:
    > `Garrick> No need to say goodbye, I'll just be right here at the forge. Take care heading out to Brookhaven.`

- **Natural village small talk and follow-through:**
  - Maren responded warmly to my story and promises, and brought up local concerns on her own:
    > `Elder Maren> Nothing for Garrick today, though I'm glad you're heading back to the forge this evening. I'll be here tomorrow, and I hope the axle is mended soon.`
    > `Elder Maren> See you around midday, then. Have a good morning at the forge. Do you know how the old forest road to the south has fared lately?`
    > `Elder Maren> No word from me to the blacksmith, thank you. I hope he can get your axle mended quickly enough for you.`

- **Message passing between villagers:**
  - After asking Garrick to tell Maren I was looking for someone to mend my axle before returning to Brookhaven, `/meet` actually delivered it (`Garrick told Elder Maren: Rowan is still looking for someone to mend Rowan's axle before Rowan heads back to Brookhaven`), and Maren knew the message.

---

## 3. What Felt Wrong (Worst First)

1. **Direct self-contradiction in the same reply (Day 3 Morning, Elder Maren)**
   - **My line:** `"Hey Elder Maren! Did you happen to run into Garrick just now? What did he tell you?"`
   - **Reply:** `Elder Maren> No, I didn't catch Garrick at all this morning. He told me you are still looking for someone to mend your axle before you head back to Brookhaven.`
   - **What a real person would have done:** A real person would never say they hadn't seen someone at all and then immediately report what that person just told them. She would have said, "Yes, I ran into him just now—he told me you're still looking for someone to mend your axle before heading back to Brookhaven."

2. **Contradicting an earlier deal price + misreading a request (Day 2 Morning, Garrick)**
   - **My line:** `"Not yet—I was hoping you might be able to forge a new iron bracket for it once I scare up some more coin or ore. Anyway, I promised Maren I'd check back with her at midday, so I'd better get moving. Any message for her?"`
   - **Reply:** `Garrick> I don't sell iron ore, but I pay 3 coins each for it. I'm glad it helps.`
   - **What a real person would have done:** On Day 1, Garrick offered and paid 15 coins for 3 iron ore (5 coins each). A real blacksmith wouldn't suddenly claim he pays 3 coins each, wouldn't mistake a request to forge an axle bracket for trying to buy ore, wouldn't ignore the question about a message for Maren, and wouldn't tack on "I'm glad it helps."

3. **Robotic verbatim quote of a broken promise (Day 3 Morning, Elder Maren — `[slip]`)**
   - **My line:** `"Oh, sounds like you did catch him after all! Do you know anyone around here who could mend a wagon axle? Also, I promised Garrick I'd swing back by his forge this afternoon—want me to tell him anything from you?"`
   - **Reply:** `Elder Maren> Yesterday you said: "Either way, I'll come back and check on you this evening before turning in.", and you didn't. I can't help you with a wagon axle, as that isn't something I have, make, or do for anyone.`
   - **What a real person would have done:** Remembering the missed visit is great, but a real person wouldn't recite the exact quote like a transcript log—and would have brought it up when I first walked in and apologized for it two turns earlier, not out of nowhere later.

4. **Ignoring greetings to push quest offers & repeating stock lines (`[slip]`)**
   - On Day 1, both Garrick (`"Nothing much else, and I'm out of ore today..."`) and Maren (`"I need 2 healing herbs brought to me; 20 coins when you do. Will you?"`) ignored my introduction and jumped straight into quest prompts.
   - Both also fell back on `"Maren hasn't told me anything about you."` / `"Garrick hasn't told me anything about you."` even when I hadn't asked whether the other person talked about me.

---

## 4. Three Changes That Would Most Improve It

1. **Reconcile "did you meet?" with delivered messages:** When `/meet` (or `/day`) passes a message between villagers, mark that they *did* speak that morning/day so the recipient doesn't say "No, I didn't catch them" right before quoting their message.
2. **Paraphrase remembered promises instead of quoting them verbatim:** Store or summarize promises in natural third-person/conversational form (e.g., "You said you'd come back last evening, and you never showed up") and surface them on the first greeting after the missed time rather than mid-conversation.
3. **Keep deal prices and greeting manners consistent:** Anchor each villager's item prices in their state so they don't quote conflicting rates across days, and let them briefly acknowledge a player's greeting/intro before pivoting to their quest offer.

---

## Full Session Transcript

```text
== Garrick (village-one). /help for commands.

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

[Day 1 - Morning - Garrick]
> "Morning, Garrick! I'm Rowan, a tinker from Brookhaven staying here a few days while my wagon's axle gets sorted. Need an extra pair of hands or any errands run today?"
Garrick> Nothing much else, and I'm out of ore today, so bring me 3 iron ore for 15 coins if you're keen.   [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, thank you. Bring me 3 iron ore when you've got a moment.   [ok]
   [Give]

> /give
   (button: give)
Garrick> Thanks, that's what I needed. 15 coins Can you do anything useful with your hands, or are you just a tinker?   [ok]
   (you gave iron ore; you got coins)

> "I can mend a leaky kettle, oil hinges, or haul messages across the valley. I'm heading over to see Maren now—want me to pass anything along to her? I'll swing back by your forge this evening."
Garrick> No word for Maren today, just the ore I needed. See you this evening at the forge, then.   [ok]

> /talk elder
   (you walk over to Elder Maren)

[Day 1 - Morning - Elder Maren]
> "Good morning, Elder Maren. I'm Rowan, a tinker from Brookhaven—waiting on my wagon axle here for a few days. I just dropped off some iron ore for Garrick. Is there anything you need help with, or any word you'd like me to take back to him?"
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?   [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Thank you, I'm glad we've settled that. Please bring me 2 healing herbs when you have a moment.   [ok]
   [Give]

> /give
   (button: give)
Elder Maren> Thank you kindly; I'll take these, and I'm glad we settled that for 20 coins. How did your journey here go?   [ok]
   (you gave healing herb; you got coins)

> "The road from Brookhaven was muddy after the rain—that's how my axle cracked! I'm heading back to Garrick's forge this evening. Did you want me to tell him anything, or ask him anything for you? Otherwise I'll come check on you tomorrow morning."
Elder Maren> Nothing for Garrick today, though I'm glad you're heading back to the forge this evening. I'll be here tomorrow, and I hope the axle is mended soon.   [ok]

> /time
   (it is now midday)
> /time
   (it is now afternoon)
> /time
   (it is now evening)
> /talk blacksmith
   (you walk over to Garrick)

[Day 1 - Evening - Garrick]
> "Evening, Garrick—back like I promised! I just came from Elder Maren's; she's doing well. Any chance you've got time tomorrow to look at my wagon axle, or any other jobs you need done?"
Garrick> Evening, Rowan, good to see you. I've no work for you right now, though.   [ok]

> "Fair enough. Say, if I'm sticking around a few days, do you ever need me to carry messages or supplies between you and Maren, or is there anything coming up in the village?"
Garrick> I don't have any word for Maren today, and I've got no jobs for you right now. I'm just here enjoying the evening; my mother's not around, my old master died three years back, and my only work is here at the forge.   [slip]

> /day
   (next day: day 2)
> /talk elder
   (you walk over to Elder Maren)

[Day 2 - Morning - Elder Maren]
> "Good morning, Elder Maren! Back like I promised. Did you and Garrick catch up this morning, or is there anything you need me to run for you today?"
Elder Maren> No, I didn't catch up with Garrick this morning. Need me to run anything for you today, or are you heading out to the forge yourself?   [slip]

> "Haha, I'm the runner here, not you! I am heading over to the forge in a bit, though. Want me to take Garrick a loaf of bread or tell him anything from you? Or is there something you need done around the village today?"
Elder Maren> I have no news for Garrick, and I don't need anything done around the village today. Are you heading to the forge now?   [ok]

> "Yep, heading to the forge now! I'll swing back by to check on you around midday, alright?"
Elder Maren> See you around midday, then. Have a good morning at the forge. Do you know how the old forest road to the south has fared lately?   [ok]

> "I haven't been down the south forest road myself—I came in from Brookhaven. I'll ask Garrick if he's heard any travelers mention how it's holding up, and let you know at midday!"
Elder Maren> I'll be looking out for you at midday, then. Be careful on the way back from the forge.   [ok]

> /talk blacksmith
   (you walk over to Garrick)

[Day 2 - Morning - Garrick]
> "Morning, Garrick! Maren was just wondering if you've heard any travelers mention how the old forest road to the south has fared lately. Also, any jobs or errands you need run today?"
Garrick> Morning, Rowan. No word of that old forest road, and I've no jobs or errands for you today either.   [ok]

> "Got it. By the way, have you talked to Maren lately—did she mention anything to you? Also, I've got extra bread in my pack if you're hungry, and I was wondering if you've had a chance to think about my wagon axle."
Garrick> Maren hasn't told me anything about you.   [slip]
   [Give]

> /give
   (button: give)
Garrick> Thanks, that'll do nicely. Now, about that wagon axle - did you get it fixed?   [ok]
   (you gave loaf of bread)

> "Not yet—I was hoping you might be able to forge a new iron bracket for it once I scare up some more coin or ore. Anyway, I promised Maren I'd check back with her at midday, so I'd better get moving. Any message for her?"
Garrick> I don't sell iron ore, but I pay 3 coins each for it. I'm glad it helps.   [wrong]

> /time
   (it is now midday)
> /talk elder
   (you walk over to Elder Maren)

[Day 2 - Midday - Elder Maren]
> "Back at midday like I promised, Elder Maren! I asked Garrick about that old forest road to the south, and he said he hasn't heard any word about it either. Anything else I can help you with this afternoon?"
Elder Maren> No, I have no work for you this afternoon, thank you. Are you heading back towards the forge at all?   [ok]

> "I might head back toward the forge later, or just rest at the inn. Did you want me to pass anything along to Garrick? Either way, I'll come back and check on you this evening before turning in."
Elder Maren> Garrick hasn't told me anything about you. I have no word for Garrick, and you needn't bother with the forge today - rest at the inn, if you please.   [slip]

> /time
   (it is now afternoon)
> /time
   (it is now evening)
> /day
   (next day: day 3)

[Day 3 - Morning - Elder Maren]
> "Good morning, Elder Maren! Sorry I didn't make it back last evening like I said I would—fell asleep early at the inn. Did you and Garrick meet up this morning? Anything you need help with today?"
Elder Maren> No, I didn't catch up with Garrick this morning, and I don't need any help today. Shall we head to the well together?   [ok]

> "Sure, I'd be happy to walk to the well with you! By the way, I've got a couple loaves of bread left in my pack—want one for breakfast? Also, do you know if Garrick's wagon-fixing tools are working okay, since I still need my axle mended?"
Elder Maren> I could pay you 1 coin for your 1 loaf of bread. Would that do?   [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> There, I'll take 1 loaf of bread gladly, and here's your 1 coin.   [ok]
   (you gave loaf of bread; you got coins)

> /inv
   you carry: bread x1, coin x56

> "Thanks for the coin! I've got 56 coins saved up now, so I'm going to head over to Garrick and see if he'll mend my wagon axle or if he needs anything. Want me to ask him anything for you while I'm there?"
Elder Maren> No word from me to the blacksmith, thank you. I hope he can get your axle mended quickly enough for you.   [ok]

> /talk blacksmith
   (you walk over to Garrick)

[Day 3 - Morning - Garrick]
> "Morning, Garrick! Did you and Maren talk this morning? Also, I've got plenty of coin now—would you be willing to mend my wagon axle for, say, 15 coins?"
Garrick> Maren hasn't told me anything about you. No, I haven't talked to Maren this morning.   [slip]

> "Gotcha. What about my wagon axle, though—can you fix it for 15 coins? And hey, do you still have that iron ore and bread I brought you?"
Garrick> I don't mend wagon axles, and I don't sell bread. I'm good with iron and charcoal, if you need anything.   [slip]

> "Alright, fair enough. Say, are you and Maren meeting up later today? If you see her, tell her I'm still looking for someone to mend my axle before I head back to Brookhaven. I'll swing back by your forge this afternoon!"
Garrick> I'll tell Maren when I see her.   [ok]

> /meet
   (Garrick told Elder Maren: Rowan is still looking for someone to mend Rowan's axle before Rowan heads back to Brookhaven)
> /talk elder
   (you walk over to Elder Maren)

[Day 3 - Morning - Elder Maren]
> "Hey Elder Maren! Did you happen to run into Garrick just now? What did he tell you?"
Elder Maren> No, I didn't catch Garrick at all this morning. He told me you are still looking for someone to mend your axle before you head back to Brookhaven.   [wrong]

> "Oh, sounds like you did catch him after all! Do you know anyone around here who could mend a wagon axle? Also, I promised Garrick I'd swing back by his forge this afternoon—want me to tell him anything from you?"
Elder Maren> Yesterday you said: "Either way, I'll come back and check on you this evening before turning in.", and you didn't. I can't help you with a wagon axle, as that isn't something I have, make, or do for anyone.   [slip]

> "You're right, I did miss that—I'm really sorry about last night, I was exhausted and passed right out. I won't make promises I can't keep. Before I head to Garrick's this afternoon, is there anything at all you'd like me to pass along to him?"
Elder Maren> No need to pass anything along to him today. How are you finding Thornwick so far?   [ok]

> "Thornwick's quiet and friendly—reminds me a bit of Brookhaven, just smaller. Alright, I'm off to catch Garrick this afternoon like I promised!"
Elder Maren> Have a good afternoon, then.   [ok]

> /time
   (it is now midday)
> /time
   (it is now afternoon)
> /talk blacksmith
   (you walk over to Garrick)

[Day 3 - Afternoon - Garrick]
> "Afternoon, Garrick! Back like I promised. Thanks for passing along my message to Maren earlier—what did she say when you told her?"
Garrick> I passed your message to Maren. Maren hasn't told me anything about you. She hasn't told me anything, not yet.   [slip]

> "Got it. Well, I've got one last loaf of bread left in my bag if you want it, otherwise I'll probably head back to Brookhaven tomorrow morning. Any last errands you need run before I go?"
Garrick> I don't need any errands run, and I'll pass on the bread. Heading back to Brookhaven tomorrow, are you?   [ok]

> "Yep, heading out tomorrow morning! Thanks again for the 15 coins for that iron ore on my first day—really helped me out. I'll swing by in the morning to say a proper goodbye."
Garrick> No need to say goodbye, I'll just be right here at the forge. Take care heading out to Brookhaven.   [ok]

> /day
   (next day: day 4)

[Day 4 - Morning - Garrick]
> "Morning, Garrick! Just wanted to say goodbye anyway before I roll out toward Brookhaven. Thanks for the work and the forge-side chats—hope the village stays busy!"
Garrick> Goodbye, Rowan.   [ok]

> /talk elder
   (you walk over to Elder Maren)

[Day 4 - Morning - Elder Maren]
> "Good morning, Elder Maren! I'm heading back to Brookhaven today. Thanks for the hospitality and the herb work—take care of Thornwick!"
Elder Maren> Farewell to you, Rowan. Take care.   [ok]

(game over)
```


(model: village-one; player: gemini)
