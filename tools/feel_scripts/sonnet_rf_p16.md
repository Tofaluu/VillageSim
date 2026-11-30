# Playtest report: Joss, travelling trader (4 days, both villagers)

## 1. Verdict

The village works as a shop. Prices, the Accept/Give buttons and the coin and item changes were all correct, and the two villagers keep a fairly accurate record of past trades. As a conversation it feels like a vending machine with moods. The villagers repeat their last offer, forget a deal they made a minute earlier, and twice flip who gave what to whom.

Tags over 59 villager replies: **ok 27 / slip 25 / wrong 7**. About 1 in 8 replies was wrong.

**Score: 4.8.** That sits between 4 (once in 5) and 5 (once in 7).

## 2. What felt real

- Maren's job loop worked end to end, with a clear promise and a clean payout. Her lines: "I need 2 healing herbs for 20 coins. Will you do it?", "I await the herbs.", "That's all of it. Here's your 20 coins." The inventory matched afterwards (coin 27 to 47, herbs gone).
- Garrick's dated memory of trades was right. On day 4 he said: "3 days ago, you sold me 3 iron ore for 9 coins and you bought 1 bundle of nails from me for 2 coins; 2 days ago, you bought 1 charcoal from me for 4 coins and you agreed to bring me 3 iron ore." That is exactly what happened.
- Maren corrected herself when I pushed back: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
- The message relay worked. I told Maren to tell Garrick I'd bring 3 ore for 15, and the next day Garrick said "Maren told me … three ore for fifteen coins by today." The "Done" in the middle of that line is garbled.
- Short lines like "I don't sell bread." and "I do not trade in nails or charcoal." sound like a gruff smith and a courteous elder.
- Maren's "Very well, you need not." and "That is quite alright." after I declined an offer felt natural.

## 3. What felt wrong, worst first

1. **Maren reversed the herb deal, twice.**
   - Me: "Morning, Maren. Yesterday you paid me 20 for two herbs. Any more work?"
   - Maren: "There is no more work for you now, and as you said, you kept the herbs and paid twenty for two herbs yesterday."
   - Two days later, with the same wrong version: "You paid twenty coins for two herbs yesterday and the traveller gave you those herbs." (It was two days earlier, not yesterday.)
   - A real person would remember who handed over what. This is the most damaging error because it is the core of the trade record. She only got it right after I corrected her.

2. **Garrick forgot his own 15-coin offer, and kept forgetting.**
   - He offered "Bring me 3 iron ore for 15 coins", and I asked which price applied.
   - Garrick: "The job is for the iron ore at 3 coins each. You find the iron ore near the village gate."
   - Later, me: "So what's the job? 3 ore, 15 coins? Say it plain."
   - Garrick: "The job is for iron ore and the price is 3 coins each. I buy iron ore for three coins each."
   - On day 3, me: "And what do you pay for those 3 ore?"
   - Garrick: "I buy iron ore for 3 coins each."
   - He had just offered, and accepted, 15 for three. A real smith would say "Fifteen for the three, because it's a rush job."

3. **Garrick swapped buyer and seller.**
   - Me: "Morning Garrick. Yesterday I sold you 3 ore for 9 and bought a bundle of nails. You wanted 3 more ore for 15, remember?"
   - Garrick: "I don't swap goods, only coins. For iron ore you'd pay 3 coins each; bundle of nails costs 2 coins each."
   - He was the one buying ore at 3. A person would not say I'd pay.

4. **Maren answered a price with a quantity.**
   - Me: "9 for two and we're done."
   - Maren: "I've only 5 healing herbs left, not 9; that's 25 coins (5 each) for them.?"
   - A person would have heard "nine coins". She offered all five herbs instead, with a stray "?" on the end.

5. **Haggling did not move anything, and the villagers talked past me.**
   - They answer a counter-offer by restating their own: "I offered to buy three for nine coins.", "I offered nine coins for the three.", "I offered you 4 coins for the two herbs. What brings you to Thornwick?"
   - Maren also tacked on unrelated chatter: "Whether the forest road to the south treated you kindly?"
   - A trader would hear "no", "a bit more", or "half-way, 6". Maren also gave different answers for herbs: she sells at 5, buys at 2, and offered 20 as a "job" a moment after refusing 4.

6. **Garrick answered "5 nails for 8" with one bundle, twice.**
   - Garrick: "I'll sell you 1 bundle of nails for 2 coins. Will you take it??"
   - He did not say why only one, or whether he had more.

7. **A pile of non-answers.**
   - "I don't know." came when I asked him to confirm 15.
   - "Just work now." came when I declined a dagger.
   - "No." and "I don't sell bread." came when I offered him bread. He did not seem to follow that I was selling.
   - "Dagger is twenty coins. You sold three ore for nine and bought nails." answered a 17-coin offer with a recap.
   - "It's near the village gate. You just go there." There is no command to go anywhere except between the two villagers, so the job could not be done.

8. **Parser:** `//inv` and `//help` were heard as speech. Garrick replied "You are here to work or just passing through?" and "Can you do anything useful with your hands?" Only the single-slash form worked, which contradicts the note I was given.

## 4. Three changes that would most improve it

1. **Make the deal ledger authoritative.** Put the agreed facts (who gave what, the price, who owes what, the day) into the prompt as structured lines, and have the villager restate from them. Maren's herb reversal and Garrick's "3 each" against the agreed 15 both come from the model improvising over a loose memory. An open job should carry its agreed price, and any mention of it should quote that price.
2. **Let counter-offers do something.** Give each villager a floor and a ceiling, and have the model respond to the number I said ("no", "split the difference", "that's my best"). Do not reset to the previous offer. Also stop the model dropping non-sequiturs like "What brings you to Thornwick?" or "Whether the forest road…" into a price reply.
3. **Give jobs a way to be done, and repair the small gaps.** Sending me to "the village gate" with no command for it means the job could not be done. Add a fetch step or don't offer such jobs. Treat `//cmd` like `/cmd`. Check garbled lines such as "Done will bring your three ore", "I have 5 healing herbs healing herbs … and one costs I'll sell you", and "?" or "??" tacked onto the end of a reply.

## Transcript (with tags)

Player (Joss) lines are marked "Me". Villager replies are tagged.

```
Me: Morning. Name's Joss, travelling trader. What do you have for sale?
Garrick> Horseshoes for eight, daggers for twenty, charcoal for four, and nails for two.   [ok]
Me: //inv
Garrick> You are here to work or just passing through?   [slip]   (command heard as speech)
Me: //help
Garrick> Can you do anything useful with your hands?   [slip]   (command heard as speech)
Me: /inv      -> you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
Me: I've got 3 iron ore. What'll you pay for it?
Garrick> I'll pay for the iron ore at 3 coins each. [Accept][Decline]   [ok]
Me: /help     -> list of commands
Me: 5 each. It's good ore.
Garrick> I pay for the iron ore at 3 coins each.   [slip]
Me: 4 each, and I take all three.
Garrick> I offered to buy three for nine coins.   [slip]
Me: Twelve for the three, or I keep them. Last word.
Garrick> I offered nine coins for the three.   [slip]
Me: /accept
Garrick> You've sold me 3 iron ore, and here's your 9 coins (3 each).   [ok]
Me: /inv      -> bread x3, coin x29, healing_herb x2
Me: Nails for two each. I'll take 5 for 8 coins.
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it?   [slip]
Me: Make it five nails for 8 then.
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it??   [slip]
Me: /accept
Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done.   [ok]
Me: Any work going, Garrick? I'll haul or sort for pay.
Garrick> Bring me 3 iron ore for 15 coins, you'll do it?   [ok]
Me: 15 for 3 ore? I just sold you 3 for 9. Where do I find more?
Garrick> The job is for the iron ore at 3 coins each. You find the iron ore near the village gate.   [wrong]  (15 became 3 each)
Me: You said 15 coins a moment ago. Which is it, 15 or 9?
Garrick> Earlier today you sold me 3 iron ore for 9 coins, and you bought 1 bundle of nails from me for 2 coins.   [slip]  (true, but a dodge)
Me: True. Now the job: 15 coins for 3 ore, yes? I'll hold you to 15.
Garrick> I don't know.   [slip]
Me: /decline
Garrick> Right.   [ok]
Me: /talk elder
Me: Good day, Elder. I'm Joss, a trader. What do you need, and what do you sell?
Maren> I sell loaf of bread for 2 coins each; healing herb for 5 coins each.   [ok]
Me: I have 2 healing herbs and 3 bread. Would you buy the herbs? 6 each.
Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?   [ok]
Me: You sell them at 5. 4 each, 8 for the pair.
Maren> I offered you 4 coins for the two herbs. What brings you to Thornwick?   [slip]
Me: Trade. Meet me at 3 each, 6 for the pair, and it's done.
Maren> I offered you 4 coins for the two herbs. Whether the forest road to the south treated you kindly?   [slip]
Me: /decline
Me: Then I keep the herbs. Road was fine. Any paid work for me?
Maren> It is a quiet morning here.   [slip]
Maren> I need 2 healing herbs for 20 coins. Will you do it?   [ok]
Me: 20 coins for the 2 herbs. Agreed.
Maren> Thank you. Bring me 2 healing herbs.   [ok]
Me: /accept
Maren> I await the herbs.   [ok]
Me: /give
Maren> That's all of it. Here's your 20 coins.   [ok]   (inv: coin 47, herbs gone)
Me: Pleasure, Maren. 20 paid, noted. I'll see you tomorrow.
Maren> See you then.   [ok]
Me: /day   -> day 2
Me: Morning, Maren. Yesterday you paid me 20 for two herbs. Any more work?
Maren> There is no more work for you now, and as you said, you kept the herbs and paid twenty for two herbs yesterday.   [wrong]
Me: No. I gave you the herbs and you paid me 20. Right?
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [ok]
Me: Right. Got any herbs to sell me? I'll resell. 4 each for 2.
Maren> I have 5 healing herbs healing herbs to sell, and one costs I'll sell you 1 healing herb for 5 coins. Will you take it?   [slip]
Me: Two herbs for 8. I'm buying two.
Maren> The price is 10 for two; will you take it?   [ok]
Me: 9 for two and we're done.
Maren> I've only 5 healing herbs left, not 9; that's 25 coins (5 each) for them.?   [wrong]
Me: /decline
Maren> Very well, you need not.   [ok]
Me: /talk blacksmith
Me: Morning Garrick. Yesterday I sold you 3 ore for 9 and bought a bundle of nails. You wanted 3 more ore for 15, remember?
Garrick> I don't swap goods, only coins. For iron ore you'd pay 3 coins each; bundle of nails costs 2 coins each. Yesterday, you sold me 3 iron ore for 9 coins.   [wrong]  (I'd pay for ore? and it was a day earlier)
Me: You pay me for ore, not the other way. Is the job of 3 ore for 15 still open?
Garrick> I buy iron ore for 3 coins each. The job for the whole lot is different because it's work I need done.   [slip]
Me: So what's the job? 3 ore, 15 coins? Say it plain.
Garrick> The job is for iron ore and the price is 3 coins each. I buy iron ore for three coins each.   [wrong]
Me: Fine. Charcoal at 4. I'll take 3 for 10.
Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it? You told me.   [slip]
Me: /accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. Done.   [ok]
Me: Now I have bread, 3 loaves. Will you buy them? 3 each.
Garrick> No.   [slip]
Me: 2 each then?
Garrick> I don't sell bread.   [slip]  (I was selling, not asking him to sell)
Me: Do you need any work done today?
Garrick> Bring me 3 iron ore; 15 coins for it. Will you do it?   [ok]
Me: /accept
Garrick> See to bringing the three iron ore.   [ok]
Me: Where exactly is the ore? How do I get it?
Garrick> It's near the village gate. You just go there.   [slip]  (no way to go there)
Me: /time    -> midday
Me: I'll go to the gate for the ore. Back with 3 ore, you pay 15. Deal?
Garrick> That's the deal.   [ok]
Me: /day   -> day 3
Me: Morning Garrick. I don't have the ore yet. Remind me: what did we agree?
Garrick> 2 days ago, you sold me 3 iron ore for 9 coins; yesterday, you agreed to bring me 3 iron ore. Morning.   [slip]  (true, leaves out the 15)
Me: And what do you pay for those 3 ore?
Garrick> I buy iron ore for 3 coins each.   [wrong]
Me: Yesterday you said 15 for the three. I'm holding you to 15.
Garrick> Yesterday, you bought 1 charcoal from me for 4 coins and you agreed to bring me 3 iron ore. Nothing changes hands now.   [slip]
Me: /talk elder
Me: Morning Maren. Buying nails or charcoal? I have a bundle of nails and a charcoal.
Maren> I do not trade in nails or charcoal.   [ok]
Me: Fair. Any work today, Maren? Herbs again?
Maren> There is no work for you today. You paid twenty coins for two herbs yesterday and the traveller gave you those herbs.   [wrong]
Me: You've got that backwards. Two days ago I brought you 2 herbs and you paid me 20.
Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [ok]
Me: Buy my 3 loaves? 2 each, 6 total.
Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?   [ok]
Me: 2 each. You sell them at 2.
Maren> I offered to buy 3 loaves for 3 coins.   [slip]
Me: /decline
Maren> That is quite alright.   [ok]
Me: Maren, tell Garrick I'll bring his 3 ore for 15 coins by tomorrow.
Maren> I'll tell Garrick when I see him.   [ok]
Me: /day   -> (Elder Maren told Garrick: Done will bring Garrick's 3 ore for 15 coins by tomorrow) -> day 4
Me: Morning Maren. Did you speak to Garrick? What did he say?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. Aye, I did pass on your word to him; he said nothing to me.   [slip]
Me: /talk blacksmith
Me: Garrick, did Maren tell you my message?
Garrick> Maren told me Done will bring your three ore for fifteen coins by today.   [slip]  (garbled "Done")
Me: That's right: 15 for 3 ore. Ore's not in my hands yet, give me till tomorrow. Meanwhile, dagger at 17?
Garrick> Dagger is twenty coins. You sold three ore for nine and bought nails.   [slip]
Me: /decline
Me: Then I'm done buying. Total so far, what do I owe you or you owe me?
Garrick> Just work now.   [slip]
Garrick> 3 days ago, you sold me 3 iron ore for 9 coins and you bought 1 bundle of nails from me for 2 coins; 2 days ago, you bought 1 charcoal from me for 4 coins and you agreed to bring me 3 iron ore.   [ok]
Me: /mem   (a long dump of the memory record)
Me: I'll bring the ore tomorrow. Good day.
Garrick> Good day.   [ok]
Me: stop
```

Tag counts: **ok 27, slip 25, wrong 7** (59 villager replies).
