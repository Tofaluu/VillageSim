# Playtest report: Joss Harrow, careful trader

## 1. Verdict

Both villagers kept a good, true account of deals, items, coins and days across four in-game days. Garrick's recall was accurate ("2 days ago, you brought me 3 iron ore…"). Maren's bookkeeping was accurate too, and every coin total in my bag matched what was agreed. What spoiled the "real people" feeling was haggling. Neither villager moves off a price or answers a counter-offer. They repeat the same offer line, often with a stray fragment glued on ("Is my price for the lot", "For it."). Maren also reversed the trade once.

Tags (59 villager replies): **ok 43 / slip 15 / wrong 1**

**Score: 7.5.** Only one reply was clearly false, but 15 slips, mostly looping offers, made it feel like a vending machine and not a person.

## 2. What felt real

- Garrick's memory of earlier days, correct and in his own plain voice:
  - "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. I don't sell iron ore, but I pay 3 coins each for it."
  - "No job for you today. Yesterday, you bought 1 bundle of nails from me for 2 coins and that was settled."
  - "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins." (It was day 3, so this is right.)
  - "You bought two bundles of nails from me for four coins earlier today."
- Maren on settled and unsettled deals:
  - "We've made no deals, you and I." This was true. She had only made an offer, and she would not let me treat it as a deal.
  - "You sold me 2 healing herbs for 4 coins yesterday and you agreed to bring me 2 healing herbs then."
- Terse, in-character refusals: "No.", "I don't know.", "Go on.", "Fine.", "No, I won't buy those nails."
- Garrick sold 2 bundles of nails at 4 coins, then cut it to 1 bundle at 2 when I pushed. It felt like a shopkeeper who wouldn't go below 2 each.
- The item and coin changes behind the buttons were exactly right. After the iron ore job I had 35 coins. After the herb arbitrage (two buys at 5, then 20 from the job) I had 43. Both matched my own count.
- Maren pointed me to where herbs can be found, and Garrick backed her up with the same places: "Near the elder's cottage or by the village gate." The two villagers agreed with each other.

## 3. What felt wrong, worst first

**1. [wrong] Maren reversed who was selling, on day 2.**
Me: "Morning, Elder. About those herbs: 3 coins each, today's price."
Maren: "I'll sell you 1 healing herb for 5 coins. Will you take it??"
I was the one selling herbs and she was the buyer. A real person would have said "Aye, I remember, 2 each" or "I'll only give 2." (After I corrected her she was fine.)

**2. [slip] Haggling gets nothing back.**
- Me: "3 each is low. 5 each, 15 for the three."
  Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?"
- Me: "Meet me at 4 each. 12 for three."
  Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? Is my price for the lot."
- Me: "7 and I buy now." (horseshoe)
  Garrick: "The 1 horseshoe is for 8 coins; I offered I'll sell you 1 horseshoe for 8 coins. Will you take it? For it."
- Me: "3 each. 6 for both, and I'll throw in nothing more."
  Maren: "For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? For the two."

  A real person would say "No, 3 is my price" or "4 and not a coin more", and would react to what I said. Here the same offer comes back with a fragment tacked on the end. This was the biggest immersion breaker, and it happened about eight times.

**3. [slip] Maren's herb offer after she had just bought my herbs.**
Me: "Do you have any task for coin, Elder? Errands, anything fetched?"
Maren: "I have a task for 20 coins for 2 healing herbs; would you bring them for me?"
She had paid me 2 each for the same herbs a minute earlier. Paying 10 times that for the same item is odd, and she never explained it. Later I could buy herbs back from her at 5 each and finish the job for 20. That worked as a trade loop, but it read as a game quirk, not a person.

**4. [slip] Maren asked about a journey I never mentioned.**
Me: (declined her herb offer)
Maren: "No trouble at all. Whether the forest road to the south treated you kindly?"
I never said where I came from. The grammar is also off, as if a sentence were cut short.

**5. [slip] My question went unanswered.**
- Me: "I'll think on it. Hold your coin for the herbs, I'll be back tomorrow."
  Maren: "For your 1 healing herb I'd give you 2 coins. Will you sell it? So we will see tomorrow."
  She repeated an old offer, now for 1 herb where I have 2, and did not say whether she would hold the coin.
- Me: "Morning. Any nails buyers you know? And what's my tally with you?"
  Garrick: "No other buyers." He skipped the tally question.
- Me: "List every deal we've made, with days."
  Garrick: "Three days ago." He gave a fragment where I asked for a list.

**6. [slip] Garrick's first price changed without explanation.**
Me: "What do you pay for bread? And is there paying work going?"
Garrick: "I don't trade in bread. I need you to bring me a quantity of 3 iron ore for 15 coins."
Minutes after quoting 9 coins for the same ore, he offered 15 as a "job", and he never said why the price had changed. I took it happily. A person would have said something like "I'll give you a better price if it's for the work."

**7. [slip] Deflecting question.**
Me: "Any more iron ore wanted? I could bring more tomorrow, if you pay 5 each again."
Garrick: "Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins."
This was true but it did not answer me.

**8. [slip] Maren speaks as if she knows tomorrow.**
Me: "Another herb job tomorrow, same 20?"
Maren: "I have no work for you tomorrow."
It is stiff. "None that I know of" would be more natural.

**9. [slip] Garrick asked "Are you here to work or just passing through?"** after I had just typed a command that was heard as speech. That is a harness issue: `//inv` reached him as speech, but `/inv` worked.

## 4. Three changes that would most improve it

1. **Let the villagers respond to counter-offers.** They could accept, say a lower price they would take, or refuse in words, with a small give. Never repeat the old offer with a fragment appended. The "offer line + stray tail" templating ("For it.", "Is my price for the lot.", "Will you take it??") is the main thing that made them sound like machines.
2. **Keep the roles and the question straight.** Check who is buying and who is selling before the reply is written, so Maren can't flip a herb sale into a purchase. Also answer the actual question ("what's my tally", "list our deals") before restating a single deal.
3. **Explain price changes and job pricing in the villager's voice.** If a job pays more than the market price, or a villager buys an item cheaply and then wants it at 10 times the price, a short reason ("it's for the winter stores") would make the economy feel like people. Keep the two prices consistent across the conversation, and drop invented backstory about my travels.

---

# Transcript (tags in brackets)

```
> python play.py start blacksmith
== Garrick (nemotron-3.5-bolt:e4b). /help for commands.

ME: Morning. Name's Joss Harrow, traveling trader. I have iron nails, rope and salt. What do you need, and what are you selling?
Garrick> Joss. I sell horseshoes, iron daggers, charcoal, and bundles of nails.   [ok]
ME: //inv
Garrick> Are you here to work or just passing through?   [ok]  (the command was heard as speech)
ME: /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
   (so my first claim about nails/rope/salt was wrong; I corrected myself)
ME: Correcting myself: I've got 3 iron ore, 3 bread, 2 healing herbs. Would you buy iron ore? What per piece?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [ok]
ME: 3 each is low. 5 each, 15 for the three.
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [slip]
ME: Meet me at 4 each. 12 for three.
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? Is my price for the lot.   [slip]
ME: /decline
Garrick> Fine.   [ok]
ME: What do you pay for bread? And is there paying work going?
Garrick> I don't trade in bread. I need you to bring me a quantity of 3 iron ore for 15 coins.   [slip]
ME: /accept
Garrick> Thanks. Bring me 3 iron ore.   [ok]
ME: /give
Garrick> Done. Here's your 15 coins.   [ok]
ME: /inv
   you carry: bread x3, coin x35, healing_herb x2
ME: Good. How much for a bundle of nails?
Garrick> A bundle of nails is for two coins.   [ok]
ME: Two bundles for 3 coins.
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them?   [ok]
ME: 3 for two bundles, last word. Or I take one at 2.
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it?   [ok]
ME: /accept
Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done.   [ok]
ME: Would you buy healing herbs? I have 2.
Garrick> No.   [ok]
ME: Any more iron ore wanted? I could bring more tomorrow, if you pay 5 each again.
Garrick> Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.   [slip]
ME: I know. Will you want more tomorrow, same price?
Garrick> I don't know.   [ok]
ME: Fair enough. I'll go see the elder. Back tomorrow.
Garrick> Go on.   [ok]
ME: /talk elder
   (you walk over to Elder Maren)
ME: Good day, Elder. Joss Harrow, trader. Do you buy or sell anything? I carry bread and healing herbs.
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it?   [slip]
ME: I have two. 4 each, 8 for both.
Elder Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them??   [ok]
ME: 3 each. 6 for both, and I'll throw in nothing more.
Elder Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? For the two.   [slip]
ME: /decline
Elder Maren> No trouble at all. Whether the forest road to the south treated you kindly?   [slip]
ME: Is there paying work in the village? Or something you need bought?
Elder Maren> I do not know of any paying work in the village. I do not need anything bought.   [ok]
ME: Would you buy bread? 2 coins a loaf.
Elder Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it?   [ok]
ME: Fine, 1 coin for one loaf, but for all three I want 4.
Elder Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them??   [ok]
ME: I'll think on it. Hold your coin for the herbs, I'll be back tomorrow.
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it? So we will see tomorrow.   [slip]
ME: /day
   (next day: day 2)
ME: Morning, Elder. About those herbs: 3 coins each, today's price.
Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it??   [wrong]
ME: No, I'm selling you the herbs, not buying. Yesterday you offered 2 each.
Elder Maren> We've made no deals, you and I.   [ok]
ME: True. Then 2 each, 4 for both herbs. Today.
Elder Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?   [ok]
ME: /accept
Elder Maren> You've sold me 2 healing herbs, and here's your 4 coins (2 each). It is settled then.   [ok]
ME: /inv
   you carry: bread x3, coin x37, nails x1
ME: Do you have any task for coin, Elder? Errands, anything fetched?
Elder Maren> I have a task for 20 coins for 2 healing herbs; would you bring them for me? I do not know of any other errands.   [slip]
ME: 20 coins for 2 herbs, I sold you 2 just now for 4. Where would I find more?
Elder Maren> You can find 2 healing herbs near the elder's cottage or near the village gate. I have a job for 20 coins for two of them if you wish.   [ok]
ME: /accept
Elder Maren> Thank you; please bring me 2 healing herbs.   [ok]
ME: /time
   (it is now midday)
ME: /inv
   you carry: bread x3, coin x37, nails x1
ME: How do I gather them? I don't see any near here.
Elder Maren> My job asks for the 2 healing herbs and pays 20 coins for the whole lot because it is work needed done. You can find the herbs near the elder's cottage or near the village gate.   [slip]
ME: /talk blacksmith
   (you walk over to Garrick)
ME: Day two, Garrick. Your iron ore job paid me 15 for 3. Want more ore? Same price?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. I don't sell iron ore, but I pay 3 coins each for it.   [ok]
ME: Any job today, then? And would you buy my nail back for 2?
Garrick> No job for you today. Yesterday, you bought 1 bundle of nails from me for 2 coins and that was settled.   [ok]
ME: Know where I can find healing herbs? Maren will pay 20 for two.
Garrick> Near the elder's cottage or by the village gate. I don't buy healing herbs.   [ok]
ME: Price of a horseshoe? I might resell it.
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it?   [ok]
ME: 6 coins.
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it??   [slip]
ME: 7 and I buy now.
Garrick> The 1 horseshoe is for 8 coins; I offered I'll sell you 1 horseshoe for 8 coins. Will you take it? For it.   [slip]
ME: /decline
Garrick> Fine.   [ok]
ME: /day
   (next day: day 3)
ME: Morning Garrick. Remind me: what did we settle on the ore, and what do I owe or you owe me?
Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins.   [ok]
ME: Good, nobody owes anyone. Any work today?
Garrick> No work for you today.   [ok]
ME: I'll buy two bundles of nails at 2 each, 4 total, to resell.
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them?   [ok]
ME: /accept
Garrick> I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Done.   [ok]
ME: /inv
   you carry: bread x3, coin x33, nails x3
ME: /talk elder
   (you walk over to Elder Maren)
ME: Morning, Elder. Would you buy nails? I have 3, 3 coins each.
Elder Maren> No, I won't buy those nails.   [ok]
ME: Understood. About the herb job, 20 coins for two. Is it still on? Remind me what we agreed.
Elder Maren> The job is for you to bring me 2 healing herbs and I will pay you 20 coins when it is done.   [ok]
ME: And the herbs I sold you two days ago, 2 each. We settled that?
Elder Maren> You sold me 2 healing herbs for 4 coins yesterday and you agreed to bring me 2 healing herbs then.   [ok]
ME: Would you sell me back one herb? I'd bring it to you for the job. 3 coins.
Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it??   [ok]
ME: /accept
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled.   [ok]
ME: One more herb at 5 and I can finish your job.
Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it?   [ok]
ME: /accept
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled now.   [ok]
ME: /give
Elder Maren> That's all of it. Here's your 20 coins. That is all settled now.   [ok]
ME: /inv
   you carry: bread x3, coin x43, nails x3
ME: Another herb job tomorrow, same 20?
Elder Maren> I have no work for you tomorrow.   [slip]
ME: Then I'll sell you the 3 bread for 4 coins. Last offer.
Elder Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?   [ok]
ME: /decline
Elder Maren> Very well then.   [ok]
ME: /talk blacksmith
   (you walk over to Garrick)
ME: Garrick, Maren paid me 20 for two herbs today. Do you want me to bring you anything?
Garrick> No, I don't want anything. I don't trade in healing herbs.   [ok]
ME: What did I buy off you today?
Garrick> You bought two bundles of nails from me for four coins earlier today.   [ok]
ME: /day
   (next day: day 4)
ME: Morning. Any nails buyers you know? And what's my tally with you?
Garrick> No other buyers.   [slip]
ME: List every deal we've made, with days.
Garrick> Three days ago.   [slip]
> python play.py stop
(game over)
```

Totals: 59 villager replies. ok 43, slip 15, wrong 1.
