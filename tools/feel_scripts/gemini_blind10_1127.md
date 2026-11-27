# Playtest Report

## 1. Verdict & Score

**Score: 4** (*It kept breaking: wrong deals, wrong memories, people mixed up.*)

On a good turn, the villagers sound grounded and distinct—pushing back on haggles, tracking stock, and even remembering yesterday's sharp words. In practice, however, the illusion broke repeatedly on what actually happened: Maren twice forced through trades while I was still arguing, underpaid me for multi-item deals, and denied transactions seconds after taking my items, while both villagers muddled messages, math, and who owed or sold what to whom.

---

## 2. What Felt Real

- **Short, firm haggling:**
  - Me: `15? make it 20, got three right here`
    `Garrick> If you want twenty, go sell it somewhere else.`
  - Me: `17 then? take it or leave it`
    `Garrick> Seventeen? I don't bargain.`
  - Me: `i'm selling charcoal, not buying. need a bundle? 5 coins`
    `Garrick> Charcoal costs me two coins.`
- **Emotional continuity across days:** After I snapped at Maren on Day 2 (`stop wasting my time`), she brought it up unprompted on Day 3 while trading:
  - `Elder Maren> There you have it, a fresh loaf for two coins. I am glad we could settle that, though my heart still feels heavy from yesterday's words.`
- **Accurate recall of most past trades and boundaries:**
  - `Elder Maren> And yes, I remember our dealings from yesterday; you brought me two herbs as promised, and you bought one from me yourself.`
  - `Garrick> You brought me three ores for fifteen coins, I sold you a bundle of nails for two, and you bought one horseshoe for eight.`
  - `Garrick> As for the horseshoe, I cannot hold it until tomorrow; come back with eight coins whenever you have them.`
- **Logical role/inventory awareness:**
  - `Elder Maren> I am sorry, but I do not need any charcoal; perhaps the blacksmith Garrick would know what to do with it.`
  - `Garrick> I do not have any charcoal left, nor do I sell bread.` (after selling me his last bundle of charcoal on Day 1)

---

## 3. What Felt Wrong (Worst First)

1. **Unconsented trades and wrong multi-item payouts (Maren, Day 3 & Day 2):**
   - **Quote (Day 3):**
     - `Elder Maren> Since you have offered two loaves for three coins, my offer stands at two coins for each loaf.`
     - Me: `wait, you'll pay 2 coins EACH? fine, deal, 4 coins for 2 loaves`
     - Me: `/give`
     - `Elder Maren> That is a fair price. Here are your two coins, and those two loaves are now mine to eat.`
     - `(you gave loaf of bread; you got coins)` (`bread` dropped from 4 to 2, `coin` only went from 44 to 46)
     - Me: `well? pay up the 2 coins or give one loaf back`
     - `Elder Maren> That is not right; I gave you two coins for both loaves as we agreed. The deal is settled, so there is nothing more to pay or return.`
     - `(you gave loaf of bread; you got coins)` (`bread` dropped from 2 to 0, `coin` went from 46 to 48)
   - **What a real person would have done:** Paid 4 coins for 2 loaves at 2 coins each—and certainly wouldn't have snatched the other two loaves out of my bag while I was arguing about being shortchanged.
   - **Quote (Day 2):**
     - `Elder Maren> And yes, I would like to buy one of your healing herbs for two coins; shall we make that deal?`
     - Me: `two coins?! you charged me 5 yesterday. give me 6`
     - `Elder Maren> Since we have made our deal and you have handed over your herbs, consider this transaction finished and settled.`
     - `(you gave healing herb; you got coins)` (`healing_herb` vanished, `coin` went from 46 to 48)
   - **What a real person would have done:** Counter-offered or refused to pay 6—not treated a flat rejection (`two coins?! ... give me 6`) as an accepted deal and taken the herb for 2 coins.

2. **Immediate amnesia / denial after a transaction (Maren, Day 2):**
   - **Quote:**
     - Me: `check your hands, you ALREADY took it and only paid me 2 coins. you owe me 3 more`
     - `Elder Maren> You are looking at the wrong hands; I have not taken any of your herbs yet. The price for one healing herb is five coins, so three would be fifteen.`
   - **What a real person would have done:** Looked at the herb they literally just took seconds earlier (and understood "you owe me 3 more [coins]" in context instead of thinking I was buying 3 herbs).

3. **Broken villager-to-villager message recall and who-said-what confusion (Day 2 & Day 3):**
   - **Quote (Maren, Day 2, right after `(Garrick told Elder Maren: the traveller got healing herbs to sell)`):**
     - Me: `morning. garrick pass along my message?`
     - `Elder Maren> Yes, Garrick saw me this morning and I gave him your word that you want ironwork done tomorrow. He seemed pleased enough when he heard it, though he is busy at the forge now.`
     - Me: `no, the message i gave HIM for YOU. did he tell you anything?`
     - `Elder Maren> Ah, my mistake. No, I have not seen any message from you meant for me this morning, and Garrick has said nothing to me about it.`
     - Me: `he didn't tell you i had healing herbs to sell? anyway, remember our deals yesterday?`
     - `Elder Maren> Yes, Garrick told me you have healing herbs to sell.`
   - **Quote (Maren, Day 3, right after `(Garrick told Elder Maren: the traveller is owed 3 coins for an herb)`):**
     - Me: `morning. hear from garrick about my 3 coins? got any work today?`
     - `Elder Maren> Good morning to you. Garrick has his word on those three coins, though I must tell you plainly that I have no work for you today.`
     - Me: `garrick told YOU that YOU owe me 3 coins. paying up or not?`
     - `Elder Maren> As for any work today, there is none to offer in this village.`
   - **Quote (Garrick, Day 2, right after `(Elder Maren told Garrick: the traveller is looking for iron work tomorrow)`):**
     - Me: `morning. maren give you my message?`
     - `Garrick> Aye, Maren received your note. She says you're wanted at the forge for some iron work tomorrow.`
   - **What a real person would have done:** Maren wouldn't deny a message and then immediately claim she heard it once prompted, nor shift her own 3-coin debt back onto Garrick or dodge a direct question. Garrick wouldn't think *Maren* wants me at *his* forge, or keep calling Day 2 "tomorrow" when the message was from Day 1.

4. **Mixed-up history and wrong identity (Garrick, Day 2 & Day 3):**
   - **Quote (Day 2):**
     - Me: `today IS tomorrow. i'm here now. got iron work for me or not?`
     - `Garrick> There's no iron job waiting for you right this moment. The last load of ore was taken yesterday by a traveller, and I'm short on everything else today.`
     - Me: `that was ME yesterday, and i didn't take ore, i brought you 3 iron ore for 15 coins. remember?`
     - `Garrick> That was you? Then I am glad to hear it, stranger.`
   - **Quote (Day 3):**
     - `Garrick> As for charcoal, I don't recall selling any to you today.` (forgot our Day 1 charcoal purchase)
   - **What a real person would have done:** Remembered that I *delivered* 3 ore to him yesterday (not *took* ore from him), recognized the person he traded with yesterday, and remembered selling his last bundle of charcoal on Day 1.

5. **Broken price math & incoherent market prices (Garrick Day 2, Maren Day 1):**
   - **Quote (Garrick, Day 2):**
     - `Garrick> If you want to see my wares, a horseshoe costs eight coins, an iron dagger twenty, or a bundle of nails is two.`
     - Me: `no, i'm selling YOU charcoal. forget it, ill keep it. how about nails + horseshoe, 9 coins for both?`
     - `Garrick> Nine coins does not cover either item alone.`
   - **Quote (Maren, Day 1):** Paid me 20 coins for 2 healing herbs (`10 coins each`) due to `"a shortness at the healer's place"`, then immediately offered to sell me `"my last herb"` for 5 coins (`Elder Maren> I have a single healing herb for five coins; would you care to take it?`).
   - **What a real person would have done:** Said "9 doesn't cover both—8 and 2 is 10", not claimed 9 doesn't cover an 8-coin or 2-coin item alone. And an elder desperate enough to pay 10 coins per herb wouldn't turn around and sell a herb she already had for 5 coins.

6. **Buyer/seller direction errors and awkward phrasing:**
   - **Quotes:**
     - Me: `sell any tools or blades? or buy bread` -> `Garrick> I don't have any bread to sell.`
     - Me: `3 coins, take it or leave it` (selling charcoal) -> `Garrick> Charcoal is two coins to me. Do you have that much?`
     - `Elder Maren> you have my last herb for five coins, and here is your payment.` (when I paid her)
     - `Garrick> Here's your bundle of charcoal, and those are your four coins.` (when I paid him)
     - `Garrick> Coins in my hand, horseshoe off your belt.` (when I bought the horseshoe from him)
     - `Elder Maren> I am glad to see you again, though I wonder if the forest road to the south was gentle with you on your way in?` (said right after `/give` mid-conversation on my very first visit)
   - **What a real person would have done:** Kept straight who is giving items and who is paying coins, and not welcomed someone "again" mid-transaction.

---

## 4. Three Changes That Would Most Improve It

1. **Separate deal-agreement from item transfer, and enforce exact unit math in code.** Never let the model trigger `(you gave ...; you got ...)` on a counter-offer, rejection, or argument—require an explicit `/accept` or unambiguous agreement, and multiply `quantity × unit_price` deterministically so selling 2 loaves at 2 coins each actually pays 4 coins instead of 2.
2. **Fix the villager memory/message injection so villagers know *who* did *what*, *when*, and in *which direction*.** Clearly distinguish "player delivered 3 ore to Garrick" vs "Garrick gave ore", "Garrick told Maren: ..." vs "Maren told Garrick: ...", and resolve relative dates ("tomorrow" said on Day 1 = "today" on Day 2) before feeding them to the model.
3. **Give each villager explicit buy vs. sell roles and consistent price tables.** Both villagers confused "buy X [from me]" with "do you sell X", reversed payment phrasing ("here is your payment" when receiving coins), and quoted nonsensical numbers (buying herbs for 10 then selling for 5; saying 9 doesn't cover 8 or 2). Separating buy-from-player and sell-to-player offers in the prompt/UI would eliminate half the weirdest breaks.

---

## 5. Full Session Transcript

```text
> python play.py start blacksmith
== Garrick (qwen3.5:9b-q4_K_M). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> got work?
Garrick> Yes, I've got one job. Go find three pieces of iron ore for me and drop them at my forge; I'll pay you fifteen coins when you're done.

> 15? make it 20, got three right here
Garrick> If you want twenty, go sell it somewhere else.

> 17 then? take it or leave it
Garrick> Seventeen? I don't bargain.

> fine, 15. here's the 3 ore
Garrick> Thanks. You were right on time, so I owe you fifteen coins - here.
   (you gave iron ore; you got coins)

> /inv
   you carry: bread x3, coin x35, healing_herb x2

> got more work? or anything to buy
Garrick> No other work, and I'm short on ore myself. You can find what you need at the gate.

> sell any tools or blades? or buy bread
Garrick> I sell horseshoes, nails, daggers, and charcoal; I don't have any bread to sell.

> not buying bread from you, selling it. how much for a dagger
Garrick> I've got two daggers, each for twenty coins. Do you want one?

> 20 is steep. 15 and a loaf of bread?
Garrick> I do not sell bread, and I cannot buy any from you. The dagger is twenty coins, no less.

> nah too pricey. how much for charcoal
Garrick> Charcoal is 4 coins each, but I only have one bundle left. If you need more, go to the gate where you can find some yourself.

> ill take the charcoal for 4
Garrick> Got it. Here's your bundle of charcoal, and those are your four coins.
   (you gave coins; you got charcoal)

> /inv
   you carry: bread x3, coin x31, healing_herb x2, charcoal x1

> tell maren i got healing herbs to sell
Garrick> Agreed. I'll tell Elder Maren about the healing herbs the next time I see her.

> /talk elder
   (you walk over to Elder Maren)

> got work?
Elder Maren> Yes, there is work, but I need two healing herbs from near my cottage or the gate to fix a shortness at the healer's place. Will you fetch those 2 healing herbs for me in exchange for 20 coins?

> make it 25, i got 2 right here
Elder Maren> Twenty-five coins? I cannot give that much.

> /accept
   (button: accept)
Elder Maren> That is kind of you to agree. Please bring those two healing herbs to me before the sun climbs too high, and I shall give you twenty coins.

> /give
   (button: give)
Elder Maren> Thank you, that is very kind of you; here are your twenty coins since the task is done. I am glad to see you again, though I wonder if the forest road to the south was gentle with you on your way in?
   (you gave healing herb; you got coins)

> /inv
   you carry: bread x3, coin x51, charcoal x1

> never mind the road. what do you sell, or got more work?
Elder Maren> I sell bread for two coins and healing herbs for five, but I have no ale left today. As for more work, I am afraid that is all I can offer at this time.

> you sell herbs for 5? sell me two then, ill pay 10
Elder Maren> I have a single healing herb for five coins; would you care to take it?

> you just paid me 10 each for herbs and now sell one for 5? weird, but ill buy it
Elder Maren> That is settled then; you have my last herb for five coins, and here is your payment. I hope that will be enough to see you through the day.
   (you gave coins; you got healing herb)

> /inv
   you carry: bread x3, coin x46, healing_herb x1, charcoal x1

> want to buy charcoal or bread?
Elder Maren> I do not sell charcoal, but I have a loaf of bread for two coins if you wish to take it; would you like that?

> /decline
   (button: decline)
Elder Maren> That is perfectly fine, there is no need to rush when the morning is still so fresh. If you ever need something from me again, I will be at the well or in my cottage west of the square.

> i meant i want to SELL you charcoal, 5 coins
Elder Maren> I am sorry, but I do not need any charcoal; perhaps the blacksmith Garrick would know what to do with it.

> alright. tell garrick i'm looking for iron work tomorrow
Elder Maren> That is agreed; I shall tell the blacksmith Garrick that you are looking for iron work tomorrow.

> /day
   (Elder Maren told Garrick: the traveller is looking for iron work tomorrow)
   (Garrick told Elder Maren: the traveller got healing herbs to sell)
   (next day: day 2)

> morning. garrick pass along my message?
Elder Maren> Yes, Garrick saw me this morning and I gave him your word that you want ironwork done tomorrow. He seemed pleased enough when he heard it, though he is busy at the forge now.

> no, the message i gave HIM for YOU. did he tell you anything?
Elder Maren> Ah, my mistake. No, I have not seen any message from you meant for me this morning, and Garrick has said nothing to me about it.

> he didn't tell you i had healing herbs to sell? anyway, remember our deals yesterday?
Elder Maren> Yes, Garrick told me you have healing herbs to sell. And yes, I remember our dealings from yesterday; you brought me two herbs as promised, and you bought one from me yourself.

> you literally just said he told you nothing. stop wasting my time. got any work or want to buy my herb?
Elder Maren> Garrick did tell me, I am sorry for the confusion. And yes, I would like to buy one of your healing herbs for two coins; shall we make that deal?

> two coins?! you charged me 5 yesterday. give me 6
Elder Maren> Since we have made our deal and you have handed over your herbs, consider this transaction finished and settled.
   (you gave healing herb; you got coins)

> /inv
   you carry: bread x3, coin x48, charcoal x1

> hey i didn't agree to 2! you just took my herb and paid 2 coins. give me 4 more or give it back
Elder Maren> I have not taken your herb without payment. The price for a healing herb is five coins, as I offered yesterday; take that or keep your herb.

> check your hands, you ALREADY took it and only paid me 2 coins. you owe me 3 more
Elder Maren> You are looking at the wrong hands; I have not taken any of your herbs yet. The price for one healing herb is five coins, so three would be fifteen.

> whatever, forget it. bye
Elder Maren> Very well, then.

> /talk blacksmith
   (you walk over to Garrick)

> morning. maren give you my message?
Garrick> Aye, Maren received your note. She says you're wanted at the forge for some iron work tomorrow.

> today IS tomorrow. i'm here now. got iron work for me or not?
Garrick> There's no iron job waiting for you right this moment. The last load of ore was taken yesterday by a traveller, and I'm short on everything else today.

> that was ME yesterday, and i didn't take ore, i brought you 3 iron ore for 15 coins. remember?
Garrick> That was you? Then I am glad to hear it, stranger.

> yeah well. want to buy charcoal or bread? or what do you have for sale today
Garrick> I do not have any charcoal left, nor do I sell bread. If you want to see my wares, a horseshoe costs eight coins, an iron dagger twenty, or a bundle of nails is two.

> i'm selling charcoal, not buying. need a bundle? 5 coins
Garrick> Charcoal costs me two coins.

> 3 coins, take it or leave it
Garrick> Charcoal is two coins to me. Do you have that much?

> no, i'm selling YOU charcoal. forget it, ill keep it. how about nails + horseshoe, 9 coins for both?
Garrick> Nine coins does not cover either item alone.

> 8 for horseshoe, 2 for nails, that's 10 total. how does 9 not cover either one alone? check your math
Garrick> I do not need to check my math. A horseshoe is eight coins, and nails are two coins.

> fine, give me a bundle of nails for 2 coins
Garrick> Two coins for the nails. You want them?

> /accept
   (button: accept)
Garrick> You have your nails, I have your two coins. That's settled.
   (you gave coins; you got bundle of nails)

> /inv
   you carry: bread x3, coin x46, charcoal x1, nails x1

> /time
   (it is now midday)

> hold a horseshoe for me, ill pay 8 coins tomorrow
Garrick> I cannot hold your horseshoe until tomorrow.

> fine. tell maren she owes me 3 coins for that herb
Garrick> I will pass that word on to Maren myself. As for the horseshoe, I cannot hold it until tomorrow; come back with eight coins whenever you have them.

> /time
   (it is now afternoon)

> /talk elder
   (you walk over to Elder Maren)

> still got bread for 2 coins?
Elder Maren> Yes, I still have a loaf left for two coins; would you say you are willing to take it at that price?

> 1 coin
Elder Maren> That is not my price for a loaf, which stands at two coins; will you give me those two coins or go without?

> take it out of the 3 coins you owe me from that herb
Elder Maren> You misunderstand; I owe you nothing for herbs, as that work was finished and paid yesterday. If you wish to buy my bread, it costs two coins, or if you want the herb I offered, it is five.

> nah forget the bread. see you tomorrow
Elder Maren> Good day to you then; I shall take my air on the east side of the square until we cross paths again.

> /day
   (Garrick told Elder Maren: the traveller is owed 3 coins for an herb)
   (next day: day 3)

> morning. hear from garrick about my 3 coins? got any work today?
Elder Maren> Good morning to you. Garrick has his word on those three coins, though I must tell you plainly that I have no work for you today.

> garrick told YOU that YOU owe me 3 coins. paying up or not?
Elder Maren> As for any work today, there is none to offer in this village.

> fine, forget it. sell me a loaf of bread for 2 coins
Elder Maren> Aye, a loaf for two coins is my price. Will that do for you?

> /accept
   (button: accept)
Elder Maren> There you have it, a fresh loaf for two coins. I am glad we could settle that, though my heart still feels heavy from yesterday's words.
   (you gave coins; you got loaf of bread)

> /inv
   you carry: bread x4, coin x44, charcoal x1, nails x1

> what do you buy from travellers?
Elder Maren> I mostly buy healing herbs when I can spare two coins for them, or a loaf of bread if you are looking to sell. What else brings you to the well this morning?

> sorry about yesterday. ill sell you 2 loaves of bread, 3 coins total?
Elder Maren> I do not buy loaves for three coins, nor do I sell them for that price; a single loaf costs two coins. Since you have offered two loaves for three coins, my offer stands at two coins for each loaf.

> wait, you'll pay 2 coins EACH? fine, deal, 4 coins for 2 loaves
Elder Maren> Is that agreement enough for you?

> /inv
   you carry: bread x4, coin x44, charcoal x1, nails x1

> /give
   (button: give)
Elder Maren> That is a fair price. Here are your two coins, and those two loaves are now mine to eat.
   (you gave loaf of bread; you got coins)

> /inv
   you carry: bread x2, coin x46, charcoal x1, nails x1

> hold on! you took TWO loaves and only gave me TWO coins! you said two coins EACH, you owe me 2 more coins
Elder Maren> Hm. Let me think on that.

> well? pay up the 2 coins or give one loaf back
Elder Maren> That is not right; I gave you two coins for both loaves as we agreed. The deal is settled, so there is nothing more to pay or return.
   (you gave loaf of bread; you got coins)

> /inv
   you carry: coin x48, charcoal x1, nails x1

> you just took my other two loaves too! done trading with you
Elder Maren> If we cannot agree on the price, then I will simply hold these two loaves and offer them to others who wish to buy at my fair rate of two coins each.

> /talk blacksmith
   (you walk over to Garrick)

> hey. got any iron work today or still short?
Garrick> No extra jobs right now. I'm pretty short on ore anyway, so even if I had work, there's nothing to make it with today.

> alright. remember what we traded the last two days? anyway, ill take a horseshoe for 8
Garrick> Yes, this one costs eight coins. Is that something you'd like to carry off?

> /accept
   (button: accept)
Garrick> Coins in my hand, horseshoe off your belt. Deal's settled.
   (you gave coins; you got horseshoe)

> /inv
   you carry: coin x40, charcoal x1, nails x1, horseshoe x1

> remember our deals from day 1 and 2?
Garrick> You brought me three ores for fifteen coins, I sold you a bundle of nails for two, and you bought one horseshoe for eight. As for charcoal, I don't recall selling any to you today.

> charcoal was day 1, 4 coins. anyway, moving on. bye
Garrick> See you around. Take care of that horseshoe.

> python play.py stop
(game over)
```
