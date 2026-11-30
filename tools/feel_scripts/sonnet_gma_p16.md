# Playtest report: Tobin Vane, careful trader (3 days, both villagers)

## 1. Verdict

Garrick and Maren have clear voices. Garrick is gruff, and Maren is gentle and polite. They keep their prices, remember earlier deals, and the game moved coins and items correctly every time. The weak spot is the buy/sell direction. Both villagers often turned my "I'm selling" into "I'm selling to you", and they dropped quantities I had named. Garrick also contradicted himself about his stock and told me I was "mistaken" when I was right.

Tags over 60 villager replies: **ok 37 / slip 13 / wrong 10**. About 1 in 6 replies was false.

**Score: 4.5 / 10**

## 2. What felt real

- Garrick's opening: "I'm Garrick. I sell horseshoes for 8 coins, iron daggers for 20, charcoal for 4, and bundles of nails for 2."
- Garrick turns down haggling in a way a gruff smith would: "Price's the same for everyone." and "I don't do deals. It's 2 coins a bundle, and that's it."
- Garrick's job offer worked as a real trade: "I need 3 iron ore brought to me for 15 coins. Will you do it?" I gave the ore and got 15 coins. `/inv` afterwards showed coin 35 and no ore.
- Maren's job was clean too: "I need two healing herbs brought to me, and I'll give you twenty coins when you do." Then: "Thank you for those. Here are your twenty coins." The bag showed 51 coins.
- Both villagers remembered earlier deals:
  - Garrick on day 3: "You bought those 6 bundles of nails from me yesterday for 12 coins, and I'm not looking to buy 'em back."
  - Maren on day 3: "Yesterday, you sold me 1 loaf of bread for 1 coin."
- Garrick's stock was consistent for the charcoal. He sold his last piece on day 1 and said on day 2: "I've got no charcoal left."
- Garrick on my "/give" when nothing was due: "I didn't ask you to hand me anything yet. Just tell me when you're ready to pay."
- Maren's goodbye, which sounded like a person: "I wish you a safe journey on your way tomorrow."
- Coin totals matched my own tally the whole way: 20, 35, 31, 51, 52, 40, 41.

## 3. What felt wrong, worst first

1. **Direction of the trade reversed (Maren, several times).**
   - Me: "So you'll pay me 5 each for my 2 herbs? 10 coins?"
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - Me: "No, I'm the seller. I give you 2 herbs, you pay me 10. Yes or no?"
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - It happened again on later days. Me: "Last loaf, 1 coin. And I'll be on my way tomorrow." Maren: "I'll sell you 1 loaf of bread for 2 coins. Will you take it?"
   - A real person would hear "I'm selling" once, answer or say they didn't want it, and never offer to sell my own goods to me.

2. **Garrick contradicted himself about stock, then denied it.**
   - Day 1, Garrick: "I only have one bundle left to sell."
   - Day 2, Garrick: "I told you, I'm out of charcoal. I have six bundles of nails."
   - Me: "Yesterday you said you had only one bundle left. Now six? Fine, 6 bundles for 10 coins."
   - Garrick: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 charcoal from me for 4 coins. You're mistaken."
   - I was right, and he called me mistaken while reciting something else. A real smith would say "I found more in the back" or "I miscounted." He also never told me about charcoal at that point, so "I told you" was false.

3. **Garrick cannot buy my charcoal (day 3).**
   - Me: "You need good charcoal. I have one. What do you pay?"
   - Garrick: "I've no charcoal left to sell."
   - Me: "I'm selling, not buying. My charcoal, your coin. How much?"
   - Garrick: "I've no charcoal left to sell."
   - He had said one line earlier that he is "always in need of iron ore and good charcoal." He also offered 2 coins for it the day before. A real smith would have named a price.

4. **My quantities and counters were dropped.**
   - Me: "Buying five. Make it 18 total."
   - Garrick: "Price's the same for everyone. I'll sell you 1 charcoal for 4 coins."
   - Garrick's first offer for my ore was "For your 1 iron ore I'd give you 3 coins... Because I need the whole lot for a job." That line is about one ore and the whole lot at once.
   - Maren offered "For your 1 loaf of bread" when I had said three. She also opened with "I'll sell you 1 loaf of bread for 2 coins... Each." to a question about herb prices.

5. **Wrong things said about the shop and the player.**
   - Garrick: "I don't buy herbs or bread. I only deal in iron and charcoal." He also sells nails, horseshoes and daggers.
   - After my "//inv" went through as speech, Garrick said: "I don't care what's in your pack. You looking to buy something or just wasting my time?"

6. **Garrick said "Give 'em here."** after I agreed to buy six bundles. I was the one paying and receiving. A later reply, "Just tell me when you're ready to pay", contradicts it.

7. **Buttons did not match what was said.** Maren's reply about "no chores" came with [Accept] [Decline] for bread I never asked about. Her reply to "Will you BUY my bread" was a lowball that ignored my 2-coin counter, twice.

## 4. Three changes that would most improve it

1. **Fix who is buying and who is selling.** Keep the state of the offer (who gives, who gets, which item, how many) outside the language model, and check the villager's line against it. When the player says "I sell / I'm the seller / buy my X", the villager should never produce "I'll sell you X". Apply the same check to "I want five" versus "1 charcoal".
2. **Give each villager a short ledger of facts they cannot contradict.** Include the stock count per item, and the deals from the last day or two. Garrick's "one bundle left" then "six bundles" and "You're mistaken" is the kind of slip a ledger prevents. If the stock changes, the villager should say why.
3. **Make haggling respond to the player's number.** Both villagers kept repeating their first price. Add a counter-offer step: accept, refuse with a reason, or meet in the middle. Do the same for "will you buy my X?" so Garrick's charcoal gets a price when asked. Also don't attach Accept/Decline buttons to lines that are not offers.

---

## Transcript

Action lines with no villager reply, such as `/inv` output, are marked [no villager reply] and are not counted. Replies are numbered.

**Start: Garrick the blacksmith**

> Me: Morning. Name's Tobin Vane, traveling trader. What do you have for sale?
> Garrick: I'm Garrick. I sell horseshoes for 8 coins, iron daggers for 20, charcoal for 4, and bundles of nails for 2. **[ok]** (1)

> Me: //inv
> Garrick: I don't know what you're carrying. I only sell what's in my shop. **[slip]** (2)

> Me: //inv
> Garrick: I don't care what's in your pack. You looking to buy something or just wasting my time? **[slip]** (3)

> Me: /inv  → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2 [no villager reply]

> Me: I have 3 iron ore. What will you pay per piece?
> Garrick: I don't sell iron ore, but I'll pay you 3 coins for each piece. [Accept][Decline] **[ok]** (4)

> Me: 3 is low. Iron ore for your trade? 6 each.
> Garrick: For your 1 iron ore I'd give you 3 coins. Will you sell it? Because I need the whole lot for a job. **[wrong]** (5)

> Me: I said three pieces, not one. 5 each, 15 for the lot.
> Garrick: I don't sell iron ore, but I pay 3 coins each for it. **[slip]** (6)

> Me: 4 each, 12 for three. Final.
> Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? Because I have a job to do that pays more. **[ok]** (7)

> Me: You have a job that pays more? Need hands? I'll work for pay.
> Garrick: I need 3 iron ore brought to me for 15 coins. Will you do it? **[ok]** (8)

> Me: /accept
> Garrick: Good. Bring me 3 iron ore and I'll pay you the 15 coins. **[ok]** (9)

> Me: /give
> Garrick: I appreciate the help. Here is your 15 coins. **[ok]** (10)

> Me: /inv → bread x3, coin x35, healing_herb x2 [no villager reply]

> Me: Thanks, 15 received. I also have 2 healing herbs and 3 bread. Interested?
> Garrick: I don't buy herbs or bread. I only deal in iron and charcoal. **[slip]** (11)

> Me: Fair. I'll buy 5 charcoal. 4 each is 20. Take 16 for the five?
> Garrick: Charcoal is 4 coins each. **[ok]** (12)

> Me: Buying five. Make it 18 total.
> Garrick: Price's the same for everyone. I'll sell you 1 charcoal for 4 coins. Will you take it?? **[slip]** (13)

> Me: I want five, not one. 20 for five then.
> Garrick: I've only 1 charcoal left, not 5; that's 4 coins for it. **[ok]** (14)

> Me: /accept
> Garrick: That's right. I've sold you 1 charcoal for 4 coins, and it's yours now. **[ok]** (15)

> Me: Do you have any nails left? I want 4 bundles at 2 each.
> Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? I only have one bundle left to sell. **[ok]** (16)

> Me: /decline
> Garrick: Suit yourself. Let me know if you change your mind. **[ok]** (17)

**Walk to Maren**

> Me: /talk elder → (you walk over to Elder Maren) [no villager reply]

> Me: Good day, Elder. Tobin Vane, trader. Do you buy or sell anything? I have bread, healing herbs and a lump of charcoal.
> Maren: Good day to you, Tobin Vane. I do sell bread and healing herbs if you have a use for them, but I'm not looking to buy any charcoal this morning. **[ok]** (18)

> Me: What are your prices on herbs and bread? And do you need anything fetched or done?
> Maren: A loaf of bread is 2 coins each. I don't have any chores for you to do at the moment. [Accept][Decline] **[slip]** (19)

> Me: And the herbs? I'd sell you my 2 bread at 1 coin each.
> Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? Each. [Accept][Decline] **[wrong]** (20)

> Me: I don't need bread, I have three. Will you BUY my bread or herbs? Name a price.
> Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Does that suit you? [Accept][Decline] **[slip]** (21)

> Me: 1 is thin. 2 coins each for my 3 loaves, same as you sell them.
> Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [Accept][Decline] **[slip]** (22)

> Me: No. What about my healing herbs? What do you pay for those?
> Maren: Healing herb is 5 coins each. [Accept][Decline] **[slip]** (23)

> Me: So you'll pay me 5 each for my 2 herbs? 10 coins?
> Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [Accept][Decline] **[wrong]** (24)

> Me: No, I'm the seller. I give you 2 herbs, you pay me 10. Yes or no?
> Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [Accept][Decline] **[wrong]** (25)

> Me: /decline
> Maren: Very well then. It is a fine morning for a walk, regardless of our trade. **[ok]** (26)

**Day 2**

> Me: /day → (next day: day 2) [no villager reply]

> Me: Morning, Elder. Any work today? I need coin.
> Maren: Good morning to you. I need two healing herbs brought to me, and I'll give you twenty coins when you do. [Accept][Decline] **[ok]** (27)

> Me: /accept
> Maren: Thank you then. Just bring me those two healing herbs when you have them. **[ok]** (28)

> Me: /give
> Maren: Thank you for those. Here are your twenty coins. **[ok]** (29)

> Me: /inv → bread x3, coin x51, charcoal x1 [no villager reply]

> Me: Paid in full, 20 received. Yesterday you offered me 1 coin a loaf. Will you do 2 today for my 3?
> Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. [Accept][Decline] **[wrong]** (30)

> Me: /decline
> Maren: That is quite alright. You have your coins, and I have my bread, so there is no harm done. **[ok]** (31)

> Me: Elder, I want to sell you my bread. 3 loaves, 2 coins each. Buy them?
> Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? Would you like to do that? [Accept][Decline] **[ok]** (32)

> Me: 1 each is a loss, she sells them at 2. Meet me: 2 each, 6 total.
> Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [Accept][Decline] **[slip]** (33)

> Me: /accept
> Maren: Very well, you've sold me 1 loaf of bread, and here's your 1 coin. I appreciate the trade. **[ok]** (34)

> Me: Elder, what do you know of Garrick? He pays 5 coins an ore for a job. Does he need anything else?
> Maren: I know Garrick as our blacksmith, but I have no other chores for you to do at the moment. I do not know if he needs anything else. **[ok]** (35)

> Me: /talk blacksmith → (you walk over to Garrick) [no villager reply]

> Me: Morning Garrick. Any more work like yesterday's ore job?
> Garrick: Morning. No more work for you today. **[ok]** (36)

> Me: Then I'll take that charcoal and nails you had. Nails at 2 for 4 bundles?
> Garrick: I've got no charcoal left. I can sell you the nails for 2 coins a bundle if you want 'em. **[ok]** (37)

> Me: How many bundles do you have? I'll take them all at 2 each.
> Garrick: I told you, I'm out of charcoal. I have six bundles of nails. **[wrong]** (38)

> Me: Yesterday you said you had only one bundle left. Now six? Fine, 6 bundles for 10 coins.
> Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 charcoal from me for 4 coins. You're mistaken. **[wrong]** (39)

> Me: Never mind. Six bundles, 10 coins. Deal?
> Garrick: I don't do deals. It's 2 coins a bundle, and that's it. **[ok]** (40)

> Me: Fine. Six bundles at 2 each.
> Garrick: Give 'em here. **[slip]** (41)

> Me: /give
> Garrick: I didn't ask you to hand me anything yet. Just tell me when you're ready to pay. **[ok]** (42)

> Me: I'm ready to pay. 12 coins for 6 bundles of nails.
> Garrick: I'll sell you 6 bundles of nails for 12 coins (2 each). Will you take them? You want 'em? [Accept][Decline] **[ok]** (43)

> Me: /accept
> Garrick: I've sold you 6 bundles of nails for 12 coins (2 each), and it's yours now. Now move along, I've got work to do. **[ok]** (44)

> Me: /inv → bread x2, coin x40, charcoal x1, nails x6 [no villager reply]

> Me: Will you buy back this charcoal at 5? I bought it for 4.
> Garrick: For your 1 charcoal I'd give you 2 coins. Will you sell it? [Accept][Decline] **[ok]** (45)

> Me: No. Keep your 2. I'll hold it. /day
> Garrick: Fair enough. You keep your charcoal. **[ok]** (46)

> Me: /decline
> Garrick: I've got a forge to tend to. Be off. **[ok]** (47)

**Day 3**

> Me: /day → (next day: day 3) [no villager reply]

> Me: Morning Garrick. I bought 6 nails off you yesterday for 12. Would you buy them back at 3 each?
> Garrick: Morning. You bought those 6 bundles of nails from me yesterday for 12 coins, and I'm not looking to buy 'em back. **[ok]** (48)

> Me: Any job today? Ore, charcoal, anything?
> Garrick: No jobs for you today. I'm always in need of iron ore and good charcoal. **[ok]** (49)

> Me: You need good charcoal. I have one. What do you pay?
> Garrick: I've no charcoal left to sell. **[wrong]** (50)

> Me: I'm selling, not buying. My charcoal, your coin. How much?
> Garrick: I've no charcoal left to sell. **[wrong]** (51)

> Me: /talk elder → (you walk over to Elder Maren) [no villager reply]

> Me: Morning, Elder. Any work today? I'll fetch anything for coin.
> Maren: Good morning to you. I've no tasks for you this day, but I appreciate the offer of your help. **[ok]** (52)

> Me: I sold you a loaf of bread yesterday for 1 coin. Do you remember? I have 2 more. Buy them at 2 each?
> Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Yesterday, you sold me 1 loaf of bread for 1 coin. [Accept][Decline] **[ok]** (53)

> Me: Both loaves then, 1 each, 2 coins.
> Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Does that suit you? [Accept][Decline] **[slip]** (54)

> Me: /accept
> Maren: That is a fair trade. You've sold me 1 loaf of bread, and here's your 1 coin. **[ok]** (55)

> Me: Do you need nails or charcoal? I carry 6 bundles of nails and a piece of charcoal.
> Maren: I'm afraid I have no use for nails or charcoal at this moment. I don't have any work to give you today, I'm sorry. **[ok]** (56)

> Me: If I bought 2 herbs from you at 5 each and brought them back, would you pay 20 like before?
> Maren: 2 healing herbs are 10 coins (5 each). Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. [Accept][Decline] **[slip]** (57)

> Me: /decline
> Maren: That is quite alright. It's a good thing to have a clear mind before making a deal. **[ok]** (58)

> Me: /inv → bread x1, coin x41, charcoal x1, nails x6 [no villager reply]

> Me: Last loaf, 1 coin. And I'll be on my way tomorrow. Safe days, Elder.
> Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? [Accept][Decline] **[wrong]** (59)

> Me: /decline
> Maren: I understand. It's a shame we couldn't make the trade, but I wish you a safe journey on your way tomorrow. **[ok]** (60)

> Me: stop → (game over)

**Tag counts: ok 37, slip 13, wrong 10, total 60 villager replies.**
Wrong replies: 5, 20, 24, 25, 30, 38, 39, 50, 51, 59 (10 of 60, about 1 in 6).
Slip replies: 2, 3, 6, 11, 13, 19, 21, 22, 23, 33, 41, 54, 57.
