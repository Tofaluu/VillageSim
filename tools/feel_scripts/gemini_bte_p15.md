# Playtest Report — Village Prototype (Pippa's Playthrough)

## 1. Verdict, Tag Counts, and Score

**Verdict:** Talking with Garrick and Elder Maren mostly feels like talking to real, distinct people—their personalities stay consistent across three days, deals and inventory math are completely reliable, and they remember key personal details like your name, dog, and past jobs. However, the illusion breaks when they drop into stiff, game-UI language ("on the trade menu"), recite transaction logs verbatim, or ignore half of a multi-part message. There were also two small factual slips (greeting with "Good morning" during an afternoon meeting, and claiming not to know my dog's name in the same sentence as saying it).

- **Tag counts:** `28 [ok]` / `10 [slip]` / `2 [wrong]` (40 villager replies total; 55 player commands/lines)
- **Score:** **8.0 / 10** — *It felt like real people; something false about once in 20 replies or less, and small (2 wrong out of 40 replies = 1 in 20).*

---

## 2. What Felt Real

- **Distinct, consistent personalities and opinions of each other:**
  - When I asked Elder Maren about Garrick, she replied: *"He's honest, though gruff, and the hardest worker here."*
  - When I carried that back to Garrick and asked what he thought of her, he answered: *"She's fair and wise, though she fusses and worries too much. What about you?"*
- **Natural handling of plans and schedules:**
  - Garrick turned down my well invite realistically: *"Nothing to pass along to her. I'll be working at the forge all day tomorrow, so no meeting at the well."* And when I suggested the forge instead, he agreed: *"You can find me working at the forge tomorrow, and I can't go down on the price of a horseshoe - I sell them for eight coins."*
  - Elder Maren remembered our Day 2 plan on Day 3 morning: *"It's good to see you here by the well, Pippa. No, I hadn't spoken to Garrick this morning at all."*
- **Genuine memory of personal details and past events:**
  - On Day 2, Garrick recalled: *"You're from Oakhaven, and your three-legged dog's name is Bramble."*
  - On Day 3, Elder Maren recalled: *"You're settling down by the water to bake honey scones, if I remember right."*
  - On Day 3, Garrick responded naturally to my cottage update: *"Glad to hear you're fine, and I'm glad the horseshoe suits the door."*

---

## 3. What Felt Wrong (Worst First)

1. **Self-contradiction about my dog's name (`[wrong]`, Day 2)**
   - **Player:** `"Haha, you've got a good sense of humor, Maren! Hey, do you remember what my father did for a living, or my dog's name? Also, do you have any errands or news in Thornwick today?"`
   - **Elder Maren:** `"I don't recall what your father did for a living, nor do I know your dog's name - I only know you moved into the cottage by the brook with three-legged Bramble. As for me, I have no errands or news in Thornwick today."`
   - **What a real person would have done:** A real person wouldn't deny knowing my dog's name in the exact same sentence they use it—they'd say, *"I don't recall what your father did, but your dog's name is Bramble, isn't it?"*

2. **Wrong time-of-day greeting at a scheduled afternoon meeting (`[wrong]`, Day 2 afternoon)**
   - **Player:** `"Good afternoon, Elder Maren! Here I am at the well as promised, and I brought honey scones! I saw Garrick at the forge this morning - he said you're fair and wise, though he reckons you fuss and worry too much. What do you make of that?"`
   - **Elder Maren:** `"Good morning to you, and thank you for bringing those scones. As for Garrick, take it the way you'd like - I've watched over Thornwick long enough to know a bit of good mischief when I see it."`
   - **What a real person would have done:** Since it was afternoon (and we had specifically agreed to meet "tomorrow afternoon" and I opened with "Good afternoon"), a real person would have said *"Good afternoon"* rather than *"Good morning"*.

3. **Ignoring part of a conversational request (`[slip]`, Day 1 & Day 2)**
   - **Player:** `"Impressive memory! Well, I'm meeting Elder Maren at the village well this afternoon. Sure you don't want me to pass along a hello or anything? Oh, and I need a bundle of nails to hang that horseshoe over my door."`
   - **Garrick:** `"No word for her."`
   - **What a real person would have done:** Even if trading uses `/buy`, a real shopkeeper would acknowledge the request for nails (e.g., *"No word for her. Nails are two coins a bundle if you're buying."*).

4. **Breaking character with game-UI phrasing (`[slip]`, Day 2 & Day 3)**
   - **Player:** `"You've got a good memory for my scones! Hey, Bramble scraped his paw on a rock this morning - could I buy a healing herb from you for four coins instead of five?"`
   - **Elder Maren:** `"I'm glad to hear it's just a scrape, and we can look over the prices for you on the trade menu if you'd like."`
   - *(Same with Garrick on Day 3: `"you can see all my wares and prices over on the trade menu"`)*
   - **What a real person would have done:** A real villager would say *"My prices are firm—five coins for a healing herb"* rather than referring to a *"trade menu"*.

5. **Robotic/log-like memory phrasing & garbled text (`[slip]`, Day 1 & Day 3)**
   - After handing Garrick 3 iron ore on Day 1: `"Thanks, Pippa. You done a job for me earlier today, and I paid 15 coins for it - nothing owed."` (Calling something that just happened *"earlier today"*).
   - On Day 3, when asked what job I did on Day 1: `"2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 horseshoe from me for 8 coins."` (Reads like a database ledger rather than casual speech).
   - Elder Maren on Day 1: `"I'm not sending anything to Garrick today, but I'll tell you no one anything myself, I promise."` (Garbled phrasing).

---

## 4. Three Changes That Would Most Improve It

1. **Strip out meta/UI language ("trade menu") in favor of in-world responses:** Have villagers state their fixed prices naturally in character (e.g., *"Five coins, no less"*) instead of pointing the player to "the trade menu."
2. **Paraphrase memory records instead of echoing raw log strings:** Convert timestamped records like *"earlier today"* or *"2 days ago, you brought me 3 iron ore... and I paid you 15 coins"* into natural conversational phrasing, and cross-check negative claims (*"nor do I know your dog's name"*) against known facts in the same reply.
3. **Ensure multi-part player messages are all addressed (and time-of-day is respected):** When a player asks two things in one turn (e.g., gossip + buying an item, or greeting in the afternoon), make sure the villager responds to both topics and matches the current time of day.

---

## Full Transcript

```text
== Start: Garrick (village-one) ==

1. Player> /help
   /talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
   /bye       end this conversation      /day   next day (the villagers meet first)
   /meet      the villagers meet now     /time  time of day moves on
   /give      the Give button            /accept, /decline   the offer buttons
   /wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
   /inv       what you carry             /mem   what they remember (records)
   /prompt    the last prompt            /quit

2. Player> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

3. Player> Morning, Garrick! I'm Pippa - just moved into that little cottage by the brook from Oakhaven with my three-legged dog, Bramble. I've been baking honey scones all morning and thought I'd come say hello. What's the latest news around the village?
   Garrick> Pippa, nice to meet you. As for news, the forge's the same old clang and smoke today, and I'm short of ore and good charcoal. [ok]

4. Player> /wares
   Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)
   Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each

5. Player> Oh, you're in luck! I've got three lumps of good iron ore in my bag. Since you're running short, would you give me four coins each for two of them? Also, I haven't met Elder Maren yet - what's she like? Any village gossip I should know before I walk over?
   Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? [Accept] [Decline] [slip]

6. Player> /accept
   (button: accept)
   Garrick> Good. Bring me those three lumps of ore when you can. Can you do anything useful with your hands? [Give] [ok]

7. Player> /give
   (button: give)
   Garrick> Thanks, Pippa. You done a job for me earlier today, and I paid 15 coins for it - nothing owed. [slip]
   (you gave iron ore; you got coins)

8. Player> /inv
   you carry: bread x3, coin x35, healing_herb x2

9. Player> Glad to help! Say, I'm heading over to meet Elder Maren next. Anything you want me to pass along to her, or any news between you two? Also, would you like to meet up at the well tomorrow morning so I can bring you some of my honey scones?
   Garrick> Nothing to pass along to her. I'll be working at the forge all day tomorrow, so no meeting at the well. [ok]

10. Player> Fair enough, a blacksmith's work never waits! How about I swing by the forge tomorrow morning with those honey scones instead? Oh, and I'd love a horseshoe for luck over my cottage door - would you take six coins for one instead of eight?
    Garrick> You can find me working at the forge tomorrow, and I can't go down on the price of a horseshoe - I sell them for eight coins. [ok]

11. Player> /buy horseshoe 1
    Garrick> 1 horseshoe: that's 8 coins. Shall we? [Accept] [Decline] [ok]

12. Player> /accept
    Garrick> Done. Pleasure doing business. [ok]

13. Player> /talk elder
    (you walk over to Elder Maren)

14. Player> Hello, Elder Maren! I'm Pippa - I just moved into the cottage by the brook from Oakhaven with my three-legged dog, Bramble. I just came from Garrick's forge! He seemed busy as ever, said he's short on ore and charcoal, though I brought him three lumps of iron ore and bought a lucky horseshoe. What's the word around the village today?
    Elder Maren> Welcome to Thornwick, Pippa; I hear Garrick is busy, though I'm sorry to hear he's short of ore and charcoal. What brings you to Thornwick? [ok]

15. Player> /wares
    Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (3 left)
    Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each

16. Player> Well, I'm a traveling tinker's daughter, and after years on the road I wanted a quiet spot by the water to settle down and bake my honey scones. Tell me, Elder Maren, what's Garrick really like when he's not hammering away? And do you need any help around here today?
    Elder Maren> He's honest, though gruff, and the hardest worker here. I need you to bring me two healing herbs for twenty coins; will you do that? [Accept] [Decline] [ok]

17. Player> /accept
    (button: accept)
    Elder Maren> Thank you, that's kind of you. When you're ready, just bring me those two healing herbs. [Give] [ok]

18. Player> /give
    (button: give)
    Elder Maren> Thank you kindly; I've paid you 20 coins for them, and now you've settled in by the brook? [ok]
    (you gave healing herb; you got coins)

19. Player> Yes, still unpacking crates while Bramble snoozes on the rug! Say, would you like to meet me at the village well tomorrow afternoon for a chat and some honey scones? Also, I've got a fresh loaf of bread in my bag - would you buy it for two coins? And is there any message you'd like me to carry back to Garrick?
    Elder Maren> No message for Garrick today, I'm afraid. [slip]

20. Player> Alright, no message then! What about meeting me at the village well tomorrow afternoon, though? I'd love to bring you those honey scones and hear more about Thornwick.
    Elder Maren> Tomorrow afternoon at the well sounds just right, and I'd certainly like to meet you and hear about your scones. I'm not sending anything to Garrick today, but I'll tell you no one anything myself, I promise. [slip]

21. Player> /talk blacksmith
    (you walk over to Garrick)

22. Player> Back again! I just had a lovely chat with Elder Maren. She had nothing bad to say about you - in fact, she called you honest, though gruff, and the hardest worker in Thornwick! What do you think of her?
    Garrick> She's fair and wise, though she fusses and worries too much. What about you? [ok]

23. Player> Oh, I think she's warm and welcoming! Though she wouldn't tell me any juicy village gossip. Anyway, I'm going to head back to the brook and let Bramble out before bed. See you at the forge tomorrow morning!
    Garrick> Good, rest up. See you at the forge tomorrow morning, then. [ok]

24. Player> /day
    (next day: day 2)

25. Player> Morning, Garrick! Kept my promise - I'm here at the forge with a fresh basket of honey scones! Say, did you and Elder Maren catch up this morning? Anything interesting going on?
    Garrick> No, Maren didn't catch up this morning, and nothing's interesting going on. Glad you came by, though I'm still working at the forge. [ok]

26. Player> You're always hard at work! Hey, do you remember where I moved here from, or the name of my three-legged dog? Also, do you have any more work for me today?
    Garrick> You're from Oakhaven, and your three-legged dog's name is Bramble. I've got no more work for you today, though I'm still at the forge. [ok]

27. Player> Impressive memory! Well, I'm meeting Elder Maren at the village well this afternoon. Sure you don't want me to pass along a hello or anything? Oh, and I need a bundle of nails to hang that horseshoe over my door.
    Garrick> No word for her. [slip]

28. Player> /buy bundle of nails 1
    Garrick> 1 bundle of nails: that's 2 coins. Shall we? [Accept] [Decline] [ok]

29. Player> /accept
    Garrick> Done. Pleasure doing business. [ok]

30. Player> /time
    (it is now midday)

31. Player> /time
    (it is now afternoon)

32. Player> /talk elder
    (you walk over to Elder Maren)

33. Player> Good afternoon, Elder Maren! Here I am at the well as promised, and I brought honey scones! I saw Garrick at the forge this morning - he said you're fair and wise, though he reckons you fuss and worry too much. What do you make of that?
    Elder Maren> Good morning to you, and thank you for bringing those scones. As for Garrick, take it the way you'd like - I've watched over Thornwick long enough to know a bit of good mischief when I see it. [wrong]

34. Player> Haha, you've got a good sense of humor, Maren! Hey, do you remember what my father did for a living, or my dog's name? Also, do you have any errands or news in Thornwick today?
    Elder Maren> I don't recall what your father did for a living, nor do I know your dog's name - I only know you moved into the cottage by the brook with three-legged Bramble. As for me, I have no errands or news in Thornwick today. [wrong]

35. Player> Haha, Bramble IS my dog's name! You remembered better than you thought. Say, I've got two extra loaves of bread in my bag - would you give me three coins for the pair? And tell me, what's Thornwick's biggest old secret or story?
    Elder Maren> I'd be glad to take those; look over my wares and prices if you'd like. As for Thornwick's biggest old secret, I'm afraid I have none I'm at liberty to share. [slip]

36. Player> /sell loaf of bread 2
    Elder Maren> For 2 loaves of bread I'd give you 2 coins. Shall we? [Accept] [Decline] [ok]

37. Player> /accept
    Elder Maren> Done. Pleasure doing business. [ok]

38. Player> /inv
    you carry: bread x1, coin x47, horseshoe x1, nails x1

39. Player> Thanks for the coins! Say, Garrick mentioned you tend to worry a lot - are you still worried about his charcoal shortage, or did he sort it out? Anything you want me to tell him if I stop by his forge?
    Elder Maren> Garrick hasn't told me anything about you. How are you settling in by the brook? [slip]

40. Player> Oh, settling in wonderfully! Tonight I'm going to nail that lucky horseshoe right over my front door. Would you like to come by my cottage by the brook tomorrow morning for tea, or should we meet by the well again?
    Elder Maren> Meeting by the well tomorrow morning sounds just fine to me. [ok]

41. Player> /day
    (next day: day 3)

42. Player> Good morning, Elder Maren! Here I am by the well like we planned. Did you and Garrick chat this morning before I got up? Also, I nailed that horseshoe over my door last night!
    Elder Maren> It's good to see you here by the well, Pippa. No, I hadn't spoken to Garrick this morning at all. [ok]

43. Player> Aw, well I'm glad we caught up! Hey, do you remember what town I moved here from, or what my favorite thing to bake is? Also, any errands you need done today?
    Elder Maren> You're settling down by the water to bake honey scones, if I remember right. As for errands, I'm all clear today, thank you. [ok]

44. Player> You've got a good memory for my scones! Hey, Bramble scraped his paw on a rock this morning - could I buy a healing herb from you for four coins instead of five?
    Elder Maren> I'm glad to hear it's just a scrape, and we can look over the prices for you on the trade menu if you'd like. [slip]

45. Player> /buy healing herb 1
    Elder Maren> 1 healing herb: that's 5 coins. Shall we? [Accept] [Decline] [ok]

46. Player> /accept
    Elder Maren> Done. Pleasure doing business. [ok]

47. Player> Thank you! I'm heading over to see Garrick at the forge next. Are you sure you don't want me to tell him anything from you - maybe ask how his charcoal supply is holding up?
    Elder Maren> Nothing I'd send over, thank you, but I hope the forge is steady enough for you today. Be careful on the way over. [ok]

48. Player> /talk blacksmith
    (you walk over to Garrick)

49. Player> Morning, Garrick! Just came from meeting Elder Maren by the well. She says she hopes the forge is steady for you today! How's your charcoal holding up? And by the way, that horseshoe I bought from you looks great nailed over my cottage door!
    Garrick> Glad to hear you're fine, and I'm glad the horseshoe suits the door. [ok]

50. Player> Thanks! Say, do you remember what job I did for you on my very first day here, and what you paid me? Oh, and what's my favorite thing to bake?
    Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 horseshoe from me for 8 coins. [slip]

51. Player> Haha, you keep better books than a merchant! Say, I've been thinking about getting an iron dagger for when I'm out foraging herbs with Bramble. Would you take eighteen coins for one instead of twenty?
    Garrick> We'll do it with the standard price, and you can see all my wares and prices over on the trade menu if you're looking to buy anything else. [slip]

52. Player> /buy iron dagger 1
    Garrick> 1 iron dagger: that's 20 coins. Shall we? [Accept] [Decline] [ok]

53. Player> /accept
    Garrick> Done. Pleasure doing business. [ok]

54. Player> /inv
    you carry: bread x1, coin x22, healing_herb x1, horseshoe x1, nails x1, iron_dagger x1

55. Player> Pleasure doing business with you, Garrick! I'm off to check on Bramble and bake another batch of scones. Catch you around Thornwick!
    Garrick> See you around, Pippa. [ok]

== Stop ==
(game over)
```


(model: village-one; player: gemini)
