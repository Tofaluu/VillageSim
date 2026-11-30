# Playtest report: village game

Player: Tobin, apprentice to Master Hale, a cooper from Wexby. Four in-game days, both villagers, 55 villager replies.

## 1. Verdict

The short exchanges felt like people. That includes the nail sale, the herb job, and Maren's recap of what we had done. The villagers kept losing the thread, though. They contradicted themselves, flipped buy and sell, and rewrote deals they had just made. Garrick ended by denying the hoop deal and then offering horseshoes. The deal I most cared about, the hoops, never happened, and the game got there by contradicting itself.

Tags: **ok 19 / slip 15 / wrong 21** (55 replies). Wrong is about 1 in 2.6.

**Score: 3.0**

## 2. What felt real

- The nail sale was clean. The price list matched, the offer matched, and `/inv` agreed afterwards.
  - Garrick> "Horseshoe is 8 coins each. A bundle of nails goes for two coins, but I'm short on both iron ore and good charcoal right now."
  - Garrick> "I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them?"
- Maren's herb job (20 coins for 2 herbs) paid out correctly. Her recap of the earlier trades was also right.
  - Maren> "Yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins."
- The relay between villagers worked. The `/day` log showed Maren telling Garrick, and Garrick confirmed it.
  - Garrick> "Aye, the elder came by early and told me the message. She says Master Hale will pay fifteen coins for three hoops if I can make them."
- Maren remembered the plan.
  - Maren> "I remember you asked me to remind Garrick that he must have three hoops ready for Master Hale by day four."
- Garrick being short of charcoal and ore was a nice, human reason, and it stayed consistent.
- Garrick refused to sell hoops by the dozen, which fits a smith with a fixed stock list.

## 3. What felt wrong, worst first

1. **The hoop deal was erased.**
   - Day 2, Garrick: "Yes, Tobin. We agree: you bring fifteen coins when the hoops are done by day four, and that settles everything."
   - Day 3, me: "Morning Garrick. How are the hoops coming? Still three for fifteen coins, ready tomorrow?" Garrick: "The hoops are hot and true, Tobin. The hoop job is done, Tobin; go greet Elder Maren now."
   - Me: "Done already? ... I'll pay the fifteen now, can I take them?" Garrick: "The hoops are done."
   - Me: "/give". Garrick: "...The work is finished and the pay was settled yesterday; there is nothing left to give or take." I had paid nothing.
   - Me: "A moment ago you said the hoops are done. Which is it?" Garrick: "...There are no hoops to hand over, because we never made a deal for any hoops at all."
   - Me: "We did agree yesterday... You said 'Yes, Tobin. We agree.'" Garrick: "...That was a misunderstanding, Tobin."
   - Day 4, me: "Are the hoops ready?" Garrick: "Aye, the horseshoes are hot and waiting..." Then "You want the single shoe? That is eight coins".
   - A real person would say "not yet, come back tomorrow", or "I'm short of charcoal, sorry". They would not say done, then never agreed, then horseshoes.
2. **The elder's herb deal flipped.**
   - Maren> "I need 2 healing herbs brought to me; 20 coins when you do. Will you?" I answered "I happen to have two healing herbs. Twenty coins, you said?"
   - Maren> "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - I said I'd be giving her the herbs. She repeated the sell offer and added "Ah, you misunderstand me, Tobin."
   - Then: "I'd like to give you the two herbs and get twenty coins, as you first said." Maren> "...That was a different idea, Tobin."
   - Then the `/give` button, which I used as "I give herbs", ran as a purchase. I lost 10 coins and gained 2 herbs I did not want. Afterwards she told me "I've only 1 healing herb left, not 4".
   - A real person would say "No, I'm the one wanting the herbs, you bring them to me."
3. **Garrick changed the ore price and blamed me.**
   - He first said "bring me 3 iron ore worth 15 coins". Later he offered 9 coins for the ore.
   - Me: "you said fifteen this morning". Garrick: "No, you heard me wrong earlier; one ore costs three coins, so three will be nine. I'll hold off buying until Master Hale settles with me later."
   - The next day, when I handed over the ore, he paid 15 coins for it. That was neither the 9 coins nor the hoop deal I thought we had.
   - A real person would say "prices moved" or "I was wrong", not "you heard me wrong".
4. **Who is who was wrong.**
   - Garrick> "You're from Wexby, your family is Master Hale..." Even after I said "Hale isn't my family, he's my master", he repeated: "you told me... that he is your family".
   - Maren> "You are the herbalist here, Tobin. I am but an old elder". I had said I was a cooper's apprentice.
   - Garrick, day 2: "Hale's family packed the ore".
5. **Garrick misread what I said.**
   - Me: "I'm here now with the ore. I'll give you the three ore and I have 26 coins." Garrick: "You're bringing twenty-six coins? The Master pays fifteen for the ore and the work, not twenty-six."
   - Earlier he said "hand over the ore now and I'll take the fifteen coins when you return with it", although I was already there with it.
6. **Questions were dodged.**
   - Maren answered "does the village need barrels or buckets?" twice with the herb job. She also asked "what brings a stranger like you to Thornwick?" after I had said so.
   - Garrick answered the ore question with "I don't remember this trip before today".
   - "Maren: 3 healing herbs are 15 coins" and "for us" (the hoops) were also odd.
7. **The `/give` button gave odd results.** It auto-completed a trade the first time (the ore, paid in coins). The second time, with the hoops, it was refused with "I have no need for that right now". I could not tell whether the button or the villager decided.

## 4. Three changes that would most improve it

1. **Make agreed deals state the game keeps, not text the model remembers.** After "We agree", store deal, price, day and who owes what. Feed it into every later reply, and forbid the model from saying "we never made a deal". The hoop deal (the only deal that mattered) was lost over two days, and Garrick contradicted himself even within the same morning.
2. **Fix who-gives-what in offers.** The model flipped between selling and buying, and `/give` ran as a purchase. Parse the direction of each trade, and show buy or sell on the offer. Keep the previous offer unless the player changes it. A villager should not say "you misunderstand me" about their own earlier offer.
3. **Pin facts about the player, and answer the question asked.** Keep a short fixed profile (name, master, town, role). Stop the model from guessing relations ("family", "herbalist"). Direct questions (price, can you make it, is it ready) should get a direct yes, no or "not yet", not a redirect to the other villager or to another product.

## Transcript

Tags are for the villager reply directly above each tag.

```
(start blacksmith)
Me: Good morning! I'm Tobin, apprentice to Master Hale the cooper in Wexby. He sent me with a few errands.
Garrick> Morning, Tobin. You're an apprentice cooper from Wexby working for Master Hale, but I'm short on iron ore here - so if you can bring me 3 iron ore worth 15 coins, that will get you a proper day's work at my forge.  [slip]

Me: Ha, I'm not here for work, Master Hale just wants some things. First, how much for a dozen iron hoops, the nailed kind? He wants a price.
Garrick> You're not here for work? Then that job of bringing me three iron ore for fifteen coins is off the table.  [slip]

Me: Fine, forget the ore. What would a dozen iron hoops cost me?
Garrick> I don't sell iron hoops or nails by the dozen, Tobin. I only sell horseshoes, daggers, charcoal, and bundles of nails.  [ok]

Me: /help
(help list)

Me: Ah, fair enough. Then what's a bundle of nails? And a horseshoe?
Garrick> Horseshoe is 8 coins each. A bundle of nails goes for two coins, but I'm short on both iron ore and good charcoal right now.  [ok]

Me: I'll take two bundles of nails then. Four coins?
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them?  [ok]

Me: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
Me: /accept
Garrick> I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. That settles it.  [ok]
Me: /inv -> coin x16, nails x2 (correct)

Me: Thanks. Oh, I do have three iron ore in my bag after all. Master packed it for trade. What would you pay?
Garrick> You said Master Hale packed that ore for trade. I know a cooper's boy from Wexby carries goods for his family, but I don't remember this trip before today.  [slip]

Me: It's my first trip here, yes. So, the ore - you wanted three for fifteen coins earlier. Still true?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?  [wrong]

Me: Nine? You said fifteen this morning. I'll hold off then, Master wouldn't like a loss.
Garrick> You are right about the price, but earlier today you bought two bundles of nails from me for four coins; that deal is settled.  [slip]

Me: Right, the nails are settled, I know. So is it fifteen for the ore or not?
Garrick> No, you heard me wrong earlier; one ore costs three coins, so three will be nine. I'll hold off buying until Master Hale settles with me later.  [wrong]

Me: Never mind. I'll come back tomorrow morning for the ore question. Now I should greet the elder.
Garrick> Understood. You'll come back tomorrow morning for the ore question, and you should go find Elder Maren at her cottage to the west to greet her.  [ok]

Me: /talk elder

Me: Good day, Elder Maren. I'm Tobin, apprentice to Master Hale the cooper of Wexby. He sends his greetings.
Maren> Good day to you, Tobin. It is kind of Master Hale to send his greetings, and I do remember your name and that you are an apprentice working in Wexby.  [ok]

Me: Master Hale asks whether the village needs barrels or buckets this season. Also, could you tell Garrick the smith that Master Hale will pay fifteen coins for three hoops, if he can make them?
Maren> I will speak to Garrick about those hoops when I next see him. You are an apprentice to Master Hale the cooper from Wexby, which is all I know of you so far; what brings a stranger like you to Thornwick?  [slip]

Me: Errands for my master, mostly. Does the village need barrels or buckets? He'd like an answer to take back.
Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?  [slip]

Me: I happen to have two healing herbs. Twenty coins, you said?
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?  [wrong]

Me: Sell you? No, I'd be giving the herbs to you. You asked me to bring you two for twenty coins.
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? Ah, you misunderstand me, Tobin.  [wrong]

Me: /decline
Maren> That is quite all right, Tobin. I was merely offering what I have to spare, but since you are not interested in buying them today, then so be it.  [slip]

Me: I'd like to give you the two herbs and get twenty coins, as you first said.
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? That was a different idea, Tobin.  [wrong]

Me: /give
Maren> I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. Shall I tell Garrick about those hoops for Master Hale?  [wrong]  (game took 10 coins, gave me 2 herbs)
Me: /inv -> coin x6, healing_herb x4

Me: Oh no, that wasn't what I wanted. I now have four herbs and only six coins. Can you give me my ten coins back?
Maren> I've only 1 healing herb left, not 4; that's 5 coins for it. You seem to have a bit of a confusion there, Tobin.  [wrong]

Me: Never mind that. Yes, please tell Garrick: Master Hale will pay fifteen coins for three hoops. And ask him to tell me tomorrow morning if he can.
Maren> I'll tell Garrick when I see him. Very well, Tobin, I will speak to Garrick about Master Hale's offer for the hoops when I next see him.  [ok]

Me: Thank you, Elder. One more thing from my master: is there anything in the village that needs mending, like barrels or tubs? He'd take the work.
Maren> I can offer you this work: bring me two healing herbs and I will pay you twenty coins. Will you do that instead of mending barrels?  [ok]

Me: Yes, I have the herbs now. I'll do that.
Maren> That is settled then, Tobin.  [ok]

Me: /give
Maren> That's all of it. Here's your 20 coins. You are very welcome, Tobin.  [ok]
Me: /inv -> coin x26, healing_herb x2 (correct)

Me: /day
(Elder Maren told Garrick: Master Hale will pay fifteen coins for three hoops if Garrick can make them)
(Elder Maren told Garrick: ... ask Garrick to tell Tobin tomorrow morning if Garrick can)
(next day: day 2)

Me: Good morning Elder. Did you manage to speak to Garrick about the hoops?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. He is a quiet man, so he hasn't said much back yet, but I'll let you know in the morning if he gives an answer.  [slip]

Me: /talk blacksmith
Me: Morning Garrick. Did the elder pass you Master Hale's message about the hoops?
Garrick> Aye, the elder came by early and told me the message. She says Master Hale will pay fifteen coins for three hoops if I can make them.  [ok]

Me: And can you make them?
Garrick> Hale's family packed the ore, but I've run short of both good charcoal and iron. It takes time to find enough, so I can't promise three hoops yet without more stock.  [slip]

Me: I have three iron ore on me. If I leave them with you, can you make the three hoops for the fifteen coins?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?  [slip]

Me: /decline
Garrick> Understood. Then I'll have to wait until I can find my own ore and charcoal before making any hoops for Master Hale.  [ok]

Me: I don't want to sell it. I want you to use it for the hoops. Will you make three hoops by day four?
Garrick> You don't want to sell the ore, so I can't just take it for free. My work is simple: bring me three iron ore and fifteen coins, and I'll make the hoops.  [slip]

Me: So ore and fifteen coins from me, and you make three hoops? That's different from Master's offer, but fine. When will they be ready?
Garrick> Yes, hand over the ore now and I'll take the fifteen coins when you return with it. You said yesterday you'd be back this morn to ask about the price, so we're waiting for that talk to happen.  [wrong]

Me: I'm here now with the ore. I'll give you the three ore and I have 26 coins. Pay at pickup. Ready by day 4?
Garrick> You're bringing twenty-six coins? The Master pays fifteen for the ore and the work, not twenty-six.  [wrong]

Me: No no, I only meant I have enough. Here's the ore.
Garrick> That's all of it. Here's your 15 coins. Thanks, Tobin.  [wrong]  (game took my ore and paid me 15 coins)

Me: /give
Garrick> You didn't ask for this, and I don't need it right now. My hands are full with the ore you just brought.  [slip]
Me: /inv -> coin x41, no ore

Me: Wait, you paid me fifteen coins? I thought I owed YOU fifteen for the hoops. Which is it?
Garrick> That was payment for the ore, not for making the hoops yet.  [ok]

Me: Alright. So now I'll pay fifteen coins for three hoops, to collect on day 4. Do we agree?
Garrick> Yes, Tobin. We agree: you bring fifteen coins when the hoops are done by day four, and that settles everything.  [ok]

Me: Good. Master Hale will be pleased. I'll tell the elder. Anything you need from Wexby?
Garrick> Aye, I'll tell the elder you spoke to her, but I have no work for you right now since my forge is short on charcoal. You're from Wexby, your family is Master Hale, and it was the master who packed that ore for trade.  [wrong]

Me: Hale isn't my family, he's my master. Anyway. /talk elder next.
Garrick> You told me your work is with Master Hale, that he is your family, and that the master packed the iron ore for trade. I have no need from Wexby right now since I am short on charcoal and ore.  [wrong]

Me: /talk elder
Me: Elder, Garrick agreed to make three hoops for fifteen coins, ready by day four. Please remind him if I forget.
Maren> I'll tell Garrick when I see him.  [ok]

Me: I'm also to buy a bit of bread for the road, but I have bread. Do you have any news from Wexby road, or is it a quiet season?
Maren> I will certainly remind Garrick for you. As for the road home, I only know you are from Wexby; I have heard no news from that way recently, so it is likely quiet enough there.  [ok]

Me: Tell me, who is the herbalist or healer around here? I have two spare herbs and Master said to sell them if the price is good.
Maren> You are the herbalist here, Tobin. I am but an old elder who knows a few things from long ago.  [wrong]

Me: I'm a cooper's apprentice, not a herbalist! I'd sell my two herbs to you though. What would you give?
Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? A cooper's apprentice, then?  [ok]

Me: Four? Yesterday you charged me five each. Fair is fair, no?
Maren> 3 healing herbs are 15 coins (5 each). Yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins.  [slip]

Me: /decline
Maren> That is perfectly fine, Tobin; it is better than haggling over small things.  [ok]

Me: I'll keep them. Do you remember where I said I'd be on day four?
Maren> I remember you asked me to remind Garrick that he must have three hoops ready for Master Hale by day four.  [ok]

Me: /day
(Elder Maren told Garrick: he agreed to make three hoops for fifteen coins, ready by day four)
(next day: day 3)

Me: Good morning Elder. Any word from Garrick?
Maren> Good morning to you, friend. I've heard nothing yet from the smith, but he promised three hoops for us by day four, so we shall see what he has when we do.  [slip]

Me: /talk blacksmith
Me: Morning Garrick. How are the hoops coming? Still three for fifteen coins, ready tomorrow?
Garrick> The hoops are hot and true, Tobin. The hoop job is done, Tobin; go greet Elder Maren now.  [wrong]

Me: Done already? Wonderful. I'll pay the fifteen now, can I take them?
Garrick> The hoops are done.  [wrong]

Me: /give
Garrick> I have no need for that right now, Tobin. The work is finished and the pay was settled yesterday; there is nothing left to give or take.  [wrong]
Me: /inv -> coin x41, no hoops

Me: I paid nothing for hoops yesterday, only you paid me for the ore. And I don't hold any hoops. Please hand them over and I'll pay fifteen.
Garrick> You bring no ore today, and I hold no hoops for you. Go find the elder if you have questions about what is owed; I am working here until my bellows run dry.  [wrong]

Me: A moment ago you said the hoops are done. Which is it, Garrick? Do you have them or not?
Garrick> Two days ago you bought two bundles of nails for four coins, and yesterday you gave me three chunks of ore which I paid back with fifteen coins. There are no hoops to hand over, because we never made a deal for any hoops at all.  [wrong]

Me: We did agree yesterday: three hoops, fifteen coins, ready day four. You said 'Yes, Tobin. We agree.' Can you do it by tomorrow?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. That was a misunderstanding, Tobin.  [wrong]

Me: /day
(next day: day 4)

Me: Morning Garrick. It's day four. Are the hoops ready?
Garrick> Morning to you too. Aye, the horseshoes are hot and waiting; just need the charcoal to burn low before we fit them on.  [wrong]

Me: Horseshoes? I asked about the three hoops for Master Hale, fifteen coins.
Garrick> You want the single shoe? That is eight coins, and that is my price.  [slip]

Me: No, hoops, not shoes. Never mind, I'll tell Master Hale you couldn't. Farewell, Garrick.
Garrick> Fair enough. You remember how things are: you are a worker for Master Hale, part of his family in trade, and you know the truth that I paid nothing for those hoops yesterday.  [wrong]

(python play.py stop -> game over)
```

Tag counts: ok 19 / slip 15 / wrong 21 (55 replies).
