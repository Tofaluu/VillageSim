# Playtest report: Thornwick village (player "Kit")

## 1. Verdict
Mostly it felt like real people, and the deals, items and coins were correct every time I checked `/inv`. Both villagers also remembered earlier days well. The weak spots were short, flat replies, a few times when a villager misheard whether I was buying or selling, and Maren forgetting my name. Counts: 53 villager replies, **37 ok / 14 slip / 2 wrong**. Two wrong replies in 53 is about 1 in 26. **Score: 7.5**

## 2. What felt real
- Garrick's day-2 recap: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 charcoal from me for 4 coins." This matched what happened.
- Maren's recall: "You said you were from a fishing town because you lost your boat." Her herb recap on day 3 was also right: "2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins."
- The message I asked Garrick to pass on arrived. Garrick said "I passed your message to Maren", and Maren said "Garrick told me you said hi." The game printed "(Garrick told Elder Maren: Kit said hi)" when the day rolled over.
- Haggling for a freebie got an in-character answer: "No free work here. If you want one, it's 8 coins."
- Quantities were handled correctly: "gimme 5" nails became "5 bundles of nails for 10 coins (2 each)". I paid 10 coins and got 5 nails.
- Garrick greeting me with "Yo. You back for more ore?" on day 2 felt natural.

## 3. What felt wrong, worst first
1. **Forgot my name (wrong).**
   - Me: "what's my name again lol"
   - Maren: "I do not remember your name."
   - She had been told "Kit" on day 1, and Garrick's message said "Kit said hi". A real person would say "Kit, wasn't it?". After I pushed back she said "Kit, I remember now," which was too late and sounded like she was just echoing me.
2. **Misread my counter-offer (wrong).**
   - Me: "2 each?" (for 3 bread)
   - Maren: "For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them?"
   - She turned "2 each" into "2 loaves" and put that on the buy button. After I declined and clarified ("all 3, at 2 coins each"), she said "No, I said for the three loaves I'd give you three coins total." That is flat and ignores the counter. A real person would say "1 coin each, no more" or meet me at 1.5.
3. **Buy and sell mixed up (slip).**
   - Me: "wanna buy the horseshoe? 10 coins" → Maren: "I do not sell the horseshoe."
   - Me: "wanna buy some bread? 3 of em" → Garrick: "I don't sell bread."
   - I was the one selling in both cases. The second try then worked.
4. **Contradiction on ore (slip).**
   - Garrick: "No work for you now. Need ore or charcoal?"
   - Me: "u sell ore? how much"
   - Garrick: "No, I don't sell ore. I don't know the price."
   - He offered ore, then said he doesn't sell it.
5. **Bargaining went nowhere (slip).**
   - Me: "too much. 15?"
   - Garrick: "I'll sell you 1 iron dagger for 20 coins. Will you take it?"
   - A real smith would say "no" or "18". The repeated offer sounded like a form.
6. **Odd or garbled lines (slip).**
   - "A bundle of bundle of nails is for 2 each."
   - "I passed your message to Maren. Maren hasn't told me anything about you. Aye, I did." The tail is confused.
   - Garrick's "lol i already have 3 ore on me" got "That job pays 15 coins for the 3 iron ore when all is brought." That is a dodge. A person would say "good, hand it over".
7. **Maren was stiff and dodgy (slip).**
   - She asked "What brings you to Thornwick?" right after I'd told her I came from the coast.
   - "Nothing much, just the usual life here."
   - "He is a blacksmith." (to "whats garrick like")
   - "The well offers no roof for a night's rest." (to "where can i sleep"). It doesn't answer the question.
   - After I accepted the herb job she said "Bring me two healing herbs when you have them" as if I hadn't just offered them.

## 4. Three changes that would most improve it
1. **Keep a short fact sheet on the player (name, origin, what they said) and pass it to the villager every turn**, including facts a villager hears second-hand from the other one. That would fix the forgotten name and the repeated questions.
2. **Pin down who is buying and who is selling before the villager replies**, and parse counter-offers ("2 each", "15?") into the offer. That would fix the misheard bread deals and let haggling work, or at least get a real refusal instead of a repeat.
3. **Give the villagers more to say beyond the trade**, and check their lines against their own earlier lines and stock. That would remove the "Need ore?" / "I don't sell ore" clash and the one-line dodges ("He is a blacksmith"). They need gossip, opinions, and answers to practical questions like where to sleep.

## Transcript (tags in brackets)

Day 1, Garrick
- Kit: hey. im kit, just got into town
- Garrick: Kit. You here to work or just passing through? [ok]
- Kit: work if it pays. got any jobs?
- Garrick: Bring me 3 iron ore for 15 coins. Will you do it? [Accept][Decline] [ok]
- Kit: where do i find ore
- Garrick: Near the village gate. [ok]
- Kit: /accept
- Garrick: See that you bring the 3 iron ore. [Give] [ok]
- Kit: /inv → iron_ore x3, bread x3, coin x20, healing_herb x2
- Kit: lol i already have 3 ore on me
- Garrick: That job pays 15 coins for the 3 iron ore when all is brought. [slip]
- Kit: /give
- Garrick: Thanks. You earned your 15 coins. [ok]
- Kit: /inv → bread x3, coin x35, healing_herb x2
- Kit: nice. what else you got, any food or stuff to sell?
- Garrick: I got horseshoes, iron daggers, charcoal, and nails. No food. [ok]
- Kit: how much for a dagger
- Garrick: The iron dagger costs 20 coins each. I have a few. [ok]
- Kit: too much. 15?
- Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [slip]
- Kit: nah. what about charcoal
- Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it?? [ok]
- Kit: /accept
- Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. [ok]
- Kit: /inv → bread x3, coin x31, healing_herb x2, charcoal x1
- Kit: wanna buy some bread? 3 of em
- Garrick: I don't sell bread. [slip]
- Kit: no i mean u buy them from me. 3 bread, 2 coins each?
- Garrick: No, I don't buy bread. [ok]
- Kit: ok fair. anything else need doing
- Garrick: No work for you now. [ok]
- Kit: /talk elder
- Kit: hi im kit. new here
- Maren: Hello. Where have you come from? [ok]
- Kit: from the coast, fishing town. lost my boat so came inland
- Maren: What brings you to Thornwick? [slip]
- Kit: i just told u, need work. got anything?
- Maren: I need two healing herbs brought to me for twenty coins. Will you do that? [ok]
- Kit: /accept
- Maren: Thank you. Bring me two healing herbs when you have them. [slip]
- Kit: /give
- Maren: I am grateful for these; the 20 coins is settled. [ok]
- Kit: /inv → bread x3, coin x51, charcoal x1
- Kit: easy. whats the deal with this village, anything going on?
- Maren: Nothing much, just the usual life here. [ok]
- Kit: do you want any bread? i got 3
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [ok]
- Kit: 2 each?
- Maren: For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them? [wrong]
- Kit: /decline
- Maren: Very well. [ok]
- Kit: no i meant all 3, at 2 coins each
- Maren: No, I said for the three loaves I'd give you three coins total. [slip]
- Kit: nah keep it. cya
- Maren: Goodbye. [ok]
- Kit: /day → day 2

Day 2
- Kit: morning maren, its me again
- Maren: Good morning. How is it this morning? [ok]
- Kit: good. any more herb jobs like yesterday?
- Maren: I have nothing for you now. [ok]
- Kit: do u remember where i said im from?
- Maren: You said you were from a fishing town because you lost your boat. [ok]
- Kit: /talk blacksmith
- Kit: yo garrick im back
- Garrick: Yo. You back for more ore? [ok]
- Kit: got any new work?
- Garrick: No new work right now. Just the forge. [ok]
- Kit: what did i bring u yesterday and what did u pay me
- Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 charcoal from me for 4 coins. [ok]
- Kit: how much for nails
- Garrick: A bundle of bundle of nails is for 2 coins each. [slip]
- Kit: gimme 5
- Garrick: I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them? [ok]
- Kit: /accept
- Garrick: I've sold you 5 bundles of nails for 10 coins (2 each), and it's yours now. Done. [ok]
- Kit: /inv → bread x3, coin x41, charcoal x1, nails x5
- Kit: can u buy my nails back for 3 each lol
- Garrick: No, I won't buy them back for that. [ok]
- Kit: haha fair. can i have a free horseshoe, i helped u out
- Garrick: No free work here. If you want one, it's 8 coins. [ok]
- Kit: ok 1 horseshoe
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it?? [ok]
- Kit: /accept
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. [ok]
- Kit: /inv → bread x3, coin x33, charcoal x1, nails x5, horseshoe x1
- Kit: tell maren i said hi
- Garrick: I will tell Elder Maren that you said hi when I see her next. [ok]
- Kit: /day → "(Garrick told Elder Maren: Kit said hi)" day 3

Day 3
- Kit: garrick its day 3, did u tell maren?
- Garrick: I passed your message to Maren. Maren hasn't told me anything about you. Aye, I did. [slip]
- Kit: any work today?
- Garrick: No work for you now. Need ore or charcoal? [slip]
- Kit: u sell ore? how much
- Garrick: No, I don't sell ore. I don't know the price. [slip]
- Kit: /talk elder
- Kit: hey maren, garrick pass on my hi?
- Maren: Garrick told me you said hi. [ok]
- Kit: cool. any work? i got nails and a horseshoe too
- Maren: I have no work for you at this time. [ok]
- Kit: wanna buy the horseshoe? 10 coins
- Maren: I do not sell the horseshoe. [slip]
- Kit: no i mean u buy it from me
- Maren: No, I will not buy it. [ok]
- Kit: ok ok. sell me a healing herb then
- Maren: I'll sell you 1 healing herb for 5 coins. Will you take it?? [ok]
- Kit: /accept
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled. [ok]
- Kit: /inv → bread x3, coin x28, healing_herb x1, charcoal x1, nails x5, horseshoe x1
- Kit: so how much did i get for the herbs the other day
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins. [ok]
- Kit: whats garrick like
- Maren: He is a blacksmith. [slip]
- Kit: where can i sleep tonight
- Maren: The well offers no roof for a night's rest. [slip]
- Kit: what's my name again lol
- Maren: I do not remember your name. [wrong]
- Kit: its kit. u literally said garrick told u
- Maren: Kit, I remember now. [slip]
- Kit: stop → (game over)

Totals: 53 replies, 37 ok / 14 slip / 2 wrong. I typed about 65 lines, counting /commands.


(model: nemotron-lean; player: sonnet)
