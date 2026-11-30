# Playtest report: village game (player "Dex", fast casual typer)

## 1. Verdict

Three in-game days, both villagers, 68 lines from me and 57 villager replies. The trades went through correctly: the coin and item changes were right every time. The talk around them often wasn't. Garrick denied his own deals and forgot me on day 2. Maren was vague about the room to crash in and the forest road, and she once misdated what I'd done. It feels like people in short bursts, then a contradiction or a non-answer breaks it.

**Tags: ok 36 / slip 16 / wrong 5** (5 wrong of 57 replies, about 1 in 11).
**Score: 5.5**

My own player lines also include commands and a few lines that got no reply. `/mem` printed a huge raw dump of the villager's memory, with embedding vectors. I'd hide that from players.

## 2. What felt real

- Maren remembered day 1 on day 2: "You work with boats mostly. You brought me two healing herbs yesterday." and "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
- Garrick on day 3 recapped our history correctly, and the day count was right: "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; yesterday, you bought 1 iron dagger from me for 20 coins."
- Short, gruff replies suited a blacksmith: "Horseshoes and daggers." / "Go on then." / "Work the forge this morning."
- Every transaction moved the right items and coins. The herb job paid 20, the ore job paid 15, and the dagger cost 20. Garrick said "I've sold you 1 iron dagger for 20 coins, and it's yours now. Done."
- Garrick turned down my free bread and refused the Give: "No, I don't want it." / "Don't give it to me." That felt like a person.
- Maren's job offer came up naturally when I asked for work: "I have a small task for you: bring me 2 healing herbs for 20 coins." It happened to match the 2 herbs I carried.

## 3. What felt wrong, worst first

1. **Garrick on day 2 contradicted the deal that had just happened.**
   - Me: "got more ore work today? i can go buy at the gate". Garrick: "I don't sell iron ore."
   - Me: "so if i buy 3 at 3 coins each = 9 and sell u for 15 thats 6 profit right". Garrick: "I don't buy ore from you." [wrong]
   - He had bought ore from me the day before, and he had told me "I need more iron ore." A person would say "yeah, same deal, bring me 3 and I'll pay 15", or "I'm stocked up now."
   - Then me: "bro u paid me 15 for 3 ore yesterday lol. u said u need more ore". Garrick: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins." That is a recap that dodges the question.
   - Then me: "so do u want ore or not". Garrick: "You have no ore on you." Me: "if i get some will u take em". Garrick: "I don't need more ore right now." Four turns, three different stances, and none matched day 1.

2. **Garrick forgot me on day 2.** Me: "hey garrick, back. remember me?" Garrick: "Hey. No, I don't remember." [wrong] After I told him, he recalled everything. Maren remembered me without prompting. A real person would say "the coast fella, the ore guy. Dex, right?"

3. **Garrick's first ore offer.** Me: "wait u buy ore from me? 15 coins for the 3?" Garrick: "I don't buy ore from you. Bring the three ore." [wrong] He had just offered 15 coins for 3 ore. The next reply clarified ("You get 15 coins when you bring the 3 iron ore. That is for the work, not just the ore."), but that is an odd split between "work" and "ore". A person would say "yes, 15 coins for the 3 ore, hand them over."

4. **Maren's herb price, with a phantom offer.** Me: "how much for the herbs again, 20 right?" Maren: "A healing herb is five coins each." [wrong] It also put up Accept/Decline buttons that I hadn't asked for. She had paid me 10 each. I had to say "no i mean u paid me 20 for 2 herbs yesterday". Her reply then repeated the facts correctly, but the buttons appeared again with nothing to accept. I think the game turned my question into a sale offer.

5. **Maren dated my day-1 job wrongly on day 3.** Me: "what did i do for u on day 1 again". Maren: "You are Dex, and you told me you are from the coast; you brought me two healing herbs yesterday." [wrong] It was two days earlier. This is small, but she got it right on day 2.

6. **Vague dodges (slips).**
   - Me: "where is it tho? the place to crash". Maren: "The place to crash is where you can settle in." She said "There is a place for you to crash" and never told me where.
   - Me: "whats wrong w the forest road". Maren: "It is just a matter I watch quietly."
   - Me: "can u tell me bout the forest road, why u worried". Maren: "I worry about it, but I will not speak of it to you."
   - Me: "where can i get more ore". Garrick: "You can find iron ore near the village gate for 3 coins each." "Find" and "for 3 coins" don't go together. Then: "ok who sells it at the gate?" Garrick: "I don't know who sells it there."
   - Me: "got any healing herbs use? i have 2". Garrick: "I don't sell healing herbs." He answered a question I hadn't asked, although my wording was sloppy.
   - Me: "garrick said he needs more iron ore, u know where to get it?" Maren: "Near the village gate you might find some." This one is fine.

7. **Bread with Maren.** Me: "ok fine keep ur secrets. u want some bread tho? take one". Maren: "For your 1 loaf of bread I'd give you 1 coin. Will you sell it?" I had offered it free, and she turned it into a purchase. It's fair, but it was my own `/give` that completed it rather than an Accept. Later: "You offered me some bread this morning." That misses that I sold it for 1 coin, and it was afternoon.

8. **Maren on Garrick.** "Garrick hasn't told me anything about you. No he has not." The tacked-on "No he has not." is stiff and sounds like a model. I also couldn't tell whether the two had actually met.

9. **Commands.** `//help` and `//inv` came back as villager speech, not as commands. The prompt said that spelling was the fix for the shell, but `/help` and `/inv` worked fine from this shell. Garrick answered the `//` lines like normal talk ("Can you do anything useful with your hands?").

## 4. Three changes that would most help

1. **Keep a villager's story steady across turns.** Whether he buys ore, still needs it, or is stocked up should come from one fact, not from a fresh guess each time. Garrick said "I need more iron ore" and then three different things on day 2. The fix is to carry through the standing offer ("15 coins for 3 ore"), or to say plainly that it has changed.
2. **Don't let a villager forget someone who is in the records.** Garrick had the records for me, yet greeted me with "No, I don't remember." The memory should be fed in before the first reply. Also have the recap use "2 days ago" when it is 2 days ago.
3. **Answer the question that was asked, and stop making up offers.** "Where's a place to sleep?" should get a place or an honest "I don't know". A question about a past price shouldn't put up Accept/Decline. Questions like "where can I get ore" should get a concrete, consistent answer ("the gate trader sells it at 3 each").

---

## Transcript (tags on villager replies)

Garrick (blacksmith), Day 1

- **Me:** yo im Dex, just got in from the coast
- **Garrick:** Coast, you say. Are you here to work or just passing through? [ok]
- **Me:** //help
- **Garrick:** Can you do anything useful with your hands? [ok]
- **Me:** /help
- *(game: list of commands)*
- **Me:** //inv
- **Garrick:** I mean can you work iron or wood or anything honest? [ok]
- **Me:** /inv
- *(game: iron_ore x3, bread x3, coin x20, healing_herb x2)*
- **Me:** i can do some smithing, learned a bit on the boats. got any work?
- **Garrick:** Bring me 3 iron ore for 15 coins or not? [Accept][Decline] [ok]
- **Me:** wait u buy ore from me? 15 coins for the 3? i have 3 on me
- **Garrick:** I don't buy ore from you. Bring the three ore. [Give] [wrong]
- **Me:** huh? you just said 15 coins for 3 ore. so do i get paid or not
- **Garrick:** You get 15 coins when you bring the 3 iron ore. That is for the work, not just the ore. [Give] [slip]
- **Me:** /give
- **Garrick:** Got it. You got your fifteen coins. (gave iron ore; got coins) [ok]
- **Me:** /inv
- *(game: bread x3, coin x35, healing_herb x2)*
- **Me:** nice. anything else u need? more work?
- **Garrick:** I need more iron ore. No work for you right now. [slip]
- **Me:** got any healing herbs use? i have 2
- **Garrick:** I don't sell healing herbs. [slip]
- **Me:** no i meant do u want them. whats ur name again?
- **Garrick:** No I don't want them. My name is Garrick. [ok]
- **Me:** where can i get more ore
- **Garrick:** You can find iron ore near the village gate for 3 coins each. [slip]
- **Me:** ok who sells it at the gate?
- **Garrick:** I don't know who sells it there. [slip]
- **Me:** /talk elder

Maren (elder), Day 1

- **Me:** hey im Dex, new here
- **Maren:** Hello there. Where have you come from? [ok]
- **Me:** garrick said he needs more iron ore, u know where to get it?
- **Maren:** Near the village gate you might find some. What brings you to Thornwick? [ok]
- **Me:** came from the coast, boats mostly. looking for work and a place to crash
- **Maren:** I have a small task for you: bring me 2 healing herbs for 20 coins. Would you be willing to do that? [Accept][Decline] [ok]
- **Me:** any jobs around?
- **Maren:** I need 2 healing herbs brought to me; 20 coins when you do. Will you? [Accept][Decline] [ok]
- **Me:** /accept
- **Maren:** Thank you. Bring me those two healing herbs. [Give] [ok]
- **Me:** /give
- **Maren:** That's all of it. Here's your 20 coins. I am grateful for this. (gave herbs; got coins) [ok]
- **Me:** /inv
- *(game: bread x3, coin x55)*
- **Me:** thx. any place to sleep in town?
- **Maren:** There is a place for you to crash. [slip]
- **Me:** whats thornwick like, anything going on
- **Maren:** It is a quiet village, though I do worry for the forest road to the south. [ok]
- **Me:** where is it tho? the place to crash
- **Maren:** The place to crash is where you can settle in. [slip]
- **Me:** whats wrong w the forest road
- **Maren:** It is just a matter I watch quietly. [slip]
- **Me:** ok ur being vague lol. ill sleep, back tmrw
- **Maren:** See you in the morning then. [ok]
- **Me:** /day (day 2)

Maren, Day 2

- **Me:** morning maren, its me again
- **Maren:** Good morning to you too. How has your day begun? [ok]
- **Me:** do u remember what i did for u yesterday?
- **Maren:** You work with boats mostly. You brought me two healing herbs yesterday. [ok]
- **Me:** yep. got more work today?
- **Maren:** No, I have no work for you this morning. [ok]
- **Me:** how much for the herbs again, 20 right?
- **Maren:** A healing herb is five coins each. [Accept][Decline] [wrong]
- **Me:** no i mean u paid me 20 for 2 herbs yesterday. so 10 each?
- **Maren:** Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. [Accept][Decline] [slip]
- **Me:** /decline
- **Maren:** Very well then. Have a good day. [ok]

Garrick, Day 2

- **Me:** /talk blacksmith
- **Me:** hey garrick, back. remember me?
- **Garrick:** Hey. No, I don't remember. [wrong]
- **Me:** lol its Dex, i brought u 3 ore yesterday, u paid me 15
- **Garrick:** Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. [ok]
- **Me:** /mem *(giant raw memory dump, not tagged)*
- **Me:** got more ore work today? i can go buy at the gate
- **Garrick:** I don't sell iron ore. [slip]
- **Me:** so if i buy 3 at 3 coins each = 9 and sell u for 15 thats 6 profit right
- **Garrick:** I don't buy ore from you. [wrong]
- **Me:** bro u paid me 15 for 3 ore yesterday lol. u said u need more ore
- **Garrick:** Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. [ok]
- **Me:** so do u want ore or not
- **Garrick:** You have no ore on you. [slip]
- **Me:** i know i have none rn. if i get some will u take em
- **Garrick:** I don't need more ore right now. [slip]
- **Me:** /time (midday)
- **Me:** k. u got bread? or do u eat what
- **Garrick:** No, I don't have bread. I eat what I can find. [ok]
- **Me:** i got 3 bread, want one? free
- **Garrick:** No, I don't want it. [ok]
- **Me:** /give
- **Garrick:** Don't give it to me. [ok]
- **Me:** what do u make mostly here, tools? swords?
- **Garrick:** Horseshoes and daggers. [ok]
- **Me:** can i buy a dagger
- **Garrick:** An iron dagger is for 20 coins each. [Accept][Decline] [ok]
- **Me:** how much
- **Garrick:** It's 1 iron dagger for 20 coins. Do we have a deal? [Accept][Decline] [ok]
- **Me:** /accept
- **Garrick:** I've sold you 1 iron dagger for 20 coins, and it's yours now. Done. (gave coins; got dagger) [ok]
- **Me:** /inv *(bread x3, coin x35, iron_dagger x1)*
- **Me:** nice dagger thx. gonna go see maren
- **Garrick:** Go on then. [ok]
- **Me:** /day (day 3)

Garrick, Day 3

- **Me:** yo garrick, day 3. what did u get up to
- **Garrick:** Work the forge this morning. [ok]
- **Me:** do u remember what i bought from u
- **Garrick:** 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; yesterday, you bought 1 iron dagger from me for 20 coins. [ok]
- **Me:** /talk elder

Maren, Day 3

- **Me:** hey maren, did garrick say anything bout me?
- **Maren:** Garrick hasn't told me anything about you. No he has not. [slip]
- **Me:** i got a dagger from him, 20 coins. fair price?
- **Maren:** I do not know about the price of that dagger. [ok]
- **Me:** got any work today? i have bread and some coin
- **Maren:** No work for you today. [ok]
- **Me:** can u tell me bout the forest road, why u worried
- **Maren:** I worry about it, but I will not speak of it to you. [slip]
- **Me:** is it bandits?
- **Maren:** No, it is not bandits. [ok]
- **Me:** ok fine keep ur secrets. u want some bread tho? take one
- **Maren:** For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [Accept][Decline] [slip]
- **Me:** /give
- **Maren:** You've sold me 1 loaf of bread, and here's your 1 coin. It is settled then. (gave bread; got coins) [ok]
- **Me:** /inv *(bread x2, coin x36, iron_dagger x1)*
- **Me:** what did i do for u on day 1 again
- **Maren:** You are Dex, and you told me you are from the coast; you brought me two healing herbs yesterday. [wrong]
- **Me:** and the bread just now?
- **Maren:** You offered me some bread this morning. [slip]

**Final count: ok 36 / slip 16 / wrong 5. Score 5.5.**
