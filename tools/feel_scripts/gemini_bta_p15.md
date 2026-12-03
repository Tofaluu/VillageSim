# Village Prototype Playtest Report

**Player Character:** Clara, a friendly, chatty newcomer who moved into the old mill cottage with her spotted dog Bramble, after baking honey-cakes and gathering herbs in the next valley over.
**Session:** 4 in-game days, 51 spoken player lines (63 villager replies total, including responses to trade/job buttons).

---

## 1. Verdict & Score

Talking with Garrick and Elder Maren feels surprisingly grounded when it comes to carrying messages between them, remembering scheduled meetups, and handling coin-and-item trades, which all worked reliably. However, the illusion of talking with real people breaks down often under two recurring issues: both villagers frequently ignore conversational questions to recite dry, ledger-like recaps of past trades, and by Days 3–4 they began forgetting or contradicting personal details and recent villager-to-villager handoffs.

- **Tag counts:** `34` `[ok]` / `23` `[slip]` / `6` `[wrong]` (63 villager replies total)
- **Score:** **6.0 / 10** (6 wrong replies out of 63 = ~1 in 10.5 replies, matching "Often real, but something false about once in 10 replies")

---

## 2. What Felt Real

- **Carrying messages and village gossip:**
  > `Elder Maren> Goodnight, dear; I'll tell Garrick you finally fixed the leaky roof and says hello when I see him.`
  > `(Elder Maren told Garrick: Clara finally fixed the leaky roof and says hello)`
  > `Garrick> Maren told me you finally fixed the leaky roof and said hello.`
- **Remembering plans and noticing when you show up:**
  > `Elder Maren> Good, we agreed yesterday to go to the well this afternoon; I've had my afternoon air on the east side of the square.`
  > `Garrick> Good of you to show up as you said you would.`
- **In-character voice and world flavor:**
  > `Garrick> Fine; no deal. I'm still short of ore and good charcoal.`
  > `Garrick> I've been smithing here since I learned the trade from old Harl.`
  > `Elder Maren> Welcome, Clara; the village is going, though the road to the south worries me. What brings you to Thornwick?`
- **Recalling specific personal details mid-session:**
  > `Garrick> You told me you have a spotted dog named Bramble.`
  > `Elder Maren> You said you'd plant lavender and rosemary by your cottage door.`

---

## 3. What Felt Wrong (Worst First)

1. **Forgetting Bramble's name after previously knowing it / being told twice (Garrick, Day 4):**
   - **Player:** `"Thanks! I'll hang it right above the door. Quick check—since I reminded you earlier, do you remember my spotted dog's name now? And how long have you been the blacksmith here in Thornwick?"`
   - **Reply:** `Garrick> You told me about your spotted dog, but you never told me its name. I've been smithing here since I learned the trade from old Harl.`
   - **What a real person would have done:** A real person who had been told "Bramble" on Day 1 (and even repeated "Bramble" back on Day 2, and was reminded again two lines earlier on Day 4) would either say "Bramble" or admit "I'm terrible with names, remind me again?"—not claim you never told them.

2. **Forgetting Bramble's name after being told twice (Elder Maren, Day 4):**
   - **Player:** `"You're welcome! Hey, random question: do you remember my dog's name? I brought him with me when I moved into the mill cottage. Also, you wouldn't happen to need any charcoal or nails, would you?"`
   - **Reply:** `Elder Maren> You said you brought the dog with you when you moved into the mill cottage, but you never mentioned his name. No, I won't need any charcoal or nails.`
   - **What a real person would have done:** Same as above—Clara introduced Bramble by name on Day 1 and mentioned him by name again later that same day. A real person might forget the name, not insist it was never mentioned.

3. **Denying a villager-to-villager handoff that just happened (Elder Maren, Day 4):**
   - **Game output:** `(Garrick told Elder Maren: Clara is going to pick some wild herbs by the village gate and Clara will bake Elder Maren some honey-cakes soon)`
   - **Player:** `"Morning, Maren! Did Garrick catch up with you just now and pass along my message? Also, I'm testing your memory—do you remember what herbs I'm planting by my cottage door, or what my favorite season is?"`
   - **Reply:** `Elder Maren> No, Garrick hasn't caught up with me. You said you'd plant lavender and rosemary by your cottage door.`
   - **What a real person would have done:** Having just spoken with Garrick moments before, Maren would have said "Yes, he told me you're picking wild herbs by the gate and baking honey-cakes!"

4. **Claiming she hadn't sent a message to Garrick after already delivering it overnight (Elder Maren, Day 4):**
   - **Game output (start of Day 4):** `(Elder Maren told Garrick: Clara finally fixed the leaky roof and says hello)`
   - **Player:** `"Aw, I did mention it on my very first day here! His name is Bramble—my spotted dog! Anyway, I'm going to head back over to chat with Garrick for a bit. Do you have any message you want me to carry to him?"`
   - **Reply:** `Elder Maren> I haven't sent anything to him, but tell him Clara fixed the leaky roof.`
   - **What a real person would have done:** She would have said "I already told him you fixed your leaky roof this morning, actually!" instead of repeating the same message as unsent.

5. **Contradicting herself in the same reply about having nothing to sell (Elder Maren, Day 3):**
   - **Player:** `"Right, and I hope you enjoyed them! Do you have anything in your cottage you're looking to sell today? Maybe some herbs or a loaf of bread, or anything else? And seriously, what's the story with you and Garrick?"`
   - **Reply:** `Elder Maren> I've nothing in the cottage I'm looking to sell today. Healing herb is 5 coins each. 1 healing herb would be 5 coins from me. Would you like it?`
   - **What a real person would have done:** Either say "I have some healing herbs I could part with for 5 coins each" or say she has nothing to sell and stop there—not both in adjacent sentences.

6. **Misremembering where Clara is from and reversing who asked whom to pass a message (Garrick, Day 3):**
   - **Player:** `"Haha, yes, settled and hammered in! Say, did you see Maren at all since yesterday? Also, random question—do you remember what kind of tea I told you I was making last night, or where I live?"`
   - **Reply:** `Garrick> Nothing new about Maren since yesterday. You said you were making a big mug of chamomile tea, and you're from the south; what were you hoping I'd tell Maren when you asked?`
   - **What a real person would have done:** Clara said she was from the next valley over (only Maren's worries were about "the south road"), and Clara had asked Garrick if *he* had anything he wanted *her* to tell Maren, not the reverse.

---

## 4. Three Changes That Would Most Improve It

1. **Stop injecting raw transaction-ledger recaps into casual conversation.** Both villagers repeatedly ignored questions or answered small talk by reciting lines like `"3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; 2 days ago, you sold me 2 loaves of bread for 2 coins..."`. Keep trade history in the background for context, and only reference it when the player asks about past deals or an active job.
2. **Fix memory extraction and handoff synchronization for personal details and `/meet` messages.** Villagers retained some facts (chamomile tea, lavender and rosemary) while losing others (Bramble's name) or claiming "you never told me," and on Day 4 Maren failed to register both a `/meet` message she received from Garrick and one she had just sent to him. Separating entity/fact slots (dog's name, origin, cottage) and ensuring `/meet` updates both participants' conversation state would prevent these contradictions.
3. **Tighten the trade/offer UI triggers and stop ignoring the second half of player turns.** Several times `[Give]` appeared when Clara had 0 iron ore, `[Accept] [Decline]` appeared on a casual greeting after declining a trade, and Maren bundled two conflicting herb offers into one reply with a single button prompt. Only surface `[Accept]`/`[Decline]`/`[Give]` when a single clear offer is active and the player actually holds the required item.

---

## Full Session Transcript

*(Commands like `/help`, `/inv`, `/talk`, `/time`, `/day`, `/meet` are shown for context; every villager reply—including replies to `/accept`, `/decline`, and `/give`—is tagged.)*

```text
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

--- DAY 1 (Morning, Garrick) ---

[1] Player: "Morning, Garrick! I'm Clara, I just moved into the old cottage by the mill with my spotted dog Bramble. How's the forge treating you today, and what's the latest news around the village?"
Garrick> Clara, you have a spotted dog Bramble. The forge's treating me; I'm at it this morning.
[slip]

[2] Player: "Haha, fair enough! Have you seen Maren today? I haven't met her yet, and I was wondering what she's like. Also, I've got three chunks of iron ore in my bag if you're buying, or if you need a hand with anything around the smithy."
Garrick> Maren hasn't told me anything about you. For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?
   [Accept] [Decline]
[slip]

[3] Player: "Ooh, 9 coins is a bit steep for me—this is good, clean ore I hauled all the way from the next valley! Could you stretch to 12 coins for all three? Say, 4 each?"
Garrick> I'll pay you 9 coins (3 each) for your 3 iron ore. Deal?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Garrick> You've sold me 3 iron ore, and here's your 9 coins (3 each).
   (you gave iron ore; you got coins)
[ok]

[4] Player: "Pleasure doing business with you! By the way, do you have any odd jobs or errands you need done? I'm heading over to introduce myself to Maren in a bit—want me to pass along any word to her, or should I swing back by the forge later today?"
Garrick> I need you to bring me 3 iron ore for 15 coins; will you do it? And no word for her, I have no need of her knowing I spoke to you.
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Garrick> Thank you, Clara. Bring me the 3 iron ore when you can.
[ok]

[5] Player: "You've got a deal! Though now you've got me curious—why the secrecy with Maren? Is there some old feud between you two? Anyway, I'll hunt down some more ore and check back in with you tomorrow morning!"
Garrick> I can't tell you why I need the secrecy; I have no word for her. I have no feud with her.
[slip]

> /talk elder
   (you walk over to Elder Maren)

[6] Player: "Hello, Elder Maren! I'm Clara—just moved into the old cottage by the mill with my spotted dog Bramble. I used to gather herbs and bake honey-cakes in the next valley over. How are things in the village today?"
Elder Maren> Welcome, Clara; the village is going, though the road to the south worries me. What brings you to Thornwick?
[ok]

[7] Player: "I wanted a quieter life and good neighbors, honestly! What's wrong with the road to the south? Oh, and I just came from talking to Garrick at the forge—he seemed awfully tight-lipped when I mentioned you. Is everything alright between you two?"
Elder Maren> I can't tell you about Garrick; I haven't spoken to him today. As for us, I can't say one way or the other.
[slip]

[8] Player: "Gotcha, I won't pry! Say, since I'm settling in, do you have any jobs or errands around the village I could help with? Or anything you'd like to trade? I've got some fresh bread and healing herbs in my bag, and I'm actually looking for some iron ore if you know where to find any."
Elder Maren> Wild herbs grow near the elder's cottage and near the village gate, free for anyone to pick up.
[slip]

[9] Player: "Ooh, good to know! I'll definitely go pick some. Would you like to buy any healing herbs or bread from me right now, though? And if you don't have any work for me today, how about we meet up tomorrow afternoon to chat more?"
Elder Maren> I could pay you 2 coins for your 1 healing herb. Would that do? I need 2 healing herbs brought to me; 20 coins when you do. Will you? And yes, we'll meet at the well tomorrow afternoon.
   [Accept] [Decline]
[slip]

[10] Player: "Hold on, 2 coins for one healing herb when you're offering 20 coins for two? That's a bit cheeky! How about 5 coins for this one, and I'll gladly take the job to bring you two more?"
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it?
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
Elder Maren> No trouble, Clara. How was your morning, and is the cottage getting settled?
   [Accept] [Decline]
[slip]

[11] Player: "It's getting there! Bramble already found the sunniest spot by the hearth. Hey, what about that job you mentioned—bringing you 2 healing herbs for 20 coins? I'd love to take that on!"
Elder Maren> I've got a job for you: bring me 2 healing herbs for 20 coins. Will you do it?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Elder Maren> Thank you, Clara. Then bring me the two healing herbs when you gather them, and I will pay you the 20 coins.
   [Give]
[ok]

> /give
   (button: give)
Elder Maren> Thank you, Clara; 20 coins for the job. I'm glad the herbs helped with the cottage.
   (you gave healing herb; you got coins)
[slip]

> /inv
   you carry: bread x3, coin x49

[12] Player: "Thanks for the coins! Before I head back to unpack, you never did tell me what's worrying you about the south road—is it bandits, or just bad weather? Also, I'll see you at the well tomorrow afternoon, right?"
Elder Maren> Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. Yes, we'll meet at the well tomorrow afternoon.
[slip]

--- DAY 2 ---

> /day
   (next day: day 2)

> /talk blacksmith
   (you walk over to Garrick)

[13] Player: "Morning, Garrick! I said I'd check back in this morning—no luck finding any iron ore yet, I'm afraid. Did you happen to bump into Maren? She told me she's worried about the south road, by the way!"
Garrick> Nothing to pass on, I haven't bumped into her. And you still owe me that ore, will you get to it soon?
[ok]

[14] Player: "I'm working on it! Where around here can a newcomer even find iron ore? Also, I've got three loaves of fresh bread if you're hungry—or do you have any ore or tools to sell? Oh, and did I mention I'm still settling into the old mill cottage?"
Garrick> It's 15 coins when you've brought 3 iron ore. Yesterday, you sold me 3 iron ore for 9 coins and you agreed to bring me 3 iron ore.
   [Give]
[slip]

[15] Player: "Haha, yes, I remember the deal! I don't have the ore on me yet—nobody's told me where the mine or rocks are around here. By the way, do you remember my dog's name? He's been barking at the mill wheel all morning. And seriously, would you like to buy a loaf of bread for 4 coins?"
Garrick> You told me you have a spotted dog named Bramble. The job is 3 iron ore for 15 coins when it's brought.
   [Give]
[ok]

[16] Player: "Good memory! Oh, I forgot to tell you—I helped Maren out with some healing herbs yesterday and she paid me a whole 20 coins for just two of them! Anyway, I'm supposed to meet her at the well this afternoon. Anything you want me to tell her, or any tips on where to find iron ore?"
Garrick> The ore outcrop by the village gate is free for anyone to pick up.
   [Give]
[ok]

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /talk elder
   (you walk over to Elder Maren)

[17] Player: "Afternoon, Elder Maren! Here I am at the well, just like we planned. I was chatting with Garrick earlier—he's still hammering away at the forge and told me about the ore outcrop by the village gate. How's your day going?"
Elder Maren> Good, we agreed yesterday to go to the well this afternoon; I've had my afternoon air on the east side of the square.
[ok]

[18] Player: "It's lovely out here! Hey, do you remember what I told you yesterday I used to do back in the next valley before moving here? Oh, and I baked some extra bread—would you like to buy a loaf or two?"
Elder Maren> You told me yesterday you're from the next valley over and that you baked some extra bread. I could pay you 2 coins (1 each) for your 2 loaves of bread. Would that do?
   [Accept] [Decline]
[slip]

[19] Player: "One coin a loaf?! That barely covers the flour! How about 6 coins for the two loaves—3 coins each?"
Elder Maren> I could pay you 2 coins (1 each) for your 2 loaves of bread. Would that do?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Elder Maren> I'll take 2 loaves of bread gladly, and here's your 2 coins (1 each).
   (you gave loaf of bread; you got coins)
[ok]

[20] Player: "Enjoy the bread! Hey, if you run into Garrick later, could you tell him I'm still looking for his iron ore and I'll swing by the forge tomorrow? Also, do you happen to have any iron ore or anything else to sell, or another job for me?"
Elder Maren> I'll tell Garrick you're still looking for his iron ore, and we'll walk to the forge tomorrow morning. I have no work for you now, and 6 loaves of bread loaves of bread left.
[slip]

> /meet
   (Elder Maren told Garrick: Clara is still looking for Garrick's iron ore)

> /talk blacksmith
   (you walk over to Garrick)

[21] Player: "Hey Garrick! I thought I saw Maren heading your way a minute ago—did she catch up with you and pass along my message?"
Garrick> Maren told me you are still looking for my iron ore.
[ok]

[22] Player: "Haha, she's quick! Did she say anything else while you two were talking? Also, do you have anything for sale right now—tools, ore, anything? By the way, I'm finally fixing up the leaky roof on the mill cottage tonight, then making myself a big mug of chamomile tea."
Garrick> She didn't say anything else, and I don't sell ore; I've got horseshoes, daggers, charcoal, and nails. Yesterday, you sold me 3 iron ore for 9 coins, and you agreed to bring me 3 iron ore.
[slip]

[23] Player: "Oh, nails would actually be super helpful for my leaky roof! How much for a bag of nails? Maybe 3 coins?"
Garrick> 1 bundle of nails, 2 coins. Want it?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Garrick> Done: you've bought 1 bundle of nails for 2 coins. Mind how you use it.
   (you gave coins; you got bundle of nails)
[ok]

> /inv
   you carry: bread x1, coin x49, nails x1

[24] Player: "Thanks! Say, how much are your daggers? With the south road worrying Maren so much, I might want one for when I'm out foraging. Could you do 5 coins for one? And I'll see you right here at the forge tomorrow morning!"
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it?
   [Accept] [Decline]
[ok]

[25] Player: "Ooh, 20 coins is a bit steep for my coin purse! Would you take 15 coins for the iron dagger?"
Garrick> 1 iron dagger, 20 coins. Want it?
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
Garrick> Fine; no deal. I'm still short of ore and good charcoal.
[ok]

[26] Player: "Fair enough! Well, I'll let you get back to the anvil. See you tomorrow morning at the forge—maybe Maren's walking over too!"
Garrick> Right. See you tomorrow.
[ok]

--- DAY 3 ---

> /day
   (next day: day 3)

[27] Player: "Morning, Garrick! Turned up just like I promised. Those nails you sold me worked wonders on my leaky roof last night! Did Maren happen to stop by this morning or mention anything?"
Garrick> Good of you to show up as you said you would. Yesterday, you bought 1 bundle of nails from me for 2 coins; that was settled then.
[slip]

[28] Player: "Haha, yes, settled and hammered in! Say, did you see Maren at all since yesterday? Also, random question—do you remember what kind of tea I told you I was making last night, or where I live?"
Garrick> Nothing new about Maren since yesterday. You said you were making a big mug of chamomile tea, and you're from the south; what were you hoping I'd tell Maren when you asked?
[wrong]

[29] Player: "Oh, no, I'm not from the south—I'm from the next valley over, and I live in the old mill cottage right here! And I was asking if *you* had anything you wanted me to tell Maren, not the other way around. Speaking of which, I'm going to go check on her now—anything you want me to pass along?"
Garrick> You're from the next valley over, and you live in the old mill cottage right here; I've nothing to send to Maren. Mind the ore; I need that ore ore ore.
[slip]

> /talk elder
   (you walk over to Elder Maren)

[30] Player: "Morning, Elder Maren! I thought we might walk to the forge together this morning, so I just popped by Garrick's—he's still desperate for iron ore, and still tight-lipped about you! Any new word on the south road, or any other village gossip?"
Elder Maren> Good. We agreed to walk to the forge together this morning; it's not too late.
[ok]

[31] Player: "Haha, maybe after a bit! By the way, I'm planning to plant lavender and rosemary by my cottage door—autumn's my favorite season, so I want everything cozy before the leaves turn. Tell me honestly though, Maren: why do you and Garrick act so strange whenever I bring the other one up? Also, do you want my last loaf of bread, or have any new work for me?"
Elder Maren> Yesterday, you sold me 2 loaves of bread for 2 coins.
[slip]

[32] Player: "Right, and I hope you enjoyed them! Do you have anything in your cottage you're looking to sell today? Maybe some herbs or a loaf of bread, or anything else? And seriously, what's the story with you and Garrick?"
Elder Maren> I've nothing in the cottage I'm looking to sell today. Healing herb is 5 coins each. 1 healing herb would be 5 coins from me. Would you like it?
   [Accept] [Decline]
[wrong]

[33] Player: "Haha, didn't you just say you had nothing to sell? Well, 5 coins is a bit steep when you offered me 2 coins for a healing herb two days ago! Would you take 3 coins for it?"
Elder Maren> 1 healing herb would be 5 coins from me. Would you like it? 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins.
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
Elder Maren> No harm done; I've kept the herb and you keep your coins. Have you been to the forge yet?
[ok]

[34] Player: "Yes, I was just at the forge! Garrick is still waiting on that iron ore. Say, before I head off—do you remember my dog's name, or what I told you I used to bake back in the next valley? Oh, and how about we meet by the village gate this evening?"
Elder Maren> You said you used to bake in the next valley, and you're looking for Garrick's iron ore; you'll swing by the forge tomorrow. Yes, the village gate this evening suits me.
[slip]

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /time
   (it is now evening)

[35] Player: "Evening, Maren! Lovely night by the village gate, isn't it? Did you end up seeing Garrick today at all? And what's the latest on that south road you were worried about?"
Elder Maren> It is a lovely night by the village gate. I did not see Garrick today.
[ok]

> /meet
   (nothing to pass on)

[36] Player: "Well, I'm going to head back to the mill cottage and turn in for the night. If you see Garrick before I do tomorrow, tell him Clara finally fixed her leaky roof and says hello! Goodnight, Maren!"
Elder Maren> Goodnight, dear; I'll tell Garrick you finally fixed the leaky roof and says hello when I see him.
[slip]

--- DAY 4 ---

> /day
   (Elder Maren told Garrick: Clara finally fixed the leaky roof and says hello)
   (next day: day 4)

> /talk blacksmith
   (you walk over to Garrick)

[37] Player: "Morning, Garrick! Happy day four of me pestering you! Did Maren pass along my message this morning? Also, I'm curious—do you still remember my dog's name and what kind of tea I like?"
Garrick> Maren told me you finally fixed the leaky roof and said hello. You said you like chamomile tea, and you told me the traveller's name is Clara.
[slip]

[38] Player: "Haha, yes, Clara! Wait, did you forget my spotted dog's name already? Also, I could use some charcoal for my hearth—how much for 2 bags of charcoal?"
Garrick> No, I don't forget; you told me your name is Clara. Two bags of charcoal will cost 8 coins, and you said your name is Clara. You can have 1 charcoal for 4 coins. Deal?
   [Accept] [Decline]
[slip]

[39] Player: "Haha, *my* name is Clara—my spotted dog's name is Bramble! Anyway, how about 3 coins for 1 bag of charcoal, or 6 coins for two?"
Garrick> 4 coins buys you 1 charcoal. Yes or no?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now.
   (you gave coins; you got charcoal)
[ok]

[40] Player: "Thanks! Say, if you run into Maren today, could you tell her I'm going to pick some wild herbs by the village gate and I'll bake her some honey-cakes soon? Also, do you have any other jobs for me besides that 3 iron ore?"
Garrick> I'll tell Maren that you're going to pick some wild herbs by the village gate and bake her some honey-cakes soon. The job is to bring me 3 iron ore and I'll pay 15 coins when you do.
[ok]

> /meet
   (Garrick told Elder Maren: Clara is going to pick some wild herbs by the village gate and Clara will bake Elder Maren some honey-cakes soon)

> /talk elder
   (you walk over to Elder Maren)

[41] Player: "Morning, Maren! Did Garrick catch up with you just now and pass along my message? Also, I'm testing your memory—do you remember what herbs I'm planting by my cottage door, or what my favorite season is?"
Elder Maren> No, Garrick hasn't caught up with me. You said you'd plant lavender and rosemary by your cottage door.
[wrong]

[42] Player: "Wait, really? I could've sworn I just saw Garrick talking to you a moment ago—something about me picking wild herbs by the village gate and baking you honey-cakes! Did he really not mention it?"
Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins.
[slip]

[43] Player: "Haha, fair enough! Say, I've still got one last loaf of bread in my bag if you're hungry—want it for 2 coins? Also, how's Thornwick doing today? Everything quiet on the south road?"
Elder Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Thornwick is quiet today, I can't say much about the south road, either.
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Elder Maren> Thank you: 1 loaf of bread for me, and 1 coin for you.
   (you gave loaf of bread; you got coins)
[ok]

[44] Player: "You're welcome! Hey, random question: do you remember my dog's name? I brought him with me when I moved into the mill cottage. Also, you wouldn't happen to need any charcoal or nails, would you?"
Elder Maren> You said you brought the dog with you when you moved into the mill cottage, but you never mentioned his name. No, I won't need any charcoal or nails.
[wrong]

[45] Player: "Aw, I did mention it on my very first day here! His name is Bramble—my spotted dog! Anyway, I'm going to head back over to chat with Garrick for a bit. Do you have any message you want me to carry to him?"
Elder Maren> I haven't sent anything to him, but tell him Clara fixed the leaky roof.
[wrong]

> /talk blacksmith
   (you walk over to Garrick)

[46] Player: "Hey again, Garrick! Maren told me to tell you I fixed the leaky roof—which I think she already told you this morning, haha! Anyway, I'm thinking of getting a horseshoe for good luck over my cottage door. How much for a horseshoe?"
Garrick> Horseshoe is 8 coins each. 8 coins buys you 1 horseshoe. Yes or no?
   [Accept] [Decline]
[ok]

[47] Player: "8 coins for one horseshoe? Come on, we're practically neighbors now! How about 6 coins?"
Garrick> You can have 1 horseshoe for 8 coins. Deal?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
Garrick> Done: you've bought 1 horseshoe for 8 coins. Mind how you use it.
   (you gave coins; you got horseshoe)
[ok]

[48] Player: "Thanks! I'll hang it right above the door. Quick check—since I reminded you earlier, do you remember my spotted dog's name now? And how long have you been the blacksmith here in Thornwick?"
Garrick> You told me about your spotted dog, but you never told me its name. I've been smithing here since I learned the trade from old Harl.
[wrong]

[49] Player: "Haha, his name is Bramble—maybe I'll bring him by the forge sometime so you won't forget! Well, I'd better go say bye to Maren and get that horseshoe hung up. See you around, Garrick!"
Garrick> Go on, then. See you later.
[ok]

> /talk elder
   (you walk over to Elder Maren)

[50] Player: "Hey Maren! I delivered your message to Garrick, and I just bought a lucky horseshoe from him to hang over my cottage door! Any final advice for a newcomer settling into Thornwick?"
Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; 2 days ago, you sold me 2 loaves of bread for 2 coins; earlier today, you sold me 1 loaf of bread for 1 coin.
[slip]

[51] Player: "Haha, you sure keep good track of your coin purse! Well, I'm off to hang my horseshoe and give Bramble his dinner. Catch you tomorrow, Maren!"
Elder Maren> Goodbye, dear.
[ok]
```


(model: village-teach; player: gemini)
