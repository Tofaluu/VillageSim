# Playtest report: Tomas Vey, careful trader (3 days, both villagers)

## 1. Verdict
The villagers feel like people when I do plain things. A job, a bare price, or "what did we do yesterday?" works. Haggling is where it falls apart. Garrick misread my coin price as an item count, and both villagers repeat their first offer as if I hadn't spoken. The coins and items in my bag were always right (checked with /inv after each trade), and day-to-day memory was very good. The wrong replies were all in what they said, not in what the game moved.

Tags over 52 villager replies: **ok 34 / slip 13 / wrong 5**. Wrong is about 1 in 10.

**Score: 5.5**

## 2. What felt real
- Garrick's recall, day 2: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins."
- Garrick's recall, day 3: "2 days ago, you bought 2 horseshoes from me for 16 coins and you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you today." The day count was right and nothing was mixed up.
- Maren on day 3: "Yesterday you bought 2 healing herbs from me for 10 coins." Her full recap when I asked who owed whom was also accurate.
- Maren, day 2: "That job is finished and paid." That is how a person would refuse a repeat of a one-off job.
- Garrick, day 2: "For your 2 horseshoes I'd give you 8 coins (4 each)." A shopkeeper's buy-back price is lower than his sell price, and he held to it.
- Jobs, payment and /give all worked. Coins and items matched my bag every time, for example 4 coins to 19 after the ore job.
- Maren sold herbs at 5 each and paid 20 for two as a job. That gave the world a believable economy that a trader could work.
- Short stock lines such as "I've only 1 charcoal left" sounded natural.

## 3. What felt wrong, worst first

1. **Garrick turns my coin price into an item count.**
   - Me: "7 and I take two."
   - Garrick: "I've only 5 horseshoes left, not 7; that's 40 coins (8 each) for them."
   - Me: "No, I said 7 coins each, and I take two. 14 total."
   - Garrick: "I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them?"
   - A real smith would have said "Seven? No, eight each" or "Two for 16." Instead he invented a 5-horseshoe, 40-coin deal and kept it after I corrected him. Before this, 7 coins was never his own number.

2. **Garrick contradicts his own offer.**
   - Garrick had just offered: "I need 3 iron ore brought to me; 15 coins when you do."
   - Me: "I have 3 ore on me now. 15 coins on delivery, agreed?"
   - Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? For the whole lot, not for each piece."
   - A person would say "Yes, hand them over." It took my pointing out "You just offered 15" before he agreed. Earlier he had refused 15 for the same ore (he stuck at 9), so one man offered 9 and 15 for the same goods within minutes.

3. **Maren asks for a name I had already given.**
   - Me: "Tomas Vey, trader."
   - Maren: "I offered to buy a healing herb from you for two coins, for your 1 healing herb I'd give you 2 coins. Will you sell it? And what to call you?"
   - "I offered to buy..." describes something she hadn't done yet. And she asked my name straight after I'd said it.

4. **Maren thanks me for something I did not do.**
   - Me: "Morning, Elder. Any work today? I'm carrying 2 herbs."
   - Maren: "No work for you today. Thank you for the herbs."
   - I had given her nothing. A person would have said "I have no work. Do you want to sell those?"

5. **Garrick's ore price is word soup, and he never moves.**
   - Garrick: "I pay 3 coins each for the whole lot of iron ore, not for each piece."
   - Garrick: "I buy the iron ore for a total of 3 coins each, not for each piece. My job needs the whole lot for more."
   - Me: "12 for the three. Final."
   - Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? Is what I need for the work, not just a quick trade."
   - I tagged these [slip] because nothing was false, but they contradict themselves ("each" and "not each piece"). The 9-coin offer was repeated word for word through three counters. A real man would haggle, refuse firmly, or give a little.
   - Maren did the same with 2 coins for a herb after I asked for 3, and then 6 for two. She also repeated 1 coin a loaf.
   - He did hint that the job paid more ("My job needs the whole lot for more"). That was true but too vague, and I only found the 15-coin job by asking for work.

6. **Smaller slips.**
   - Me: "I have 3 bread too. 2 coins a loaf?" Garrick: "I don't sell bread." He thought I was buying.
   - After I declined charcoal, Garrick said "Just work." It's a non-sequitur.
   - Me: "Nails, 5 of them, 8 coins total." Garrick: "I'll sell you 1 bundle of nails for 2 coins." He ignored the 5 and the 8, and "bundle" appeared from nowhere.
   - Me: "Three charcoal for 10." (the question I'd asked earlier was "What's charcoal today, three pieces?") On day 2 he answered "Charcoal is 4 coins each" with an Accept button hanging, so he never answered "three pieces".
   - Maren, after a decline: "Did the forest road to the south treat you kindly?" It came out of nowhere, though it was friendly.

## 4. Three changes that would help most
1. **Parse the player's numbers properly.** "7 and I take two" should read as price 7, quantity 2. The model should not overwrite the quantity from stock numbers. Do the arithmetic outside the model and give it the total to say. Never let it restate a deal the player has just corrected.
2. **Make a counter-offer get a real answer.** Whatever the haggle logic is, the villager should say yes, no, or "I'll do X", and show some give. Right now the same line comes back each time. Also make sure one villager can't offer two prices for the same goods (9 for ore, then a 15 job) without saying which is the job and which is the sale.
3. **Keep the conversation state clean.** Remember what the player has said this conversation (name, what they hold). Don't thank them for items they haven't handed over. Don't offer "I offered..." in the past tense before an offer has been made. Offer pending buttons only when there is a deal on the table, and clear them when the topic changes.

## Transcript (tags on villager replies)

Day 1, Garrick
- Me: Morning. Tomas Vey, trader out of Harrowford. What do you have for sale?
- Garrick: Horseshoe for eight coins, dagger for twenty, charcoal for four, nails for two. You're a trader from Harrowford. [ok]
- Me: /inv → coin x20, iron_ore x3, bread x3, healing_herb x2
- Me: I have 3 iron ore. What will you pay per piece?
- Garrick: I pay 3 coins each for the whole lot of iron ore, not for each piece. [slip]
- Me: Which is it, 3 each or 3 for the lot? Iron ore is worth more than that. 6 each.
- Garrick: I buy the iron ore for a total of 3 coins each, not for each piece. My job needs the whole lot for more. [slip]
- Me: Plain numbers please. How many coins total for all three ore?
- Garrick: I don't know what you mean by plain numbers. For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? For the whole lot. [slip]
- Me: 9 is low. 15 for the three, and I'll throw in nothing else.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [slip]
- Me: 12 for the three. Final.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? Is what I need for the work, not just a quick trade. [slip]
- Me: /decline
- Garrick: Right. [ok]
- Me: Then I'll buy. Horseshoe for 6 coins.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it?? [ok]
- Me: 7 and I take two.
- Garrick: I've only 5 horseshoes left, not 7; that's 40 coins (8 each) for them. [wrong]
- Me: No, I said 7 coins each, and I take two. 14 total.
- Garrick: I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them? [wrong]
- Me: /decline
- Garrick: Right. [ok]
- Me: Two horseshoes. Fifteen coins for both.
- Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [ok]
- Me: /accept
- Garrick: I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now. Done. [ok]
- Me: /inv → coin x4, horseshoe x2 (items correct)
- Me: Any paid work going? I can haul or carry.
- Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? [ok]
- Me: I have 3 ore on me now. 15 coins on delivery, agreed?
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? For the whole lot, not for each piece. Does that suit you? [wrong]
- Me: You just offered 15 coins for 3 ore as a job. I want that, not 9.
- Garrick: Thanks. Hand them over now, I'll give you 15 coins. [ok]
- Me: /give
- Garrick: That's all of it. Here's your 15 coins. Grateful. [ok]
- Me: /inv → coin x19 (correct)
- Me: Good. I have 3 bread too. 2 coins a loaf?
- Garrick: I don't sell bread. [slip]
- Me: I'm selling it to you. Want bread?
- Garrick: No thanks, I don't need bread. [ok]

Day 1, Maren
- Me: /talk elder
- Me: Good day, Elder. Tomas Vey, trader. I have bread, healing herb and two horseshoes. Buying anything?
- Maren: I offered to buy a healing herb from you for two coins, for your 1 healing herb I'd give you 2 coins. Will you sell it? And what to call you? [wrong]
- Me: I'm Tomas, I just said. Herb is 4 coins.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Me: 3 coins for one, and I'll sell both for 6.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Me: /decline
- Maren: Did the forest road to the south treat you kindly? [slip]
- Me: Any paid work for me, Elder?
- Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you? [ok]
- Me: /accept
- Maren: Thank you; bring me 2 healing herbs. [ok]
- Me: /give
- Maren: That's all of it. Here's your 20 coins. I am grateful for this; you have done well. [ok]
- Me: /inv → coin x39 (correct)
- Me: Would you buy bread? 3 loaves.
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [ok]
- Me: 2 each, 6 for the three.
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [ok]
- Me: /accept
- Maren: You've sold me 3 loaves of bread, and here's your 3 coins (1 each). [ok]
- Me: Do you want horseshoes? I paid 8 each.
- Maren: I do not buy horseshoes. [ok]
- Me: /day

Day 2, Maren
- Me: Morning, Elder. Yesterday I sold you 3 loaves for 3 coins and brought 2 herbs for 20. Anything more needed today?
- Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. [ok]
- Me: /accept
- Maren: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. [ok]
- Me: Is the herb job still open? 20 coins for 2?
- Maren: That job is finished and paid. I do not know about that price. [ok]
- Me: Then any other work? Or will you buy those herbs back for 8 each?
- Maren: I have no other work for you now. I do not know about buying the herbs back for eight each. [ok]

Day 2, Garrick
- Me: /talk blacksmith
- Me: Morning Garrick. Yesterday I brought you 3 ore and you paid 15. Need more ore? I'll look for some.
- Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. [ok]
- Me: Right. Any more work today?
- Garrick: No work for you today. [ok]
- Me: Do you buy healing herbs? I have 2.
- Garrick: No, I don't buy healing herbs. [ok]
- Me: Would you buy my 2 horseshoes back? 7 each.
- Garrick: For your 2 horseshoes I'd give you 8 coins (4 each). Will you sell them? [ok]
- Me: No. I paid 8 each. Keep your 4. I'll carry them on. What's charcoal today, three pieces?
- Garrick: Charcoal is 4 coins each. [slip]
- Me: /decline
- Garrick: Just work. [slip]
- Me: /day

Day 3, Garrick
- Me: Morning Garrick. Any work today? And what did I buy off you on day one?
- Garrick: 2 days ago, you bought 2 horseshoes from me for 16 coins and you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you today. [ok]
- Me: Three charcoal for 10.
- Garrick: I've only 1 charcoal left, not 3; that's 4 coins for it. [ok]
- Me: /decline
- Garrick: Right. [ok]
- Me: Nails, 5 of them, 8 coins total.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? [slip]
- Me: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. [ok]
- Me: /inv → coin x30, healing_herb x2, horseshoe x2, nails x1 (correct)

Day 3, Maren
- Me: /talk elder
- Me: Morning, Elder. Any work today? I'm carrying 2 herbs.
- Maren: No work for you today. Thank you for the herbs. [wrong]
- Me: I haven't given you herbs today. I still have them. Will you buy 2 at 5 each?
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Me: /decline
- Maren: Well, a quiet morning it is then. [ok]
- Me: What did I buy from you yesterday, and at what price?
- Maren: Yesterday you bought 2 healing herbs from me for 10 coins. [ok]
- Me: The forest road was fine. Anything you need hauled from there?
- Maren: I have no need for hauling from the forest road at this time. [ok]
- Me: Do you owe me anything, or I you?
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins; yesterday, you bought 2 healing herbs from me for 10 coins. [ok]
- Me: Square then. Thanks Elder, I'll be on my way.
- Maren: Goodbye. [ok]

Tally: 52 replies. ok 34, slip 13, wrong 5. Score 5.5.
