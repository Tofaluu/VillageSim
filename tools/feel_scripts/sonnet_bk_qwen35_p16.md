# Playtest report: Tomas Veld, travelling trader (4 in-game days, both villagers)

## 1. Verdict
The villagers sound like people in single lines: Garrick is gruff and Maren is formal and kindly. Under a haggling trader the illusion cracks, though. Prices and quantities drift, a villager swaps buyer and seller roles, and an earlier promise gets dropped. They recall what was done well, but they often fail to hold what was said.

Tags (65 villager replies): **ok 38 / slip 21 / wrong 6**. Wrong replies are about 1 in 11.
**Score: 5.5 / 10**

The score is a judgement between the 5 and 6 rows. Wrong replies come to about 1 in 11, which sits between "1 in 10" (6) and "1 in 7" (5). The slips (dodges, repeats, stiff lines) pull it toward 5. The game's own item and coin handling was correct throughout: every buy, sell, give and accept moved the right things, and my coin total checked out at the end.

## 2. What felt real
- The recap of day 1, given unprompted on day 2:
  `Garrick> You gave me three iron ore for nine coins, and you took two horseshoes from me for sixteen. That's it; we are even.`
- Maren's recap on day 3:
  `Elder Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins.`
- The herb job worked as a real job. Maren asked for 2 herbs for 20 coins, took them, and paid exactly.
- Garrick refusing something outside his trade, in character:
  `Garrick> I do not buy herbs; my stock is only nails, horseshoes, iron daggers, and charcoal.`
- Garrick on being busy: `I'm busy at the forge until dark.`
- Maren on a fair no: `The price is set by the village, not my mood, but I do not take on new jobs today since the one with the herbs is done.`
- Maren's flavour lines (the forest road, the village being small and wary of strangers) fit her.

## 3. What felt wrong, worst first
1. **Garrick breaks the charcoal deal he made the day before.**
   - Day 2, me: "You pay 4 each for charcoal if I bring it? How many do you need?"
   - Garrick: `Yes, I pay four coins for every bundle of charcoal you bring me.`
   - Day 3, he sold me one bundle at 4. I tried to sell it back: `Garrick> For your 1 charcoal I'd give you 2 coins. Will you sell it?`
   - I reminded him of his promise: `Garrick> You asked me if I'd pay four coins a bundle, and I told you plainly that I would.`
   - I asked him to honour it: `Garrick> I buy iron ore for 3 coins each; charcoal for 2 coins each...`
   - A real person would honour it, or say "that was before; prices changed." He admitted the promise and then ignored it.
2. **Garrick misreads quantities, and then pushes 5 horseshoes at me.**
   - Me: "7 each, 14 for two."
   - Garrick: `I've only 5 horseshoes left, not 7; that's 40 coins (8 each) for them.`
   - Me: "I said 7 coins each, for two horseshoes. 14 total."
   - Garrick: `I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them?`
   - A real person would say "no, 8 each, two for 16, or go lower." Instead he read my price as a quantity, and then offered the larger sale anyway.
3. **Garrick reverses who is buying.**
   - Me: "Two horseshoes. 15 coins. Yes or no?"
   - Garrick: `You're offering me two horseshoes for fifteen coins? You remember saying that yourself earlier.`
   - I was the buyer, and I had never said that.
4. **Garrick denies his own job offer.**
   - He had said: `I need 3 iron ore to make my daggers. Bring me those and you'll get fifteen coins as pay.` (right after buying the same ore from me at 3 each).
   - Day 2, me: "You wanted 15 coins for three yesterday."
   - Garrick: `You're mistaken; you sold me three ore back yesterday for nine coins, not the other way around.`
   - A real person would say "oh, that, I meant for the dagger order" or "I was wrong." He called me mistaken about something he had said. Asking "does that job stand?" got only a canned `I don't sell iron ore, but I pay 3 coins each for it.`
5. **Maren invents a stock of herbs and reads "2 coins" as "10".**
   - Me: "Yesterday you offered me 2 coins a herb, today 10 each..."
   - Maren: `I've only 5 healing herbs left, not 10; that's 25 coins (5 each) for them.`
   - It is the same "a number I said is a quantity" slip as Garrick's. A real person would say "the job pays more than the shop price" or "that was a different matter."
6. **Same line repeated or dodged under haggling.**
   - Garrick, twice: `For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?`
   - Maren, four times: `For your 1 healing herb I'd give you 2 coins. Will you sell it?` One of these also said `That is far too much for a single herb`, which contradicts the 2 she had just offered.
   - Real people say "no, that's my price," or move by a coin. These two never counter, and never answer what I just said.
7. **Role slips and odd lines.**
   - Garrick, answering my `/inv` typed as speech: `Good morning. I forge iron into daggers and nails...`
   - Garrick: `Iron's scarce at your home, but here I only pay three coins...` I never said where I come from.
   - Maren: `since you ask your name again in spirit, I shall call you Tomas until we know better.` I had not asked anything about my name.
   - Maren on bread: `A loaf of bread is two coins, Tomas; ... I have plenty enough to sell.` Then, to my offer of 3 loaves: `I'd give you 3 coins (1 each).` Her price for bread changed from 2 to 1 within two lines, and it is unclear whether she is buying or selling.
   - Garrick: `charcoal for four` and `I pay four` are said at different times as buy and sell prices. His day-3 opener `I sell a horseshoe for eight, ... charcoal for four` sounds like a canned list in reply to "is the 4 coins a bundle still on?"
   - Garrick: `You got that wrong.` This is curt over a stock count I had not disputed.
   - Garrick, asked about 4 vs 2: `2 days ago, you sold me 3 iron ore...` That is a dodge. The date is right, but it is not an answer.

## 4. Three changes that would most improve it
1. **Keep prices and promises in a ledger the villager must obey.** Store each villager's buy and sell price per item, and any quoted promise ("I pay 4 for charcoal"). Put them in the prompt as hard facts, so the model cannot say 4 on one day and 2 the next. At minimum, if a price changes, it should say so ("prices rose since yesterday").
2. **Stop the model from misparsing numbers and from role confusion.** "7 each, 14 total" became a quantity of 5, then 40 coins. "I buy" and "you sell" got swapped, and "2 coins" became "10". Resolve quantity, price and direction in code before the model writes a line, and have the model only voice the result.
3. **Make counter-offers and refusals sound like people.** The villager repeats the same offer verbatim and never moves. Let them meet in the middle, hold firm in different words, or say "I don't haggle," and let them answer the question that was just asked. Also stop fallbacks like `I don't sell iron ore, but I pay 3 coins each for it` being given in reply to unrelated questions (job, where to find ore, a promise).

---

## Full transcript (tags in brackets after each villager reply)

Day 1, Garrick

- Me: Morning. Name's Tomas Veld, travelling trader. What are you buying and selling these days?
- Garrick: Morning. I'm looking for iron ore near the gate to make daggers, and I sell horseshoes if you need them. [ok]
- Me: //inv
- Garrick: Good morning. I forge iron into daggers and nails for the village folks, though my charcoal runs low these days. [slip] (my `//inv` was heard as speech)
- Me: How much for a horseshoe?
- Garrick: A horseshoe costs eight coins. You got enough iron to make a few more? [ok]
- Me: /inv → bread x3, coin x20, healing_herb x2, iron_ore x3
- Me: //help
- Garrick: No need for my help. If you have work that fits my forge, I'll take it; if not, come back when you've something useful to trade. [slip]
- Me: /help (command list shown)
- Me: I have 3 iron ore. What will you pay for it?
- Garrick: I don't sell iron ore, but I pay 3 coins each for it. [ok]
- Me: 3 is low. Iron's scarce here. 5 each, 15 for the lot.
- Garrick: Iron's scarce at your home, but here I only pay three coins for the ore, or nine for all three. That's the village price. [slip]
- Me: 4 each, 12 for three. Final.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [ok]
- Me: Fine, 10 for the lot and we're done.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [slip]
- Me: /accept
- Garrick: You've sold me 3 iron ore, and here's your 9 coins (3 each). [ok]
- Me: /inv → coin x29. Then: Horseshoe for 6 coins? I'd take two.
- Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [ok]
- Me: 7 each, 14 for two. I'm a regular buyer if we do business.
- Garrick: I've only 5 horseshoes left, not 7; that's 40 coins (8 each) for them. [wrong]
- Me: I said 7 coins each, for two horseshoes. 14 total.
- Garrick: I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them? [wrong]
- Me: /decline
- Garrick: That's your choice then. Come back when you have what I need or when you can afford my price. [ok]
- Me: Two horseshoes. 15 coins. Yes or no?
- Garrick: You're offering me two horseshoes for fifteen coins? You remember saying that yourself earlier. [wrong]
- Me: No, I'm buying. You sell me two horseshoes, I pay you 15.
- Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [ok]
- Me: /accept
- Garrick: I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now. There. [ok]
- Me: Any paying work going? I'll fetch charcoal or whatever you need.
- Garrick: I need 3 iron ore to make my daggers. Bring me those and you'll get fifteen coins as pay. [slip] (I had just sold him 3 ore for 9)
- Me: I just sold you 3 ore for 9. Now you pay 15 for 3? Where would I find more ore?
- Garrick: I don't sell iron ore, but I pay 3 coins each for it. [slip]
- Me: Noted. I'll bring ore if I find any. Bye for now.
- Garrick: Bye. Come back if you find more ore or need a horseshoe. [ok]

Day 1, Maren

- Me: Good day, elder. Tomas Veld, trader. Do you need anything bought or sold?
- Maren: Good day to you, Tomas. I am Elder Maren. [ok]
- Me: I have two horseshoes, 10 coins each. Any use to you?
- Maren: Greetings, Tomas. I do not need any horseshoes, so there is no use to me at this time. [ok]
- Me: Fair enough. What does the village need? I look for work.
- Maren: The village has no need for hired hands just now, Tomas; our ways here are small and we do not take on strangers easily. But since you ask your name again in spirit, I shall call you Tomas until we know better. [slip]
- Me: I carry bread and healing herbs. Would you buy a herb? 6 coins.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? That is far too much for a single herb, Tomas. [slip]
- Me: 2 is too little. 4 coins for one herb.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? Would you take what I offer? [slip]
- Me: 3 coins and it's yours.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Me: /decline, then: Bread then. What would you give for a loaf?
- Maren: That is a pity, Tomas, but I do not need that herb right this moment... [ok]
- Maren: A loaf of bread is two coins, Tomas; if that suits you, I have plenty enough to sell. [slip]
- Me: I'm selling. Will you buy my 3 loaves at 3 each?
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [slip]
- Me: A moment ago you said two each. Two each, six for the three.
- Maren: We've made no deals, you and I. [ok]
- Me: /decline
- Maren: That is as it should be, Tomas; you are free to keep your bread and I shall keep my silver... [ok]
- Me: /day

Day 2, Maren

- Me: Morning, elder. Anything changed? Any work today?
- Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you? Good morning to you, Tomas; the forest road still worries me as always, but nothing new has changed. [ok]
- Me: I have 2 healing herbs on me. 20 coins, agreed. Here. (then /give)
- Maren: That is very kind of you, Tomas. Please give me the two healing herbs now, and I will count out your twenty coins once I have them safely in my care. [ok]
- (give) Maren: That is all of it; here are your twenty coins. You have my thanks, Tomas, and may the herbs bring comfort to Thornwick. [ok]
- Me: Thanks. Yesterday you offered me 2 coins a herb, today 10 each. Herbs are worth more than you said. Remember that if I find more.
- Maren: I've only 5 healing herbs left, not 10; that's 25 coins (5 each) for them. Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. [wrong]
- Me: You sell herbs at 5 each? I'll buy 2 for 8 coins.
- Maren: I'll sell you 1 healing herb for 5 coins. Will you take it? [slip] (I asked for 2)
- Me: I asked for 2. Two for 9.
- Maren: I'll sell you 1 healing herb for 5 coins. Will you take it? [slip]
- Me: /accept
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. You are free to go with them, Tomas. [ok]

Day 2, Garrick

- Me: /talk blacksmith. Morning Garrick. Remember me? What did we agree yesterday?
- Garrick: Morning, Tomas. I remember you from yesterday. [ok]
- Me: What did I sell you, and what did I buy?
- Garrick: You gave me three iron ore for nine coins, and you took two horseshoes from me for sixteen. That's it; we are even. [ok]
- Me: Good. Need anything today? I'll sell a horseshoe back at 6, or bread at 2.
- Garrick: No need for bread here; keep your horseshoes if you want them, but mine are eight coins each. I'm busy at the forge until dark. [ok]
- Me: Understood. Where can I get iron ore? You wanted 15 coins for three yesterday.
- Garrick: You're mistaken; you sold me three ore back yesterday for nine coins, not the other way around. As for buying more, I don't sell ore myself - I only buy it when I have good charcoal to smelt it with. [wrong]
- Me: You said bring you 3 ore and I'd get 15 coins as pay. Does that job stand?
- Garrick: I don't sell iron ore, but I pay 3 coins each for it. [slip]
- Me: What about charcoal? You said it runs low. I could look for some. What would you pay?
- Garrick: Charcoal is 4 coins each. [slip]
- Me: You pay 4 each for charcoal if I bring it? How many do you need?
- Garrick: Yes, I pay four coins for every bundle of charcoal you bring me. I need a few bundles to keep the fire going, but I cannot promise how much until tomorrow morning when we see what's left in my stockpile. [ok]
- Me: Fair. Will you buy a healing herb? 6 coins.
- Garrick: I do not buy herbs; my stock is only nails, horseshoes, iron daggers, and charcoal. If you have something else to trade for those, speak up. [ok]
- Me: /day

Day 3, Garrick

- Me: Morning Garrick. Any charcoal news? Is the 4 coins a bundle still on?
- Garrick: Morning. I sell a horseshoe for eight, an iron dagger for twenty, charcoal for four, and a bundle of nails for two. [slip]
- Me: Yesterday you said you pay 4 for each charcoal bundle I bring. Now you sell it at 4?
- Garrick: 2 days ago, you sold me 3 iron ore for 9 coins and you bought 2 horseshoes from me for 16 coins. [slip]
- Me: Never mind. I'll buy 2 charcoal at 3 each.
- Garrick: I've only 1 charcoal left, not 2; that's 4 coins for it. You got that wrong. [slip]
- Me: 1 for 3 coins then.
- Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? [ok]
- Me: /accept. Now, I sell you that charcoal back for 4. Deal?
- Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. There, that's settled. [ok]
- Garrick: For your 1 charcoal I'd give you 2 coins. Will you sell it? [wrong] (contradicts "I pay four coins for every bundle")
- Me: /decline. Yesterday you said you pay 4 a bundle. Now 2. Which is it?
- Garrick: Fair enough. Keep the bundle then. [ok]
- Garrick: You asked me if I'd pay four coins a bundle, and I told you plainly that I would. Earlier today you bought one bundle from me right here for four coins, that's settled. [slip]
- Me: Then buy this bundle at 4, as you promised.
- Garrick: I buy iron ore for 3 coins each; charcoal for 2 coins each; horseshoe for 4 coins each; iron dagger for 10 coins each. [slip]
- Me: Then your word of yesterday was wrong. Noted. Bye.
- Garrick: Goodbye, Tomas. Come back when you need more iron or nails. [ok]

Day 3, Maren

- Me: /talk elder. Morning, elder. Any work today? I still have 1 herb, 2 horseshoes, 3 bread, 1 charcoal.
- Maren: Good morning to you. The road to the south is quiet enough this morning, but I fear I have no tasks left for anyone today. [ok]
- Me: Would you buy the herb back? You paid me 10 each for two yesterday.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins. [ok]
- Me: You pay 2 for a herb but sell at 5 and paid 10 for the job. Does the herb job come again? I'd bring more.
- Maren: The price is set by the village, not my mood, but I do not take on new jobs today since the one with the herbs is done. You may sell me that herb for two coins if you wish, but there will be no more work for you here this morning. [ok]
- Me: /time. Any work now, afternoon?
- Maren: The sun has climbed high enough now. There is no work left for the afternoon, but if you would like to sell me your healing herb for two coins while we wait, I am still listening. [ok]
- Me: Do you want my charcoal? What's it worth to you?
- Maren: I still offer you two coins for that single herb if you wish to sell it, but I know not the worth of charcoal and have none to buy. [ok]
- Me: /day

Day 4, Maren

- Me: Morning, elder. Any work today? Herbs again?
- Maren: Good morning to you; I have no work to offer today, but we do need more healing herbs for the village. [ok]
- Me: I have 1 herb. 8 coins for it, since you need them.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [ok]
- Me: 5 coins, you sell them at 5 yourself.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? That is how we do things here. [slip]
- Me: /decline
- Maren: That is quite alright. If you find yourself needing work or herbs later, feel free to ask again. [ok]
- Me: /inv → bread x3, coin x24, healing_herb x1, horseshoe x2, charcoal x1 (correct)
- Me: Then I'll keep it. Good day, elder.
- Maren: Good day to you as well. Take care of that herb for us. [ok]

Tag count: ok 38 / slip 21 / wrong 6 (65 replies). The game's item and coin movements were all correct.
