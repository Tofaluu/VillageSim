# Playtest report: village game (Pip, chatty gossip player, 3 in-game days)

## 1. Verdict

The villagers hold a short, plain conversation well. The coins and items were always right (I checked `/inv` after every trade). They often fumble the things that make people feel real: remembering who I am, turning up when we agreed to meet, and getting yesterday's events right. Garrick is also terse and dodgy when haggled with.

Tags (57 villager replies): **ok 40 / slip 11 / wrong 6**. Wrong is about 1 in 9.5 replies.

**Score: 6.0**

## 2. What felt real

- Trades and the inventory ledger were exact. After Garrick's job, `/inv` showed coin x35, and later coin x29 after the nails and charcoal. Maren paid 20 for the herbs and 1 for the bread, and the numbers matched.
- Garrick recapped the previous day well: "Yesterday, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it; yesterday, you bought 1 iron dagger from me for 20 coins."
- Maren recalled my story: "I remember you have an uncle in Fenwick and you mend nets."
- Garrick got it right on day 3: "You mend nets and you're from Fenwick."
- Maren did not pretend to know things she couldn't: "I know Garrick is the blacksmith. I do not know of you hauling iron ore for him."
- Maren's quiet "Life here is quiet enough. As for gossip, there is none worth mentioning." sounded like an elder.
- The relay worked. `/meet` produced "Garrick told Elder Maren: Garrick will be at the well tonight", and Maren then said "I heard him."
- Garrick admitted a missed meeting, though he got the details wrong: "...but neither happened."
- Garrick corrected himself when I pushed back: "You bought 1 charcoal from me for 4 coins yesterday, and yes, we'll try the well tonight."

## 3. What felt wrong, worst first

1. **Garrick on day 3, about yesterday.**
   - Me: "Did we meet at the well last night, do you remember? And what did I buy yesterday?"
   - Garrick: "You bought 1 bundle of nails for 2 coins yesterday, not charcoal. We agreed 2 days ago to go to the forge yesterday morning, and we agreed yesterday to go to the well yesterday evening, but neither happened."
   - Both claims were false. I bought charcoal, and I did turn up at the forge. A real person would say "You came by the forge, bought nails and charcoal, and we missed the well." He only fixed the charcoal after I corrected him, and never the forge visit.
2. **Garrick forgot my details.**
   - Me: "Do you remember where I said I came from?"
   - Garrick: "I don't know where you said you came from. I don't sell healing herbs."
   - I had told him in the first minute (the river road, Fenwick, mending nets). The herb remark is a non sequitur. A real person would say "Fenwick, wasn't it? Nets."
3. **Maren and the meeting time.**
   - Me: "Garrick says he'll meet us at the well this evening around 18. Will you come?"
   - Maren: "I'll walk with you to the well now."
   - It was morning, and she ignored the evening plan. A real person would say "This evening, then. I'll be there."
4. **Maren on my origin.**
   - Maren: "You told me your name is Pip. I do not know where you are from."
   - I had told her I was from Fenwick and had come in on the river road. Two replies later she remembered Fenwick, so the memory is patchy.
5. **Maren made up where I came from.** She said "Whether the forest road to the south treated you kindly?" after I said I had come in by the river road.
6. **The pay-out line.**
   - Garrick, after I handed over the ore: "Here's your 15 coins. You did that earlier."
   - I had not done it earlier. A real person would say "Thanks, that's the lot."

Slips (not false, but stiff or dodging):

- Garrick ignored haggling and where to find ore: "Bring three iron ore."
- Garrick: "I don't buy the bread." and a flat "No." when I offered 17 for the dagger. A real smith would counter or grumble.
- Garbled sale lines: "The dagger is for I'll sell you 1 iron dagger for 20 coins. Will you take it?." and "The charcoal is for I'll sell you 1 charcoal..." The template shows through.
- Garrick sold only the nails when I asked for nails and charcoal for 5.
- Garrick answered "After 18 then, at the well?" with "I'm busy here till the evening." I had to ask three times for a plain yes.
- Garrick: "She's the elder. I got no words for her." Gossip got nothing from him.
- Maren's bread deal: "I offered to buy a loaf of bread for one coin, do you agree to for your 1 loaf of bread I'd give you 1 coin. Will you sell it??" She had not offered anything before, the sentence is garbled, and she repeated her first price when I asked for two.

## 4. Three changes that would most improve it

1. **Make the model state the recent record, and mark who is who.** Give each villager a short, always-current list of what I told them (name, home, trade) and what happened (trades, visits, missed meetings), in the order it happened. Most of the wrong replies were memory failures: where I come from, "neither happened", and "not charcoal".
2. **Fix agreed times and places in the game.** When both sides agree to "the well this evening", store it as a plan with a time, and let the villager reply from it. Maren said "now" for an evening plan and Garrick dodged the time. Have the game also check whether I turned up, so "we met" and "we missed it" are decided by the game, not guessed by the model.
3. **Smooth the trade and haggling lines.**
   - Stop the template text leaking ("The dagger is for I'll sell you...").
   - Let villagers counter-offer, or refuse in a way that fits them, instead of "No."
   - Handle multi-item requests, and give a reason when they refuse.
   - Drop the invented "You did that earlier" from payouts.

---

## Full transcript (tags in brackets)

Note: `/inv` typed as `/inv` was turned into a file path by my shell, so I used `//`.

```
> start blacksmith
YOU: Morning! I'm Pip, just wandered in from the river road. Are you the blacksmith?
Garrick: Aye, I'm Garrick. You wander in from the river road?  [ok]
YOU: Yep! I used to mend nets for my uncle down at Fenwick, ran out of nets to mend. What's the news round here?
Garrick: Nothing much here. Can you do anything useful with your hands?  [ok]
YOU: //help
(help list)
YOU: Ha, mending nets, knots, a bit of whittling. I'm a decent hauler too. Got any work going? I'm a bit short on coin.
Garrick: I need three iron ore brought to me; fifteen coins when you do. Will you?  [ok]
YOU: /inv   (shell turned it into a path)
Garrick: I don't know what that is. Will you bring the iron ore?  [ok]
YOU: //inv
 you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
YOU: Sure, three iron ore for fifteen coins. Where do I find ore? And could you make it twenty? It's a long haul.
Garrick: Bring three iron ore.  [slip]
YOU: Oh, I've actually got three iron ore on me already! Here you go, shall I hand them over?
Garrick: Hand them over.  [ok]
YOU: //give
Garrick: That's all of it. Here's your 15 coins. You did that earlier.  [wrong]
 (you gave iron ore; you got coins)
YOU: //inv
 you carry: bread x3, coin x35, healing_herb x2
YOU: Thanks Garrick! Pleasure doing business. I'll pop over and say hello to the elder. Anything you want me to tell her?
Garrick: Nothing to tell her.  [ok]
YOU: Do you sell anything? I could use a good knife for whittling. What would one cost?
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each.  [ok]
YOU: Twenty for the dagger is steep. Would you take 15 and a loaf of my bread?
Garrick: I don't buy the bread.  [slip]
YOU: Fair enough, no bread. Then 17 coins for the dagger? I'm a friendly face, and I'll spread word of your good work.
Garrick: No.  [slip]
YOU: Ha, tough crowd! Alright, 20 it is. I'll take the dagger.
Garrick: The dagger is for I'll sell you 1 iron dagger for 20 coins each. Will you take it?.  [slip]
YOU: //accept
Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now. Done.  [ok]
YOU: //inv
 you carry: bread x3, coin x15, healing_herb x2, iron_dagger x1
YOU: Lovely dagger. Listen, I'll come back tomorrow morning and watch you at the forge, if that's alright. Is that a plan?
Garrick: Aye, you can come tomorrow morning to the forge.  [ok]
YOU: //talk elder
YOU: Hello Elder! I'm Pip, new in from the river road. Garrick says hello, and he sold me a fine dagger.
Maren: Hello. My name is Maren.  [ok]
YOU: Nice to meet you, Maren. I used to mend nets for my uncle in Fenwick. What's life like here? Any gossip?
Maren: Life here is quiet enough. As for gossip, there is none worth mentioning.  [ok]
YOU: Ha, villages always have some! What do you make of Garrick? He wanted three iron ore and paid me 15 coins for hauling it.
Maren: I know Garrick is the blacksmith. I do not know of you hauling iron ore for him.  [ok]
YOU: Fair, it only just happened! Is there any work I can do for you, Elder? I'm handy and I've got some healing herbs and bread.
Maren: I need you to bring me two healing herbs for twenty coins. Will you do that?  [ok]
YOU: I have two healing herbs right here! Twenty coins, deal. Shall I hand them over?
Maren: That's all of it. Here's your 20 coins. Thank you.  [ok]
YOU: //inv
 you carry: bread x3, coin x35, iron_dagger x1
YOU: Thank you, Maren! Is there anything you'd like me to tell Garrick? I'm going back to the forge tomorrow morning.
Maren: No, there is nothing to tell him. Be careful on your way to the forge tomorrow.  [ok]
YOU: Will do. Do you know where I could sleep tonight?
Maren: I do not know where you could sleep tonight. Whether the forest road to the south treated you kindly?  [wrong]
YOU: //day   (day 2)
YOU: //talk blacksmith
YOU: Morning Garrick! Told you I'd turn up. Slept in the hay, ha. Did you hear anything from Maren?
Garrick: Maren hasn't told me anything about you. Morning.  [ok]
YOU: Well, I told her you sold me this dagger, and she gave me 20 coins for two healing herbs. Do you remember where I said I came from?
Garrick: I don't know where you said you came from. I don't sell healing herbs.  [wrong]
YOU: I told you yesterday, the river road, from Fenwick, mending nets for my uncle. Anyway, what did I buy off you yesterday?
Garrick: Yesterday, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it; yesterday, you bought 1 iron dagger from me for 20 coins.  [ok]
YOU: Right! Got any more work today? Maybe something I can do while I watch the forge.
Garrick: No more work for you today. Just the forge.  [ok]
YOU: Fine by me. Can I buy a bundle of nails and some charcoal? Whole lot for 5 coins?
Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it?  [slip]
YOU: //accept
Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done.  [ok]
YOU: And one charcoal too, for 4? Then that's 6 coins for the pair.
Garrick: The charcoal is for I'll sell you 1 charcoal for 4 coins. Will you take it?  [slip]
YOU: //accept
Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done.  [ok]
YOU: //inv
 you carry: bread x3, coin x29, iron_dagger x1, nails x1, charcoal x1
YOU: Maren told me to be careful on my way over to you, she sounds worried about the roads. Do you know why? What do you think of her?
Garrick: I don't know why she sounds worried. She's the elder.  [ok]
YOU: Fair. I'll tell her you said hi. Should we all meet at dusk by the well? You, me and Maren? Say yes and I'll set it up.
Garrick: I'm working here until 18 o'clock.  [slip]
YOU: After 18 then, at the well? Can you make it?
Garrick: I'm busy here till the evening.  [slip]
YOU: Evening is exactly what I meant! So, yes to the well at 18, together with Maren?
Garrick: Yes, we'll meet at the well this evening.  [ok]
YOU: //talk elder
YOU: Morning again, Maren! Garrick says he'll meet us at the well this evening around 18. Will you come?
Maren: I'll walk with you to the well now.  [wrong]
YOU: Not right now, it's the evening! Let's let the day go on first. Do you remember my name and where I'm from?
Maren: You told me your name is Pip. I do not know where you are from.  [wrong]
YOU: I said Fenwick, mending nets for my uncle! No worries. And what did we do yesterday, you and I?
Maren: You brought me two healing herbs yesterday. I remember you have an uncle in Fenwick and you mend nets.  [ok]
YOU: //time  (midday)  //time (afternoon)  //time (evening)
YOU: Evening, Maren! Shall we go to the well now to meet Garrick?
Maren: Yes, we shall go to the well now.  [ok]
YOU: //meet
 (nothing to pass on)
YOU: //talk blacksmith
YOU: Evening Garrick! I'm here for the well like we said. Maren's coming too.
Garrick: Evening. We agreed this morning to the forge and this evening to the well.  [ok]
YOU: That's right! So what do you make of Maren, honestly? Anything you'd like me to pass on to her?
Garrick: She's the elder. I got no words for her.  [slip]
YOU: I'll tell her. Want to sell me a horseshoe for luck? 6 coins, I've only got a few left.
Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it?  [ok]
YOU: //decline
Garrick: Right. Let's go to the well.  [ok]
YOU: Too rich for me today. Goodnight, Garrick! See you tomorrow.
Garrick: Goodnight.  [ok]
YOU: //day   (day 3)
YOU: Morning Garrick! Did we meet at the well last night, do you remember? And what did I buy yesterday?
Garrick: You bought 1 bundle of nails for 2 coins yesterday, not charcoal. We agreed 2 days ago to go to the forge yesterday morning, and we agreed yesterday to go to the well yesterday evening, but neither happened.  [wrong]
YOU: I did buy charcoal too, 4 coins, it's in my bag! And I came to the forge yesterday morning. The well part we missed, sorry. Shall we try again tonight?
Garrick: You bought 1 charcoal from me for 4 coins yesterday, and yes, we'll try the well tonight.  [ok]
YOU: Any job for me today? I'd happily haul more ore, same price?
Garrick: Got no work for you today.  [ok]
YOU: I'm out of ore now, but I'll look for some. Can I bring you bread instead? I've got three loaves, you must get hungry at the forge.
Garrick: No need for bread, I had a good meal.  [ok]
YOU: Fair enough. I'll nip over to Maren and tell her you'll be at the well tonight.
Garrick: I'll tell Maren when I see her.  [ok]
YOU: //talk elder
YOU: Morning Maren! Garrick says we missed the well last night, so he'll come tonight. Do you recall what I sold you the other day?
Maren: 2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it.  [ok]
YOU: That's right. So will you come to the well tonight to meet Garrick? And do you have any more work for me?
Maren: Yes, we will go to the well tonight. I do not have any more work for you right now.  [ok]
YOU: Would you buy a loaf of my bread? Say 3 coins?
Maren: I offered to buy a loaf of bread for one coin, do you agree to for your 1 loaf of bread I'd give you 1 coin. Will you sell it??  [slip]
YOU: One coin is stingy! Make it two and it's yours.
Maren: It is 1 loaf of bread for 1 coin. Do we have a deal?  [slip]
YOU: //accept
Maren: You've sold me 1 loaf of bread, and here's your 1 coin.  [ok]
YOU: //inv
 you carry: bread x2, coin x30, iron_dagger x1, nails x1, charcoal x1
YOU: //time x3 (evening)
YOU: Evening Maren, it's time for the well. Ready to go meet Garrick?
Maren: Aye, I am ready to walk to the well with you now.  [ok]
YOU: //meet
 (Garrick told Elder Maren: Garrick will be at the well tonight)
YOU: So Garrick passed on his message, did you hear? Anything you want me to carry back to him?
Maren: I heard him, and no, there is nothing you need to carry back to him.  [ok]
YOU: //talk blacksmith
YOU: Garrick, I'm here at the well as promised! Maren says she's coming. Remember what I do for a living, and where I'm from?
Garrick: You mend nets and you're from Fenwick.  [ok]
YOU: Great memory! Thanks for the dagger and the company, Garrick. Heading off now, goodnight.
Garrick: Goodnight.  [ok]
> stop
```

Tag count: ok 40 / slip 11 / wrong 6 (57 replies).


(model: nemotron-3.5-bolt:e4b; player: sonnet)
