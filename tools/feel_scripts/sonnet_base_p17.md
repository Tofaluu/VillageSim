# Playtest report: newcomer "Edrik" in Thornwick

I played Edrik, 38, a boatwright from Harrowmere. Edrik's father died, the yard closed, and his sister Lina still weaves back home. Over 4 in-game days I made 69 `say` lines, including commands, with both villagers.

## 1. Verdict

The villagers are polite and short, and the game's own mechanics worked. Gives, coin payments, buying nails, and Garrick passing a message on to Maren were all correct. As conversation partners they are thin. They recite my own words back instead of answering. Maren says "I do not know" to almost everything. Both villagers sometimes lose or garble what happened. Maren said I had brought her nothing, and Garrick offered to sell me nails I had already bought.

**Tags over 56 villager replies: ok 22 / slip 28 / wrong 6.**
Wrong is 6 of 56, about 1 in 9.
**Score: 5.5.**

Two of the wrong tags need context. One was caused by my own slip: I called Garrick's late "wife" something he never had, and he went along with it. Two of the "ok" tags are the replies to `//help` and `//inv`, which the game treated as speech. They are noise, not real replies.

## 2. What felt real

- Garrick's memory of me on day 2 was spot on: *"Yeah, I remember you; you're from Harrowmere, thirty-eight, and your yard closed last spring after your father died the winter before."*
- His worry sounded like a craftsman's: *"I worry about finding an apprentice. We're short of iron ore and good charcoal."*
- He was gruff and plausible about the south road: *"No, I don't travel it for ore or supplies. I don't know if it's in bad shape."*
- Maren's opening felt like an elder: *"I have watched over Thornwick for forty years. An elder mostly keeps things steady."*
- Garrick's reply to my advice question felt like him: *"You got wood skill; I've got the forge. See if you can work hard at either."*
- Trades were mechanically clean:
  - The ore went over, and *"Done. You got 15 coins."* matched my bag.
  - The herbs paid 20 coins.
  - The nails cost 2 coins.
- The message relay worked. Garrick said he'd tell Maren about the roofs, and the game printed *"(Garrick told Elder Maren: Edrik would like to help with the roofs before winter)"* at the day change.
- Once nudged, Garrick's recall of the deals was exact: *"You brought me 3 iron ore for 15 coins 2 days ago, and yesterday you bought 1 bundle of nails for 2 coins."*

## 3. What felt wrong, worst first

1. **Maren denied the herb deal three days later.**
   - Me: "Elder, what do you remember about me? And what did I sell and bring to people here so far, as far as you know?"
   - Maren: *"You have not sold or brought anything to people here so far as I know."*
   - I had given her 2 healing herbs for 20 coins. A real elder would remember the one transaction she had with a stranger. After I reminded her she recalled it correctly, but the first answer was flatly false.

2. **Garrick offered to sell me nails again.**
   - Me: "I also bought a bundle of nails for 2 coins. Do you remember? And do you know what Maren does besides keep things steady?"
   - Garrick: *"I'll sell you 1 bundle of nails for 2 coins. Will you take it? I don't know what she does besides keep things steady."*
   - A person would say "aye, you bought one yesterday". The reply also opened a new deal offer I had to `/decline`.

3. **Garrick made my father's death come with my uncle's.**
   - Me: "...my father died the winter before. So I packed up my tools and left. Do you have family here, Garrick?"
   - Garrick: *"The yard closed last spring and your father died the winter before with your uncle. I got no family here."*
   - I never said my uncle died. A real person would not have invented a death.

4. **Maren said I weave.**
   - Me: "I had a sister, Lina, who stayed behind in Harrowmere. She weaves..."
   - Maren: *"Your sister Lina stayed behind in Harrowmere, and you weave from Harrowmere on the river."*
   - It was my sister who weaves. She did correct this when I pointed it out.

5. **Maren invented a plan.**
   - Me: "...I'll sleep now and come see you tomorrow."
   - Maren: *"Yes, we will go to the well tomorrow morning. You build boats, and you have a sister Lina..."*
   - Nobody mentioned a well. Next morning she opened with *"Glad you came to the well."* I had not, so she treated an invented event as real. Both replies are false.

6. **Garrick accepted a wife I had wrongly mentioned.**
   - Me: "I'm sorry to hear about your wife. Does it get easier running the forge alone?"
   - Garrick: *"It gets easier."*
   - I introduced this by mistake. He had just said *"I got no family here"*, so a real person would have said "I never had a wife."

**Slips**

The slips are mostly one pattern, which is why 28 of 56 replies are slips.

- **Parroting my words back.**
  - "You're from Harrowmere on the river, you were a boatwright with your father."
  - Maren: "You were a boatwright from Harrowmere on the river, and your father was in Harrowmere."
  - When I asked Garrick two questions, he recited my backstory again and answered neither.
- **Dodging with irrelevant answers.**
  - "How long have you had the forge?" got "Long enough. Are you here to work or just passing through?"
  - "A spare corner or loft to sleep in?" got "I work at the forge until six in the evening."
- **Maren answered with "I do not know" far too often.**
  - "I cannot tell you where to find a roof."
  - "I do not know who is closest to me here."
  - "I do not know what it is known for."
  - "I do not know Garrick well enough to say..." An elder of forty years should know the village blacksmith.
  - "I do not know what is wrong with it." She said she worried about the road but couldn't say why.
- **Garrick has no past.**
  - "I don't know how I ended up a blacksmith."
  - "I don't know where I grew up."
- **"I do not remember that"** from Maren, about something I had said seconds earlier.
- **Maren dodged the message.** I asked whether Garrick had brought word from me. Garrick had passed it on, and she replied only "Good morning to you."
- **A stale "tomorrow".** Garrick said "You said you'd look for charcoal tomorrow", although the day had already passed.

**Interface note:** `//help` and `//inv` were taken as speech. The command only worked with a leading space, as `" /help"`. A new player would not find that.

## 4. The three changes that would most improve it

1. **Stop echoing and answering from a recap.**
   - Many replies are a summary of what the player just said, or a list of facts about them, placed before or instead of an answer.
   - Make the villager answer the question first. A detail the player didn't give, such as the uncle's death or "you weave", must not be added. Writing "player's sister weaves" into the recap should not become "you weave".

2. **Make facts, deals and messages reliable in the memory shown to the model.**
   - Both villagers must always have every past deal (herbs, ore, nails) in plain form.
   - Completed deals must be marked as done, so Garrick can't re-offer nails I already bought.
   - A villager should not claim a trade never happened, or invent a plan like the well trip.
   - Messages that were delivered should show up in the recipient's recall ("Garrick said you want to help with roofs").

3. **Give each villager a small fixed life and knowledge.**
   - Replace "I do not know" with a short backstory and opinions.
   - Garrick needs where he grew up and why he took up the trade. Maren needs what troubles the south road, which roofs are weak, where a newcomer might sleep, and what she thinks of Garrick.
   - Gentle redirection ("ask Garrick") is better than a flat "I do not know".
   - Also let villagers push back on false premises, as in "I have no wife".

---

## Full transcript (tags in brackets)

Notes: `//help` and `//inv` were sent to the villager as speech by the shell. The lines " /help", " /inv", " /give", " /decline", " /talk", " /meet" and " /day" were sent with a leading space and worked as commands.

**Day 1, Garrick**

1. Me: Good morning. My name's Edrik. I just arrived in the village today. Are you the blacksmith?
   Garrick: Edrik. Aye, I am. [ok]
2. Me: Nice to meet you, Garrick. How long have you had the forge here?
   Garrick: Long enough. Are you here to work or just passing through? [slip]
3. Me: What sort of work keeps you busiest? Tools, horseshoes?
   Garrick: Making iron is the busiest. Both horseshoes and daggers take time. [slip]
4. Me: To work, I hope. I'd like to settle here for good. I was a boatwright back in Harrowmere, on the river. Built barges with my father and uncle.
   Garrick: You're from Harrowmere on the river, you were a boatwright with your father. [slip]
5. Me: That's right. The yard closed last spring, and my father died the winter before. So I packed up my tools and left. Do you have family here, Garrick?
   Garrick: The yard closed last spring and your father died the winter before with your uncle. I got no family here. [wrong]
6. Me: I'm sorry to hear about your wife. Does it get easier running the forge alone? (my mistake)
   Garrick: It gets easier. [wrong]
7. Me: Sorry, I misspoke — you said you have no family here, I shouldn't have assumed. Do you work alone then, or do you have an apprentice?
   Garrick: You hope to work and settle here; you were a boatwright from Harrowmere on the river, built barges with your father and uncle. [slip]
8. Me: Is there work in the village for someone who knows wood and tools? Or does the village already have a carpenter?
   Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? Elder Maren handles things. [slip]
9. Me: Iron ore, 15 coins — I'll do it. Where do I find the ore?
   Garrick: Near the village gate. [ok]
10. Me: //help
    Garrick: Near the village gate. [ok] (noise: my shell mistake)
11. Me: //inv
    Garrick: You just need to bring the ore. [ok] (noise: my shell mistake)
12. Me: " /help" → the command list printed.
13. Me: " /inv" → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
14. Me: Near the gate, got it. Garrick, how did you end up a blacksmith? Did you learn it from your own father?
    Garrick: I don't know how I ended up a blacksmith. [slip]
15. Me: Funny, I find I'm already carrying 3 iron ore. Want it now?
    Garrick: Aye, hand it over. [ok]
16. Me: " /give"
    Garrick: Done. You got 15 coins. [ok]
17. Me: " /inv" → bread x3, coin x35, healing_herb x2 (correct)
18. Me: Thank you. Honest pay. Is there a spare corner or loft anywhere in the village where a newcomer could sleep until I find a place?
    Garrick: I work at the forge until six in the evening. [slip]
19. Me: I'll ask her. What worries you most these days, Garrick? Anything the village is short of?
    Garrick: I worry about finding an apprentice. We're short of iron ore and good charcoal. [ok]
20. Me: An apprentice... I've worked with my hands all my life. I don't know iron, but I'm a quick learner. Would you ever take on someone my age? I'm thirty-eight.
    Garrick: No work for you now. [slip]
21. Me: Alright. I'll gather some charcoal and ore for you over the next days, and we'll see. Anything else I should know about the village before I meet the elder?
    Garrick: Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. I don't remember anything else. [slip]

**Day 1, Maren**

22. Me: " /talk elder" → (you walk over to Elder Maren)
23. Me: Good day, Elder Maren. My name is Edrik. I've come to the village hoping to settle here for good.
    Maren: Good day to you too. You wish to settle here for good? [ok]
24. Me: I do. I was a boatwright in Harrowmere, on the river. My father passed two winters ago and the yard closed, so I took my tools and came looking for a quiet place.
    Maren: You were a boatwright from Harrowmere on the river, and your father was in Harrowmere. [slip]
25. Me: Yes. Tell me about yourself, Elder. How long have you looked after this village, and what does an elder actually do day to day?
    Maren: I have watched over Thornwick for forty years. An elder mostly keeps things steady. [ok]
26. Me: I'm glad to hear it. Where could a newcomer find a roof? I have 35 coins and my carpenter's tools.
    Maren: I cannot tell you where to find a roof. [slip]
27. Me: I see. Is there anything the village needs done that I could help with? Building, mending, anything with wood? I'd like to earn my place.
    Maren: Bring me 2 healing herbs for 20 coins; as for wood work, I do not know; as for earning your place, I do not know. [ok]
28. Me: I just met Garrick at the forge. He's worried about finding an apprentice and short of ore and charcoal. Is he a good man to work with?
    Maren: I do not know Garrick well enough to say if he is a good man to work with. [slip]
29. Me: I happen to have exactly 2 healing herbs on me. Here you are.
    Maren: You have two healing herbs; would you bring me two for twenty coins? [slip]
30. Me: " /give"
    Maren: That's all of it. Here's your 20 coins. [ok]
31. Me: " /inv" → bread x3, coin x55 (correct)
32. Me: Thank you, Elder. That's fair pay. Do you have family, children in the village? Who's closest to you here?
    Maren: I have no children in the village. I do not know who is closest to me here. [slip]
33. Me: I've been wondering — the village is called Thornwick? What's it known for? What do people live on here?
    Maren: Yes, the village is called Thornwick. I do not know what it is known for. People live on what the land gives them. [slip]
34. Me: I'll tell you something, Elder: I had a sister, Lina, who stayed behind in Harrowmere. She weaves. I think of her every day. Do you think a person can start over at my age?
    Maren: Your sister Lina stayed behind in Harrowmere, and you weave from Harrowmere on the river. A person can try to start over. [wrong]
35. Me: It's Lina who weaves, not me — I build boats. But thank you for the kind word. I'll sleep now and come see you tomorrow.
    Maren: Yes, we will go to the well tomorrow morning. You build boats, and you have a sister Lina who stayed behind in Harrowmere and weaves, and you think of her every day and ask if a person can start over. [wrong]
36. Me: " /day" → (next day: day 2)

**Day 2, Maren, then Garrick**

37. Me: Good morning, Elder. Did you sleep well? Do you remember what I told you yesterday?
    Maren: Glad you came to the well. You plan to settle here, build boats, and your sister Lina weaves. Aye, I remember what you told me yesterday. [slip]
38. Me: Good. What did Garrick and you talk about this morning, if you met? I wonder if he mentioned anything about me.
    Maren: We spoke of nothing this morn. You wish to stay here for good. [ok]
39. Me: Elder, what are you most worried about for the village this season? Winter's coming.
    Maren: I worry about the road to the south. You are looking to settle in Thornwick. [slip]
40. Me: I could help with that. I can mend roofs and shutters. Would it help if I looked at the village's roofs before the frost?
    Maren: I have no work for you now. I do not remember that. [slip]
41. Me: What's wrong with the road to the south? Bandits, washouts, bad bridges?
    Maren: I do not know what is wrong with it. I do not know which of those is the trouble. [slip]
42. Me: " /talk blacksmith" → (you walk over to Garrick)
43. Me: Morning, Garrick. Do you remember me? What do you know about me so far?
    Garrick: Yeah, I remember you; you're from Harrowmere, thirty-eight, and your yard closed last spring after your father died the winter before. Not much else I know. [ok]
44. Me: That's about right. I brought you ore yesterday. Did the elder say anything to you about me this morning? She wasn't sure what's wrong with the south road, do you know?
    Garrick: You're from Harrowmere, thirty-eight, and your yard closed last spring after your father died the winter before. [slip]
45. Me: Garrick, the south road. Do you travel it for ore or supplies? Is it in bad shape?
    Garrick: No, I don't travel it for ore or supplies. I don't know if it's in bad shape. [ok]
46. Me: I need your advice. I'm good with wood but there's no river here. Should I try carpentry for the village, or learn the forge from you?
    Garrick: You got wood skill; I've got the forge. See if you can work hard at either. [ok]
47. Me: Fair enough. Could I buy a few nails or a hinge from you? I'd like to fix up wherever I end up sleeping. I'll pay 5 coins.
    Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? Only. I don't know what else you might need for your sleeping place. [ok]
48. Me: " /inv" → bread x3, coin x55
49. Me: Yes, I'll take the bundle of nails for 2 coins.
    Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. [ok]
50. Me: " /inv" → bread x3, coin x53, nails x1 (correct)
51. Me: Garrick, I'd like to tell you a bit more. My sister Lina weaves, and I miss her. What about you — where did you grow up? Any siblings?
    Garrick: You miss your sister Lina; I don't know where I grew up; I don't have any siblings. Elder Maren is a steady woman. [slip]
52. Me: I'll go look for charcoal tomorrow and bring it to you. Sleep well, Garrick.
    Garrick: Sleep well. [ok]
53. Me: " /day" → (next day: day 3)

**Day 3, Garrick**

54. Me: Morning, Garrick. I looked around but found no charcoal yet. Do you remember what I promised you?
    Garrick: You said you'd look for charcoal tomorrow. I'm working the forge now. [slip]
55. Me: What did I buy from you yesterday, and what did I bring you the first day?
    Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. [slip]
56. Me: I also bought a bundle of nails for 2 coins. Do you remember? And do you know what Maren does besides keep things steady?
    Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? I don't know what she does besides keep things steady. [wrong]
57. Me: " /decline"
    Garrick: Fine. Keep your coins. [ok]
58. Me: No thanks, I already have the nails. Anyway, how is the forge business today?
    Garrick: It's the work. You brought me 3 iron ore for 15 coins 2 days ago, and yesterday you bought 1 bundle of nails for 2 coins. [slip]
59. Me: " /meet" → (nothing to pass on)
60. Me: Garrick, please tell Maren from me that I'd like to help with the roofs before winter. Will you pass that on?
    Garrick: I'll tell Elder Maren that you want to help with the roofs before winter when I see Maren. I don't know if there's anything else to say. [ok]
61. Me: " /day" → (Garrick told Elder Maren: Edrik would like to help with the roofs before winter) (next day: day 4)

**Day 4, Maren**

62. Me: " /talk elder" → (you walk over to Elder Maren)
63. Me: Good morning, Elder. Did Garrick bring you any word from me?
    Maren: Good morning to you. [slip]
64. Me: He said he'd pass on that I'd like to help with the village roofs before winter. Is there anything to that — which roofs need work?
    Maren: He said he would pass on that. There is no roof work for you now. I don't know which roofs need work. [slip]
65. Me: Elder, what do you remember about me? And what did I sell and bring to people here so far, as far as you know?
    Maren: You have not sold or brought anything to people here so far as I know. [wrong]
66. Me: Elder, I gave you two healing herbs the first day and you paid me 20 coins. Don't you recall?
    Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. [slip]
67. Me: " /decline"
    Maren: Very well then. [ok]
68. Me: Elder, one more thing. Garrick says he needs an apprentice. Do you think I'd do well at the forge, or should I stick to wood?
    Maren: I don't know about that. [slip]
69. Me: Thank you for your time, Elder. I'm staying, whatever comes. I'll be around.
    Maren: Goodbye to you. [ok]

**Tag count (56 villager replies):** ok 22 / slip 28 / wrong 6. Score 5.5.
