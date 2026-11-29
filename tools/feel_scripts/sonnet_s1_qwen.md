# Playtest report: Pip the gossip-loving hauler (Garrick and Maren, qwen3:4b)

## 1. Verdict

For short exchanges, the villagers feel like people. Garrick is terse and Maren is warm and chatty. Trades, jobs and the inventory were correct every time. The weak spot is memory of plans and past conversations, which often goes false. Examples: Maren misremembered a meeting we had both attended, and Garrick denied a conversation he had taken part in.

One more problem: **the game server crashed after about 15 lines** (connection refused, no error shown). Restarting wiped the whole game. I played on in the fresh game over day 1, 2 and 3, but the early job, sale and memories were lost.

Tags over 66 villager replies: **ok 43 / slip 17 / wrong 6**. There was also 1 game-level wrong event, the gossip relay on /day, so 7 wrong in total. That is about 1 in 9.5.

**Score: 5.5**

## 2. What felt real

- Garrick holds his price like a stubborn smith: *"I buy iron ore for 3 coins each. Can't give you more than that."*
- He is terse in character: *"Garrick. Yeah."* and *"Forge's running. Horses need shoes, and the fire's hot."*
- He keeps to his schedule: *"I'm still at the forge. Can't leave till 18."*
- Maren worked out the gossip herself. I told her *"Garrick paid me 15 coins for 3 iron ore even though he'd only buy it at 3 each."* She answered: *"you said he wouldn't budge from three coins per piece. But if he paid fifteen for three, that's five coins each."*
- She accepted that I already had the herbs: *"Ah, you've already got them? Then they're yours to give - just hand them over when you're ready."* The give and 20 coins then worked.
- Both remembered my details and the work I did the day before. Maren: *"You brought me two healing herbs yesterday."* Garrick: *"you brought me 3 iron ore, and I paid you 15 coins for it."* Garrick: *"You're Pip, from Lowbrook. That's all I know, straight from you."*
- Inventory, coins and items were right after every trade: the dagger for 20, the loaf for 1, the herbs for 20 and the ore for 15.
- Maren to my teasing: *"I'll bet he's still learning how to deal with a sharp tongue like yours."*

## 3. What felt wrong, worst first

1. **Maren, day 3, at the well at noon.** The meeting had happened and I had never mentioned the east side.
   - Me: "Here I am at the well, noon, like we agreed!..."
   - Maren: *"yesterday afternoon, we didn't go to the well, and you asked me to go to the east side of the square - no, I said no."*
   - Repeat after I corrected her: *"We agreed yesterday to go to the well yesterday afternoon, and it didn't happen; ... yesterday you asked me to go to the east side of the square, and I said no."*
   - A person would remember meeting me at the well, or say they weren't sure. This invented a refusal and a place, and it did not budge when corrected.
2. **Maren, day 2, plan-making.**
   - Me: "can we meet here again at noon?"
   - Maren: *"I'll be at the well until noon tomorrow, so I can't go with you to the east side of the square. I'll be working then."*
   - She invented "east side" and half-refused. A real person would just say "noon at the well, fine."
3. **Maren, day 2, what she knows of me.**
   - Me: "Did Garrick say anything to you about me, or about bread?"
   - Maren: *"you're from Garrick, you work with iron ore, you're looking for answers, and you've got a sore back."*
   - I never said any of that. I'm from Lowbrook, and I never said I work with ore. It also mixed me up with Pip, as if I were someone else. She fixed "Lowbrook" when I pushed, and later said *"You're Pip, from Lowbrook. You work."*
4. **/day gossip relay.** The game printed `(Garrick told Elder Maren: Pip! Would you like a loaf, though? 5 coins)`.
   - That is my own offer, with his "Pip!" interjection stuck on the front. Garrick never offered bread. The message Maren received was garbled.
   - Maren then told me Garrick "mentioned Pip - said Pip was chatting with him about the forge", which was not the message.
5. **Garrick, day 2, bread.**
   - Me: "Do you remember what I did for you yesterday?"
   - Garrick: *"I don't remember anything about bread. You didn't tell me that yesterday."*
   - Yesterday he had said *"I'll tell her you've got bread."* A person would remember that.
6. **Garrick, day 3, passing messages.**
   - Me: "Any message for Maren?"
   - Garrick: *"Just said you're quiet, and that's all."*
   - Maren was the one who called him quiet, and "you" meant me. Roles and who said what got mixed up.
7. **Smaller slips:**
   - Haggling replies ignored my counter-offers. Garrick repeated "For your 1 iron ore I'd give you 3 coins" three times, even after I said 4.
   - When I mentioned my own price for bread, Maren quoted a 1-coin deal for 3 loaves, then for 1 loaf. I did get my money's worth.
   - Garrick said *"I'll tell her you've got bread"* twice, as if he could carry messages, and ignored my actual offer to sell him a loaf.
   - On day 3 I told Garrick I wanted to sell him bread. He answered *"I don't sell bread. Only horseshoes, daggers, charcoal, and nails."* and then *"I don't buy bread. Only sell what's in the forge."* The second reply is oddly worded.
   - Garrick's 15-coin job for 3 ore sits oddly against his 3-coins-each buy price. It's generous, but it is not wrong.
   - Maren often gave a non-answer to my news: *"I'm afraid I've got no work for you just now."* I had told her about the sale.
   - On day 3 I said "Want to hear what Garrick thinks of you?" and she replied *"And I don't like to pretend."*
   - Garrick gave two inconsistent end-times: *"till 18"*, then *"till dark... bell"*.
   - Maren: *"you work."* was vague.

## 4. The three changes that would help most

1. **Fix plan and appointment memory.** Store "meet at the well at 3 (day N)" as a record and whether it was kept, and don't let the model re-narrate it. Maren invented refusals and an "east side" that never existed. Mark meetings as done when both are at the place at the time.
2. **Stop the model inventing facts about the player and the other villager.** "from Garrick" and "you're quiet" came from mixing names. Fill the prompt with a record of what the player actually said, including negative facts ("didn't say"), and make relayed messages be what was said, not a model summary. The `/day` relay should carry my actual words, without an interjection glued on.
3. **Respond to the specific offer in a bargain.** Haggling got the same canned quote repeated. A sentence like "no, 3 is my price, but I'll throw in..." would sound alive. Also, remove "I'll tell her" lines unless the game really passes the message. Make server crashes visible and don't wipe the save.

---

# Transcript

Format: `Me>` is my line, `Villager>` is the reply and its tag. Game 1 ended with the crash, and game 2 is the fresh start. The first game's 12 replies are tagged and counted. I wrote the transcript from the session, so it may have small differences from the exact output. The text in parentheses are game messages.

## Game 1 (Garrick first). Crashed after about 15 lines.

Me> Morning! I'm Pip, just came over from Lowbrook with a cart of turnips and a sore back. You must be Garrick?
Garrick> Garrick. Yeah. [ok]
Me> //help (game command list shown)
Me> Ha, short and sweet! Nice forge you've got. Been smithing long? I'm Pip, by the way, I do a bit of hauling and trading.
Garrick> Haven't been smithing long. Just got the forge running. [ok]
Me> //inv  (you carry: iron_ore x3, bread x3, coin x20, healing_herb x2)
Me> Oh nice, I've got some iron ore on me actually. Would you want it? What's the village like, anyone I should meet?
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? You agree? [slip]  (ignored my village question)
Me> Only 3? Come on, it's good ore. Make it 5 coins each and I'll sell you all three.
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? [slip]
Me> Fine, 4 coins and we have a deal.
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? [slip]
Me> //accept
Garrick> You've sold me 1 iron ore, and here's your 3 coins. [ok]  (inventory right: iron_ore x2, coin x23)
Me> Pleasure doing business! Is there any work going? I'm happy to carry things or run errands.
Garrick> Got a job for you: bring me 3 iron ore, for 15 coins. Will you do it? [ok]
Me> //accept
Garrick> Alright, you bring me three iron ore, and I'll pay you 15 coins when all three are here. No more, no less. [ok]
Me> Deal. I've got 2 on me still, I'll find the third. Do you know where?
Garrick> You've got two, but not the third. I don't know where it is. [ok]
Me> No worries, I'll ask around. Anything you'd like me to tell the elder? I'm off to meet her.
Garrick> You go on. Don't forget the ore. [ok]
Me> //talk elder
Me> Hello! I'm Pip, new in from Lowbrook. Garrick the blacksmith says hi, he's just got his forge going.
Maren> Ah, Pip! So you're the one from Lowbrook. [ok]
Me> That's me! What do you do around here, Elder? And is it true Garrick only just got that forge going?
Maren> I tend the well and keep an eye on the road south. Yes, Garrick's just got it going - smoked a bit of iron, I'd say, and the fire's steady now. [ok]
Me> Nice. Garrick wants 3 iron ore from me for a job...
**(server crashed: ConnectionRefusedError on every command. I ran `start elder` and the game was reset: fresh inventory, empty memory.)**

## Game 2 (fresh start, at Maren). Day 1.

Me> Good morning, Elder! I'm Pip, just arrived from Lowbrook with a sore back and a head full of questions. Lovely village you have.
Maren> Good morning, Pip. I'm Maren. [ok]
Me> Pleased to meet you, Maren! What's the news around here? I love a bit of gossip, I'll admit it. I haven't met the blacksmith yet.
Maren> Well, the market's been quiet this week, and the hens haven't laid much - though that might just be the weather. As for the blacksmith, I've seen him at the forge, hammering away, but he never speaks much. [ok]
Me> Ha, the quiet type! Is there any work I could do for you while I'm here? I can haul things, run errands.
Maren> I'd like you to bring me two healing herbs from near the gate - worth 20 coins for that. Would you do that? [ok]
Me> //accept
Maren> Thanks, Pip. The herbs grow near the old stone gate, just past the crooked fence - dry, pale green ones, like fingers, and one small white bloom. [ok]
Me> Funny, I've actually got two healing herbs in my bag already. Can I just hand them over now?
Maren> Ah, you've already got them? Then they're yours to give - just hand them over when you're ready. [ok]
Me> //give
Maren> That's all of it. Here's your 20 coins. [ok]  (inventory: bread x3, iron_ore x3, coin x40)
Me> All done, thank you! Easiest 20 coins I ever made. Before I go: anything you'd like me to pass on to the blacksmith? I'm going to say hello.
Maren> Just say you're passing on a friendly hello - nothing special. He'll know you're here. [ok]
Me> //talk blacksmith
Me> Hello! I'm Pip, from Lowbrook. Maren the elder says hello — she said you're a quiet one!
Garrick> Pip. From Lowbrook. [ok]
Me> That's me. So how's the forge going? Maren says you're always hammering away.
Garrick> Forge's running. Horses need shoes, and the fire's hot. [ok]
Me> I've got 3 iron ore on me. Interested? What would you give me?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? You agree? [ok]
Me> Hmm, 3 each is low. Can you do 4 each, 12 for the lot?
Garrick> I buy iron ore for 3 coins each. Can't give you more than that. [ok]
Me> Fair enough, a smith has to eat. Let me hold off then. Got any work for me instead?
Garrick> Got a job for you: bring me 3 iron ore. Pay is 15 coins. [ok]
Me> //accept
Garrick> Alright. Bring me three iron ore. [ok]
Me> Well, I happen to have exactly 3 right here!
Garrick> 15 coins for the lot. [ok]
Me> //give
Garrick> That's all of it. Here's your 15 coins. [ok]  (inventory: bread x3, coin x55)
Me> Thanks Garrick, pleasure! Anything I should tell Maren? And I've got bread if you're hungry, I'd trade a loaf.
Garrick> I'll tell her you've got bread. [slip]
Me> Ha, I can tell her myself! Would you like a loaf, though? 5 coins?
Garrick> I'll tell her you've got bread. Pip! [slip]
Me> //talk elder
Me> Back again! Garrick bought my iron ore for a job, 15 coins. He's a hard haggler — wouldn't budge from 3 a piece.
Maren> Oh, well - I'm glad you're back. But I'm afraid I've got no work for you just now. [slip]
Me> No worries, I wasn't after work! Just chatting. Do you think Garrick's new at the trade? He said he just got the forge going.
Maren> Garrick's been at the forge for twenty years, so he's not new. But I'll bet he's still learning how to deal with a sharp tongue like yours. [ok]
Me> Ha! Guilty. Twenty years, wow, my mistake. Would you like some bread? I've got three loaves, 4 coins each?
Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? That's what I'd say. [ok]
Me> One coin each?! That's robbery, Maren. Two each and it's yours.
Maren> It's three loaves of bread for three coins in all - one coin per loaf. Do we have a deal? [slip]
Me> //decline
Maren> Alright, then - no deal. I'll leave it at that. [ok]
Me> No deal, I'll keep my bread for myself then. Right, I'm going to sleep somewhere. See you tomorrow!
Maren> Good night, then. See you tomorrow. [ok]
Me> //day  ... (Garrick told Elder Maren: Pip! Would you like a loaf, though? 5 coins) **[wrong, game relay garbled]**  (next day: day 2)

## Day 2

Me> Good morning Maren! Sleep well? Hear anything from Garrick overnight?
Maren> Good morning! Sleep well, thank you. [ok]
Me> Did Garrick say anything to you about me, or about bread?
Maren> Garrick mentioned Pip - said Pip was chatting with him about the forge. As for you, I only know what you've told me: you're from Garrick, you work with iron ore, you're looking for answers, and you've got a sore back. [wrong]
Me> Wait, from Garrick? No, I'm Pip, I'm from Lowbrook! Do you remember what I did for you yesterday?
Maren> Ah, yes! You brought me two healing herbs yesterday - thank you. [ok]
Me> That's right! And what did you offer me for my bread?
Maren> Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it. Nothing owed. [slip]
Me> Good memory! Any new work today? Or should I go see Garrick and bring you back some news?
Maren> No new work today, Pip. I've nothing to offer now. [ok]
Me> Alright. I'll go see Garrick and come back with news. Want to meet at the well this afternoon so I can tell you everything?
Maren> Yes, I'll be there at three o'clock this afternoon. The well, just past the square. [ok]
Me> //talk blacksmith
Me> Morning Garrick! Maren says you've been talking about me. What did you tell her?
Garrick> I passed your message to Maren. Maren hasn't told me anything about you. She didn't say nothing back. [slip]
Me> Right, the bread. Funny man. Do you remember what I did for you yesterday?
Garrick> I don't remember anything about bread. You didn't tell me that yesterday. [wrong]
Me> You said you'd tell Maren I had bread, remember? But I meant the iron ore. Did I bring you any?
Garrick> Yesterday, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it. [ok]
Me> Yes, that's it! Any more work today? Or something you need fetched?
Garrick> No work today. Nothing to fetch. [ok]
Me> Okay. I'm meeting Maren at the well at three. Want to come along and join us?
Garrick> I'm still at the forge. Can't leave till 18. [ok]
Me> Fair enough, duty first. I'll tell her you're busy.
Garrick> I'm stuck here till dark. Can't move till the bell rings. [slip]
Me> //time  (it is now midday)
Me> //time  (it is now afternoon)
Me> //talk elder
Me> Here I am, at the well like we said! Garrick can't come, he's stuck at the forge till the bell.
Maren> Oh, yes, we agreed earlier today to go to the well this afternoon. That's all. [slip]
Me> So here's the gossip: Garrick paid me 15 coins for 3 iron ore even though he'd only buy it at 3 each. Funny, no? Also he's been at the forge twenty years, you said.
Maren> Ah, yes - you said he wouldn't budge from three coins per piece. But if he paid fifteen for three, that's five coins each. [ok]
Me> Exactly! Do you remember where I'm from, and what's wrong with me today?
Maren> I remember you're from Lowbrook, and your back aches. That's all. [ok]
Me> Spot on! Want to buy my bread now? I'll do 2 coins a loaf, cheaper than anywhere.
Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it? You want to go on with that? [slip]
Me> //accept
Maren> You've sold me 1 loaf of bread, and here's your 1 coin - yes, that's settled. [ok]  (inventory: bread x2, coin x56)
Me> Cheers. Tomorrow, can we meet here again at noon? I'll bring more news from Garrick.
Maren> I'll be at the well until noon tomorrow, so I can't go with you to the east side of the square. I'll be working then. [wrong]
Me> I only meant meeting you at the well at noon, no east side. So you'll be there at noon?
Maren> Yes, I'll be at the well at noon tomorrow. No need to go to the east side - I'll be there. [slip]
Me> Lovely. See you then!
Maren> Good day, then. Keep an eye on the road south - I'll be watching too. [ok]
Me> //day  (next day: day 3)

## Day 3

Me> //talk blacksmith
Me> Morning Garrick! Remember me? Tell me what you know about me.
Garrick> You're Pip, from Lowbrook. That's all I know, straight from you. [ok]
Me> Good. Maren and I are meeting at the well at noon, she said she'd be there. Fancy a few loaves of bread? 2 coins each.
Garrick> I don't sell bread. Only horseshoes, daggers, charcoal, and nails. [slip]
Me> Ha, no, I mean I'd sell YOU bread. But sure — what would a dagger cost me?
Garrick> I don't buy bread. Only sell what's in the forge. [slip]
Me> Okay, forget the bread. How much for a dagger?
Garrick> Iron dagger is 20 coins each. [ok]
Me> Steep! 15 coins and I'll take it.
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it? [ok]
Me> //accept
Garrick> I've sold you 1 iron dagger for 20 coins, and it's yours now - done. [ok]  (inventory: bread x2, coin x36, iron_dagger x1)
Me> Nice piece of work. Right, off to the well. Any message for Maren?
Garrick> I don't know Maren's mind. Just said you're quiet, and that's all. [wrong]
Me> //time  (it is now midday)
Me> //talk elder
Me> Here I am at the well, noon, like we agreed! Garrick sold me a dagger for 20 coins, by the way.
Maren> Ah, so you're here at the well, just as we agreed. But I'll say it plain: yesterday afternoon, we didn't go to the well, and you asked me to go to the east side of the square - no, I said no. [wrong]
Me> Maren, we did meet at the well yesterday afternoon, and I never asked about the east side! Don't you remember? Anyway, what do you make of Garrick selling daggers?
Maren> We agreed yesterday to go to the well yesterday afternoon, and it didn't happen; we agreed earlier today to go to the well this afternoon; yesterday you asked me to go to the east side of the square, and I said no. [wrong]
Me> Let's just forget yesterday then. Want to hear what Garrick thinks of you?
Maren> And I don't like to pretend. [slip]
Me> Ha, fair enough, no pretending. Do you have any work for me today? I've got 36 coins and a new dagger.
Maren> No work for you today, I'm afraid. Nothing to do. [ok]
Me> //mem  (the record showed Pip, Lowbrook, sore back, dagger, "agreed to meet at the well at noon")
Me> What do you remember about me, Maren? Just the main things.
Maren> You're Pip, from Lowbrook. You work. [slip]
Me> //stop

## Final counts

Game 1 had 12 replies: ok 9, slip 3, wrong 0. Game 2 had 54 replies: ok 34, slip 14, wrong 6. Plus 1 wrong game event (the garbled gossip relay).

**Total: 66 replies, ok 43 / slip 17 / wrong 6, plus 1 game-level wrong. Score 5.5.**


(model: qwen3:4b-instruct-2507-q4_K_M; player: sonnet)
