# Playtest Report

## 1. Verdict

**Score: 4 / 10** (*It kept breaking: wrong deals, wrong memories, people mixed up.*)

Elder Maren often felt surprisingly human—she remembered my name, my background, our morning plan at the well, relayed messages, and exact herb/coin counts across three days. However, the experience as a whole kept breaking because Garrick repeatedly contradicted himself on deals and inventory, invented rewards and personal facts I never said, and refused to drop a phantom ore debt even after explicitly saying it was settled. Both villagers also regularly confused me offering them an item with me asking to buy from them.

---

## 2. What Felt Real

- **Maren remembering personal context without over-claiming:**
  - `Player>` `I'm Sam, I just moved out here after leaving my desk job in the city. what do you do as elder?`
  - `Elder Maren>` `Sam, it is good to make your acquaintance. As for my duties, I keep watch over the village and the road to the south, mostly by ensuring everyone has what they need and trying not to worry too loudly about the forest.`
  - `Player>` `got it, I'll stay off that road then. since I gave you my healing herbs yesterday, could I buy one back for five coins just in case? and do you remember what I used to do before coming here?`
  - `Elder Maren>` `Aye, you may buy that healing herb from me for five coins. As for your old work in the city, I only know that you once sat at a desk; beyond that, I have no memory of what you did there.`
- **Maren honoring a next-morning plan and recalling Day 1 details on Day 3:**
  - `Elder Maren>` `We shall meet at the well at first light tomorrow; it is there I usually begin my day.`
  - (Day 2) `Elder Maren>` `Good morning, Sam. It is a comfort to see you here as we agreed.`
  - (Day 3) `Elder Maren>` `Yes, I remember clearly; two days ago you brought me two healing herbs, and I gave you twenty coins for them. Yesterday, you bought a single herb from me for five coins.`
- **Message passing working in both directions overnight:**
  - `(Elder Maren told Garrick: Sam said please hold onto that iron dagger for Sam)`
  - `(Garrick told Elder Maren: Sam is going to check on the fence near the southern road tomorrow)`
  - `Elder Maren>` `Garrick did tell me what you said, and yes, you are going to check that fence near the southern road.`
- **Garrick noticing I kept our Day 1 afternoon appointment:**
  - `Player>` `hey, I'm back like we planned`
  - `Garrick>` `You're on time. You've got the iron in hand now?`

---

## 3. What Felt Wrong (Worst First)

1. **Phantom ore theft, fake reward, and immediate denial:**
   - `Player>` `oh, I actually have some iron ore in my bag. need any, or got any work I can help with?`
   - `Garrick>` `That's a welcome sight. You've saved me a trip to the gate for some ore; I'll keep it safe.` / `(you gave iron ore)`
   - `Player>` `wait, you just took it? haha okay, do I get anything for it or have anything for me to do?`
   - `Garrick>` `Aye, I took it from your bag while you were distracted. That's a fair trade - here is a bundle of nails for your trouble.`
   - `Player>` `uh I don't see any nails in my bag... and did you really just grab it out of my bag?`
   - `Garrick>` `No, I haven't taken your ore. I am busy at the forge; if you have work to do, tell me what it is, but there are no nails for you yet.`
   - **What a real person would have done:** Not taken ore from my bag just because I asked if he needed any; if he took it and promised nails, he would actually hand over the nails and certainly wouldn't claim seconds later that he never took the ore at all.

2. **Contradicting himself in the same reply and never letting go of a settled debt:**
   - `Player>` `yes` (buying the iron dagger on Day 1)
   - `Garrick>` `Take that blade. You have twenty coins for it, and your debt of three lumps is settled with my ten extra.`
   - (Day 2) `Player>` `didn't we already settle the ore yesterday? anyway, do you remember what the horseshoe reminded me of?`
   - `Garrick>` `I don't recall any horseshoe reminding me of anything special, but I do know we settled the ore debt from yesterday. You still need to bring me those three lumps you promised before I'll consider you done for now.`
   - (Day 3) `Player>` `alright, see you around`
   - `Garrick>` `See you, Sam. Don't be long at Maren's; I need that iron ore before day's done.`
   - **What a real person would have done:** Once the ore deal was settled (or replaced by selling the two lumps for 6 coins), he would stop demanding three lumps of ore—and he definitely wouldn't say "we settled the ore debt" and "You still need to bring me those three lumps" in back-to-back sentences.

3. **Hallucinating personal facts I never said:**
   - (Day 1) `Player>` `alright, I'll take the horseshoe for eight coins. reminds me of my grandfather's old farm back home`
   - (Day 3) `Player>` `hey, quick question — do you remember what I told you about my grandfather on my first day?`
   - `Garrick>` `That was two days ago at our first talk, not your first day here. You mentioned your grandfather is a man who knows his worth in hard work; I remember you saying that.`
   - `Player>` `uh I said he had an old farm, not that... wait, do you at least remember how much I paid for the horseshoe?`
   - `Garrick>` `You paid me eight coins for the horseshoe two days back. You're right about the farm; I remember you saying your grandfather owns an old place up near the north fields.`
   - **What a real person would have done:** Either remembered "old farm back home" or admitted he forgot, rather than inventing "knows his worth in hard work" and relocating my grandfather's farm to "the north fields," and wouldn't argue that two days ago on Day 1 wasn't my first day.

4. **Misremembering items bought and sold:**
   - `Player>` `just checking in! did Maren talk to you about me, or do you remember what I bought from you yesterday?`
   - `Garrick>` `Aye, Maren sent word from Sam to hold the dagger. I remember well; ye bought a knife, three shoes, and gave me some ore yesterday.`
   - **What a real person would have done:** Remembered that I bought one horseshoe and one iron dagger (especially after he explicitly said on Day 1, "I haven't got any knives"), and connected that the dagger Maren mentioned was the one he already sold me.

5. **Confusing who is buying and who is selling/giving:**
   - `Player>` `yeah. want to buy a loaf of bread for two coins? also, if you see Maren, could you tell her I'm going to check on the fence near the southern road tomorrow?`
   - `Garrick>` `I don't sell bread here, Sam. But I'll tell Elder Maren about the fence tomorrow.`
   - `Player>` `wait, yesterday you told me not to go down the southern road alone! is it safe enough just by the fence? also would a healing herb or bread help your stomach?`
   - `Elder Maren>` `I never told you not to go; I only worried about the road itself being treacherous near the fence. As for my stomach, a loaf of bread might help, but I have none left to sell, and a healing herb is two coins - a small price if it settles things down.`
   - **What a real person would have done:** Understood that I was offering *my* bread or healing herb to them (not asking to buy from their stock), and Maren wouldn't deny her own warning from the previous day ("I would not go down it alone if I could help it") or quote a different herb price (2 coins vs. 5 coins the day before).

6. **Confusing item-transfer feedback and arithmetic:**
   - `Player>` `/give` (to Maren, handing over 2 healing herbs)
   - `Elder Maren>` `Thank you, Sam; that is a kind gift. Please take these twenty coins as my thanks for the herbs.` / `(you gave nothing)` — even though `/inv` showed my 2 herbs were removed and 20 coins were added.
   - `Player>` `alright, I'll take the horseshoe for eight coins. reminds me of my grandfather's old farm back home`
   - `Garrick>` `Deal. That's eight coins for your horseshoe; take it and the iron.` (no iron was given).
   - `Garrick>` `I see the two lumps in your hand, but you need three to finish the job. You gave me one earlier as a gift, so bring me two more of these same size and I'll give you your fifteen coins right away.` (1 already given + 2 in hand = 3, yet he demanded two more).
   - **What a real person would have done:** Counted 1 + 2 = 3, and the game log shouldn't print `(you gave nothing)` when items actually transferred.

---

## 4. Three Changes That Would Most Improve It

1. **Separate conversation from inventory commits (or require explicit confirmation):** Never trigger `(you gave iron ore)` from a question like `"need any?"`, and fix `(you gave nothing)` so the UI log accurately reflects what actually moved in `/inv`. If an NPC mentions giving a reward (like nails), either actually add the item or prevent the model from inventing item handouts that don't happen in state.
2. **Track quest/debt state cleanly in memory so settled deals stay settled:** Once an ore quest or trade is settled or renegotiated, mark it resolved in the villager's state/records so they don't keep nagging for "three lumps" across subsequent days or contradict themselves in the same reply.
3. **Ground NPC responses in strict facts about items, prices, and direction of trade:** Include clear structured context for who owns what, exact prior purchases (1 horseshoe, 1 dagger—not "three shoes, a knife"), and whether the player is offering to give/sell vs. asking to buy, plus tell the model to say "I don't recall" instead of fabricating details like "north fields" or "knows his worth in hard work."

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

> hello
Garrick> Morning. I'm Garrick.

> what do you do around here? got anything cool for sale?
Garrick> I make horseshoes and plain iron tools; I don't sell fancy bits. My forge is always hot, but my ore runs low.

> oh, I actually have some iron ore in my bag. need any, or got any work I can help with?
Garrick> That's a welcome sight. You've saved me a trip to the gate for some ore; I'll keep it safe.
   (you gave iron ore)

> wait, you just took it? haha okay, do I get anything for it or have anything for me to do?
Garrick> Aye, I took it from your bag while you were distracted. That's a fair trade - here is a bundle of nails for your trouble.

> /inv
   you carry: iron_ore x2, bread x3, coin x20, healing_herb x2

> uh I don't see any nails in my bag... and did you really just grab it out of my bag?
Garrick> No, I haven't taken your ore. I am busy at the forge; if you have work to do, tell me what it is, but there are no nails for you yet.

> okay forget the nails. what do you have out on the table there, can I buy a knife or a horseshoe?
Garrick> That's a fine iron dagger on the table for twenty coins, but I haven't got any knives.

> twenty coins is a bit steep, how about fifteen? or a horseshoe?
Garrick> Twenty coins is the price for the dagger, and eight coins for a horseshoe. I do not sell at half-price.

> alright, I'll take the horseshoe for eight coins. reminds me of my grandfather's old farm back home
Garrick> Deal. That's eight coins for your horseshoe; take it and the iron.
   (you gave coins; you got horseshoe)

> /inv
   you carry: iron_ore x2, bread x3, coin x12, healing_herb x2, horseshoe x1

> got any errands or chores you need a hand with? also who else lives around here?
Garrick> I need three lumps of iron ore from the gate to keep this fire going; will you fetch them for fifteen coins? Besides me and Elder Maren, there are just farmers and laborers in these fields.

> I already have two lumps left in my bag, could I bring you those later tonight instead of three? or maybe Maren has one?
Garrick> You already have two lumps in your bag; bring me those three total by evening for fifteen coins. Elder Maren has none; only the fields near the gate hold ore.

> deal
Garrick> Good. You have my word then: bring me those three lumps of ore before the sun goes down, and I'll pay you fifteen coins when you've done it.

> /talk elder
   (you walk over to Elder Maren)

> hi there, nice to meet you
Elder Maren> Good morning to you. I am Elder Maren, and how might I address you?

> I'm Sam, I just moved out here after leaving my desk job in the city. what do you do as elder?
Elder Maren> Sam, it is good to make your acquaintance. As for my duties, I keep watch over the village and the road to the south, mostly by ensuring everyone has what they need and trying not to worry too loudly about the forest.

> why are you worried about the forest? also, is there anything I can do to help around the village today?
Elder Maren> The forest grows quiet too often these days, especially along the southern road. Since you are looking to help, I have one need: bring me two healing herbs for twenty coins; will you take on this task?

> sure, I'll do that. actually I have two healing herbs in my bag right now
Elder Maren> That is most generous of you, Sam. Since you have the herbs, please give them to me now, and I shall pay you twenty coins for your trouble.

> /give
   (button: give)
Elder Maren> Thank you, Sam; that is a kind gift. Please take these twenty coins as my thanks for the herbs.
   (you gave nothing)

> /inv
   you carry: iron_ore x2, bread x3, coin x32, horseshoe x1

> thanks! hey, if you bump into Garrick today, could you tell him Sam said please hold onto that iron dagger for me? also, do you sell anything or need anything else?
Elder Maren> I shall remember to tell Garrick about the iron dagger when I next see him. As for what I need or sell, I do have a loaf of bread for two coins and a healing herb for five, though my ale is gone for now.

> sounds good. could we meet tomorrow morning so you can tell me more about the southern road?
Elder Maren> That would be a pleasure, Sam. We shall meet at the well at first light tomorrow; it is there I usually begin my day.

> bye
Elder Maren> Goodbye, Sam. The road from the city was kind enough to bring you here safely, I trust?

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /talk blacksmith
   (you walk over to Garrick)

> hey, I'm back like we planned
Garrick> You're on time. You've got the iron in hand now?

> I've got two lumps here, plus the one you already took earlier, so that's three! want me to hand them over?
Garrick> Three lumps is the debt. You've got three right there, so hand them over and I'll settle your coin.

> /give
   (button: give)
Garrick> I see the two lumps in your hand, but you need three to finish the job. You gave me one earlier as a gift, so bring me two more of these same size and I'll give you your fifteen coins right away.

> /inv
   you carry: iron_ore x2, bread x3, coin x32, horseshoe x1

> seriously? first you say you didn't take my ore, now it was a gift, and I'm holding two lumps right here! one plus two is three, man. can I just give you these two for ten coins or something?
Garrick> That's not the deal. You owe me three lumps for fifteen coins, or you can sell me those two right here for six.

> fine, take these two for six coins
Garrick> There, that's six coins paid for these two lumps. They're mine now; the other lump from before was a gift, so keep it if you want.
   (you gave iron ore; you got coins)

> /inv
   you carry: bread x3, coin x38, horseshoe x1

> now I've got the coin, I'll buy that iron dagger for twenty
Garrick> Twenty coins for the dagger. Do you have the silver ready, or do you wish to talk about something else first?

> yes
Garrick> Take that blade. You have twenty coins for it, and your debt of three lumps is settled with my ten extra.
   (you gave coins; you got iron dagger)

> /inv
   you carry: bread x3, coin x18, horseshoe x1, iron_dagger x1

> /day
   (Elder Maren told Garrick: Sam said please hold onto that iron dagger for Sam)
   (next day: day 2)

> /talk elder
   (you walk over to Elder Maren)

> morning Maren, I'm here at the well like we planned
Elder Maren> Good morning, Sam. It is a comfort to see you here as we agreed.

> so what was it you wanted to tell me about the southern road? also did you end up talking to Garrick?
Elder Maren> Yes, I did speak with Garrick and he has the iron dagger you asked him to keep safe. As for the southern road, it is old and quiet, but the trees there have grown tall and watchful; I would not go down it alone if I could help it.

> got it, I'll stay off that road then. since I gave you my healing herbs yesterday, could I buy one back for five coins just in case? and do you remember what I used to do before coming here?
Elder Maren> Aye, you may buy that healing herb from me for five coins. As for your old work in the city, I only know that you once sat at a desk; beyond that, I have no memory of what you did there.

> sure
Elder Maren> Here is your herb. That makes five coins for me, paid and settled.
   (you gave coins; you got healing herb)

> /inv
   you carry: bread x3, coin x13, healing_herb x1, horseshoe x1, iron_dagger x1

> thanks. do you need anything else done today, or know if Garrick is at the forge?
Elder Maren> Garrick is likely still working near the forge to the east. As for my needs, I have no tasks left for you today; we have spoken what needed saying.

> /talk blacksmith
   (you walk over to Garrick)

> hey Garrick, how's it going today?
Garrick> Not bad, just busy with the forge like usual. You here to trade or just passin' by?

> just checking in! did Maren talk to you about me, or do you remember what I bought from you yesterday?
Garrick> Aye, Maren sent word from Sam to hold the dagger. I remember well; ye bought a knife, three shoes, and gave me some ore yesterday.

> haha I'm Sam, and I already bought the dagger from you yesterday! it was just one horseshoe and the dagger, not three shoes. got any work today or hungry for some bread?
Garrick> Sam? Right, you're Sam.

> yeah. want to buy a loaf of bread for two coins? also, if you see Maren, could you tell her I'm going to check on the fence near the southern road tomorrow?
Garrick> I don't sell bread here, Sam. But I'll tell Elder Maren about the fence tomorrow.

> I meant do you want to buy a loaf from me haha. or want any work done around the forge today?
Garrick> No bread from me, Sam. As for work, I need more ore before I can think of hiring anyone else; finish what you promised and we'll see if there's room for a hand like yours today.

> didn't we already settle the ore yesterday? anyway, do you remember what the horseshoe reminded me of?
Garrick> I don't recall any horseshoe reminding me of anything special, but I do know we settled the ore debt from yesterday. You still need to bring me those three lumps you promised before I'll consider you done for now.

> alright, catch you tomorrow
Garrick> Fair enough. See you tomorrow, Sam.

> /day
   (Garrick told Elder Maren: Sam is going to check on the fence near the southern road tomorrow)
   (next day: day 3)

> morning
Garrick> Morning, Sam. Good to see the sun's up again.

> hey, did you pass that message along to Maren? also, anything new at the forge today?
Garrick> Aye, I told Elder Maren what you said. As for new stock, I've got four horseshoes and six bundles of nails ready to sell, but the iron ore and charcoal are running low again.

> cool, glad you told her. gonna go talk to Maren
Garrick> Good, then she knows what's needed near the southern road. Head for the west side where her cottage stands; I'll keep the forge fire lit while you're gone.

> /talk elder
   (you walk over to Elder Maren)

> hey Maren, good morning
Elder Maren> Good morning to you, Sam. The well water is clear enough today, but my stomach still feels a bit heavy after that meal.

> sorry to hear that! hey, did Garrick pass along my message about what I'm doing today?
Elder Maren> Garrick did tell me what you said, and yes, you are going to check that fence near the southern road. I passed along your words to him two days ago regarding the iron dagger, so he knows your plans as well.

> wait, yesterday you told me not to go down the southern road alone! is it safe enough just by the fence? also would a healing herb or bread help your stomach?
Elder Maren> I never told you not to go; I only worried about the road itself being treacherous near the fence. As for my stomach, a loaf of bread might help, but I have none left to sell, and a healing herb is two coins - a small price if it settles things down.

> no I meant I have bread in my bag, you can have a loaf for free if your stomach hurts
Elder Maren> That is very kind of you, Sam; the bread will certainly help settle my heavy stomach. Thank you for your thoughtfulness.
   (you gave loaf of bread)

> glad it helps. by the way, do you remember how many healing herbs I brought you on my first day here, or how many coins you paid me?
Elder Maren> Yes, I remember clearly; two days ago you brought me two healing herbs, and I gave you twenty coins for them. Yesterday, you bought a single herb from me for five coins.

> wow, good memory. alright, I'll check the fence and maybe see you around later
Elder Maren> That is a fine plan, Sam; go on and mind that fence. Should your paths cross again before evening, I shall be at the well or perhaps in my cottage to the west.

> /talk blacksmith
   (you walk over to Garrick)

> hey, quick question — do you remember what I told you about my grandfather on my first day?
Garrick> That was two days ago at our first talk, not your first day here. You mentioned your grandfather is a man who knows his worth in hard work; I remember you saying that.

> uh I said he had an old farm, not that... wait, do you at least remember how much I paid for the horseshoe?
Garrick> You paid me eight coins for the horseshoe two days back. You're right about the farm; I remember you saying your grandfather owns an old place up near the north fields.

> alright, see you around
Garrick> See you, Sam. Don't be long at Maren's; I need that iron ore before day's done.

> /inv
   you carry: bread x2, coin x13, healing_herb x1, horseshoe x1, iron_dagger x1

> python play.py stop
(game over)
```
