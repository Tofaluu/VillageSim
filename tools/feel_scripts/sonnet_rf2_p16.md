# Playtest report: Corwin the trader (3 days, both villagers)

## 1. Verdict
Garrick and Maren sound like villagers: short, in-world lines, sensible prices, and good day-by-day recaps of what we did. The trading falls apart in two ways. Maren repeatedly flips who is buying and who is selling, and Garrick goes into a loop about "swapping goods", which I never proposed. The money and items that did change hands were always correct in my bag.

Tags (56 villager replies): **ok 32 / slip 16 / wrong 8**. That is about one wrong reply in 7.

**Score: 4.5.** Real in places, but the deals often had to be forced through. Wrong replies were 8 of 56 (about 1 in 7), and the same deal-direction failure repeated several times.

## 2. What felt real
- Garrick's opening: "Horseshoes for eight coins, daggers for twenty, charcoal for four, and nails for two."
- Garrick's day-2 recap: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you now."
- Garrick turning down a haggle: "No, it's twenty coins for the dagger." and a flat "No." when I asked him to buy the nails back.
- Maren's day-2 summary was right: "Yesterday you sold me two healing herbs for four coins and three loaves of bread for three coins, and you agreed to bring two healing herbs."
- Maren holding the line when I tried to cut her price: "I will not sell them for that price."
- Maren on the job: "Thank you, bring me 2 healing herbs." and later "Thank you for the herbs; I've given you the 20 coins."
- Honest ignorance: "I do not know where herbs grow."
- The /give hand-over and the coin and item counts in /inv matched every deal.
- The herb job paying 20 coins right after she had bought herbs from me for 4 was a nice trader's loop. It felt like a market.

## 3. What felt wrong, worst first
1. **Maren reverses buyer and seller.**
   - Me: "Herb for 2 is cheap. I'll sell both herbs for 5 coins." Maren: "I'll sell you 1 healing herb for 5 coins. Will you take it??"
   - Me: "Make it 9 for two herbs and three loaves... Seven total, agreed?" Maren: "I'll sell you 3 loaves of bread for 6 coins (2 each). Will you take them?"
   - Me: "Now the bread. Three loaves, 1 coin each as you said. I'll sell for 3 total." Maren: "I'll sell you 3 loaves of bread for 6 coins (2 each)."
   - Me: "Maren, just the herbs. Two healing herbs, four coins. Yes or no?" Maren: "I'll sell you 2 healing herbs for 10 coins (5 each)."
   - Me: "Fine, 5 each." Maren: "I'll sell you 5 healing herbs for 25 coins (5 each)."
   - It took about five tries and wording like "I'm giving you 3 loaves, you pay me 3 coins" to get the right offer. A real person would just say "OK, 4 for the herbs."
2. **Maren's sentence about my loaf was garbled.** She said "For your 1 loaf of bread I'd give you 1 coin. Will you sell it? For the herbs." I had said 3 loaves, and I was asking about herbs.
3. **Garrick's "I don't swap goods" loop.**
   - Me: "I said a dagger and two horseshoes for 34. You left the dagger out." Garrick: "Right." and then "I don't swap goods, only coins. Horseshoe costs 8 coins each; iron dagger costs 20 coins each. Yesterday, you brought me 3 iron ore..."
   - I never offered a swap. He said it again word for word when I replied "I never offered a swap, coins only... I pay 26 for both." A real smith would say "26? No, 28" or "25 for the dagger, 8 for the shoe."
   - When I haggled the dagger and two horseshoes, he quietly dropped the dagger from his offer (2 horseshoes for 16).
4. **Garrick invented things I never said.** I typed a shell-mangled "//help" and he answered "Nails are for two coins each." with an Accept/Decline button, an offer I never asked for. Later, after I offered 7 for the nails, he said "I don't sell the healing herb." and I had never mentioned herbs to him.
5. **Garrick's job text contradicted the facts.**
   - He said "Bring the three iron ore when you have it" while my bag showed three ore.
   - After I gave the ore he said "You agreed earlier today to bring me three iron ore, and now you have given the three iron ore" and "you've got your 15 coins already". That was before the coins had arrived.
   - The 15 coins did arrive correctly. It is a little odd that he first offered 3 coins each, then a "job" at 5 each for the same ore.
6. **Maren said "I have none of the mug of ale left."** She had listed ale as something the village needs to buy, so this was a muddle about whether she sells it. Later: "I have no ale left. I do not know what you mean by that." when I asked if she'd pay for an ale. She also answered my question about ale with a recap of past trades, as if I hadn't asked anything.
7. **Odd small things.**
   - Accept/Decline buttons appeared under a flat refusal ("I will not sell them for that price.").
   - After a completed sale she re-posted another offer: "2 healing herbs are 10 coins (5 each). Yesterday, you bought 2 healing herbs from me...".
   - "You seem thoughtful this morning." and "You are unhurried today." were tacked onto replies where I was pressing for a price. The elder's filler lines didn't match the moment.
8. **Memory (/mem) mis-recorded me.** It shows "herb job" as my occupation and "the traveller is selling herbs and bread". I said I was a trader who buys and sells.

## 4. Three changes that would help most
1. **Fix who pays whom in deal offers.** When the player says "I'll sell you X" or "I give you X, you pay Y", the villager's counter must keep that direction. Right now it sometimes flips to the villager selling, with a made-up price and quantity. It would help to have the villager's offer always built from the stated item, quantity, direction and last price, and to check it against what the player just said.
2. **Stop the canned or irrelevant lines.** Examples are "I don't swap goods, only coins", "I don't sell the healing herb", and the repeated recaps. A villager answering a haggle should counter with a number ("26? Make it 27.") and stay on the item and price being discussed. The same goes for the stale filler ("You seem thoughtful") and the recap of old trades when the player asked something new.
3. **Make job and offer wording match the real state.** Don't say "bring it when you have it" when the player is carrying it. Don't claim coins were already paid before the hand-over. Don't show Accept/Decline under a refusal. Don't post a fresh offer after a deal is done. Also keep the "what the village needs" list consistent: Maren lists ale, then says she has none left and doesn't understand a question about it.

---

## Transcript (with tags)

Day 1, Garrick
- Me: Morning. I'm Corwin, travelling trader. What do you have for sale?
  - Garrick: Horseshoes for eight coins, daggers for twenty, charcoal for four, and nails for two. **[ok]**
- Me: /inv → bread x3, coin x20, iron_ore x3, healing_herb x2
- Me: //help (the shell turned it into speech)
  - Garrick: Nails are for two coins each. [Accept][Decline] **[slip]**
- Me: /decline
  - Garrick: Are you here to work or just passing through? **[ok]**
- Me: /help (command list)
- Me: I have iron ore, 3 pieces. What will you pay for it?
  - Garrick: I pay for the iron ore at 3 coins each. [Accept][Decline] **[ok]**
- Me: Too low. Six each, 18 for all three.
  - Garrick: I buy the iron ore for 3 coins each, but for the whole lot, I need you to do something useful with your hands. **[slip]**
- Me: Four each, 12 total, and I'll do a small job on top. What work have you got?
  - Garrick: I need three iron ore brought to me for fifteen coins. Will you do it? **[slip]**
- Me: /accept
  - Garrick: Good. Bring the three iron ore when you have it. [Give] **[slip]**
- Me: /inv (still iron_ore x3, coin x20)
- Me: I have them now. Giving you all three, 15 coins as agreed.
  - Garrick: You agreed earlier today to bring me three iron ore, and now you have given the three iron ore. **[slip]**
- Me: /give
  - Garrick: Thanks for the ore, you've got your 15 coins already. (ore gone, +15 coins, coins now 35) **[slip]**
- Me: Good doing business. I've got 3 bread and 2 healing herbs. Interested in the bread? Three coins each.
  - Garrick: No interest in the bread or the healing herb. **[ok]**
- Me: Fine. Then I'll buy 4 nails. Two each is 8, I'll give you 7.
  - Garrick: I don't sell the healing herb. The nails are two coins each, so four are eight coins. **[slip]**
- Me: Eight it is. Four nails.
  - Garrick: I'll sell you 4 bundles of nails for 8 coins (2 each). Will you take them? **[ok]**
- Me: /accept
  - Garrick: I've sold you 4 bundles of nails for 8 coins (2 each), and it's yours now. **[ok]**

Day 1, Maren
- Me: /talk elder, then: Good day. I'm Corwin, a trader. Do you need bread, nails or healing herb? I buy and sell.
  - Maren: Good day to you too. You say you are a trader. **[ok]**
- Me: Yes. What does the village need? What would you buy from me?
  - Maren: The village needs healing herb for 2 coins each; loaf of bread for 1 coin each; mug of ale for 2 coins each and I do not know what else to buy from you. **[ok]**
- Me: Herb for 2 is cheap. I'll sell both herbs for 5 coins.
  - Maren: I'll sell you 1 healing herb for 5 coins. Will you take it?? **[wrong]**
- Me: /decline, then: No, I'm the one selling. You buy my herbs. 2 herbs, 5 coins total.
  - Maren: What brings you to Thornwick? / For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? **[slip]**
- Me: Make it 9 for two herbs and three loaves, bread at 1 each. Wait, 4 for herbs plus 3 for bread. Seven total, agreed?
  - Maren: I'll sell you 3 loaves of bread for 6 coins (2 each). Will you take them? **[wrong]**
- Me: /decline, then: I SELL you the bread. You pay me. Let's do herbs first: 2 herbs for 4 coins.
  - Maren: You seem thoughtful this morning. / For your 1 loaf of bread I'd give you 1 coin. Will you sell it? For the herbs. **[wrong]**
- Me: /decline, then: Maren, just the herbs. Two healing herbs, four coins. Yes or no?
  - Maren: You are unhurried today. / I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? **[wrong]**
- Me: /decline, then /give
  - Maren: You seem to have your mind on other things. / You have nothing for me to take. **[ok]**
- Me: I'm giving you my 2 healing herbs. You pay me 4 coins.
  - Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? **[ok]**
- Me: /accept
  - Maren: You've sold me 2 healing herbs, and here's your 4 coins (2 each). (coins 31) **[ok]**
- Me: Now the bread. Three loaves, 1 coin each as you said. I'll sell for 3 total.
  - Maren: I'll sell you 3 loaves of bread for 6 coins (2 each). Will you take them? **[wrong]**
- Me: /decline, then: I'm giving you 3 loaves of bread. You pay me 3 coins.
  - Maren: You seem to think on your feet. / For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? **[slip]**
- Me: /accept, then: Maren, ale: you sell it at 2 coins? I'll take one.
  - Maren: You've sold me 3 loaves of bread, and here's your 3 coins (1 each). **[ok]**
  - Maren: I have none of the mug of ale left. **[slip]**
- Me: Any paying work for me, Maren?
  - Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you? **[ok]**
- Me: /accept, then: I just sold you two herbs a minute ago. Do you want me to find more? Where do herbs grow?
  - Maren: Thank you, bring me 2 healing herbs. **[ok]**
  - Maren: Earlier today you sold me 2 healing herbs for 4 coins, and you agreed to bring me 2 healing herbs; I do not know where herbs grow. **[ok]**

Day 2, Maren
- Me: /day, then: Morning Maren. Where do we stand on our deals? What do you owe me?
  - Maren: Yesterday you sold me two healing herbs for four coins and three loaves of bread for three coins, and you agreed to bring two healing herbs. You owe me nothing. **[ok]**
- Me: Can you sell me back two herbs at 3 each? Then I bring them for your 20.
  - Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? **[ok]**
- Me: 4 each, 8 total. You're paying me 20 for them anyway.
  - Maren: I will not sell them for that price. [Accept][Decline] **[slip]**
- Me: Fine, 5 each.
  - Maren: I'll sell you 5 healing herbs for 25 coins (5 each). Will you take them? **[wrong]**
- Me: /decline, then: Two herbs, 5 each, ten coins. Just two.
  - Maren: Very well then. / I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? **[ok]**
- Me: /accept (coins 24, herbs 2)
  - Maren: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. **[ok]**
- Me: Here are your 2 herbs for the 20 coins.
  - Maren: Shake on it, then? [Give] **[slip]**
- Me: /give
  - Maren: Thank you for the herbs; I've given you the 20 coins. (coins 44) **[ok]**
- Me: I have 4 nails. Will you buy them? 3 each.
  - Maren: No, I will not buy your nails. **[ok]**
- Me: Understood. I'll go back to Garrick.
  - Maren: Go on then. **[ok]**

Day 2, Garrick
- Me: /talk blacksmith, then: Morning Garrick. Yesterday I sold you three iron ore for 15 coins. Any more work today?
  - Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you now. **[ok]**
- Me: Will you buy my 4 nails back? 2 each, what I paid.
  - Garrick: No. **[ok]**
- Me: Then I'll buy a dagger. Twenty is steep. 15?
  - Garrick: No, it's twenty coins for the dagger. **[ok]**
- Me: 18, and I take two horseshoes at 8 too. 34 for the lot.
  - Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? **[slip]**
- Me: /decline, then: I said a dagger and two horseshoes for 34. You left the dagger out.
  - Garrick: Right. / I don't swap goods, only coins. Horseshoe costs 8 coins each; iron dagger costs 20 coins each. Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 4 bundles of nails from me for 8 coins. **[wrong]**
- Me: I never offered a swap, coins only. Dagger 20 and horseshoe 8 is 28. I pay 26 for both.
  - Garrick: I don't swap goods, only coins. Horseshoe costs 8 coins each; iron dagger costs 20 coins each. **[wrong]**

Day 3, Garrick
- Me: /day, then: Morning Garrick. Got any work, or iron ore you want? I can look for more.
  - Garrick: No work now. Just the forge hot this morn. **[ok]**
- Me: Then one horseshoe, 8 coins.
  - Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? **[ok]**
- Me: /accept
  - Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. (coins 36) **[ok]**

Day 3, Maren
- Me: /talk elder, then: Maren, morning. Would you buy a horseshoe? 12 coins.
  - Maren: Not today. **[ok]**
- Me: What did we agree yesterday, and today does the village need anything I can bring?
  - Maren: Yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins. No, we have not agreed on anything for today. **[ok]**
- Me: Will you pay me for an ale if I find one? 2 coins?
  - Maren: I have no ale left. I do not know what you mean by that. **[slip]**
- Me: You said the village needs ale at 2 coins. I'm asking if you'd pay me 2 for one.
  - Maren: 2 days ago, you sold me 2 healing herbs for 4 coins and you sold me 3 loaves of bread for 3 coins; yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins. **[slip]**
- Me: Right. Another herb job for 20 would suit me. Anything like that?
  - Maren: I do not know. **[ok]**
- Me: Buy 2 herbs from you again at 5, if you still have them.
  - Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? **[ok]**
- Me: /accept, then: Maren, will you pay 20 for two herbs again, like yesterday?
  - Maren: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. **[ok]**
  - Maren: 2 healing herbs are 10 coins (5 each). Yesterday, you bought 2 healing herbs from me... [Accept][Decline] **[slip]**
- Me: /decline, then: I'll sell you the 2 herbs for 4 coins, your original price.
  - Maren: Very well then. **[ok]**
  - Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? **[ok]**
- Me: /decline, /mem, /inv (coin 26, herbs 2, nails 4, horseshoe 1)
  - Maren: Understood. **[ok]**

Final count: ok 32 / slip 16 / wrong 8 (56 villager replies). Score 4.5.
