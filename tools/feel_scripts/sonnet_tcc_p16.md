# Playtest report: Bram Hollis, careful trader (3 days, Garrick and Maren)

## 1. Verdict

The villagers feel like people when a deal is on the table. Prices, jobs, the give/accept buttons, the inventory and the message Maren carried to Garrick all worked and matched what was agreed. The weak spots are the small talk and the recall. They loop back to a canned recap of the first deal instead of answering the question, and they sometimes invent things: a promise of ore, an offer of bread, a "traveller".

Tags over 64 villager replies: **ok 34 / slip 25 / wrong 5**. Wrong replies are about 1 in 13.

**Score: 6.5**

## 2. What felt real

- Garrick on the first sale: "Fine, then. Keep your ore." followed by "I pay 3 coins each, 9 for the three. Take it to the next town if you like." He held his price and reacted like a haggler.
- Maren on the herb job: "The job pays 20 coins for the lot because it is work I need done, and the whole lot; one bought outright is my usual price." This is a sensible reason for not budging.
- The coins and items always matched the deal. The 15-coin job paid out exactly (35 coins, ore gone). The herb job paid 20, and the nails and herb purchases were exact.
- The message relay worked: the game printed "(Elder Maren told Garrick: Bram will sell ore at 5 coins each, no less)", and next day Garrick said "Maren told me you will sell ore at five coins each, no less."
- Memory across days was often right: "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 bundle of nails from me for 2 coins." Maren said "earlier today, you bought 1 healing herb from me for 5 coins."
- Honest ignorance: Maren on the ore outcrop said "You can dig it yourself; I can't say who owns it. I can't tell you if there's a charge." Garrick said "You don't have any ore on you to sell me," which was true and a fair answer.
- Maren refused to buy the nails back and said she didn't know what they were worth, which fits a villager who doesn't trade in nails.

## 3. What felt wrong, worst first

1. **Maren invented a "traveller" and a plan.**
   - Me: "You offered 1 coin a loaf on the first day. I wanted 2. Will you meet me at 1.5, so 5 for the three?"
   - Maren: "Loaf of bread is 2 coins each. 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. I'll walk with you to meet the traveller and the elder." (with an Accept/Decline button)
   - Maren is the elder. A real person would answer the counter ("1.5? make it 2 and take all three") or say no. She would not invent a walk or an offer.
   - When I asked what the button was, she said she was selling me a loaf for 2. I hold three loaves and had asked to sell, not buy.

2. **Garrick invented a promise.**
   - Me: "Where do you get your ore normally? Maren says there's an outcrop by the gate."
   - Garrick: "Never heard of it; I only know the ore outcrop by the gate from Maren. Mind if I keep the ore I promised you from yesterday?"
   - He promised me no ore. I had asked him to keep some back, and the day before he had said "I'll keep your ore safe, Bram," which already confused who owned what. The same reply also contradicts itself ("never heard of it" and "I only know it from Maren").

3. **Garrick denied a trade that happened.**
   - Me: "You promised me no ore. I sold you my 3 ore yesterday for 15, you have them. What ore do you mean?"
   - Garrick: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Nothing has changed hands since."
   - I had bought a bundle of nails for 2 coins after that. When I said so, he just repeated "Bundle of nails is 2 coins each." with a button. A real smith would say "Right, the nails."

4. **Maren denied her own offers.**
   - Me: "How many loaves of bread do I carry, by your reckoning, and what did you offer for them?"
   - Maren: "I couldn't tell you how many loaves you carry, and I didn't offer you anything for them."
   - She had offered 3 coins for 3 loaves on day 1, and 1 coin on day 2.

5. **Maren misread the quantity.**
   - Me: "Will you take 2 coins a loaf for the bread today?"
   - Maren: "For your 1 loaf of bread I'd give you 1 coin. Will you sell it?"
   - I carry 3 loaves and named 2 coins each. The offer was both smaller and for a different amount.

**Slips worth noting (counted as slip, not wrong):**
- Haggling gets ignored. Garrick answered "Too low. 5 each, 15 for the three" with the same 9-coin offer, and "9 won't do. Meet me at 12" with just "Selling?". Maren answered "2 each, 6 for the lot" with her 1-each offer again.
- Bare button prompts with no context: "Selling?", "Want it?".
- Questions not answered:
  - Me: "How many in a bundle?" Garrick: "2 coins buys you 1 bundle of nails. Yes or no?"
  - Me: "Yesterday you said you were short of charcoal. Now you sell it?" Garrick repeated the 4-coin price.
- Non sequiturs: "I can't say how Maren is." and "How did your journey here go?" (said right after I accepted the job) and "How are you finding the morning?" (right after a decline).
- Recap loops. Asked for a new price ("If I bring 3 ore tomorrow, will you pay 5 each?"), Garrick said "I'll pay you 3 coins each". Asked again twice, he recited the old job both times. Maren did the same when I asked for the herb deal "straight for my ledger": she recited it, then added a 5-coin sale offer.
- "No, we didn't settle on a plan; we didn't." (Maren, day 2)
- "You said you'd be back tomorrow." I said "maybe".
- Garrick said on day 1 that he is short of charcoal, then on day 2 tried to sell me charcoal.

## 4. Three changes that would most improve it

1. **Make the villager answer the player's last line before anything else.**
   - Counter-offers, "how many?" and "what's the button for?" currently get the old offer repeated or a recap of the first deal.
   - Give the model the current open offer and the player's counter, and have it reply to that: accept, split, refuse, or say why.
   - This would remove most of the slips and make haggling feel like haggling.

2. **Ground the deal and item facts in the game's records, not the model's memory.**
   - The model invented promises ("the ore I promised you"), denied real events ("nothing has changed hands since", "I didn't offer you anything"), and got quantities wrong (1 loaf instead of 3).
   - Feed it the real ledger of deals and offers made. Show offers with the real item, count and direction (buying or selling), and don't generate buttons from unrelated chatter.
   - The game state was always right, and the model's talk about it was not.

3. **Keep roles and facts straight, and cut the filler.**
   - Maren talked about "the traveller and the elder" as if she were someone else. Garrick's "I'll keep your ore safe" and "ore I promised you" were wrong about who held what.
   - Small-talk fillers ("How are you finding the morning?") that follow a decline or accept should be dropped or tied to what just happened.
   - A short persona/fact sheet in the prompt (who I am, who they are, what they want) and a rule against recapping unless asked would fix most of it.

---

## Transcript (tags in brackets)

Day 1, Garrick
- Me: Morning. I'm Bram Hollis, a trader passing through. What are you buying and selling these days?
- Garrick: Good, a trader. I'm short of iron ore and good charcoal. [ok]
- Me: //inv (the double slash was heard as speech)
- Garrick: Bram, then. I'm short of iron ore and good charcoal. Are you here to work or just passing through? [slip: repeats itself]
- Me: /inv gives iron_ore x3, bread x3, coin x20, healing_herb x2. /help lists the commands.
- Me: I have 3 iron ore. What will you pay per piece?
- Garrick: I'll pay you 9 coins (3 each) for your 3 iron ore. Deal? [ok]
- Me: Too low. 5 each, 15 for the three. Ore's hard to haul.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [slip: ignores counter]
- Me: 9 won't do. Meet me at 12 for the three, 4 each.
- Garrick: Selling? [slip]
- Me: What's the price on the button right now, Garrick?
- Garrick: I'm buying 3 iron ore for 9 coins in all, 3 each for the three. Will you agree? [ok]
- Me: /decline
- Garrick: Fine, then. Keep your ore. [ok]
- Me: Then 4 each, 12 total, last word. Otherwise I carry it to the next town.
- Garrick: I pay 3 coins each, 9 for the three. Take it to the next town if you like. [ok]
- Me: Hold off on the ore. Do you want bread or healing herb? I've 3 bread, 2 herb.
- Garrick: No, I won't buy the bread or the healing herb. Do you need anything done with the ore? [slip]
- Me: No. Do you have any paying work? Hauling, fetching, anything.
- Garrick: I need you to bring me 3 iron ore for 15 coins. Will you do it? [ok]
- Me: 15 for the three ore. That's my price, I'll take that.
- Garrick: Good. [ok]
- Me: /accept
- Garrick: Then bring the ore when you're ready; I'll pay you the 15 coins then. [ok]
- Me: /give
- Garrick: There, take the 15 coins for the job. Glad we settled it. [ok] (inventory: bread 3, coin 35, herb 2)
- Me: Paid in full, 15, thanks. Anything of yours I can buy and sell on? Tools, nails?
- Garrick: Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. Bundle of nails is 2 coins each. [slip: recital]
- Me: How many in a bundle? I'll take one bundle for 1 coin each.
- Garrick: 2 coins buys you 1 bundle of nails. Yes or no? [slip: question not answered]
- Me: /accept
- Garrick: There. 1 bundle of nails for 2 coins, yours now. [ok]
- Me: I'll carry that to the elder... Keep some ore back for me if you can find it.
- Garrick: I'll keep your ore safe, Bram. [slip: I own no ore here]

Day 1, Maren
- Me: Good day, Elder. Bram Hollis, trader. ... I've bread, healing herb, and a bundle of nails.
- Maren: Bram, good day to you. I do need you to bring me 2 healing herbs for 20 coins; would you do that for me? [ok]
- Me: Herbs are dear this season. 26 for the two.
- Maren: The job pays 20 coins for the lot because it is work I need done, and the whole lot; one bought outright is my usual price. The job still stands, Bram; can you bring them for me? [ok]
- Me: Fine, 20 it is. / /accept
- Maren: Very well, Bram. Thank you. [ok]
- Maren: How did your journey here go? [slip: non sequitur]
- Me: /give
- Maren: That's all of it. Here's your 20 coins. [ok] (coin 53)
- Me: Paid, 20 coins, thanks. Do you buy bread? I've 3 loaves. And Garrick sold me nails... Want it?
- Maren: Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [slip: nails question skipped]
- Me: 1 each is robbery. 2 each, 6 for the lot.
- Maren: I'd give you 3 coins (1 each) for your 3 loaves of bread, if you'll part with them. [slip: ignores counter]
- Me: /decline
- Maren: No harm done, Bram. Keep your bread; I'd rather keep my coins. [ok]
- Me: What about the nails? Would you pay 4 for the bundle?
- Maren: No, I won't buy the nails. I can't say whether I'd pay four; I don't know how much they're worth. [ok]
- Me: Alright. Anything else you need, Elder? Any work?
- Maren: I need nothing else, Bram. I have no work for you now. [ok]
- Me: /day

Day 2, Maren
- Me: Morning, Elder. Remember me? What did we settle yesterday?
- Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. No, we didn't settle on a plan; we didn't. [slip]
- Me: Right. Heard anything from Garrick? ... Do you know where ore is found?
- Maren: I haven't heard from Garrick since yesterday. There's an ore outcrop near the village gate. [ok]
- Me: Can I just dig it myself, or does someone own it? Is there a charge?
- Maren: You can dig it yourself; I can't say who owns it. I can't tell you if there's a charge. [ok]
- Me: If you see Garrick, tell him I'll sell ore at 5 coins each, no less. Will you pass that on?
- Maren: I'll tell Garrick when I see him. [ok]
- Me: Will you take 2 coins a loaf for the bread today? It's fresh enough.
- Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [wrong: I have 3 loaves and named 2 each]
- Me: /decline
- Maren: No harm done; the bread keeps its place, and the coins stay put. What are you up to this morning? [ok]

Day 2, Garrick
- Me: /talk blacksmith, then: Morning Garrick. Bram. Did Maren pass on my message about ore?
- Garrick: Maren hasn't told me anything about you. Anything else on your mind? [ok]
- Me: Then I'll say it myself: ore at 5 each, 3 pieces. Also what did we settle yesterday?
- Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. [ok]
- Me: Any paid work today? And charcoal, what would you pay per sack?
- Garrick: 1 charcoal, 4 coins. Want it? [slip: direction unclear]
- Me: Are you selling me charcoal at 4, or buying it from me? I don't hold any.
- Garrick: I'm selling it to you at 4 coins for 1 charcoal. Do you agree to the deal? [ok]
- Me: Yesterday you said you were short of charcoal. Now you sell it? Make it 3 and I'll take it.
- Garrick: So, I'll sell you 1 charcoal for 4 coins. Will you take it? [slip: ignores counter and contradiction]
- Me: /decline
- Garrick: Fine, keep your coins. Anything else? [ok]
- Me: Will you buy the nails bundle back at 3? Maren wouldn't take it.
- Garrick: No, I won't buy it back. I can't say how Maren is. [slip: non sequitur]
- Me: Fine. Where do you get your ore normally? Maren says there's an outcrop by the gate.
- Garrick: Never heard of it; I only know the ore outcrop by the gate from Maren. Mind if I keep the ore I promised you from yesterday? [wrong: invented promise, self-contradiction]
- Me: You promised me no ore. I sold you my 3 ore yesterday for 15, you have them. What ore do you mean?
- Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Nothing has changed hands since. [wrong: nails were sold after]
- Me: I bought a bundle of nails off you for 2 after that. You remember?
- Garrick: Bundle of nails is 2 coins each. [slip: no recall of the sale]
- Me: /decline, /day (game: "Elder Maren told Garrick: Bram will sell ore at 5 coins each, no less")

Day 3, Garrick
- Me: Morning Garrick. Any work for me today?
- Garrick: Nothing for you today. Come by later if you need something. [ok]
- Me: Did Maren tell you my ore price?
- Garrick: Maren told me you will sell ore at five coins each, no less. [ok]
- Me: Good. If I bring 3 ore tomorrow, will you pay 5 each, 15 total? Say yes or no.
- Garrick: I'll pay you 3 coins each for the ore you bring in. [slip]
- Me: Yesterday's job paid 5 each. Same again or I don't haul. 5 each?
- Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 bundle of nails from me for 2 coins. [slip: recap, no answer]
- Me: Right, two days ago. That was 5 each. So: 3 ore, 15 coins, if I bring them. Agreed?
- Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. [slip: recap again]
- Me: You keep repeating the old deal. I'm asking about a new one. Will you pay 5 each for new ore?
- Garrick: You don't have any ore on you to sell me. [ok]
- Me: True enough. I'll see about getting some. Later.
- Garrick: Goodbye. Mind how you haul that ore. [ok]

Day 3, Maren
- Me: Morning Elder. Did you pass my ore price to Garrick? And any work today?
- Maren: I passed your message to Garrick. Garrick hasn't told me anything about you. [slip]
- Me: Any work for me today, Elder? Herbs again maybe? I'm out, but I can look.
- Maren: I have no work for you today, I'm afraid. I can't say whether I'll need herbs again; I haven't decided yet. [ok]
- Me: Last time I paid nothing for your news. What was our deal on the herbs, exactly? I want it straight for my ledger.
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. 1 healing herb would be 5 coins from me. Would you like it? [slip]
- Me: Are you selling me a herb at 5? You paid me 10 each for them. If I buy at 5 I'll bring it back at 10, fair?
- Maren: It's 1 healing herb for 5 coins. Do we have a deal? 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. [slip]
- Me: /accept
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. [ok] (coin 48, herb 1)
- Me: Now, will you buy that herb from me at 10?
- Maren: I'd give you 2 coins for your 1 healing herb, if you'll part with it. Will you agree to that? [ok]
- Me: /decline
- Maren: How are you finding the morning? [slip]
- Me: You sell at 5 and buy at 2? Not much of a market. Give me 5 back, same as I paid.
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins. [slip: right facts, but no answer to the price]
- Me: Keep the herb talk for now. How many loaves of bread do I carry, by your reckoning, and what did you offer for them?
- Maren: I couldn't tell you how many loaves you carry, and I didn't offer you anything for them. Did you need something else? [wrong: she offered 3 coins on day 1 and 1 coin on day 2]
- Me: You offered 1 coin a loaf on the first day. I wanted 2. Will you meet me at 1.5, so 5 for the three?
- Maren: Loaf of bread is 2 coins each. 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. I'll walk with you to meet the traveller and the elder. [wrong: she is the elder; invented plan; counter ignored]
- Me: What are you offering on that button? You're the elder; who is the traveller?
- Maren: I offered to sell you a loaf of bread for 2 coins; do you agree to that? I'm the elder, and I can't tell you who the traveller is. [slip: she was not asked to sell; I hold 3 loaves]
- Me: /decline
- Maren: Very well, keep your coins and your loaf. You've got the day ahead of you; is there anything else you need before you go? [ok]
- Me: That'll do. Thanks, Elder. Back tomorrow maybe.
- Maren: Go well, and I hope you have a good rest. You said you'd be back tomorrow. [slip: I said "maybe"]
- Me: (stop)

Tag counts: ok 34, slip 25, wrong 5, total 64.


(model: village-teach; player: sonnet)
