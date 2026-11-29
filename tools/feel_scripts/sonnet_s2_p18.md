# Playtest report: Thornwick (player "Jo")

## 1. Verdict

Talking with the villagers feels fairly natural for short exchanges. The trades, the memory across days and the message-passing mostly work. The weak spots are a failed charcoal purchase where Garrick said it was done while nothing moved, Garrick contradicting himself about what he sells, and Maren forgetting a job she had recalled the day before.

Tags over 51 villager replies: **36 ok / 10 slip / 5 wrong**. That is about one false reply in 10, and the item failure happened more than once.

**Score: 5.5 / 10**

## 2. What felt real

- Garrick, after I asked what I'd brought him the day before: "You brought three iron ore." and "You bought one charcoal for four coins yesterday. That was settled then."
- Maren on day 2: "You slept on the ground. I remember you from yesterday." This was a nice, human callback.
- Maren recalling the job when I nudged her: "Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it."
- The short, gruff blacksmith lines fit him ("near the village gate.", "no work now.").
- The give and accept buttons moved the right items and coins on the ore, herb, horseshoe and (second) charcoal deals: "Here's your 15 coins", "Here's your 20 coins", "I've sold you 1 horseshoe for 8 coins".
- The relay worked. I asked Maren to say hi to Garrick, and the game reported it passed the message on.
- Prices were consistent once stated: horseshoe 8, charcoal 4, ore bought at 3.

## 3. What felt wrong, worst first

1. **Charcoal "sale" that never happened.**
   - Me: "ok ill take it"
   - Garrick: "There."
   - My bag still had 55 coins and no charcoal.
   - Me: "i dont see the charcoal in my bag" → Garrick: "It's here."
   - Me: `/give` → "You didn't ask for anything."
   - Me: `/accept` → "It was a deal."
   - Inventory was still unchanged.
   - A real person would have handed it over, or said "that'll be 4 coins". Here he announced the deal was done three times and nothing moved. It only worked when I pushed with "bro i still got 55 coins and no charcoal. 4 coins for the bundle pls", which got "I'll sell you 1 charcoal for 4 coins. Will you take it??"

2. **Garrick contradicting his own wares.**
   - Day 1: "i only sell shoes and iron and charcoal."
   - Day 4, me: "fine. can i buy a pair of shoes" → Garrick: "I don't sell shoes."
   - Me: "u literally told me u sell shoes day 1" → Garrick: "I sell horseshoes."
   - Earlier he also said "I don't sell iron ore I buy it", which contradicts "sell ... iron".
   - A real person wouldn't flip on this. The horseshoe fix was fine, but "I don't sell shoes" was false.

3. **Maren forgetting.**
   - Day 2 she recited the herb job.
   - Day 4, me: "do u remember what i did for u on day 1" → Maren: "I don't remember what you did for me on that day."
   - Then, when prompted with "the herbs, 20 coins. u said it yesterday", she answered correctly: "3 days ago, you did a job for me...".
   - A real person doesn't lose it and regain it in one breath.
   - Also day 2: "what did i do for you yesterday" → "Hm. Let me think on that." That is a stall instead of an answer.

4. **Invented or garbled context.**
   - Maren: "did the forest road to the south treat you kindly?" I never said I came from the south. (When I corrected her, she just moved on.)
   - Maren: "Garrick hasn't told me anything about you. Will you do that?" This came right after I told her about Garrick's coins, and it is a stiff run-on.
   - Maren: "I passed your message to Garrick. Garrick hasn't told me anything about you. Yes I did." This is garbled.
   - Garrick: "Maren told me said hi." This is stiff, and he also said earlier "she hasn't spoken to me".
   - Garrick, day 3, to "does maren talk to u? she any good": "Maren hasn't told me anything about you. No, she hasn't spoken to me." He dodged the question.

5. **Non-answers.**
   - Me: "whats the deal with this village" → Garrick: "i only sell shoes and iron and charcoal."
   - Me: "can i buy some charcoal? how much" → "I don't sell iron ore, but I pay 3 coins each for it." He ignored the question I asked.
   - Me: "ill sell u my bread, 3 loaves, 2 coins each?" → "No." A real person might say why. This is minor.

## 4. Three changes that would most improve it

1. **Make the speech match the ledger.** A villager must never say "There." or "It was a deal." unless the item and coins moved. Either make a spoken "ok i'll take it" create the offer, or have the villager say "press accept to buy" and never claim completion before it happens.
2. **Pin each villager's facts: stock, prices, and what they remember.** Garrick's wares and Maren's memory of past jobs should come from the game record every turn, not be improvised. This would stop "I don't sell shoes" and "I don't remember what you did".
3. **Answer the question that was asked, and don't invent things.** Several replies answered a different question (charcoal → ore prices, village → wares). Others added things I never said (the south forest road, "Garrick hasn't told me anything about you"). Keep replies short and on topic, and don't bring in facts the player didn't give.

## Transcript

Tags are on villager replies. Player lines are as typed (`//` means a game command).

```
Jo: hey
Garrick> hey who are you  [ok]
Jo: im jo, just got here. looking for work and coin
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?  [ok]
Jo: //help   (command list shown)
Jo: where do i even get iron ore
Garrick> near the village gate.  [ok]
Jo: //inv   -> iron_ore x3, bread x3, coin x20, healing_herb x2
Jo: oh wait i already have 3 ore lol. deal, 15 coins right
Garrick> You bring it here.  [ok]
Jo: //give
Garrick> That's all of it. Here's your 15 coins. thanks.  [ok]  (ore gone, coins 35)
Jo: //inv -> bread x3, coin x35, healing_herb x2
Jo: nice thx. got any more work
Garrick> no work now.  [ok]
Jo: do you buy healing herbs
Garrick> no.  [ok]
Jo: whats the deal with this village
Garrick> i only sell shoes and iron and charcoal.  [slip]
Jo: //talk elder
Jo: hi im jo
Elder Maren> Hello. I am Maren.  [ok]
Jo: garrick gave me 15 coins for some ore. any work here?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? Garrick hasn't told me anything about you. Will you do that?  [slip]
Jo: yep i got 2 herbs on me. 20 coins yeah?
Elder Maren> You may leave them here. What brings you to Thornwick?  [ok]
Jo: //give
Elder Maren> That's all of it. Here's your 20 coins. Now, tell me, did the forest road to the south treat you kindly?  [slip]
Jo: didnt come from the south tbh, came from the east. whats thornwick like
Elder Maren> It is a small village. I have watched it for forty years.  [ok]
Jo: is there somewhere to sleep
Elder Maren> No, there is not.  [ok]
Jo: ok lol. any more jobs
Elder Maren> No, there are no more jobs for you at this time.  [ok]
Jo: //day   (day 2)
Jo: morning
Elder Maren> Morning to you. How was your night?  [ok]
Jo: slept on the ground lol. do you remember me
Elder Maren> You slept on the ground. I remember you from yesterday.  [ok]
Jo: what did i do for you yesterday
Elder Maren> Hm. Let me think on that.  [slip]
Jo: the herbs? u paid me 20
Elder Maren> Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it.  [ok]
Jo: any work today
Elder Maren> I have no work for you today.  [ok]
Jo: //talk blacksmith
Jo: yo garrick, its jo again
Garrick> Morning. What is it?  [ok]
Jo: got any work today
Garrick> No work for you today.  [ok]
Jo: what did i bring you yesterday
Garrick> You brought three iron ore.  [ok]
Jo: can i buy some charcoal? how much
Garrick> I don't sell iron ore, but I pay 3 coins each for it.  [slip]
Jo: no charcoal. u said u sell it
Garrick> I have one bundle of charcoal for four coins.  [ok]
Jo: ok ill take it
Garrick> There.  [wrong]  (inv: coin x55, no charcoal)
Jo: i dont see the charcoal in my bag
Garrick> It's here.  [wrong]
Jo: //give
Garrick> You didn't ask for anything.  [slip]
Jo: //accept
Garrick> It was a deal.  [wrong]  (inv unchanged)
Jo: bro i still got 55 coins and no charcoal. 4 coins for the bundle pls
Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it??  [ok]
Jo: //accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. It's done.  [ok]
Jo: //day   (day 3)
Jo: morning garrick
Garrick> Morning. Need anything?  [ok]
Jo: what did i buy off u yesterday
Garrick> You bought one charcoal for four coins yesterday. That was settled then.  [ok]
Jo: do u need any more ore? i can look for some
Garrick> No need for ore right now.  [ok]
Jo: does maren talk to u? she any good
Garrick> Maren hasn't told me anything about you. No, she hasn't spoken to me.  [slip]
Jo: //talk elder
Jo: hey maren, any work today?
Elder Maren> No work for you today.  [ok]
Jo: //time  (midday)    //meet  (nothing to pass on)
Jo: what do you know about garrick
Elder Maren> He is the blacksmith in Thornwick.  [ok]
Jo: can u tell him i said hi
Elder Maren> I'll tell Garrick when I see him.  [ok]
Jo: //day   (Maren told Garrick: said hi; day 4)
Jo: //talk blacksmith
Jo: did maren say anything to u
Garrick> Maren told me said hi.  [slip]
Jo: lol ok. any work today
Garrick> No work for you today.  [ok]
Jo: ill sell u my bread, 3 loaves, 2 coins each?
Garrick> No.  [slip]
Jo: fine. can i buy a pair of shoes
Garrick> I don't sell shoes.  [wrong]
Jo: u literally told me u sell shoes day 1
Garrick> I sell horseshoes.  [ok]
Jo: how much for iron then
Garrick> I don't sell iron ore I buy it for 3 coins each.  [ok]
Jo: buy horseshoes then, how much
Garrick> Horseshoe is 8 coins each.  [ok]
Jo: //inv -> bread x3, coin x51, charcoal x1
Jo: ok 1 horseshoe pls
Garrick> I've sold you 1 horseshoe for 8 coins, and it's yours now. Done.  [ok]
Jo: //talk elder
Jo: hey its jo, got a horseshoe from garrick lol. anything need doing
Elder Maren> No work for you right now.  [ok]
Jo: did garrick tell u i said hi
Elder Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. Yes I did.  [slip]
Jo: do u remember what i did for u on day 1
Elder Maren> I don't remember what you did for me on that day.  [wrong]
Jo: the herbs, 20 coins. u said it yesterday
Elder Maren> 3 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it.  [ok]
Jo: ok cool. ill check back tmrw
Elder Maren> See you then.  [ok]
Jo: //stop
```

Final count: 51 villager replies. 36 ok, 10 slip, 5 wrong. Score 5.5.


(model: nemotron-3.5-bolt:e4b; player: sonnet)
