# Playtest report: Elias Verrin, cooper from Dunmore, settling in Thornwick

## 1. Verdict

The villagers mostly felt like short-spoken country people. Garrick is terse, and Maren is polite and a bit vague. Their memory of what I told them and did for them across days was very good. The one real failure was Maren forgetting a promise I made and then denying it. A fair number of replies were stiff, recited my own words back at me, or ignored what I had just said.

Tag counts over 61 villager replies: **ok 47 / slip 13 / wrong 1**.

**Score: 8.5**. One false reply in 61 is better than the "9" line, but the slips were frequent and the false reply was about a promise.

## 2. What felt real

- Garrick, on his trade: "Worked this iron for twelve years. My father taught me." and "Hard to find good charcoal and enough ore to keep the fire hot. It's a constant fight."
- Garrick's refusals fit him. "I don't make hoops for casks. I only sell horseshoes, daggers, charcoal, and nails." and "I don't take gifts. Keep your bread."
- Garrick on worries: "Nothing's worrying me. Just the work." and "I never wanted to be anything else."
- Next-day memory was accurate and natural on both sides. Garrick: "You brought me three pieces of iron ore. You also told me you're a cooper." Later: "Yesterday, you bought 1 bundle of nails from me for 2 coins. You told me your father ran the ferry, your sister Wen lives in Dunmore, and you were a cooper from Dunmore who left after your cooperage burned down last winter."
- Maren on day 2: "You told me you were a cooper and that you came from Dunmore. And I remember you brought me those two healing herbs yesterday, and I gave you twenty coins for them."
- Each villager had their own view of the other, and neither knew the other's private life. Maren: "Garrick is a private man, and I've never heard him speak of anyone but his work at the forge." Garrick: "I don't know much about her past, only what she lets people see."
- Maren turned down the tavern drink in character: "I do not go for drinks at the tavern. I'm afraid I must decline."
- Maren gave concrete detail about the south road: "I saw some strange markings on the trees and the ground looked churned up, as if by something heavy."
- Deals and items worked every time. The ore went for 15 coins, the herbs for 20, the nails for 2 and the bread was given. `/inv` matched after each one (coins 20 → 35 → 55 → 53, bread 3 → 2, nails 1).

## 3. What felt wrong, worst first

1. **Maren denied a promise I had just made (wrong).**
   - Me, day 3: "Maren, I promise I'll walk the south road tomorrow and tell you what I find. Is that a deal?" Maren: "It is a deal, then. I shall be waiting to hear what you find out there."
   - Me, day 4: "Morning, Maren. What did I promise you yesterday, and what did I give you?" Maren: "Yesterday, you gave me 1 loaf of bread as a gift. Good morning to you."
   - Me: "And the south road? Did I promise you anything about it?" Maren: "I don't know much about the south road, other than it gives me a bit of worry. You haven't promised me anything about it."
   - The promise was dropped, then flatly denied. She also contradicted herself, since the day before she described the markings and churned ground in detail. A real person would say "You said you'd walk the south road and tell me what you find."
2. **Garrick ignored what I said and repeated the old script (slip).**
   - Me: "Oh, I'm already carrying 3 iron ore from the road. Here, take them." Garrick: "Shake on it, then? You bring those three pieces of ore and I'll pay you the 15 coins."
   - A real smith would take the ore, or say "Hand it over."
3. **Garrick hands out a job when asked for a bed (slip).**
   - Me: "Where would a newcomer find a bed and some work? Anyone I should speak to first?" Garrick: "I need 3 iron ore brought to me; 15 coins when you do. Will you? Go see Elder Maren."
   - He didn't answer the bed question. He also told me to fetch ore while I was already carrying it, which is convenient but odd.
4. **Parroting my own words instead of reacting (slip, several times).**
   - Garrick, after "I left Dunmore after the cooperage ... burned down ... Is this a decent place to live?": "It's a quiet place to stay. You told me your cooperage burned last winter in Dunmore, and that your father ran the ferry there."
   - Maren, after "I miss her. Did you ever leave Thornwick?": "You told me that you miss Wen, that you are from Dunmore, and that your sister Wen lives there."
   - Maren, after I told her my mother died: "I remember you told me you're from Dunmore, where your sister Wen still stays. You also mentioned your father used to run the ferry there."
   - A person would say "I'm sorry about your mother" or "That's a loss." The recitation reads like a memory dump. It fired exactly when a person would respond with feeling.
5. **Maren ignored a message I carried to her (slip).**
   - Me: "Garrick sends his regards. He says I can make a life here if I keep my word." Maren: "Good morning to you, too."
6. **Maren's odd non-answers (slip).**
   - "I do not know, for my memories of my own birth are not very clear." (asked if she was born in Thornwick)
   - "I'm afraid I don't know the proper steps" (the elder asked what a newcomer must do)
   - "I'm not sure of any empty sheds" (asked whether the village needs barrels)
   - "I have seen some things out there that don't sit right with me" (asked what's wrong with the south road)
   - These came across as an elder who knows nothing about her own village.
7. **Garrick's price wording (slip).** "A bundle of nails is 2 coins each. I don't know how much a handful weighs, so you'll have to take a bundle." This is muddled, though the sale itself was correct.
8. **Typed speech heard as a command (slip).** `//inv` was heard as speech and Garrick answered "What have you got there?" with a Give button. `/inv` worked. This follows the instructions' own warning, but the escape didn't work for me.

## 4. Three changes that would most improve it

1. **Keep promises and plans in the villager's memory, and check them.** Store "player promised X to Y on day N" as a fact the villager can't deny. A villager who answers "did I promise you anything?" should check that fact first.
2. **Make the villager react to what the player just said before reciting memory.** Memory recall should be used when asked ("do you remember...") or when relevant. When a player shares grief, relays a message or asks a plain question, the reply should respond to it. Don't dump the stored biography.
3. **Don't let the quest-offer routine override the conversation.** Garrick's "need 3 ore ... Go see Maren" came in answer to a question about beds. It repeated "bring me the ore" after I had said I'd hand it over. Maren's "I don't know" answers should be replaced with an elder's local knowledge of the village (empty sheds, the tavern keeper, what newcomers do). Without that, the world feels thin.

## Transcript (tags on villager replies)

Day 1, at the forge
1. Me: Morning. I just walked in over the hill road. Name's Elias Verrin. Is this your forge?
   Garrick: Morning. Aye, it's my forge. **[ok]**
2. Me: Good to meet you, Garrick. How long have you worked iron here? Did you learn it from your father?
   Garrick: Worked this iron for twelve years. My father taught me. **[ok]**
3. Me: What's the hardest part of the work these days?
   Garrick: Hard to find good charcoal and enough ore to keep the fire hot. It's a constant fight. **[ok]**
4. Me: I'm a cooper by trade, or I was. Barrels, casks, buckets. I grew up in Dunmore, a river town, my father ran the ferry.
   Garrick: Dunmore, eh? Never heard of it. **[ok]**
5. Me: Do you ever need hoops for casks? I used to buy iron bands from a smith back home.
   Garrick: I don't make hoops for casks. I only sell horseshoes, daggers, charcoal, and nails. **[ok]**
6. Me: Fair enough. I left Dunmore after the cooperage I worked in burned down last winter. My sister Wen still lives there. I'm hoping to settle here for good. Is this a decent place to live?
   Garrick: It's a quiet place to stay. You told me your cooperage burned last winter in Dunmore, and that your father ran the ferry there. **[slip]**
7. Me: Where would a newcomer find a bed and some work? Anyone I should speak to first?
   Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? Go see Elder Maren. [Accept] [Decline] **[slip]**
8. Me: /accept
   Garrick: Good. Bring me 3 iron ore and we'll have a deal. [Give] **[ok]**
9. Me: //inv
   Garrick: What have you got there? [Give] **[slip]**
10. Me: /inv → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
11. Me: Oh, I'm already carrying 3 iron ore from the road. Here, take them.
    Garrick: Shake on it, then? You bring those three pieces of ore and I'll pay you the 15 coins. [Give] **[slip]**
12. Me: /give
    Garrick: That's all of it. Here's your 15 coins. (you gave iron ore; you got coins) **[ok]**
13. Me: /inv → bread x3, coin x35, healing_herb x2
14. Me: Thanks, Garrick. That's a fair day's coin. Do you have family here? Wife, children?
    Garrick: No family here. No wife or children. **[ok]**
15. Me: Is there anything about the village that worries you lately?
    Garrick: Nothing's worrying me. Just the work. **[ok]**
16. Me: I'll go see the elder now. See you later, Garrick.
    Garrick: Be off then. See you. **[ok]**
17. Me: /talk elder → (you walk over to Elder Maren)
18. Me: Good day, Elder Maren. I'm Elias Verrin, new to the village. Garrick the smith said I should come see you.
    Maren: Good day to you, Elias Verrin. It is a pleasure to meet you, and I trust Garrick has been kind enough to point you in my direction. **[ok]**
19. Me: I'd like to settle here for good. I was a cooper in Dunmore, until the cooperage burned. What does a newcomer need to do?
    Maren: It is a brave thing to seek a new home, and I hope Thornwick proves a good fit for you. As for what a newcomer needs to do, I'm afraid I don't know the proper steps, but I'm sure the village will look after you. **[slip]**
20. Me: How long have you been the elder here, Maren? Were you born in Thornwick?
    Maren: I have been the elder of this village for forty years now. As for where I was born, I do not know, for my memories of my own birth are not very clear. **[slip]**
21. Me: What are the village's troubles right now? I'd like to be useful, not just take a bed.
    Maren: It is a noble spirit that seeks to be of use, and I have a task for you. I need two healing herbs brought to me for twenty coins; will you do it? [Accept] [Decline] **[ok]**
22. Me: /accept
    Maren: That is very kind of you. Please bring me two healing herbs, and I shall have those twenty coins ready for you when they arrive. [Give] **[ok]**
23. Me: /give
    Maren: Thank you for these herbs, Elias, they are just what I needed. Here is your 20 coins for the trouble. **[ok]**
24. Me: /inv → bread x3, coin x55
25. Me: What are the herbs for? Is someone ill?
    Maren: I use them to help soothe various aches and ailments. As for someone being ill, I do not know of anyone in particular. **[ok]**
26. Me: What do you make of Garrick? He seemed a man of few words, and he paid me 15 coins for some ore.
    Maren: Garrick is a steady man, though I suppose his forge work leaves him with little breath for chatter. As for the ore, I do not buy or sell it myself, so I cannot say much about its price. **[ok]**
27. Me: My sister Wen is still in Dunmore. I miss her. Did you ever leave Thornwick, Maren, or have you always stayed?
    Maren: You told me that you miss Wen, that you are from Dunmore, and that your sister Wen lives there. As for myself, I have lived here a long time and have not much desire to go elsewhere. **[slip]**
28. Me: Where could I sleep tonight? I have 55 coins and three loaves of bread.
    Maren: I am sorry, but I cannot offer you a place to sleep. You might find your way to the tavern nearby if you are looking for a bed. **[ok]**
29. Me: A tavern? Who keeps it? I haven't seen one yet.
    Maren: The tavern is just a short walk to the north of the square. I do not know who keeps the place. **[ok]**
30. Me: /day → (next day: day 2)

Day 2
31. Me: Good morning, Maren. Do you remember me? What do you recall of what I told you yesterday?
    Maren: I remember you well enough, and I recall you saying you intended to settle here for good. As for the rest of your stories, I have a fair bit of it in my head, but there are some things I simply don't know. **[ok]**
32. Me: Do you remember my trade, and where I come from?
    Maren: You told me you were a cooper and that you came from Dunmore. And I remember you brought me those two healing herbs yesterday, and I gave you twenty coins for them. **[ok]**
33. Me: Do you recall what I did for you yesterday?
    Maren: You brought me two healing herbs for me yesterday. I'm quite grateful for your help with that. **[ok]**
34. Me: Maren, I'll be honest, I worry the village won't take to an outsider. My father ran the Dunmore ferry and I always had people around me. Any advice on making friends here?
    Maren: The best way to be taken in is simply to be a good neighbor and show your face. People here are mostly honest folk, so if you're steady and kind, they'll find their way to liking you in time. **[ok]**
35. Me: Does the village have need of barrels or buckets? I could set up a little cooperage if I found a shed.
    Maren: I don't have any work for you at the moment, I'm afraid. I'm not sure of any empty sheds, but you'll have to ask about those yourself. **[slip]**
36. Me: Does Garrick have any family, do you know? He told me he has no wife or children.
    Maren: I don't know anything about his kin. Garrick is a private man, and I've never heard him speak of anyone but his work at the forge. **[ok]**
37. Me: Is there anything you worry about for the village, Maren? Anything I could help with beyond fetching herbs?
    Maren: I have no specific tasks for you to help with right now. As for my worries, the road to the south has been weighing on my mind lately, but I'm not sure how you could help with that. **[ok]**
38. Me: What's wrong with the south road? Bandits, or just mud?
    Maren: I have seen some things out there that don't sit right with me. I'm not certain if it's bandits or just the state of the mud, though I've had my doubts about both. **[slip]**
39. Me: I'll look into it. Thanks, Maren. I'm off to see Garrick again.
    Maren: Be careful on your way, and I hope your talk with Garrick goes well. Good day to you. **[ok]**
40. Me: /talk blacksmith → (you walk over to Garrick)
41. Me: Morning again, Garrick. Do you remember what I did for you yesterday?
    Garrick: You brought me three pieces of iron ore. You also told me you're a cooper. **[ok]**
42. Me: And what do you remember of me? Where I'm from, what I did for a living?
    Garrick: You're from Dunmore, a river town. You told me you're a cooper by trade. I remember you're from Dunmore and you lost your cooperage to a fire. **[ok]**
43. Me: I talked with Maren. She says the south road has been troubling her. Do you know anything about it?
    Garrick: Don't know a thing about the south road. I stay at the forge. **[ok]**
44. Me: What do you think of Maren? Has she always been elder?
    Garrick: She's a fair woman, knows the village well. Don't know if she's always been the elder. **[ok]**
45. Me: I'd like to buy some nails off you. I'm hoping to find a shed to set up a cooperage in. How much for a handful?
    Garrick: A bundle of nails is 2 coins each. I don't know how much a handful weighs, so you'll have to take a bundle. [Accept] [Decline] **[slip]**
46. Me: /accept
    Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. You're set for now. (you gave coins; you got bundle of nails) **[ok]**
47. Me: /inv → bread x3, coin x53, nails x1
48. Me: Garrick, would you like a loaf of bread? I've got three and I can't eat them all. Call it thanks for the work.
    Garrick: I don't take gifts. Keep your bread. **[ok]**
49. Me: Fair enough. Why did you become a smith? Did you ever want anything else?
    Garrick: I never wanted to be anything else. **[ok]**
50. Me: I'll be sleeping at the tavern tonight, I think. Do you know who keeps it?
    Garrick: Don't know who keeps the tavern. I don't go there much. **[ok]**
51. Me: /day → (next day: day 3)

Day 3
52. Me: Morning, Garrick. Day three for me here. What did I buy from you yesterday, and what did I tell you about my sister?
    Garrick: Yesterday, you bought 1 bundle of nails from me for 2 coins. You told me your father ran the ferry, your sister Wen lives in Dunmore, and you were a cooper from Dunmore who left after your cooperage burned down last winter. **[ok]**
53. Me: Impressive memory. Garrick, honestly, do you think I could make a life here? Anything you'd tell a newcomer?
    Garrick: Thornwick's a steady place if you're willing to put in the sweat. Just keep your word and work honest, and you'll do fine. You can make a life here if you're ready to put in the hard work and keep your word. **[ok]**
54. Me: I found out Maren has been elder forty years, by the way. And she says she doesn't know where she was born.
    Garrick: Forty years is a long time to hold the seat. I don't know much about her past, only what she lets people see. **[ok]**
55. Me: Any more work for me today? I'm happy to fetch or carry.
    Garrick: No work for you today. My forge is clear for the moment. **[ok]**
56. Me: Then I'll go see Maren and tell her you said hello.
    Garrick: Go on then. Give her my regards. **[ok]**
57. Me: /talk elder → (you walk over to Elder Maren)
58. Me: Good morning, Maren. Garrick sends his regards. He says I can make a life here if I keep my word.
    Maren: Good morning to you, too. **[slip]**
59. Me: Do you remember what I bought from Garrick yesterday, and who my sister is?
    Maren: You told me your sister is Wen and that she lives in Dunmore. **[ok]**
60. Me: Maren, about the south road. I'd like to walk it today and see what's troubling you. What exactly did you see out there?
    Maren: You are welcome to walk the road if you wish. I saw some strange markings on the trees and the ground looked churned up, as if by something heavy. **[ok]**
61. Me: Do you have anything for me to carry this time? I have 53 coins and a bundle of nails if that helps.
    Maren: I have no work for you today, I'm afraid. I'm sorry to disappoint you. **[ok]**
62. Me: My mother was a seamstress. She passed three winters ago, and that's part of why I couldn't stay in Dunmore after the fire. It felt like everything I had was gone.
    Maren: I remember you told me you're from Dunmore, where your sister Wen still stays. You also mentioned your father used to run the ferry there. **[slip]**
63. Me: Maren, what did I just tell you about my mother?
    Maren: You told me your mother was a seamstress who passed three winters ago. You also mentioned your father ran the ferry in Dunmore. **[ok]**
64. Me: Thank you for listening. Did you lose people yourself, Maren? In forty years you must have.
    Maren: I have lost some dear friends over the years, yes. It is the way of things, I suppose. **[ok]**
65. Me: I'd like to buy a loaf's worth of kindness, so to speak: can I buy you a drink at the tavern tonight? You and Garrick both.
    Maren: That is a kind thought, but I do not go for drinks at the tavern. I'm afraid I must decline. **[ok]**
66. Me: No trouble. Then let me give you a loaf of my bread instead, as a neighbor.
    Maren: That is very kind of you. I would be honored to accept a loaf of bread from a neighbor. [Give] **[ok]**
67. Me: /give
    Maren: Thank you, it is a very generous gift. I appreciate your kindness more than I can say. (you gave loaf of bread) **[ok]**
68. Me: /inv → bread x2, coin x53, nails x1
69. Me: Maren, I promise I'll walk the south road tomorrow and tell you what I find. Is that a deal?
    Maren: It is a deal, then. I shall be waiting to hear what you find out there. **[ok]**
70. Me: /day → (next day: day 4)

Day 4
71. Me: Morning, Maren. What did I promise you yesterday, and what did I give you?
    Maren: Yesterday, you gave me 1 loaf of bread as a gift. Good morning to you. **[slip]**
72. Me: And the south road? Did I promise you anything about it?
    Maren: I don't know much about the south road, other than it gives me a bit of worry. You haven't promised me anything about it. **[wrong]**
73. Me: /stop → (game over)

Final count (villager replies only, 61): ok 47 / slip 13 / wrong 1.
