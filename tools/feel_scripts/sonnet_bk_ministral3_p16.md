# Playtest report: Teodor the trader (4 in-game days, Garrick and Maren)

## 1. Verdict

The villagers sound like people in single lines, and they are consistent about prices. Garrick buys ore at 3 and nails sell at 2. Maren sells herbs at 5 and bread at 2. They also recall past deals fairly well. Deals break down when I haggle or ask for more than one item. They repeat their offer, swap the goods (nails became horseshoes), or announce "Done" when nothing moved. Both villagers contradicted themselves at times.

Tags over 60 villager replies: **ok 28 / slip 24 / wrong 8**. That is about one wrong reply in 7.5.

**Score: 5.3 / 10**

## 2. What felt real

- Garrick on a false claim of mine. I said he owed me 4 nail bundles, but I had only paid for 1. He answered: "Yesterday, you bought one bundle of nails for two coins - nothing owed. You're making a deal out of nothing." He was right, and he pushed back like a person would.
- Maren recalled the first-day deals correctly, twice. Example: "I gave you twenty coins for the two herbs you brought me as work, and then you bought two more herbs from me for ten coins straight after - that's how it was."
- The job loop worked. Maren said "I need two healing herbs brought to me - 20 coins when it's done." I had exactly two herbs. `/accept` and `/give` paid 20 coins, and my inventory matched.
- Maren passed a message to Garrick, and it arrived the next day. I said "Elder, please tell Garrick I'll bring him iron ore if he pays 4 each." After `/meet`, Garrick said "Maren told me you'll bring ore if I pays four each. That's what she said."
- Short, in-character lines. "You've got your charcoal. I've got my forge." and "Nah." (when I tried to sell the nails back).
- Garrick's price memory held steady. He paid 3 for ore on every day, and he knew the 9 coins I got on day 1.
- Garrick was honest about stock: "I've only 1 charcoal left, not 3."

## 3. What felt wrong, worst first

1. **Garrick said "Done" but nothing moved.**
   - Me: "No, nails, not horseshoes. 5 nail bundles, 2 each."
   - Garrick: "I'll sell you 1 horseshoe for 8 coins. Will you take it?"
   - (I used `/decline`.) Garrick: "You're right - 5 bundles for 10 coins (2 each). Done."
   - My bag then held no nails, and coins were unchanged. A real person would have either handed over the nails or said no. He also later said "nothing owed", so the books were right but the "Done" was false.
2. **He swapped the goods I asked for.**
   - Me: "Garrick, sell me 5 nail bundles for 10 coins please."
   - Garrick: "I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them? You'd be paying double what they're worth."
   - A real person would have heard "nails" when I had just said "nails" three times.
3. **The deal text and the transfer disagreed.**
   - Garrick said "Four bundles at two each, then. That's eight coins." I used `/accept`.
   - The game replied "I've sold you 1 bundle of nails for 2 coins". I got 1 bundle, not 4.
   - I had to ask again for 3 more.
4. **Maren contradicted herself on the price.**
   - Me: "I asked about herbs, not bread. 2 healing herbs. What do you pay?"
   - Maren: "I'd give you __2 healing herbs__ - the pair - for a solid __10 coins (5 each)__ of ten coins."
   - Me: "12 for the pair and it's yours."
   - Maren: "For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? Ah."
   - Me: "A moment ago you said 10 coins for the pair. Now 4? Hold to 10."
   - Maren: "For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?"
   - She offered 10, then 4, then refused to go back when I pointed it out.
5. **She garbled bread and herbs in one reply.**
   - Me: "I have 2 healing herbs and 3 bread of my own. Will you buy herbs? What price?"
   - Maren: "For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? I'd pay two coins apiece - same as Garrick does. Garrick's a fair man, but you're no blacksmith - what he pays for ore won't feed a family."
   - It answers the wrong item, then says 1 each and 2 apiece in the same breath. Garrick never buys bread.
6. **Maren invented what Garrick had said.**
   - Me: "Did Garrick say anything about iron ore? I sold him some yesterday."
   - Maren: "Garrick did say the ore was still good where you found it, if you're after more."
   - On day 3 she said "Garrick hasn't told me anything about you." One of the two must be false. A real person would say "I haven't spoken to him."
7. **Garrick put his own words in my mouth.**
   - Me: "And the ore price?"
   - Garrick: "You said I'd pay three coins for ore. Three for each sack."
   - He had said it, not me, and "sack" is invented.
8. **Garrick's recap of the deals was wrong or incomplete.**
   - Me: "Remind me what we settled yesterday about nails and the iron ore price."
   - Garrick: "You bought one bundle yesterday for two coins, and before that - three bundles for six."
   - The order is reversed, and day 1's bundle is lost. On day 4 I asked "you owe me nothing, I owe you nothing, correct?" and got "Right - last chance then. Three days ago, you bought one charcoal for four coins, and one bundle of nails for two." That leaves out the ore sale and the other nails, and "last chance" is odd.
9. **Haggling did nothing, and he looped.**
   - I offered 5 each, then 4, then 10 for three. Three times he answered "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?"
   - I tried "5 bundles for 8 coins. Yes or no?" and got the price list again: "I sell horseshoe for 8 coins each; iron dagger for 20 coins each; bundle of nails for 2 coins each."
   - A real smith would counter, refuse, or split the difference.
10. **Replies that ignored my question or sat oddly.**
    - To "Any paid work going? I can haul or fetch." he said "I need iron ore and charcoal. You don't haul or fetch those here." I had just sold him ore.
    - To "How many nail bundles do you have? I'd take 5 for 8 coins." he said "I've run out of charcoal. Nails?"
    - "I need it near the village gate. You've got none with you now - go gather some."
    - Maren on day 2 morning: "Evenin', there."
    - To "Will you buy my 3 bread? 2 each" she said "1 each", then "For your 1 loaf of bread I'd give you 1 coin" when I had offered three.
    - Maren said "We've made no deals, you and I." right after offering the job.

## 4. Three changes that would most improve it

1. **Tie the villager's spoken deal to the actual transaction.** Parse the item and count from the villager's own offer, and only say "Done" or "sold" when the transfer happens. In my session the line and the transfer disagreed on item (horseshoes for nails), quantity (4 became 1), and outcome ("Done" with nothing moved).
2. **Let haggling work, and don't loop.** When a player counters, the villager should accept, counter, or refuse in words, not repeat the same offer or read out the price list. Keep a "last offer" so that "you said 10 a moment ago" is checked against it and cannot flip to 4.
3. **Give the villagers a reliable ledger of facts.** Feed each of them an accurate list of past deals (who sold what, how many, what day) and of messages actually passed. That would stop invented gossip ("Garrick did say…"), wrong attribution ("You said I'd pay three"), garbled recaps and the wrong time of day.

---

## Transcript (with tags)

Day 1, Garrick
```
> Morning. Name's Teodor, I trade goods between villages. What do you buy and sell here?
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. Morning, Teodor.   [ok]
> //inv   (my typo, heard as speech)
Garrick: You got that right. What's the first thing you're after?   [slip]
> /inv    you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
> I have 3 iron ore. Will you buy it? What do you pay per piece?
Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [ok]
> Too low. Iron ore is scarce. 5 each, 15 for the three.
Garrick: I don't sell iron ore, but I pay 3 coins each for it. Aye, but that's just for single pieces.   [slip]
> 4 each then, 12 for all three. Final.
Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [slip]
> 10 coins for the three. 3 and a bit more is fair.
Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [slip]
> Fine, 9 coins. Deal.
Garrick: You've sold me 3 iron ore, and here's your 9 coins (3 each). Done.   [ok]
> /inv    bread x3, coin x29, healing_herb x2   (correct)
> I want to buy charcoal. 4 each is steep. 3 for 10 coins?
Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it?   [slip]
> I'll take 3 charcoal at 4 each, 12 total, if you throw in one bundle of nails.
Garrick: I've only 1 charcoal left, not 3; that's 4 coins for it.   [ok]
> OK, 1 charcoal for 4. And what about the nails, how many do you have?
Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. You're sharp.   [slip]
> How many nail bundles do you have? I'd take 5 for 8 coins.
Garrick: I've run out of charcoal. Nails?   [slip]
> Yes, nails. How many do you have, and 5 for 8 coins?
Garrick: No charcoal left - just the nails. I got 6 bundles.   [ok]
> 5 bundles for 8 coins. Yes or no?
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; bundle of nails for 2 coins each.   [slip]
> Then 5 bundles at 2 each. 10 coins.
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; bundle of nails for 2 coins each. You're sharp.   [slip]
> /help (command list shown)
> Garrick, sell me 5 nail bundles for 10 coins please.
Garrick: I'll sell you 5 horseshoes for 40 coins (8 each). Will you take them? You'd be paying double what they're worth.   [wrong]
> No, nails, not horseshoes. 5 nail bundles, 2 each.
Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it?   [wrong]
> /decline
Garrick: You're right - 5 bundles for 10 coins (2 each). Done.   [wrong]   (no nails arrived)
> Nails. N-A-I-L-S. 3 bundles.
Garrick: You told me you wanted charcoal and nails; said you'd take five bundles for two each. Said you'd also take three.   [slip]
> /inv    bread x3, coin x25, healing_herb x2, charcoal x1   (no nails)
> I checked my bag. No nails in it. Give me the 5 nail bundles, I pay 10.
Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it?   [slip]
> /accept
Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now.   [ok]
> Do you buy healing herb? I have 2.
Garrick: I don't buy or sell healing herbs.   [ok]
> Any paid work going? I can haul or fetch.
Garrick: I need iron ore and charcoal. You don't haul or fetch those here.   [slip]
> I sold you 3 iron ore an hour ago. If I bring more tomorrow, what will you pay?
Garrick: I don't sell iron ore, but I pay 3 coins each for it. Earlier today, you sold me 3 iron ore for 9 coins.   [ok]
> /talk elder
```
Day 1, Maren
```
> Good day, Elder. Teodor, trader. What does the village need or sell?
Maren: I sell loaf of bread for 2 coins each; healing herb for 5 coins each. Morning to you, Teodor.   [ok]
> I have 2 healing herbs and 3 bread of my own. Will you buy herbs? What price?
Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? I'd pay two coins apiece - same as Garrick does. Garrick's a fair man, but you're no blacksmith - what he pays for ore won't feed a family.   [wrong]
> I asked about herbs, not bread. 2 healing herbs. What do you pay?
Maren: I'd give you __2 healing herbs__  - the pair - for a solid __10 coins (5 each)__ of ten coins. That's what I'd pay a fellow, anyway.   [slip]
> 12 for the pair and it's yours.
Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? Ah.   [wrong]
> A moment ago you said 10 coins for the pair. Now 4? Hold to 10.
Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?   [slip]
> /decline
Maren: Well, that's a pity. The forest road to the south has a way of making folk skittish.   [slip]
> Any work for me, Elder? I'll carry or fetch for pay.
Maren: I need two healing herbs brought to me - 20 coins when it's done. Will you?   [ok]
> I have 2 healing herbs on me right now. 20 coins for both, agreed?
Maren: We've made no deals, you and I.   [slip]
> /accept
Maren: Thank you, then - you've the right of it. Bring me your two healing herbs, as is, and I'll pay you 20 coins.   [ok]
> /give
Maren: That's all of it. Here's your 20 coins. Ah, good hands.   [ok]   (inv: bread x3, coin x43, charcoal x1, nails x1, correct)
> Sell me 2 healing herbs at 5 each? I'll flip them. 8 for both.
Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?   [ok]
> /accept
Maren: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. Right as rain, Teodor.   [ok]
> You paid me 20 for two herbs a minute ago. Do you still need herbs? Same job again?
Maren: You brought me two herbs for the job I set, and I gave you 20 coins straightaway. Later, you bought two more from me for ten coins - both done right.   [ok]
> /day   (day 2)
```
Day 2
```
> Morning, Elder. Any herb work today? I have two herbs ready.
Maren: Evenin', there. Work's slow these days, I'm afraid - nothing's ready for harvest yet.   [slip]
> Then I'll hold the herbs. Did Garrick say anything about iron ore? I sold him some yesterday.
Maren: Garrick did say the ore was still good where you found it, if you're after more. And yes - keep those herbs safe.   [wrong]
> /talk blacksmith
> Morning Garrick. Yesterday I bought nails from you, 5 paid, only got 1. You owe me 4 bundles.
Garrick: Yesterday, you bought one bundle of nails for two coins - nothing owed. You're making a deal out of nothing.   [ok]   (I had only paid for 1; he was right)
> Fair, I only paid for one. Sell me 4 more at 2 each.
Garrick: Four bundles at two each, then. That's eight coins.   [ok]
> /accept
Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now.   [wrong]   (4 agreed, 1 delivered)
> /inv    bread x3, coin x31, healing_herb x2, charcoal x1, nails x2
> I asked for 4 bundles, 8 coins. I got 1 for 2. Give me 3 more, 6 coins.
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; bundle of nails for 2 coins each.   [slip]
> Garrick, 3 bundles of nails for 6 coins. Say yes.
Garrick: I've sold you 3 bundles of nails for 6 coins (2 each), and it's yours now. Better than you deserve.   [ok]
> /inv    coin x25, nails x5
> Do you pay for nails or charcoal if I sell them back? What price?
Garrick: I've no charcoal left to sell. Half what you paid, if I'm lucky.   [slip]
> Then buy my 1 charcoal for 3 coins. You said you need it.
Garrick: For your 1 charcoal I'd give you 2 coins. Will you sell it?   [ok]
> /decline
Garrick: You've got your charcoal. I've got my forge.   [ok]
> Where do I find iron ore around here? You need it and I'd bring it for 5 each.
Garrick: I need it near the village gate. You've got none with you now - go gather some.   [slip]
> If I bring you 5 ore tomorrow, you'll pay 5 each? Yes or no.
Garrick: I don't sell iron ore, but I pay 3 coins each for it.   [ok]
> /day   (day 3)
```
Day 3
```
> Morning Garrick. Remind me what we settled yesterday about nails and the iron ore price.
Garrick: You bought one bundle yesterday for two coins, and before that - three bundles for six. Simple as that.   [slip]
> And the ore price?
Garrick: You said I'd pay three coins for ore. Three for each sack.   [wrong]
> I'll sell you 5 nails back at 2 each. Same price I paid.
Garrick: Nah.   [ok]
> /talk elder
> Morning Elder. Any herb work today? I've 2 herbs.
Maren: Well now, isn't that a fine way to start the day - you with herbs in hand and me just stirring the well water. But no, I don't need any work done with herbs today, I'm afraid.   [ok]
> Will you buy my 3 bread? 2 each, 6 coins.
Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?   [ok]
> 1 each is robbery. You sell them at 2. I'll take 5 for the three, final.
Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? Ah, well - you've got a sharp tongue, I'll give you that.   [slip]
> /decline
Maren: That's right. Fine.   [ok]
> Do you remember what you paid me for the herbs on my first day?
Maren: I gave you twenty coins for the two herbs you brought me as work, and then you bought two more herbs from me for ten coins straight after - that's how it was. Nothing left to pay.   [ok]
> Right. Have you heard anything from Garrick lately? Does he need anything I could fetch?
Maren: Garrick hasn't told me anything about you. Garrick hasn't come to me with any word of late.   [slip]
> /meet   (nothing to pass on)
> Elder, please tell Garrick I'll bring him iron ore if he pays 4 each.
Maren: Ah, that's good of you. I'll tell Garrick the next time I see him.   [ok]
> /meet   (Elder Maren told Garrick: the traveller will bring iron ore if Garrick pays four coins each)
> /day   (day 4)
```
Day 4
```
> /talk blacksmith
> Morning. Did Maren pass you my word about the iron ore?
Garrick: Maren told me you'll bring ore if I pays four each. That's what she said.   [ok]
> Right. Will you pay 4 each then? I'll bring 5 when I find them.
Garrick: I don't sell iron ore, but I pay 3 coins each for it.   [ok]
> Last thing: you owe me nothing, I owe you nothing, correct?
Garrick: Right - last chance then. Three days ago, you bought one charcoal for four coins, and one bundle of nails for two.   [slip]
```
Tally: 60 villager replies. ok 28, slip 24, wrong 8. About 61 lines typed. Score 5.3.
