# Playtest Report — Thornwick Village Prototype

**Player Persona:** Bram, a careful traveling trader from Oakhaven.  
**Session Length:** 55 spoken lines (plus button/movement/time commands) across 4 in-game days, speaking with both Garrick (blacksmith) and Elder Maren.

---

## 1. Verdict

Talking with the villagers occasionally felt grounded—especially when they recalled exact past transactions from days earlier or stayed in character during small talk—but it did not consistently feel like talking with real people. Both villagers repeatedly contradicted their own inventory and roles, dodged negotiation or credit entirely, and twice the trade mechanics broke on agreed deals (selling the wrong item on `/accept` and taking promised goods as a free gift on `/give`).

- **Tag Counts:** `42 [ok]` / `20 [slip]` / `13 [wrong]` (75 villager replies total; ~1 `[wrong]` every 5.8 replies)
- **Score:** **4.3** (between 4 and 5 on the scale: roughly 1 false reply in 6, and deals/items went wrong more than once)

---

## 2. What Felt Real

- **Exact memory of past trades across days:**
  - `Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins, you bought 1 loaf of bread from me for 2 coins and you bought 2 healing herbs from me for 10 coins. I could pay you 1 coin for your 1 loaf of bread. Would that do?`
  - `Garrick> No work for you today, and yesterday you bought 2 bundles of nails from me for 4 coins.`
- **Dry, in-character banter and village flavor:**
  - `Garrick> You take it to Maren, then. I wouldn't trust her with the iron.`
  - `Elder Maren> Oh, no work for you today, I'm afraid, and I can't do much about Garrick's counting. I hope you have a good day nonetheless.`
  - `Elder Maren> Fair enough, then. If you're heading that way, take care of yourself and the road over there - it worries me, the old bridge.`
- **Remembering where the player is from:**
  - `Elder Maren> Be mindful on your way, and do take care of yourself. I wish you safe travels back towards Oakhaven.`

---

## 3. What Felt Wrong (Worst First)

1. **Promised 4 coins for charcoal, then took it as a free gift and denied owing anything**
   - **My line:** `Hold on—how many coins are you paying me for that charcoal? I don't hand over goods without a price.`
   - **Reply:** `Garrick> It's four coins, just like I sell it, and you can hand it over when you've settled on that.`
   - **My line:** `/give`
   - **Reply:** `Garrick> Thanks, I appreciate the gift. How's the work treating you today?` `(you gave charcoal)`
   - **My line:** `Gift? You just told me it's four coins, and you didn't pay me a single coin! You owe me four coins for that charcoal.`
   - **Reply:** `Garrick> You bought one charcoal from me for four coins yesterday, and earlier today you gave me another one as a gift, so nothing's owed.`
   - **What a real person would have done:** Paid the 4 coins they just agreed to, or—if they couldn't buy charcoal—said up front "I can't pay for it" instead of naming a price and then treating it as a gift.

2. **Sold the wrong item when the player explicitly chose one of two offers**
   - **My line:** `I'll take the two healing herbs for ten coins, leave the bread. Deal?`
   - **Reply:** `Elder Maren> I can sell you healing herbs for 5 coins each, or a loaf of bread for 2 coins.`
   - **My line:** `/accept`
   - **Reply:** `Elder Maren> There we are: 1 loaf of bread for 2 coins. It's yours now, dear. Are you heading off now?` `(you gave coins; you got loaf of bread)`
   - **What a real person would have done:** Handed over the 2 healing herbs for 10 coins, since the buyer explicitly said "leave the bread."

3. **Contradicting own stock in the same reply ("none left" while offering to sell)**
   - **My line:** `Back for the afternoon, Garrick. Need anything for the forge—charcoal, nails, bread? Or any afternoon work?`
   - **Reply:** `Garrick> No charcoal left, and no work for you this afternoon. I've got none left of bundle of nails for 2 coins each a bundle, if you still need it. You can have 1 bundle of nails for 2 coins. Deal?`
   - **What a real person would have done:** Either said "I'm out of nails too" and not offered any, or offered the nails they actually had in stock.

4. **Misunderstanding buy vs. sell and garbling stock**
   - **My line:** `You just said you've got no charcoal left. I've got a bag of charcoal right here—buy it off me for five coins, or six?`
   - **Reply:** `Garrick> I don't have charcoal to sell, only none left left. How about you'd take some nails instead?`
   - **What a real person would have done:** Recognized that I was offering to *sell* charcoal to him, not asking to buy from him.

5. **Stating the wrong item for a job and mashing a sale into it**
   - **My line:** `Midday already. Any midday work going, or need bread for the table?`
   - **Reply:** `Elder Maren> I've got a small job for you: bring me loaf of bread for 20 coins, and my loaf of bread is 2 coins each. Will you take the work? 1 loaf of bread would be 2 coins from me. Would you like it?`
   - **What a real person would have done:** Asked clearly for the 2 healing herbs (which the job actually wanted) without mixing in an unrelated bread sale.

6. **Denying they buy or sell anything when they actually do**
   - **My line:** `Here to make a living, same as anywhere. What are you buying, what are you selling, and got any paid work?`
   - **Reply:** `Elder Maren> I'm not buying anything at the moment, and I don't sell or have any paid work to offer. How did your journey here go, by the way?`
   - *(And Garrick similarly said `I forge, I don't sell` right before listing items he sells, then `I forge horseshoes, iron daggers, charcoal, and nails - I sell those, not make them`.)*
   - **What a real person would have done:** Given an accurate list of what they actually buy and sell.

7. **Quoting the wrong price for an item**
   - **My line:** `Midday now. Any midday work, or want to buy bread, herbs, nails, or charcoal?`
   - **Reply:** `Elder Maren> I've got no work for you today, dear. As for goods, a loaf of bread is 5 coins each, and a healing herb is 5 coins each. 1 healing herb would be 5 coins from me. Would you like it?`
   - **What a real person would have done:** Quoted the actual price of bread (2 coins), instead of mixing it up with the herb price (5 coins).

---

## 4. Three Changes That Would Most Improve It

1. **Bind buttons (`/accept`, `/give`) strictly to a single explicit, unambiguous trade state:** Never put up `[Give]` for a priced sale if `/give` executes a 0-coin gift, and never attach `[Accept]` to a different item than the one the player just named. If a villager offers two items, let the player confirm which one before activating `[Accept]`.
2. **Ground villager replies in a single source of truth for inventory, prices, and roles:** Inject each villager's exact current stock, buy/sell list, and prices into their prompt in a structured way—and forbid them from claiming "I don't sell" or "none left" for items they actually carry or trade.
3. **Support simple negotiation, buy-from-player offers, and credit/promises:** Right now, haggling or offering to sell an item outside a preset job causes villagers to either repeat fixed prices verbatim, dodge the question, or misread who is buying and who is selling. Allowing even small price flexibility or a clear "my price is firm" response—plus a proper "buy from player" offer button—would make trading feel like dealing with real people.

---

## Full Transcript

### Day 1 — Morning (Garrick)
- **Bram:** Morning. Name's Bram, trader out of Oakhaven. Got three iron ore to sell if you're buying, or work that pays.
- **Garrick>** Selling? Will you do it? Your 3 iron ore? 9 coins (3 each) from me. Selling? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Three a piece is too thin. Good Oakhaven ore—make it twelve coins for the three, or four each.
- **Garrick>** For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Not at nine. Tell you what, eleven coins for the lot, or I'll hold onto them.
- **Garrick>** I'll pay you 9 coins (3 each) for your 3 iron ore. Deal? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Are you looking for work at the forge? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Depends on what you need done and what it pays. What's the job?
- **Garrick>** Bring me 3 iron ore and I'll pay 15 coins for the lot - will you do it? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Garrick>** Good. Bring me those 3 iron ore when you're done with your morning. `[ok]`
  *(Buttons: [Give])*
- **Bram:** `/give`
- **Garrick>** Thanks, Bram. That's 15 coins for the job. Anything else you know of around here? `[ok]`
  *(you gave iron ore; you got coins)*
- **Bram:** Paid in full, fair enough. You got anything forged to sell me, or know what the elder's looking to buy?
- **Garrick>** I forge, I don't sell, and I don't know what the elder's after, sorry. Is there anything you need me to make for you today? `[wrong]`
- **Bram:** What can you make, and what do you charge? Also, I've got bread and healing herbs if you're buying.
- **Garrick>** I forge horseshoes, iron daggers, charcoal, and nails - I sell those, not make them, and I'm short on ore and good charcoal. I don't buy bread or healing herbs, and I've no idea what the elder is looking to buy. `[wrong]`
- **Bram:** You just got three ore off me, and a minute ago you said you forge, not sell. Which is it? What's a dagger or a bag of nails run?
- **Garrick>** I sell the finished goods, like a bundle of nails for 2 coins each, or a bundle of nails for 2 coins each. You want something? 2 coins buys you 1 bundle of nails. Yes or no? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Make it two bundles of nails for three coins, and throw in what a dagger costs.
- **Garrick>** I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them? I'll sell you 1 iron dagger for 20 coins. `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Garrick>** There. 2 bundles of nails for 4 coins (2 each), yours now. How are you finding Thornwick so far? `[ok]`
  *(you gave coins; you got bundle of nails)*
- **Bram:** Quiet place, good for business if the coin flows. If I find more iron ore or charcoal, what'll you pay me tomorrow? Same five a piece for ore?
- **Garrick>** Anything else I can help you with at the forge? `[slip]`
- **Bram:** Just a straight answer—five coins for ore tomorrow if I bring some?
- **Garrick>** Anything else you're after from me today? `[slip]`

### Day 1 — Morning (Elder Maren)
- *(you walk over to Elder Maren)*
- **Bram:** Day to you, Elder. Name's Bram, trader out of Oakhaven. I've got bread, healing herbs, and fresh nails from Garrick. Looking to buy, sell, or hire?
- **Elder Maren>** A fine set of goods, Bram - you've certainly got your hands full this morning. What brings you to Thornwick? `[ok]`
- **Bram:** Here to make a living, same as anywhere. What are you buying, what are you selling, and got any paid work?
- **Elder Maren>** I'm not buying anything at the moment, and I don't sell or have any paid work to offer. How did your journey here go, by the way? `[wrong]`
- **Bram:** Long road, muddy past the creek. You sure you don't need healing herbs or nails? Or a message run to Garrick?
- **Elder Maren>** For your 1 healing herb I'd give you 2 coins. Will you sell it? As for a message to Garrick, I'm afraid I don't know his current whereabouts. `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Two coins is mighty low for a fresh healing herb. Four each, or seven for the pair.
- **Elder Maren>** I could pay you 2 coins for your 1 healing herb. Would that do? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Elder Maren>** Very well, then. Have a good rest of your day, Bram. I hope you settle in alright, Bram - what do you think of the village so far? `[slip]`
- **Bram:** Small, quiet, folks keep their coin tight. You selling anything yourself—food, herbs, anything? Or will you need nails or herbs tomorrow?
- **Elder Maren>** No, I don't sell anything myself, and I've no need of nails or herbs tomorrow. I'm not buying them, either. `[wrong]`

### Day 1 — Midday (Elder Maren)
- *(it is now midday)*
- **Bram:** Midday already. Any midday work going, or need bread for the table?
- **Elder Maren>** I've got a small job for you: bring me loaf of bread for 20 coins, and my loaf of bread is 2 coins each. Will you take the work? 1 loaf of bread would be 2 coins from me. Would you like it? `[wrong]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Hold on—are you paying me twenty coins for a loaf of bread, or selling me a loaf for two? Make that clear before I agree.
- **Elder Maren>** The job asks for 2 healing herbs and pays 20 coins for the lot, which is more than my usual price for buying outright. Will you do it? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Elder Maren>** Thank you, Bram. When you have them, please bring me the 2 healing herbs, and I'll pay you 20 coins. `[ok]`
  *(Buttons: [Give])*
- **Bram:** `/give`
- **Elder Maren>** That's all of it. Here's your 20 coins. Thank you kindly, Bram. How are you finding our quiet little spot so far? `[ok]`
  *(you gave healing herb; you got coins)*
- **Bram:** Paid fair, Elder. Earlier you said you sell bread at two coins a loaf—want to buy any of mine, or sell me one? And if I bring more herbs tomorrow, will you pay twenty for two again?
- **Elder Maren>** Earlier today, 2 healing herbs would be 10 coins (5 each) from me. Would you like them? 1 loaf of bread would be 2 coins from me. Would you like it? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** I'll take the two healing herbs for ten coins, leave the bread. Deal?
- **Elder Maren>** I can sell you healing herbs for 5 coins each, or a loaf of bread for 2 coins. `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Elder Maren>** There we are: 1 loaf of bread for 2 coins. It's yours now, dear. Are you heading off now? `[wrong]`
  *(you gave coins; you got loaf of bread)*
- **Bram:** Hold on, I asked for two healing herbs for ten coins, not bread. Keep the bread or let me buy two healing herbs for ten coins.
- **Elder Maren>** I don't swap goods, Bram, only sell or buy with coins, so I'll keep the bread. If you're looking to buy, I sell loaf of bread costs 2 coins each; healing herb costs 5 coins each - a loaf of bread for two coins, and a healing herb for five coins each. `[wrong]`
- **Bram:** Alright, forget the bread. Sell me two healing herbs for ten coins.
- **Elder Maren>** Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Elder Maren>** You've bought 2 healing herbs from me for 10 coins (5 each). Use it well. `[ok]`
  *(you gave coins; you got healing herb)*

### Day 1 — Midday (Garrick)
- *(you walk over to Garrick)*
- **Bram:** Back again, Garrick. Midday now—you hungry for bread, or got any afternoon work for me? Otherwise I'll turn in till morning.
- **Garrick>** No work for you this afternoon, I'm afraid. Heading to my loft to rest now. `[ok]`

### Day 2 — Morning (Garrick)
- *(next day: day 2)*
- **Bram:** Morning, Garrick. Bram here again. Yesterday you took three ore off me for fifteen coins and sold me two bundles of nails for four. Need anything today, or got paid work?
- **Garrick>** No work for you today, and yesterday you bought 2 bundles of nails from me for 4 coins. `[ok]`
- **Bram:** Fair enough. What are you selling today—charcoal, horseshoes? And are you buying bread or healing herbs?
- **Garrick>** I'm selling horseshoes, iron daggers, charcoal, and nails - I'm not buying bread or healing herbs, either. `[ok]`
- **Bram:** What's a horseshoe and a bag of charcoal run? Give me a fair trader's price if I buy both.
- **Garrick>** A horseshoe is a piece of iron for a horse, and a bag of charcoal is just that - charcoal. I've got charcoal and it'll cost you 4 coins each if you buy both. 1 charcoal, 4 coins. Want it? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** I know what they are, Garrick—I asked the price. Three coins for the charcoal, and how much for a horseshoe?
- **Garrick>** You can have 1 charcoal for 4 coins. Deal? Horseshoe is 8 coins each. `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/accept`
- **Garrick>** I've sold you 1 charcoal for 4 coins, and it's yours now. Are you finding the village alright today? `[ok]`
  *(you gave coins; you got charcoal)*
- **Bram:** Doing fine. Tell you what—I've got two healing herbs and four loaves of bread. If you need any later, or if you want me to run a message to Elder Maren for a coin, say the word.
- **Garrick>** I'm just working the forge today, no need for a message to Maren. Keep those herbs and loaves, I'm not in need of them. `[ok]`

### Day 2 — Morning (Elder Maren)
- *(you walk over to Elder Maren)*
- **Bram:** Morning, Elder. Bram again. Yesterday I did your two-herb job for twenty coins, then bought two herbs back for ten—plus that loaf of bread I didn't mean to buy for two. Any work today, or anything you're buying?
- **Elder Maren>** No work for you today, I'm afraid. Are you needing anything at all, or just passing through this morning? `[ok]`
- **Bram:** I've got charcoal and nails from Garrick, plus four loaves of bread and two healing herbs. Any of that useful to you, or anything you're buying?
- **Elder Maren>** No, I'm not buying anything this morning, though those healing herbs would be handy if I needed them. Are you off to meet someone, or just passing through today? `[slip]`
- **Bram:** Staying in Thornwick a few days—still trading out of Oakhaven. You selling anything besides bread and herbs, or will you need herbs later today?
- **Elder Maren>** I've got nothing else to sell, only healing herb and 5 coins each for the herbs. Are you staying in Thornwick for a few days? I can let you have 1 healing herb for 5 coins, dear. Shall we? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** Five is steep when I've already got two. Three coins for one herb, or seven for two?
- **Elder Maren>** 2 healing herbs would be 10 coins (5 each) from me. Would you like them? 1 healing herb would be 5 coins from me. Would you like it? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Elder Maren>** Very well, then. Perhaps you'll need something else day or two, or are you heading off somewhere after all? `[slip]`

### Day 2 — Midday (Elder Maren)
- *(it is now midday)*
- **Bram:** Midday now. Any midday work going, or want to buy bread, herbs, nails, or charcoal?
- **Elder Maren>** I've got no work for you today, dear. As for goods, a loaf of bread is 5 coins each, and a healing herb is 5 coins each. 1 healing herb would be 5 coins from me. Would you like it? `[wrong]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Elder Maren>** Very well then, no deal today. Do you have any plans for the rest of your stay in Thornwick? `[ok]`
- **Bram:** Wait—yesterday you sold me bread at two coins a loaf, and now you say five. Are you buying bread at five, or selling?
- **Elder Maren>** I'm selling it for two coins a loaf, just as I did yesterday. Are you buying any? `[ok]`

### Day 2 — Midday (Garrick)
- *(you walk over to Garrick)*
- **Bram:** Back for the afternoon, Garrick. Need anything for the forge—charcoal, nails, bread? Or any afternoon work?
- **Garrick>** No charcoal left, and no work for you this afternoon. I've got none left of bundle of nails for 2 coins each a bundle, if you still need it. You can have 1 bundle of nails for 2 coins. Deal? `[wrong]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Fine then, I'll keep my bundle of nails. What else did you need for the forge? `[slip]`
- **Bram:** You just said you've got no charcoal left. I've got a bag of charcoal right here—buy it off me for five coins, or six?
- **Garrick>** I don't have charcoal to sell, only none left left. How about you'd take some nails instead? `[wrong]`

### Day 3 — Morning (Garrick)
- *(next day: day 3)*
- **Bram:** Morning, Garrick. Day three in Thornwick. Bought nails off you day one, charcoal yesterday for four coins. Got any paying work today, or buying charcoal back?
- **Garrick>** No paying work for you today, I'm afraid. Just selling horseshoes, iron daggers, and bundles of nails. `[ok]`
- **Bram:** Been a steady customer—fifteen coins of ore I brought you day one, plus nails and charcoal. Cut me a break on a horseshoe, say six coins?
- **Garrick>** 8 coins buys you 1 horseshoe. Yes or no? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Fine, then. We'll stick to the ore and charcoal for now. Good work, the honest sort, do you know anyone who can prove it? `[slip]`
- **Bram:** Elder Maren knows I'm honest—I delivered her healing herbs day one and got paid twenty coins. Did she mention me when you two talked?
- **Garrick>** Maren hasn't told me anything about you. `[ok]`
- **Bram:** Tell you what—sell me that horseshoe for four coins now and I'll owe you the other four tomorrow. Fair?
- **Garrick>** You can have 1 horseshoe for 8 coins. Deal? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Nothing changes hands then. Are you heading back to the ore, or just passing through? `[slip]`

### Day 3 — Morning (Elder Maren)
- *(you walk over to Elder Maren)*
- **Bram:** Morning, Elder Maren. Bram from Oakhaven here—day three. Any paying work going today, or anything you're looking to buy?
- **Elder Maren>** No paying work today, I'm afraid. Are you looking to buy anything from the village, or are you staying for the day? `[ok]`
- **Bram:** Staying the day. Still got that loaf of bread you sold me by mistake on day one for two coins—will you buy it back, or buy charcoal or nails?
- **Elder Maren>** 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins, you bought 1 loaf of bread from me for 2 coins and you bought 2 healing herbs from me for 10 coins. I could pay you 1 coin for your 1 loaf of bread. Would that do? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** You sold me that loaf for two coins. Give me two coins back for it, or three coins for two loaves.
- **Elder Maren>** 2 days ago, you bought 1 loaf of bread from me for 2 coins. I'd give you 2 coins (1 each) for your 2 loaves of bread, if you'll part with them. `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Elder Maren>** Very well, no need to keep your coins then. Are you headed to the forest road today, or just taking a rest at the well? `[slip]`

### Day 3 — Midday (Elder Maren)
- *(it is now midday)*
- **Bram:** Midday now, Elder. Any midday work, or need healing herbs? Also, did Garrick mention anything when you two met?
- **Elder Maren>** Garrick hasn't told me anything about you. For your 1 healing herb I'd give you 2 coins. Will you sell it? `[ok]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Elder Maren>** Fair enough, then. If you're heading that way, take care of yourself and the road over there - it worries me, the old bridge. `[ok]`
- **Bram:** Old bridge? Needs nails or timber? I've got two bundles of nails right here if the village needs them.
- **Elder Maren>** It needs both nails and timber, and I don't buy nails, thank you. How is your trade going since you arrived in Thornwick? `[ok]`
- **Bram:** Slow, Elder—folks here buy low and sell high. I'll go see Garrick before evening.
- **Elder Maren>** I hope you find what you need at the forge, and do take care on the road from there. `[ok]`

### Day 3 — Midday (Garrick)
- *(you walk over to Garrick)*
- **Bram:** Afternoon, Garrick. Elder Maren says the old bridge needs nails and timber. You got any work on that, or buying nails or charcoal?
- **Garrick>** I've got no work for the bridge on me, and I'm short on charcoal right now, too. Need anything else? `[ok]`
- **Bram:** I'm offering to sell YOU my charcoal. I have one bag of charcoal in my pack. Will you buy it off me, and for how many coins?
- **Garrick>** Gladly take it, thank you. How are you finding Thornwick today? `[slip]`
  *(Buttons: [Give])*
- **Bram:** Hold on—how many coins are you paying me for that charcoal? I don't hand over goods without a price.
- **Garrick>** It's four coins, just like I sell it, and you can hand it over when you've settled on that. `[ok]`
  *(Buttons: [Give])*
- **Bram:** `/give`
- **Garrick>** Thanks, I appreciate the gift. How's the work treating you today? `[wrong]`
  *(you gave charcoal)*
- **Bram:** Gift? You just told me it's four coins, and you didn't pay me a single coin! You owe me four coins for that charcoal.
- **Garrick>** You bought one charcoal from me for four coins yesterday, and earlier today you gave me another one as a gift, so nothing's owed. `[wrong]`
- **Bram:** I'm no charity, Garrick. You said four coins before I handed it over. Mark it down—you owe me four coins.
- **Garrick>** 1 charcoal, 4 coins. Want it? `[slip]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Suit yourself, then. Are you passing through or staying? `[ok]`

### Day 4 — Morning (Garrick)
- *(next day: day 4)*
- **Bram:** Morning, Garrick. Bram here—day four. You still owe me four coins for that bag of charcoal you took off me yesterday afternoon. Ready to settle up?
- **Garrick>** 4 coins buys you 1 charcoal. Yes or no? `[wrong]`
  *(Buttons: [Accept] [Decline])*
- **Bram:** `/decline`
- **Garrick>** Fair enough, keep your coins. How is the rest of your day going? `[ok]`
- **Bram:** I'm not buying back my own charcoal—you took it for four coins and called it a gift. I'm taking it up with the Elder.
- **Garrick>** You take it to Maren, then. I wouldn't trust her with the iron. `[ok]`

### Day 4 — Morning (Elder Maren)
- *(you walk over to Elder Maren)*
- **Bram:** Morning, Elder. Garrick agreed to four coins for a bag of charcoal yesterday, took it off me, then paid nothing and called it a gift. Can you sort him out, and got any work today?
- **Elder Maren>** Oh, no work for you today, I'm afraid, and I can't do much about Garrick's counting. I hope you have a good day nonetheless. `[ok]`
- **Bram:** Figures. Last chance before I pack up—buying bread, herbs, or nails today, or selling anything I can turn a profit on?
- **Elder Maren>** I do not trade in nails, though I do not need them myself. If you're looking to buy bread or herbs, I have some, but I can't help with nails. `[slip]`
- **Bram:** Alright then, Elder. Coin's tight in Thornwick, and I'm still four coins short from Garrick, but I'll be on my way back toward Oakhaven. Safe keeping.
- **Elder Maren>** Be mindful on your way, and do take care of yourself. I wish you safe travels back towards Oakhaven. `[ok]`


(model: village-one; player: gemini)
