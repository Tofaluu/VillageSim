# Playtest report: Tomas Veld, travelling trader (4 in-game days, both villagers)

## 1. Verdict

Talking to the villagers sometimes feels like talking to real people. They have a clear manner: Garrick is curt and Maren is polite. They haggle in their own voices, and each can recall the previous day's trades correctly. The mood breaks when they mix up who is buying and who is selling, repeat one price line word for word, or flatly deny things they said the day before.

Tag counts across 72 villager replies: **ok 44 / slip 19 / wrong 9** (wrong is about 1 in 8 replies).

**Score: 5.0** (real in places; something false about once in 8 replies, with deals and job memory going wrong more than once).

## 2. What felt real

- Garrick's flat manner: "I don't buy food. I'm here to work." and "Charcoal is 4 coins each." followed by "I've only 1 charcoal left, not 3; that's 4 coins for it." He corrects an impossible order the way a shopkeeper would.
- Garrick refusing to haggle: "Price is the same for everyone."
- Maren's yesterday recap on day 2: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Good morning to you." This was accurate.
- Garrick's recap on day 3: "Yesterday, you bought 2 horseshoes from me for 16 coins and you bought 1 charcoal from me for 4 coins." This was accurate. On day 4 he also correctly said "Yesterday, you bought 5 bundles of nails from me for 10 coins."
- Maren remembering my own words: "I remember you told me you were planning to sell bread yourself." She recalled this from day 1.
- Maren's buy-back behaviour after I sold herbs: "I'd have to explain that my regular price for buying them is lower, but I'm happy to stick to that if you agree." She sells at 5 and buys at 2. That is a believable shop margin, and I could use it to plan trades.
- The inventory and coins changed correctly after the clean deals: ore 9 coins, horseshoes 16, charcoal 4, nails 10, herbs sold 20 and bought 10.
- Small human touches: "My apologies, my mind isn't as sharp as it used to be this morning." and "Fair enough, no sense in you carrying more than you need."

## 3. What felt wrong, worst first

1. **Garrick denies the job and the agreement he made.**
   Me (day 2): "Morning Garrick. Tomas again. What did we agree yesterday?"
   Garrick: "Morning. We didn't agree on anythin'."
   Me: "Yesterday you offered 15 for 3 ore, pay on delivery. Still stands?"
   Garrick: "You sold me 3 iron ore for 9 coins yesterday. That's all we did."
   Day 3: "And the ore job? Still 15 coins for 3, paid on delivery?" got "2 days ago, you sold me 3 iron ore for 9 coins; yesterday, you bought 2 horseshoes..." and then "I don't sell iron ore, but I pay 3 coins each for it."
   He had said "Pay on delivery. Bring 'em back to the forge." A real person would say "Yes, the 15 coins for 3 ore still stands." The job only came back when I asked "Any job for me today?", and he then offered it as if it were new. As a trader keeping track of what I'm owed, I couldn't confirm a standing agreement. He did remember completed trades.

2. **Maren's money and deal state contradicted itself.**
   - Me: "6 each, 12 for both." Maren: "For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?" She had just offered 5 each, and she was the one buying. A real person would counter or say no, not cut the price by half.
   - Me: "Good, 5 each. 10 for the two. Deal." and /accept. She said "I don't have enough coins on me to pay 10", then after /accept said "Well, if you're certain, then we have a deal. I'll have to see to it that I get my coins together for you soon." Nothing moved. When I proposed 3 coins now and 7 tomorrow, she said "I'm afraid there are no deals between us yet. I don't have a way to promise a payment for tomorrow." A moment earlier she had said "we have a deal". Two minutes later she paid 20 coins at once ("That's all of it. Here's your 20 coins."), after saying she had only 3 coins. A real person would say either "I'll owe you the rest" or "not now, come back tomorrow", and would not flip between them.

3. **Buyer and seller roles were swapped.**
   - Me: "I have two herbs right here. 20 coins for them, I'll take it. Paid now?" Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?" I had to say "No, I'm selling YOU my 2 herbs" before the 20 coins came.
   - Me: "Thanks. I have 3 bread. Want to buy it? 3 coins each." Maren: "I'll sell you 3 healing herbs for 15 coins (5 each). Will you take them?"
   A real person would answer the offer I had just made.

4. **The game moved items from a bare /accept.**
   Maren said she sells bread at 2 and "cannot go that low". I then pressed /accept, and she said "That's settled then, I've sold you 3 loaves of bread for 6 coins (2 each)". I had received no offer of that kind, so the game moved 6 coins and 3 loaves on nothing. (My /accept was a careless press, but she should not have had a deal to accept.) My coins fell to 3.

5. **Questions answered with a sales line.**
   - Me: "What did you sell me, and what did I sell you, in all these days?" Garrick: "I'll sell you 1 bundle of nails for 2 coins. Will you take it?"
   - Me: "What did I buy... " (day 3 job question) got a recap of old trades instead of an answer.
   - Me: "Garrick: I'm Garrick. I sell horseshoes, daggers, charcoal, and nails." did not answer my question about what he buys.
   A real person would answer the question, or say "I don't remember".

6. **The same line repeated, ignoring my counter.**
   - Me: "4 coins each for the ore, all three. 12 total." Garrick: "For your 1 iron ore I'd give you 3 coins. Will you sell it?" The offer was for "1 ore" when I had 3 and had asked about all of them.
   - Me: "Make it 10 and it's yours." Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?" (identical to the line before)
   - Maren on 1 coin for bread, repeated twice. A real person would say "no, that's my price".

7. **Lines that did not fit the moment.**
   - After the ore trade had already completed ("you gave iron ore; you got coins"), Garrick said "Hand 'em over." twice.
   - "Just get that ore and we're even." after I had said I would go to the gate. We were not square on anything.
   - When I asked what we settled on day 3, Maren said "I'll sell you 1 healing herb for 5 coins" in the middle of an otherwise correct recap.

## 4. Three changes that would most improve it

1. **Make agreed jobs and promises persistent.** "Pay on delivery, 15 for 3 ore" should be stored as an open job and shown to the villager next day, as completed trades already are. Garrick denied it on day 2 and day 3. Add the same for owed money ("I'll owe you 7 tomorrow"), which Maren refused to handle.
2. **Fix the offer logic.** Villagers must tell apart "I sell to you" from "you sell to me" from the player's wording, and counter-offers must stay in a consistent range (Maren's 5, then 4, then 10, then 2 each). A villager should not claim "we have a deal" or "no deals yet" when the game state says otherwise. Also stop /accept from completing a trade when no offer is on the table.
3. **Answer the question asked.** The villagers often replied with a stock sales line ("Will you take it?") or an unrelated recap. If the player asks "what did we agree?" or "what do you buy?", the villager should answer that first. The same offer text, repeated word for word, makes them feel like a menu.

## Transcript (with tags)

### Day 1, Garrick

```
Me: Morning. Name's Tomas Veld, travelling trader. What do you buy and sell here?
Garrick> I'm Garrick. I sell horseshoes, daggers, charcoal, and nails.   [slip] (ignored the "buy" half)
Me: /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
Me: How much for a horseshoe?
Garrick> Horseshoe is 8 coins each.   [ok]
Me: 8 is steep. I'll take two for 12.
Garrick> Price is the same for everyone. I'll sell you 1 horseshoe for 8 coins. Will you take it??   [slip]
Me: I also have iron ore, 3 pieces. Want it? What would you pay per piece?
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? For a single piece.   [slip]
Me: /help
   (help text)
Me: 4 coins each for the ore, all three. 12 total.
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it?   [slip]
Me: Three pieces, not one. 3 ore for 10 coins. Final.
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [ok]
Me: Make it 10 and it's yours.
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [slip] (word for word repeat)
Me: Fine, 9. Deal.
Garrick> You've sold me 3 iron ore, and here's your 9 coins (3 each). Hand 'em over.   [slip] (items had already moved)
   (you gave iron ore; you got coins)
Me: /accept
   (button: accept)
Garrick> Hand 'em over. I'll get the ore to the forge.   [slip]
Me: /inv
   you carry: bread x3, coin x29, healing_herb x2
Me: Ore's delivered, you have it. Now, I have 3 bread. Buy any?
Garrick> I don't buy food. I'm here to work.   [ok]
Me: Fair enough. Any work going? I'll do a paying job.
Garrick> I need you to bring me 3 iron ore for 15 coins. Will you do it?   [ok]
Me: I just sold you 3 ore. Where would I get more?
Garrick> You can find it near the village gate.   [ok]
Me: 15 for 3 ore. Agreed, I'll bring them. Pay on delivery, yes?
Garrick> Pay on delivery. Bring 'em back to the forge.   [ok]
Me: Good. Now one horseshoe, 7 coins?
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it?   [ok]
Me: /talk elder
   (you walk over to Elder Maren)
```

### Day 1, Maren

```
Me: Good day, Elder. Tomas Veld, trader. What do you buy and sell?
Maren> Good day to you, Tomas Veld. I am Maren, and I sell loaves of bread and healing herbs here in the village.   [ok]
Me: I have 3 bread and 2 healing herbs myself. Would you buy any? What price?
Maren> I could use some more stock for my shelves. Two healing herbs would be ten coins, which is five coins for each.   [ok]
Me: 6 each, 12 for both.
Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?   [wrong] (just offered 10)
Me: You just said 5 each, 10 for both. Now it's 4? Keep to 10.
Maren> My apologies, my mind isn't as sharp as it used to be this morning. I meant to say my usual price for a healing herb is 5 coins.   [slip]
Me: Good, 5 each. 10 for the two. Deal.
Maren> I'm afraid I don't have enough coins on me to pay 10. I only have a few coins left after a bit of a setback this morning.   [slip]
Me: /accept
   (button: accept)
Maren> Well, if you're certain, then we have a deal. I'll have to see to it that I get my coins together for you soon.   [wrong] (no deal, nothing moved)
Me: /inv
   you carry: bread x3, coin x29, healing_herb x2
Me: I still hold the herbs. What do you have on you now? I'll hand them over for what you can pay, and the rest owed.
Maren> I have three coins on me right now.   [ok]
Me: Then: both herbs now, you pay 3 today and the other 7 tomorrow. Agreed?
Maren> I'm afraid there are no deals between us yet. I don't have a way to promise a payment for tomorrow.   [wrong] (contradicts "we have a deal")
Me: Fine. Any paying work for me, Elder?
Maren> I need two healing herbs brought to me, and I'll give you 20 coins when you do. Will you?   [ok]
Me: I have two herbs right here. 20 coins for them, I'll take it. Paid now?
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?   [wrong] (roles swapped)
Me: No, I'm selling YOU my 2 herbs. You said you'd pay 20 for two herbs brought to you.
Maren> That's all of it. Here's your 20 coins.   [wrong] (she had said she had 3 coins)
   (you gave healing herb; you got coins)
Me: /inv
   you carry: bread x3, coin x49
Me: Thanks. I have 3 bread. Want to buy it? 3 coins each.
Maren> I'll sell you 3 healing herbs for 15 coins (5 each). Will you take them?   [wrong] (roles swapped)
Me: I'm not buying. Will you buy my bread? You sell bread yourself, I know. 2 coins each then.
Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it?   [slip]
Me: All three for 6.
Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it?   [slip] (repeat)
Me: /day
   (next day: day 2)
```

### Day 2

```
Me: Morning, Maren. Remind me what we settled yesterday?
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Good morning to you.   [ok]
Me: Right. Any more herb work today? I'll buy 2 herbs from you first, 5 each.
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? I don't have any more work for you today, I'm afraid.   [ok]
Me: /accept
Maren> That's settled then. I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now.   [ok]
   (you gave coins; you got healing herb)
Me: /inv
   you carry: bread x3, coin x39, healing_herb x2
Me: Will you buy these two herbs back, 7 each?
Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? I'd have to explain that my regular price for buying them is lower, but I'm happy to stick to that if you agree.   [ok]
Me: No. Keep it at 5. I'll hold them.
Maren> Fair enough. If you'd prefer to keep them, that's your business.   [ok]
Me: /talk blacksmith
Me: Morning Garrick. Tomas again. What did we agree yesterday?
Garrick> Morning. We didn't agree on anythin'.   [wrong]
Me: I sold you 3 iron ore for 9 coins. And you wanted 3 more ore for 15 coins.
Garrick> I don't sell iron ore, but I pay 3 coins each for it.   [slip]
Me: Yesterday you offered 15 for 3 ore, pay on delivery. Still stands?
Garrick> You sold me 3 iron ore for 9 coins yesterday. That's all we did.   [wrong]
Me: You told me 'Pay on delivery. Bring 'em back to the forge.' Any job for me today?
Garrick> I need 3 iron ore brought to the forge; I'll give you 15 coins when you deliver. Will you do it?   [ok]
Me: Yes, I'll fetch it. Meanwhile, 2 horseshoes for 15?
Garrick> I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them?   [ok]
Me: Fine, 16.
Me: /accept
Garrick> I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now. Done.   [ok]
Garrick> Then get moving and fetch that ore. I've got work to do.   [ok]
Me: /inv
   you carry: bread x3, coin x23, healing_herb x2, horseshoe x2
Me: Do you buy horseshoes back? 9 each.
Garrick> For your 1 horseshoe I'd give you 4 coins. Will you sell it?   [ok]
Me: /decline
Me: I'll go to the gate for ore. Back later.
Garrick> Fair enough. Just get that ore and we're even.   [slip]
Garrick> Get it done then. I'll be here.   [ok]
Me: /time
   (it is now midday)
Me: Back. The gate had no ore, I found none. Sorry. Do you have charcoal for sale? Price?
Garrick> Charcoal is 4 coins each.   [ok]
Me: 3 charcoal for 10.
Garrick> I've only 1 charcoal left, not 3; that's 4 coins for it.   [ok]
Me: /accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now.   [ok]
Me: /inv
   you carry: bread x3, coin x19, healing_herb x2, horseshoe x2, charcoal x1
Me: /talk elder
Me: Maren, I have a horseshoe and a charcoal. Any use? 8 for the horseshoe.
Maren> I'm afraid I have no use for a horseshoe or charcoal at the moment. You'll have to find another buyer for those.   [ok]
Me: What work would you have tomorrow? Herbs again?
Maren> I have no more work to offer you for the time being. As for the herbs, I am all set for now after the ones you brought me yesterday.   [ok]
Me: /day
   (next day: day 3)
```

### Day 3

```
Me: Morning Maren. Two days ago I sold you herbs for 20 and yesterday I bought 2 back for 10. Right?
Maren> I'll sell you 1 healing herb for 5 coins. Will you take it? Yesterday, you bought 2 healing herbs from me for 10 coins. Good morning to you.   [slip]
Me: No more herbs now. I have 2 already. Any work today?
Maren> Fair enough, no sense in you carrying more than you need. I don't have any chores for you this morning, but I'm always keeping an eye on that southern road.   [ok]
Me: What about the southern road? Something I could earn from?
Maren> I have no work for you on that road today. As for what you could earn from it, I truly do not know. It's a road that gives me a bit of worry, to be honest.   [slip]
Me: /talk blacksmith
Me: Morning Garrick. I still owe you ore, I know. What do I owe, and what did I buy off you yesterday?
Garrick> Yesterday, you bought 2 horseshoes from me for 16 coins and you bought 1 charcoal from me for 4 coins.   [ok]
Me: And the ore job? Still 15 coins for 3, paid on delivery?
Garrick> 2 days ago, you sold me 3 iron ore for 9 coins; yesterday, you bought 2 horseshoes from me for 16 coins and you bought 1 charcoal from me for 4 coins.   [slip] (dodge)
Me: Yes, I remember. But the job: 3 ore for 15 coins. Is it still on?
Garrick> I don't sell iron ore, but I pay 3 coins each for it. 2 days ago, you sold me 3 iron ore for 9 coins.   [slip]
Me: Any work for me today then?
Garrick> I need 3 iron ore. Bring 'em to me and I'll give you 15 coins.   [ok]
Me: Good, that's the one I meant. I'll bring it when I find ore. Does a healing herb interest you? 6 coins.
Garrick> I don't buy herbs. Just bring the ore when you find it.   [ok]
Me: Then 2 daggers: price?
Garrick> One dagger is 20 coins. Two would be 40.   [ok]
Me: Too rich for me. 5 nails for 4 coins?
Garrick> I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them?   [ok]
Me: 3 bundles for 5.
Garrick> I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them?   [slip] (repeat)
Me: OK, 5 for 10.
Me: /accept
Garrick> I've sold you 5 bundles of nails for 10 coins (2 each), and it's yours now. Done.   [ok]
Garrick> Then get to work finding that ore. I'm waiting on it.   [ok]
Me: /inv
   you carry: bread x3, coin x9, healing_herb x2, horseshoe x2, charcoal x1, nails x5
Me: /talk elder
Me: Maren, I have nails, 5 bundles, 3 coins each. Interested?
Maren> No, thank you. I don't have much use for nails here at the moment.   [ok]
Me: Bread then. 3 loaves, you sell it too. 1 coin each?
Maren> I sell my bread for 2 coins a loaf, so I cannot go that low. I remember you told me you were planning to sell bread yourself.   [ok]
Me: /accept (careless: no offer on the table)
Maren> That's settled then, I've sold you 3 loaves of bread for 6 coins (2 each), and it's yours now. You've a good pair of hands for a trade.   [wrong] (game moved 6 coins and 3 loaves without an offer)
Me: /inv
   you carry: bread x6, coin x3, healing_herb x2, horseshoe x2, charcoal x1, nails x5
Me: Oops, that accept was a slip on my part. Will you buy 6 loaves back at 2?
Maren> For your 6 loaves of bread I'd give you 6 coins (1 each). Will you sell them? I see.   [slip]
Me: /day
   (next day: day 4)
```

### Day 4

```
Me: Morning Maren. What did I buy from you yesterday, and what did it cost?
Maren> Good morning to you. You bought three loaves of bread from me yesterday for six coins.   [ok]
Me: Right. Any work today? I'm short of coin.
Maren> I'm afraid I have no work for you today. I'm sorry, but I don't have anything else to offer at this moment.   [ok]
Me: /talk blacksmith
Me: Garrick, morning. Still no ore. Will you buy my 5 bundles of nails back at 2?
Garrick> Morning. I ain't buying nails today.   [ok]
Me: What did you sell me, and what did I sell you, in all these days?
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it?   [slip] (did not answer)
Me: No. Just tell me what happened yesterday between us.
Garrick> Yesterday, you bought 5 bundles of nails from me for 10 coins. That's all that happened.   [ok]
Me: /decline
Garrick> Fair enough.   [ok]
Me: Thanks Garrick. I'll look for ore.
Garrick> Good luck with that. Hope you find some.   [ok]
Me: stop
(game over)
```

**Tag totals: ok 44 / slip 19 / wrong 9 (72 replies). Score 5.0.**
