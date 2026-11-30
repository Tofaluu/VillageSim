# Playtest report: Thornwick, played as "Jake" (fast, casual, lowercase)

## 1. Verdict

The villagers handle the basics well. Prices, trades, jobs, coins and inventory were all right every time I checked `/inv`, and they remembered past deals correctly over five days. What breaks the illusion is the odd wording. Villagers repeat the same canned line when I haggle or push, they give garbled half-sentences, they say "Goodbye" for no reason, and in one case Maren thanked me for an item I never handed over. I was impatient, and the villagers often didn't answer the question I asked.

**Tags (67 villager replies): ok 49 / slip 16 / wrong 2.**
**Score: 7.5.** About 1 wrong reply in 33 would score higher on the scale. I pulled it down because 16 slips is a lot, and one of the wrongs involved an item. The game also never gave me a way to find ore, so the job I accepted was stuck.

## 2. What felt real

- Garrick's straight price list: "Horseshoes for eight coins, daggers for twenty, charcoal for four, and nails for two."
- Garrick on stock: "I've only 1 charcoal left, not 2; that's 4 coins for it." I asked for 2 and he corrected me.
- Maren and my own herbs. I asked about ore, and she offered "a job for you to bring me 2 healing herbs for 20 coins". I happened to be carrying exactly 2. The give and payout worked, and `/inv` matched.
- Messages carried between villagers. I told Maren about Garrick's ore job, the `/day` log showed "Elder Maren told Garrick: Jake will get 3 iron ore for 15 coins", and next morning Garrick said "Maren told me you'll get three iron ore for fifteen coins." The "tell maren i said hi" message also arrived.
- Memory over days:
  - Garrick: "You bought two bundles of nails from me yesterday for four coins."
  - Maren: "4 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins." This was right on the numbers and the day count.
  - Maren: "I do not remember what you did yesterday. I recall you bringing two healing herbs for me two days ago." This was honest and accurate.
- Maren's "The village gate is to the south from here."
- Short human lines such as "Right." after a decline, and "See that the ore comes soon."

## 3. What felt wrong, worst first

**1. Maren thanks me for something I never gave.**
- Me: "ok. i got a horseshoe, want it?"
- Maren> "Very well." (this was for the declined offer) and then "Thank you for the horseshoe."
- `/inv` still showed the horseshoe. A real person would say "Not much use to me, but thanks for asking." Here she acted as if a trade had happened. When I said "i didnt give u anything lol", she just said "No, I do not want the horseshoe," with no acknowledgment of the mistake.

**2. The day-change log says one thing and Maren says another.**
- The `/day` log said "Elder Maren told Garrick: Jake will get 3 iron ore for 15 coins."
- Me: "its jake lol. did u see garrick"
- Maren> "You told me your name is Jake. No, I have not seen Garrick this morn."
- A real person would say "Yes, I passed your word on to him." The game moved the message, but the villager denied it.
- The same morning she greeted me with "You are from new in town, and you are here for work and coin." That is garbled, and she didn't know my name until I said it again.

**3. Garrick won't answer, and loops.**
- Me: "can i cancel it then. give me something easier"
- Garrick> "3 days ago, you sold me 3 iron ore for 9 coins, you agreed to bring me 3 iron ore and you bought 1 horseshoe from me for 8 coins; yesterday, you bought 1 charcoal from me for 4 coins."
- Me: "ok ok. so cancel or not". He sent the identical paragraph again. Only on the third push did he say "You agreed to bring 3 iron ore." A real person would say "No, a deal's a deal" or "Fine, forget it." He never said whether the job could be cancelled.

**4. Haggling is ignored and the offer is repeated word for word.**
- Me: "4 each?" for my ore. Garrick> "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?"
- Me: "15?" for the dagger. Garrick> "I'll sell you 1 iron dagger for 20 coins. Will you take it??"
- Maren did the same when I said "lol u sold it 5. 4?" about my herb: "I offered two coins for your one healing herb."
- Nobody ever said "no, 20 is my price" or "meet you at 18". Prices felt like a vending machine.

**5. Garbled or contradictory sentences.**
- Me: "can i just buy 3 ore off u then n hand it back lol". Garrick> "I don't sell iron ore you buy it for 3 coins each but the job pays more for the whole lot."
- Me: "do i owe u anything for the horseshoe". Garrick> "No you do not owe for the horseshoe the 8 coins each." It then put up an Accept/Decline for a sale I hadn't asked for.
- Me: "ok but where is the ore. mine? river?". Garrick> "It's near the village gate for the 3 iron ore and you get 15 coins when you bring the whole lot."
- Me: "lol i just sold u 3. where do i find more". Garrick> "Thanks. Bring me 3 iron ore." It doesn't answer, and "Thanks" is out of place.

**6. Sudden "Goodbye".**
- Me: "back. no ore yet sry" (first line on day 3). Garrick> "Goodbye."
- Me: "lol what, i just got here. garrick?" Garrick> "I meant farewell." This is the moment I most felt I was talking to a program.

**7. Questions misread.**
- Me: "whats the horseshoe worth if i sell back". Garrick offered to sell me another horseshoe for 8. When I clarified he said "Right." and offered 4, which was fine.
- Me: "can i /time and go dig there or nah". Maren> "I have no tasks for you at this time." It's a dodge.
- Maren said "Thank you. Bring me the two healing herbs when you are done" right after I accepted. It was fine, but a bit stiff since I had said I was carrying them.

**8. A stuck quest, as a design problem.** Both villagers said ore is "near the village gate", and Maren said the gate is south. I never found a way to go there, and `/time` did nothing. I held a job I could not finish for four days. Garrick also said he wouldn't sell me ore.

## 4. Three changes that would help most

1. **Handle haggling and pushback.** When I counter-offer, answer it ("no, 20 firm", or "18 and I throw in nails") rather than reprinting the offer. When I ask the same thing twice, say something different ("I told you, ...") instead of the same paragraph.
2. **Don't narrate a trade or a gift that didn't happen.** Check the villager's line against what actually changed before it is shown. The cases I hit were "Thank you for the horseshoe", Maren saying she hadn't seen Garrick after the log showed she told him, and unprompted Accept/Decline buttons.
3. **Make the replies fit the question.** Questions like "where is the ore", "can i cancel" and "what do I owe" got paraphrases of the job text or a full history dump. Short, direct answers would fit how fast players type. Also stop the stray "Goodbye" and other greeting and farewell lines at odd moments. Give the player a way to reach the ore, or let the villager say plainly that nobody knows.

---

## Transcript (tags in brackets after each villager reply)

```
(start blacksmith)
YOU: yo, im jake. just got here, whats for sale
Garrick> Horseshoes for eight coins, daggers for twenty, charcoal for four, and nails for two.  [ok]
YOU: /help   /inv   -> carry: iron_ore x3, bread x3, coin x20, healing_herb x2
YOU: i got 3 iron ore, u buy that?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [Accept][Decline]  [ok]
YOU: 4 each?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [Accept][Decline]  [slip]
YOU: /accept
Garrick> You've sold me 3 iron ore, and here's your 9 coins (3 each).  [ok]   (inv: coin x29, ore gone)
YOU: any work going? i need coin
Garrick> Bring me 3 iron ore for 15 coins. Will you do it? [Accept][Decline]  [ok]
YOU: lol i just sold u 3. where do i find more
Garrick> Thanks. Bring me 3 iron ore.  [slip]
YOU: ok but where is the ore. mine? river?
Garrick> It's near the village gate for the 3 iron ore and you get 15 coins when you bring the whole lot.  [slip]
YOU: /accept
Garrick> You have the job to bring me 3 iron ore for 15 coins.  [ok]
YOU: buy a horseshoe pls
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it? [Accept][Decline]  [ok]
YOU: /accept
Garrick> I've sold you 1 horseshoe for 8 coins, and it's yours now. Done.  [ok]   (inv correct: coin x21)
YOU: whats the deal with ur ore job again
Garrick> The job is for 3 iron ore and you get 15 coins when you bring the whole lot.  [ok]
YOU: /talk elder
YOU: hi im jake, new in town
Maren> Hello. What brings you to Thornwick?  [ok]
YOU: just looking for work n coin. any ore around here?
Maren> There is iron ore near the village gate, but I have a job for you to bring me 2 healing herbs for 20 coins. Will you do it? [Accept][Decline]  [ok]
YOU: /accept
Maren> Thank you. Bring me the two healing herbs when you are done. [Give]  [slip]
YOU: i have 2 herbs rn
Maren> The job asks for two healing herbs and pays you 20 coins for the lot. [Give]  [ok]
YOU: /give
Maren> That's all of it. Here's your 20 coins. I am grateful for this.  [ok]   (inv: coin x41)
YOU: easy. anything else u need?
Maren> I have some bread and a healing herb if you are interested.  [ok]
YOU: how much for the herb
Maren> Healing herb is 5 coins each. [Accept][Decline]  [ok]
YOU: /accept
Maren> I've sold you 1 healing herb for 5 coins, and it's yours now.  [ok]   (inv correct: coin x36)
YOU: who's garrick, the smith? is he ok to deal with
Maren> He is the blacksmith, and he is steady as you please.  [ok]
YOU: he wants 3 iron ore for 15 coin, tell him i'll get it
Maren> I'll tell Garrick you will get 3 iron ore for 15 coins when I see him. I will tell Garrick about that when I see him next.  [slip]
YOU: /day   -> (Elder Maren told Garrick: Jake will get 3 iron ore for 15 coins) (day 2)
YOU: morning maren. remember me?
Maren> Good morning to you. You are from new in town, and you are here for work and coin.  [slip]
YOU: its jake lol. did u see garrick
Maren> You told me your name is Jake. No, I have not seen Garrick this morn.  [wrong]
YOU: /talk blacksmith
YOU: hey garrick, jake again. maren say anything?
Garrick> Hey. Maren told me you'll get three iron ore for fifteen coins.  [ok]
YOU: yea. where do i actually get ore tho
Garrick> Get it near the village gate. The job is for 3 iron ore and the pay is 15 coins.  [ok]
YOU: /inv  /time  -> it is now midday
YOU: can i just buy 3 ore off u then n hand it back lol
Garrick> I don't sell iron ore you buy it for 3 coins each but the job pays more for the whole lot.  [slip]
YOU: sell me the bread u have? nah i got bread. whats the horseshoe worth if i sell back
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it? [Accept][Decline]  [slip]
YOU: /decline
Garrick> Right.  [ok]
YOU: no i mean buy mine. my horseshoe
Garrick> For your 1 horseshoe I'd give you 4 coins. Will you sell it? [Accept][Decline]  [ok]
YOU: nah keep it. got any dagger deal
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it?? [Accept][Decline]  [ok]
YOU: 15?
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it?? [Accept][Decline]  [slip]
YOU: /decline
Garrick> Right.  [ok]
YOU: ok ill think abt it. gonna look for ore
Garrick> See that the ore comes soon.  [ok]
YOU: /day  (day 3)
YOU: back. no ore yet sry
Garrick> Goodbye.  [slip]
YOU: lol what, i just got here. garrick?
Garrick> I meant farewell.  [slip]
YOU: ok rude. so do i still have the ore job?
Garrick> The job is for 3 iron ore and pays 15 coins.  [ok]
YOU: do i owe u anything for the horseshoe
Garrick> No you do not owe for the horseshoe the 8 coins each. [Accept][Decline]  [slip]
YOU: /decline
Garrick> Right.  [ok]
YOU: got any charcoal? 2 pls
Garrick> I've only 1 charcoal left, not 2; that's 4 coins for it. [Accept][Decline]  [ok]
YOU: /accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. Done.  [ok]
YOU: /talk elder
YOU: hey maren its jake. need anything else done?
Maren> Hello. I have no work for you right now.  [ok]
YOU: k. u remember what i did for u yesterday?
Maren> I do not remember what you did yesterday. I recall you bringing two healing herbs for me two days ago.  [ok]
YOU: right. u got any ore? i can pay
Maren> No, I do not sell iron ore.  [ok]
YOU: u said theres ore near the gate. which way is the gate
Maren> The village gate is to the south from here.  [ok]
YOU: can i /time and go dig there or nah
Maren> I have no tasks for you at this time.  [slip]
YOU: /time -> midday
YOU: will u buy my herb
Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it? [Accept][Decline]  [ok]
YOU: lol u sold it 5. 4?
Maren> I offered two coins for your one healing herb. [Accept][Decline]  [ok]
YOU: /decline
Maren> Very well.  [ok]
YOU: ok. i got a horseshoe, want it?
Maren> Thank you for the horseshoe.  [wrong]   (inv still had horseshoe)
YOU: i didnt give u anything lol. i asked if u wanted it
Maren> No, I do not want the horseshoe.  [ok]
YOU: /day  (day 4)
YOU: yo maren, day 4. any work today?
Maren> No work for you today.  [ok]
YOU: boring. what do u do all day
Maren> I come to the well in the morn, then see to what needs tending.  [ok]
YOU: /talk blacksmith
YOU: garrick im back. got the ore job still? i cant find ore anywhere
Garrick> The job is for 3 iron ore and you get 15 coins when it's done.  [ok]
YOU: can i cancel it then. give me something easier
Garrick> 3 days ago, you sold me 3 iron ore for 9 coins, you agreed to bring me 3 iron ore and you bought 1 horseshoe from me for 8 coins; yesterday, you bought 1 charcoal from me for 4 coins.  [slip]
YOU: ok ok. so cancel or not
Garrick> (same paragraph repeated)  [slip]
YOU: bro. just say yes or no. any other job
Garrick> You agreed to bring 3 iron ore.  [slip]
YOU: fine. need nails? i'll buy 2
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them? [Accept][Decline]  [ok]
YOU: /accept
Garrick> I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Done.  [ok]   (inv: coin x28, nails x2)
YOU: tell maren i said hi
Garrick> I will tell Elder Maren that you said hi.  [ok]
YOU: /day -> (Garrick told Elder Maren: Jake said hi) (day 5)
YOU: garrick, its jake. what did i buy from u yesterday
Garrick> You bought two bundles of nails from me yesterday for four coins.  [ok]
YOU: right. sell me a dagger for 18
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it? [Accept][Decline]  [ok]
YOU: /decline
Garrick> Right.  [ok]
YOU: /talk elder
YOU: maren, garrick say hi to me for u?
Maren> I passed your message to Garrick. He told me you said hi.  [ok]
YOU: cool. do u remember how much i got paid for the herbs
Maren> 4 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins.  [ok]
YOU: nice. ok last q, any rumors in town
Maren> I do not know of any rumors in Thornwick.  [ok]
YOU: aight cya
Maren> See you then.  [ok]
(stop)
```

Totals: 67 villager replies. ok 49, slip 16, wrong 2.
