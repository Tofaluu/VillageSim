# Playtest Report — Bram (Careful Trader)

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like talking to stubborn, transaction-focused shopkeepers rather than full people: they keep an accurate ledger of completed trades, prices, and your name across four days, which gives a solid backbone to the interaction. However, they frequently ignore half of a two-part question, repeat canned offer lines verbatim, and fail to handle haggling, credit, messages, or barter—which culminated on Day 4 in the game forcibly taking my charcoal as a "gift" when I agreed to buy an iron dagger for 20 coins.

- **Tag counts (71 villager replies):**
  - `[ok]`: 45
  - `[slip]`: 21
  - `[wrong]`: 5
- **Score: 5.5 / 10** (By pure frequency, 5 `[wrong]` replies in 71—about 1 in 14.2—sits near **7**, "Mostly real; something false about once in 15 replies." However, because deals and items went wrong more than once—a criterion under **4**—and 21 replies were `[slip]`s that dodged questions or repeated canned prompts, **5.5** best reflects the overall experience.)

---

## 2. What Felt Real

- **Firm, consistent pricing and haggling pushback:**
  - `Garrick> Fifteen coins for the lot, no more.`
  - `Garrick> You can have 1 horseshoe for 8 coins. Deal? That's my usual price, the same for anyone.`
  - `Elder Maren> It's 20 coins when you've brought 2 healing herbs.`
- **Stock awareness:**
  - `Garrick> I've only 1 charcoal left, not 2; that's 4 coins for it.`
- **Cross-day memory of completed trades and identity:**
  - `Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 2 healing herbs from me for 10 coins. I have no paying work for you today.`
  - `Garrick> 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; 2 days ago, you bought 2 bundles of nails from me for 4 coins; yesterday, you bought 1 charcoal from me for 4 coins. Bram.`
- **Natural village flavor when not stuck in a trade prompt:**
  - `Garrick> Fine. Go see Maren; does she need ore, or charcoal?`
  - `Elder Maren> Nothing I need you to tell him or fetch. I've known Garrick since he was a boy at the forge; he'll take care of his own business.`

---

## 3. What Felt Wrong (Worst First)

1. **Barter turned into forced "gift" seizure of charcoal (#64–#66, #68)**
   - **My line:** `Good memory, Garrick. Tell you what—I've got forty coins in my purse. Will you sell me that iron dagger for eighteen coins if I throw in this charcoal I bought yesterday?`
   - **Reply:** `Garrick> Yesterday, you bought 1 charcoal from me for 4 coins. I'll sell you 1 iron dagger for 20 coins. Will you take it?` `[Give]`
   - **My line:** `No barter, eh? Fine—twenty coins for the iron dagger. Here's your coin.`
   - **Reply:** `Garrick> Thank you for the charcoal. With the dagger it is, then.` `(you gave charcoal)`
   - **My line:** `Hold on! You took my charcoal, I still have all forty coins, and you didn't give me the iron dagger! Give me back my charcoal or hand over the dagger for twenty coins.`
   - **Reply:** `Garrick> You can have 1 iron dagger for 20 coins. Deal?` `[Accept] [Decline]`
   - **My line:** `That's the dagger paid for, twenty coins. Now what about the charcoal you took from me a moment ago—you owe me four coins for it or the bag back.`
   - **Reply:** `Garrick> Yesterday, you bought 1 charcoal from me for 4 coins; earlier today, you gave me 1 charcoal as a gift. 1 charcoal, 4 coins. Want it?` `[Accept] [Decline]`
   - **What a real person would have done:** Rejected the barter, taken 20 coins and handed over the dagger, and never pocketed a declined barter item as a "gift" while keeping the dagger and trying to sell the charcoal back for 4 coins.

2. **Re-offering an already-completed job as if it were new (#30)**
   - **My line:** `Resell it up the road—it's your dagger, not mine. Tell you what: I'll take two bundles of nails at your price, four coins. And how's that three lumps of ore I sold you yesterday holding up?`
   - **Reply:** `Garrick> Nothing has changed hands just now; we haven't dealt in the dagger. You bring me three lumps of iron ore, and I pay you 15 coins.` `[Accept] [Decline]`
   - **What a real person would have done:** Answered how the ore worked up in the forge and sold me the two bundles of nails, rather than pitching yesterday's completed job as a fresh contract.

3. **Ignoring direct questions, messages, and story details (#14, #15, #21, #36, #48, #51, #56, #58, #71)**
   - **My line:** `Right. I'll sell you my last two loaves of bread for two coins, and if you see Garrick, tell him Bram's offering six coins for a horseshoe before I head north.`
   - **Reply:** `Elder Maren> For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them?` `[Accept] [Decline]`
   - **What a real person would have done:** Agreed to pass the message (or refused), and acknowledged the broken cart near Redford or the direction I said I was heading (`Heading north` vs. Maren's `mind the forest road to the south`).

4. **Price/direction slips and odd phrasing (#2, #6, #18, #29, #31, #43)**
   - **My line:** `Aye, selling. Good ore—eight coins apiece, or twenty-two for all three. And if you've got any hauling or forge work, I'm looking to earn.`
   - **Reply:** `Garrick> My job is to bring me 3 iron ore for 15 coins; that pays more because it is work I need done, so I'll pay you that, not your usual price. Will you do it?`
   - **What a real person would have done:** Said 15 coins is *less* than 22, not "pays more", and wouldn't refer to "your usual price" on our first meeting.

---

## 4. Three Changes That Would Most Improve It

1. **Fix the `[Give]` vs. `[Accept]/[Decline]` trigger so barter text never silently converts into a gift.** When the player mentions an item in a counter-offer, the game shouldn't arm `[Give]` on the next line or auto-consume the item unless the player explicitly confirms giving it.
2. **Prevent completed jobs from re-triggering as active `[Accept]/[Decline]` offers.** Once a job is settled, mentioning the item name ("that three lumps of ore I sold you yesterday") should query the ledger, not re-open the job prompt.
3. **Make villagers answer non-trade parts of a message.** Right now, whenever a line triggers a buy/sell/job parser, the villager drops everything else in the sentence (questions about stock, messages for the other villager, personal story details like the broken cart, or farewells). Answering the conversational part alongside the offer would make them feel much more human.

---

## Full Session Transcript

*(50 spoken lines plus UI button/navigation commands across 4 in-game days)*

```text
== Garrick (village-teach). /help for commands.
> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- Day 1 ---
1. Player: Morning. Name's Bram, trader out of Millford. I've got three lumps of iron ore here—what are you paying, and do you need any work done?
Garrick> Selling?
   [Accept] [Decline]
[slip]

2. Player: Aye, selling. Good ore—eight coins apiece, or twenty-two for all three. And if you've got any hauling or forge work, I'm looking to earn.
Garrick> My job is to bring me 3 iron ore for 15 coins; that pays more because it is work I need done, so I'll pay you that, not your usual price. Will you do it?
   [Accept] [Decline]
[slip]

3. Player: Fifteen's thin for three lumps—call it eighteen coins and you have a deal. Or fifteen plus a piece of worked iron I can sell up the road.
Garrick> Fifteen coins for the lot, no more.
   [Give]
[ok]

4. Player: Hard bargain. Fifteen it is—here's the three lumps of ore.
Garrick> Shake on it, then? The ore's mine now, and the work's settled.
   [Give]
[ok]

> /give
   (button: give)
5. Garrick> That's all of it. Here's your 15 coins.
   (you gave iron ore; you got coins)
[ok]
> /inv
   you carry: bread x3, coin x35, healing_herb x2

6. Player: Good doing business. Anything you're looking to sell—knives, nails, worked iron—or any need for bread or healing herbs? I've got both.
Garrick> No, I'm not buying any bread. And I'm not buying knives, nails, or herbs either.
[slip]

7. Player: I meant do you have any tools or ironware for sale? And will you have more paying work for me tomorrow?
Garrick> I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. I have no paying work for you tomorrow.
[ok]

8. Player: How about a horseshoe and two bundles of nails for ten coins total? Cash in hand.
Garrick> You can have 1 horseshoe for 8 coins. Deal? That's my usual price, the same for anyone.
   [Accept] [Decline]
[ok]

9. Player: Too steep for a trader's margin. I'll pass for now—going to see what Maren's buying or needing done.
Garrick> Fine. Go see Maren; does she need ore, or charcoal?
[ok]

> /talk elder
   (you walk over to Elder Maren)

10. Player: Good day, Elder. I'm Bram, travelling trader out of Millford. I've got fresh bread and healing herbs to sell, and I'm looking for paying work if the village has any.
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?
   [Accept] [Decline]
[ok]

11. Player: Healing herbs are scarce on the road—make it twenty-four coins for the two, and I've got them right here in my pack.
Elder Maren> It's 20 coins when you've brought 2 healing herbs.
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
12. Elder Maren> Thank you; that's very kind of you. I need those 2 healing herbs when you've got a moment.
   [Give]
[ok]

> /give
   (button: give)
13. Elder Maren> Thank you, I'm grateful; that was the job, and I've paid you 20 coins for it.
   (you gave healing herb; you got coins)
[ok]
> /inv
   you carry: bread x3, coin x55

14. Player: Pleasure doing business. What have you got for sale, Elder? And are you buying bread—I've three loaves left, four coins apiece. Also, Garrick asked if you need ore or charcoal.
Elder Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?
   [Accept] [Decline]
[slip]

15. Player: One coin a loaf? I'd lose my shirt. Six coins for all three, or I keep them for the road. And what do you sell here—anything I can trade? Tell me too if you need ore or charcoal from Garrick.
Elder Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
16. Elder Maren> No need to fret, then; the bread stays with you. Ore and charcoal might suit the forge, but I've no need of either.
[ok]

17. Player: Fair enough. What do you have for sale yourself? And if you've got any work or deliveries for tomorrow, name your price.
Elder Maren> I have no work for you tomorrow, I'm afraid. The job was for 2 healing herbs at 20 coins.
[slip]

18. Player: Do you sell anything at all? Herbs, potions, cloth, anything?
Elder Maren> I have no work for you now, I'm afraid. As for healing herbs, I sell them for 5 coins each; I have healing herb left.
   [Accept] [Decline]
[slip]

19. Player: Five coins each? I'll take two off your hands for eight coins total.
Elder Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
20. Elder Maren> You've bought 2 healing herbs from me for 10 coins (5 each). Use it well.
   (you gave coins; you got healing herb)
[ok]
> /inv
   you carry: bread x3, coin x45, healing_herb x2

21. Player: I'm turning in for the night. Tomorrow morning, if I bring you fresh herbs or ironware from Garrick, what will you pay? And remember my name's Bram—keep an eye out if any paying work turns up.
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it?
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
22. Elder Maren> No harm done. Have a good rest, Bram.
[ok]

> /day
   (next day: day 2)

--- Day 2 ---
23. Player: Morning, Elder. Any paying work today? And if you've thought better of my bread—six coins for all three loaves, or ten coins for a healing herb like yesterday.
Elder Maren> No paying work today, I'm afraid. For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
24. Elder Maren> Very well; no harm done. I hope your morning is easy.
[ok]

25. Player: Heading over to Garrick's. Need me to carry a message or buy anything from him for you? Also, you remember I'm Bram out of Millford, aye?
Elder Maren> Ask who I need the message sent to, and yes, Bram.
[slip]

26. Player: To Garrick the blacksmith—that's where I'm walking. Anything you want me to tell him or fetch?
Elder Maren> Nothing I need you to tell him or fetch. I've known Garrick since he was a boy at the forge; he'll take care of his own business.
[ok]

> /talk blacksmith
   (you walk over to Garrick)

27. Player: Morning, Garrick. Bram again. Got any paying work today, or any use for healing herbs? Also, Maren says she doesn't need ore or charcoal.
Garrick> No work for you today, I've nothing to pay for. And no, I'm not buying your healing herbs.
[ok]

28. Player: What about that iron dagger—twenty's steep. Give it to me for sixteen coins, or ten now and eight tomorrow?
Garrick> 1 iron dagger, 20 coins. Want it?
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
29. Garrick> Fine, keep your coins and your dagger. What were you hoping to do with it?
[slip]

30. Player: Resell it up the road—it's your dagger, not mine. Tell you what: I'll take two bundles of nails at your price, four coins. And how's that three lumps of ore I sold you yesterday holding up?
Garrick> Nothing has changed hands just now; we haven't dealt in the dagger. You bring me three lumps of iron ore, and I pay you 15 coins.
   [Accept] [Decline]
[wrong]

> /decline
   (button: decline)
31. Garrick> All right, fine. How was the ore you brought me yesterday?
[slip]

32. Player: You're the smith, you tell me—we settled that 3 ore for 15 coins yesterday. Now sell me two bundles of nails for four coins.
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. 2 bundles of nails, 4 coins (2 each). Want them?
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
33. Garrick> Done: you've bought 2 bundles of nails for 4 coins (2 each). Mind how you use it.
   (you gave coins; you got bundle of nails)
[ok]
> /inv
   you carry: bread x3, coin x41, healing_herb x2, nails x2

34. Player: Good. Will you need bread or anything else by tomorrow? And if I find any iron ore on the road, is fifteen coins still your price?
Garrick> I don't know about bread.
[ok]

> /time
   (it is now midday)
> /talk elder
   (you walk over to Elder Maren)

35. Player: Back again, Elder. Just bought two bundles of nails from Garrick—I'll sell you both for seven coins, or four each. Any paying work turned up since morning?
Elder Maren> I don't trade in bundles of nails, Bram. No work has come of it this morning, I'm afraid.
[ok]

36. Player: What else do you buy or sell besides healing herbs and bread? And if I leave two loaves of bread with you now, will you pay me four coins for them tomorrow?
Elder Maren> I could pay you 2 coins (1 each) for your 2 loaves of bread. Would that do? Would that do?
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
37. Elder Maren> No matter, Bram. Keep your bread; no harm done.
[ok]

38. Player: Do you sell anything else at all—cloth, salt, grain, candles? If not, I'll turn in early and try you again tomorrow.
Elder Maren> I do not sell or buy sacks of grain. Turn in early, Bram; I'll speak with you again tomorrow.
[ok]

> /day
   (next day: day 3)

--- Day 3 ---
39. Player: Morning, Elder. Day three—got any paying work for me today? Also, what did you pay me for those two healing herbs on my first day?
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 2 healing herbs from me for 10 coins. I have no paying work for you today.
[ok]

40. Player: Good memory. Did you and Garrick talk this morning? Does he have any work, or is he looking for anything I might carry?
Elder Maren> Garrick hasn't told me anything about you. I have no paying work for you today.
[ok]

41. Player: Alright. How about my two healing herbs—I'll sell them to you for six coins total, three each. Deal?
Elder Maren> I'd give you 4 coins (2 each) for your 2 healing herbs, if you'll part with them.
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
42. Elder Maren> Quite right, no need for an argument over herbs. What else can I help you with this morning?
[ok]

> /talk blacksmith
   (you walk over to Garrick)

43. Player: Morning, Garrick. Day three—got any paying work today? And do you remember what we traded on my first two days?
Garrick> No paying work for you today. You said "day three" when you spoke to me.
[slip]

44. Player: Aye, it is day three. I mean our deals—the ore and the nails. Also, what's your best price on two bags of charcoal?
Garrick> Charcoal is 4 coins each.
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
45. Garrick> Fine, no deal. What are you after then?
[ok]

46. Player: Two bags of charcoal for seven coins total. Take it or leave it.
Garrick> I've only 1 charcoal left, not 2; that's 4 coins for it.
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
47. Garrick> There. 1 charcoal for 4 coins, yours now.
   (you gave coins; you got charcoal)
[ok]
> /inv
   you carry: bread x3, coin x37, healing_herb x2, nails x2, charcoal x1

48. Player: Good. Now hold that iron dagger for me until tomorrow morning—I'll bring you twenty coins for it, or sixteen coins and two loaves of bread. Deal?
Garrick> 1 iron dagger, 20 coins. Want it?
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
49. Garrick> Fine; nothing changes hands. What can I do for you?
[ok]

50. Player: My cart's axle cracked three miles south near Redford, so I'm travelling light on foot. Do you buy anything besides iron ore?
Garrick> I pay 15 coins for 3 iron ore; I buy nothing else. And you have no ore on you, do you?
[ok]

51. Player: No ore left—sold you my last three lumps on day one. What would you charge to mend a cart axle if I haul the cart up from Redford?
Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins.
[slip]

> /talk elder
   (you walk over to Elder Maren)

52. Player: Elder, I'm stuck on foot—my cart's axle cracked three miles south near Redford. Still no paying work in the village? And if I sell you one loaf of bread now, what's the best you'll give?
Elder Maren> No work for you in the village just now. I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.
   [Accept] [Decline]
[ok]

> /accept
   (button: accept)
53. Elder Maren> There, thank you: 1 loaf of bread for me, and 1 coin for you.
   (you gave loaf of bread; you got coins)
[ok]
> /inv
   you carry: bread x2, coin x38, healing_herb x2, nails x2, charcoal x1

54. Player: One coin's better than carrying stale bread. Tell me—did Garrick mention anything to you about my nails or charcoal, or needing ore?
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 2 healing herbs from me for 10 coins; earlier today, you sold me 1 loaf of bread for 1 coin. Garrick hasn't told me anything about you.
[ok]

> /day
   (next day: day 4)

--- Day 4 ---
55. Player: Morning, Elder. Day four. Any paying work today? And do you remember where I'm from and what happened to my cart?
Elder Maren> No paying work for you today. You told me you're from Millford, that you're looking for work, and that it is day four.
[slip]

56. Player: Right. I'll sell you my last two loaves of bread for two coins, and if you see Garrick, tell him Bram's offering six coins for a horseshoe before I head north.
Elder Maren> For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them?
   [Accept] [Decline]
[slip]

> /accept
   (button: accept)
57. Elder Maren> You've sold me 2 loaves of bread, and here's your 2 coins (1 each).
   (you gave loaf of bread; you got coins)
[ok]
> /inv
   you carry: coin x40, healing_herb x2, nails x2, charcoal x1

58. Player: Will you pass that word to Garrick—six coins for a horseshoe—if you see him? And how many healing herbs do you have left to sell?
Elder Maren> Healing herb is 5 coins each. I've 3 healing herbs left.
   [Accept] [Decline]
[slip]

> /decline
   (button: decline)
59. Elder Maren> No harm done, and no need to worry about Garrick just yet. How are you finding Thornwick so far?
[ok]

60. Player: Quiet enough, though the margins are thin. Take care, Elder—I'm off to check with Garrick before I hit the road.
Elder Maren> Take care of yourself, Bram.
[ok]

> /talk blacksmith
   (you walk over to Garrick)

61. Player: Morning, Garrick. Day four—any paying work today, or will you take six coins for a horseshoe before I head north?
Garrick> No work for you today. 8 coins buys you 1 horseshoe. Yes or no?
   [Accept] [Decline]
[ok]

> /decline
   (button: decline)
62. Garrick> Fine, keep your coins. Nothing changes hands.
[ok]

63. Player: Fair enough, too steep for me. Before I leave Thornwick—do you remember my name, where I'm from, and what we've traded over these four days?
Garrick> 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; 2 days ago, you bought 2 bundles of nails from me for 4 coins; yesterday, you bought 1 charcoal from me for 4 coins. Bram.
[ok]

64. Player: Good memory, Garrick. Tell you what—I've got forty coins in my purse. Will you sell me that iron dagger for eighteen coins if I throw in this charcoal I bought yesterday?
Garrick> Yesterday, you bought 1 charcoal from me for 4 coins. I'll sell you 1 iron dagger for 20 coins. Will you take it?
   [Give]
[wrong]

65. Player: No barter, eh? Fine—twenty coins for the iron dagger. Here's your coin.
Garrick> Thank you for the charcoal. With the dagger it is, then.
   (you gave charcoal)
[wrong]
> /inv
   you carry: coin x40, healing_herb x2, nails x2

66. Player: Hold on! You took my charcoal, I still have all forty coins, and you didn't give me the iron dagger! Give me back my charcoal or hand over the dagger for twenty coins.
Garrick> You can have 1 iron dagger for 20 coins. Deal?
   [Accept] [Decline]
[wrong]

> /accept
   (button: accept)
67. Garrick> Done: you've bought 1 iron dagger for 20 coins. Mind how you use it.
   (you gave coins; you got iron dagger)
[ok]
> /inv
   you carry: coin x20, healing_herb x2, nails x2, iron_dagger x1

68. Player: That's the dagger paid for, twenty coins. Now what about the charcoal you took from me a moment ago—you owe me four coins for it or the bag back.
Garrick> Yesterday, you bought 1 charcoal from me for 4 coins; earlier today, you gave me 1 charcoal as a gift. 1 charcoal, 4 coins. Want it?
   [Accept] [Decline]
[wrong]

> /decline
   (button: decline)
69. Garrick> Fine; nothing changes hands.
[ok]

70. Player: It was no gift, Garrick—I offered it in trade and you took it without taking a coin off the dagger. Remember that when I pass back through Thornwick. Goodbye.
Garrick> Earlier today, you bought 1 iron dagger from me for 20 coins.
[slip]

> /talk elder
   (you walk over to Elder Maren)

71. Player: Heading north now, Elder. Garrick just pocketed a bag of charcoal I offered in barter and called it a gift—keep an eye on him. Safe days to you.
Elder Maren> Safe days to you, Bram; mind the forest road to the south.
[slip]

> /stop
(game over)
```


(model: village-teach; player: gemini)
