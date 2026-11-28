# Playtest Report: Thornwick Village Prototype

## 1. Verdict

Talking with the villagers feels promising in quiet storytelling moments—especially with Elder Maren, who builds atmosphere around Thornwick, remembers your name and backstory across days, and passes messages overnight—but it frequently breaks down into stiff, evasive, or contradictory program behavior. Trade and deal tracking with Garrick repeatedly broke down over items he claimed to sell (hammers, horseshoes) versus what the game could actually transfer, and both villagers occasionally echoed raw memory records, inverted who owed whom, or hallucinated plans. Because false statements happened roughly once in every 6 replies and deals/items went wrong multiple times, this session lands at a **4** on the scale.

- **Tag counts:** `28 ok` / `25 slip` / `10 wrong` (63 villager replies across 56 spoken lines and 7 offer/give interactions over 3 in-game days)
- **Score:** **4 / 10**

---

## 2. What Felt Real

- **Maren's secrecy, warmth, and worldbuilding around Thornwick and the forest road:**
  > **Elder Maren:** "That is very fortunate indeed. The herbs will help keep our village healthy; as for why I need them, that is a secret you shall not learn until we know each other better."
  > **Elder Maren:** "The worry is old, not new; the woods shift in ways that do not fit on any map, and I have watched too many travelers vanish without a trace. But you are welcome here in Thornwick as long as you stay close to the gate."
  Connecting the shifting woods to Clara's mapmaking felt genuinely responsive and natural.

- **Maren following up on her secret a day later and weaving in Clara's background:**
  > **Elder Maren:** "As for my herbs yesterday, I needed them simply because I am old and do not always feel quite as strong as I used to, so a little help from nature is welcome here in Thornwick."
  > **Elder Maren:** "You are from Redwater and you work as a mapmaker, though I admit my memory of all our dealings is not as sharp as it should be. Thornwick is quiet, but the forest road to the south worries me; I would hope a person like you finds it safe enough to settle here one day."
  > **Elder Maren:** "Good day to you, Clara. Walk safely along the road, and may your maps be true."

- **Overnight message delivery and turning up for planned meetups:**
  On Day 2 morning, Garrick knew Maren had passed word about the horseshoe and greeted Clara on time at the forge:
  > **Garrick:** "Maren told me you'd like to buy one of my iron horseshoes for good luck before you leave. We agreed last night to come here together this morning, so you're right on time."
  And on Day 2 afternoon, Maren remembered the gate-sketch plan from Day 1:
  > **Elder Maren:** "Good afternoon, Clara; yes, we agreed to walk together to the village gate this very afternoon so you can finish showing me your rough sketch. I am glad the work is done and that you have come as planned."

- **Garrick's grounded backstory and building on Maren's forest worry:**
  > **Garrick:** "My father taught me at the forge before I could hold a plow. I was born in Thornwick and haven't left these fields since."
  > **Garrick:** "I meant I saw tracks at the gate that look like a man walked there, not deer. Yes, Clara, I know your name."
  And Maren reacted naturally when asked about Garrick's cryptic relayed line:
  > **Elder Maren:** "Garrick is often too busy for his words, but he meant well. As for those tracks near the gate, no, I do not know anything of them; I have watched the road to the south for many years, but this is new to me."

---

## 3. What Felt Wrong (Worst First)

1. **Phantom shop inventory, contradictory pricing, and mismatched `/accept` / `/give` binding (Garrick, Day 2 morning):**
   - **Player:** `/give` *(after agreeing to pay 8 coins for the horseshoe Garrick priced at 8 coins and told me to hand coins over for)*
     **Garrick:** `You bring me eight coins? That is not what we agreed.`
   - **Player:** `What do you mean that's not what we agreed? You said eight coins for the horseshoe! If you don't actually have a horseshoe to hand over, what items do you physically have right there on your rack that I can buy?`
     **Garrick:** `You sold me three chunks of iron ore for nine coins yesterday, and earlier today we agreed that you would bring me three more chunks. You still have not handed over any coins for the horseshoe yet.`
   - **Player:** `Wait—let's forget the horseshoe for a moment since our deal keeps getting tangled up. I didn't see any loose ore near the gate earlier. Do you have any other task around the forge I could do right here, or would you like to buy a fresh loaf of bread from me for your lunch?`
     **Garrick:** `You still owe me three chunks of iron ore found near the gate; you agreed to bring them. I do not buy bread, nor am I looking for other errands right now.`
   - **What a real person would have done:** A real blacksmith would know what he actually has on his rack and what price he just named seconds earlier, wouldn't ask for coins and then claim 8 coins wasn't what we agreed, and wouldn't confuse me agreeing to buy a horseshoe with agreeing to bring him 3 chunks of ore (especially when there is no way in the world to mine ore by the gate).

2. **Inventing a hammer price and immediately denying he sells hammers (Garrick, Day 1):**
   - **Player:** `I'd like to buy one hammer right now. How many coins do you want for it?`
     **Garrick:** `A good iron hammer costs 3 coins each, but if you mean ore, I don't sell that - I only buy it from you for three coins each. Tell me which you want and we can talk.`
   - **Player:** `One good iron hammer for three coins, please—I accept that price!`
     **Garrick:** `You misunderstand me; I do not sell hammers or ore. I only buy raw iron from you.`
   - **What a real person would have done:** If he didn't have hammers for sale, he wouldn't have spent three turns saying "I have horseshoes, tools like hammers" and quoting "3 coins each" only to reverse himself the moment I said yes.

3. **Inverting who paid whom and denying her own Day 1 story (Elder Maren, Day 2 afternoon):**
   - **Player:** `That makes complete sense, Elder Maren—I'm glad those herbs could help you feel stronger. You mentioned yesterday that travelers have vanished on the south forest road and that the woods shift. Did someone you knew ever go missing out there? And do you remember where I traveled here from?`
     **Elder Maren:** `You have me confused, Clara; I remember you bringing me two healing herbs yesterday and paying me twenty coins for them, but I do not recall anyone going missing or knowing where you traveled from. Please, let us focus on walking to the gate so you can show me your sketch of it.`
   - **What a real person would have done:** Maren paid *me* 20 coins for the herbs, and she was the one who told me the day before that "I have watched too many travelers vanish without a trace." A real person might forget where a newcomer traveled from, but wouldn't flip who paid whom or claim they don't recall anyone going missing after describing it the day before.

4. **Ignoring an evening question to replay a morning message dump verbatim, then hallucinating a trip to a well (Garrick, Day 3 evening):**
   - **Player:** `Evening, Garrick! Winding down at the forge? Elder Maren told me travelers stay at the tavern terrace to the north—is it a good spot to get a meal and turn in for the night?`
     **Garrick:** `I passed your message to Maren. Maren told me you would like to buy one of his iron horseshoes for good luck when you meet him yesterday morning, if he can set one aside; and you looked near the gate and couldn't find any iron ore to gather, so you won't be able to finish that ore order, and ask if he'll be at the forge this morning.`
   - **Player:** `Haha, we already talked about that this morning, Garrick! Well, get some rest tonight—I'll see you around Thornwick tomorrow.`
     **Garrick:** `We already talked about that this morning. I'm not heading to the well with you tomorrow; I'll be working here until late.`
   - **What a real person would have done:** Answered whether the tavern terrace is a good place for a meal and a bed, instead of repeating an old message summary word-for-word in the third person ("his iron horseshoes", "meet him yesterday morning") and inventing an imaginary plan to go to a well.

5. **Falsely claiming I picked up ore and falsely claiming he passed a message (Garrick, Day 3 morning):**
   - **Player:** `Morning, Garrick! Glad to see you at the forge. Did Elder Maren let you know what I told her about the iron ore by the gate?`
     **Garrick:** `I passed your message to Maren. Maren told me you would like to buy one of his iron horseshoes for good luck when you meet him yesterday morning, if he can set one aside; and you looked near the gate and couldn't find any iron ore to gather, so you won't be able to finish that ore order, and ask if he'll be at the forge this morning. Maren knows what you said.`
   - **Player:** `Glad you remember! Listen, since I couldn't find iron ore by the gate, is there anything at all you'd sell me right now, or a job I can actually do for you here—like helping at the forge or carrying a message to Elder Maren this afternoon?`
     **Garrick:** `I have a job waiting for you to bring three more chunks of iron ore, but I don't sell charcoal or nails today. You told me you were looking for an iron horseshoe and picked up those three chunks, but there was no loose ore near the gate earlier.`
   - **What a real person would have done:** Wouldn't claim he passed a message I never gave him (especially when the overnight relay sent `"anything you want Clara to tell Maren"`, which Maren later parroted as `"Garrick told me anything you want you to tell me"`), and wouldn't say I picked up three chunks of ore in the same breath as saying there was no loose ore near the gate.

6. **Getting the direction of an item transfer backwards upon `/accept` (Garrick, Day 1):**
   - **Player:** `/accept` *(handing Garrick 3 iron ore for 9 coins)*
     **Garrick:** `You have the ore and I've paid you nine coins. As for what I make, I forge horseshoes, tools, and plain iron weapons here at the forge.`
   - **What a real person would have done:** Said "I have the ore" (or "Thanks for the ore"), not "You have the ore" right as he took it into his own stock.

---

## 4. Three Changes That Would Most Improve It

1. **Ground villager trade dialogue strictly in real inventory and active offer state:**
   Villagers should never quote prices for items they cannot actually transfer in the game engine (hammers, horseshoes), and `/accept` / `/give` should clearly echo what offer is active rather than silently binding to a different deal (like Garrick's ore job) when the player thinks they are buying an item. Likewise, transaction summaries fed to the model must make direction unambiguous (`player -> villager` vs `villager -> player`) so villagers never say "You have the ore" or "paying me twenty coins" backwards.

2. **Paraphrase and rewrite memory/message records instead of pasting raw prompts:**
   Both villagers repeatedly dumped memory records verbatim (`"2 days ago, you did a job for me..."`) and kept third-person pronouns intact (`"buy one of his iron horseshoes... when you meet him"`). Also, overnight message generation should only fire when a villager actually agreed to pass a specific message—not turn a conversational question like `"anything you want me to tell her"` into a garbled relay (`"anything you want Clara to tell Maren"`).

3. **Keep the model focused on answering the player's actual turn before surfacing background memories:**
   Too many turns ended up dodging half of a two-part question, repeating an irrelevant rule (`"I don't sell ore"` four times in a row), or dumping yesterday's messages over a simple evening greeting. Ensuring the reply directly addresses what the player just asked or showed (e.g., reacting to the gate sketch or answering about the tavern terrace) before bringing up background state would eliminate most of the `[slip]` turns.

---

## 5. Full Transcript

### Day 1 — Garrick (Blacksmith)

1. **Player:** Hello there! You must be the blacksmith. I'm Clara, just arrived in the village today. Do you have a minute to chat?
   **Garrick:** I am Garrick. I've got my hands full with the heat today, but you're welcome to speak if you aren't here to sell or buy anything. `[slip]`

2. **Player:** It really is warm by that forge. I'm a mapmaker from Redwater, looking for a quiet place to settle and chart the valley. What's life like here, and what keeps you so busy at the anvil?
   **Garrick:** The heat is part of the trade. Life here means keeping the roads safe and the fields fed, while I keep my bellows pumping for iron and charcoal that's always too expensive to come by. `[ok]`

3. **Player:** Funny you mention iron—I actually picked up three chunks of iron ore on my way here. Why is it so hard to get around here, and who else lives in the village besides you?
   **Garrick:** Three chunks is a start, but don't expect me to buy them cheap. We also got Elder Maren running things and a few farmers out in the fields. `[slip]`

4. **Player:** Fair enough! How much would you offer for my three chunks of iron ore, and do you have anything for sale—like a sturdy knife or compass—or any work a newcomer could help with?
   **Garrick:** I'll give you nine coins for the three chunks of ore, but I don't sell knives or compasses here. Tell me if you agree to that price. `[ok]`

5. **Player:** Nine coins for the three chunks sounds fair to me! Let's do it. What kinds of things do you actually make and sell here?
   **Garrick:** Deal. You hand me the ore and I pay you nine coins. `[slip]`

   *(check `/inv`: `iron_ore x3, bread x3, coin x20, healing_herb x2`)*

6. **Player:** `/accept` *(button: accept)*
   **Garrick:** You have the ore and I've paid you nine coins. As for what I make, I forge horseshoes, tools, and plain iron weapons here at the forge. `[wrong]`
   *(you gave iron ore; you got coins)*
   *(check `/inv`: `bread x3, coin x29, healing_herb x2`)*

7. **Player:** Thanks for the coins! Since you forge tools, do you have a small hatchet or hammer I could buy for clearing brush while I map the woods? And do you happen to have any work or errands I could help with?
   **Garrick:** I don't sell ores; I only sell my wares. I have horseshoes, tools like hammers, and plain iron weapons. `[slip]`

8. **Player:** A hammer would be great! How much for a good iron hammer?
   **Garrick:** You misunderstand; I do not sell ore, only buy it from folk like you at three coins a chunk. As for tools, I have hammers and nails if you wish to purchase those, though I don't accept work here unless you can swing an axe as well as talk about maps. `[slip]`

9. **Player:** Haha, I can swing an axe well enough when needed—what kind of axe work did you have in mind? And name your price for a hammer!
   **Garrick:** I don't sell ore, I only buy it at three coins the chunk. I have hammers and nails if you want them for work, but ask first before you expect me to offer any special errands. `[slip]`

10. **Player:** I'd like to buy one hammer right now. How many coins do you want for it?
    **Garrick:** A good iron hammer costs 3 coins each, but if you mean ore, I don't sell that - I only buy it from you for three coins each. Tell me which you want and we can talk. `[slip]`

11. **Player:** One good iron hammer for three coins, please—I accept that price!
    **Garrick:** You misunderstand me; I do not sell hammers or ore. I only buy raw iron from you. `[wrong]`

12. **Player:** Wait—you just told me a good iron hammer costs three coins! Why did you change your mind? Is there anything you do have for sale today, or maybe Elder Maren knows where I can get supplies?
    **Garrick:** Maren hasn't told me anything about you. `[slip]`

13. **Player:** Well, I haven't met Maren yet—I'm heading over to introduce myself soon. What's Maren like, and how long has this village been here?
    **Garrick:** Maren runs things fairly enough. The village is as old as the stones in my forge; I don't keep track of years like that. `[ok]`

14. **Player:** I'll head over to speak with Maren now. Should I come back and check in with you tomorrow morning? Also, is there anything you'd like me to mention to Maren for you?
    **Garrick:** Maren keeps a clean ledger and listens well. You can go talk to her; tell her I am busy with the bellows until evening. `[ok]`

15. **Player:** Will do, I'll let her know you're busy with the bellows until evening. Can I meet you back here at the forge tomorrow morning?
    **Garrick:** Yes, you can find me here at the forge tomorrow morning when I am working. Tell Maren to expect my reply if she asks about it. `[slip]`

### Day 1 — Elder Maren

*(command `/talk elder` -> `you walk over to Elder Maren`)*

16. **Player:** Good day, Elder Maren! I'm Clara, just arrived from Redwater. I'm a mapmaker hoping to settle down somewhere quiet and chart the valley. I just came from the forge—Garrick asked me to tell you he's busy with the bellows until evening.
    **Elder Maren:** Good day to you, Clara. The forge being busy is no surprise; I've seen Garrick's hands at work before. `[ok]`

17. **Player:** Could you tell me a bit about the village and what it's like living here? I'd love to learn the lay of the land—and if there's any work you need done or anything I could buy or trade for supplies, let me know.
    **Elder Maren:** The village is quiet and the fields are good enough to grow bread, though I have a little request: would you be willing to bring me 2 healing herbs in exchange for 20 coins? `[slip]`

18. **Player:** You're in luck—I actually gathered two healing herbs along the road on my way here! What do you need them for? I'd be glad to take the job and trade them for twenty coins.
    **Elder Maren:** That is very fortunate indeed. The herbs will help keep our village healthy; as for why I need them, that is a secret you shall not learn until we know each other better. `[ok]`

19. **Player:** `/accept` *(button: accept)*
    **Elder Maren:** Then that is settled; please bring those two healing herbs to me, and I will pay you twenty coins once they are in my hand. Welcome to Thornwick, Clara. `[ok]`

20. **Player:** `/give` *(button: give)*
    **Elder Maren:** That is all of it. Here are your twenty coins; you have done a kindness for us by bringing them safely. `[ok]`
    *(you gave healing herb; you got coins)*
    *(check `/inv`: `bread x3, coin x49`)*

21. **Player:** Thornwick—I'll write that at the top of my first map! Thank you for the twenty coins. How long have you been Elder of Thornwick, and what's the village known for? Do you or anyone else sell supplies like paper, food, or tools?
    **Elder Maren:** Forty years I have watched over this place; we are known mostly for our bread and our quiet life by the forest. As for your things, you can buy a loaf of bread or a healing herb from me, but I do not sell paper or tools myself, nor will I push my wares upon you unless you ask. `[ok]`

22. **Player:** Forty years is a long time to watch over Thornwick! What's in the forest nearby—is it safe to walk and map? Also, I'd love to buy a fresh loaf of your village bread; how much for one loaf?
    **Elder Maren:** It comes to 2 coins for 1 loaf of bread. Forty years is a long time indeed. `[slip]`

23. **Player:** Two coins for a loaf sounds wonderful—I'll take one! And what about the forest nearby—is it safe for me to walk through and map, or are there things I should watch out for?
    **Elder Maren:** That loaf of bread is yours for 2 coins, though I must warn you that the forest road to the south is quiet only when we are careful, and I would not recommend walking there until you know these woods better. Shall we make this exchange now? `[ok]`

24. **Player:** `/accept` *(button: accept)*
    **Elder Maren:** There is your loaf for those two coins; take it well. As for the forest road, be warned that I worry quietly about it, so tread with care before you venture too far into the woods. `[ok]`
    *(you gave coins; you got loaf of bread)*
    *(check `/inv`: `bread x4, coin x47`)*

25. **Player:** Thank you for the bread! Why do you worry about the forest road to the south? Has something been happening out there?
    **Elder Maren:** The worry is old, not new; the woods shift in ways that do not fit on any map, and I have watched too many travelers vanish without a trace. But you are welcome here in Thornwick as long as you stay close to the gate. `[ok]`

26. **Player:** That sounds eerie—especially for someone trying to draw a map! I'll stick close to the gate for now. How long have you and Garrick lived in Thornwick together, and if you see him tonight, could you pass word to him for me? Tell him I'd like to buy one of his iron horseshoes for good luck when I meet him tomorrow morning, if he can set one aside.
    **Elder Maren:** I'll tell Garrick when I see him. Garrick and I have lived here together for as long as I can remember; he is the only other soul in this cottage besides myself. `[slip]`

27. **Player:** Wait, you and Garrick share a cottage? I thought there were farmers out in the fields too—do many folks live in Thornwick? Also, could I meet you back here tomorrow afternoon to show you my first sketch of the village gate?
    **Elder Maren:** There are others in the fields and at the square, though we keep to our own corners much of the time. I will tell Garrick that you wish to buy a horseshoe for good luck when you meet him tomorrow. `[slip]`

28. **Player:** Thank you, Elder Maren! Would tomorrow afternoon work for me to come back and show you my sketch of the village gate?
    **Elder Maren:** Tomorrow afternoon suits me; I will come to you at the village gate then. You may show your sketch of the gate to me there, and we shall see how it looks on your map. `[ok]`

### Day 2 — Garrick (Blacksmith)

*(command `/day` -> `Elder Maren told Garrick: Clara would like to buy one of his iron horseshoes for good luck when they meet him tomorrow morning, if he can set one aside` -> `next day: day 2`)*
*(command `/talk blacksmith` -> `you walk over to Garrick`)*

29. **Player:** Good morning, Garrick! I'm here just as we planned. Did Elder Maren happen to pass along my message?
    **Garrick:** Maren told me you'd like to buy one of my iron horseshoes for good luck before you leave. We agreed last night to come here together this morning, so you're right on time. `[slip]`

30. **Player:** That's great she passed it along! Do you have an iron horseshoe set aside for me, and how many coins is it? Also, do you have any work at the forge or errands today I could earn a coin or two doing?
    **Garrick:** Yes, I have the horseshoe set aside for you. As for work, my forge is low on ore, so I only need three chunks of iron ore brought to me before noon; I'll pay you fifteen coins for it. `[slip]`

31. **Player:** Fifteen coins for three chunks of iron ore—that's even better than yesterday's nine! Where around Thornwick can someone find iron ore? And how many coins do you want for that horseshoe?
    **Garrick:** The ore is found near the village gate. You asked about the horseshoe price; I sell it for eight coins, not more. `[ok]`

32. **Player:** Eight coins sounds fair—I'll buy the iron horseshoe right now!
    **Garrick:** You are buying the horseshoe, not the ore. I do not sell iron ore to anyone; I only accept three chunks of it from an apprentice in exchange for fifteen coins. `[slip]`

33. **Player:** `/accept` *(button: accept)*
    **Garrick:** Agreed. `[slip]`
    *(check `/inv`: `bread x4, coin x47`)*

34. **Player:** Hold on, Garrick—I didn't get the horseshoe and my coins didn't leave my pouch! Do you actually have an iron horseshoe to hand over for eight coins, or did you mean something else when you said 'Agreed'?
    **Garrick:** I have one set aside if you want it for eight coins. I was just clarifying the deal: I do not sell ore, but you can buy this horseshoe now. `[ok]`

35. **Player:** Alright, here are eight coins—please hand over the iron horseshoe! Oh, and by the way, do you remember what brought me to Thornwick and where I traveled from?
    **Garrick:** You haven't handed over any coins yet, so I cannot give you the horseshoe. As for where you came from, I know you are a mapmaker looking for a quiet place to settle and chart this valley, and perhaps some work with your hands. `[ok]`

36. **Player:** `/give` *(button: give)*
    **Garrick:** You bring me eight coins? That is not what we agreed. `[wrong]`
    *(check `/inv`: `bread x4, coin x47`)*

37. **Player:** What do you mean that's not what we agreed? You said eight coins for the horseshoe! If you don't actually have a horseshoe to hand over, what items do you physically have right there on your rack that I can buy?
    **Garrick:** You sold me three chunks of iron ore for nine coins yesterday, and earlier today we agreed that you would bring me three more chunks. You still have not handed over any coins for the horseshoe yet. `[wrong]`

38. **Player:** Wait—let's forget the horseshoe for a moment since our deal keeps getting tangled up. I didn't see any loose ore near the gate earlier. Do you have any other task around the forge I could do right here, or would you like to buy a fresh loaf of bread from me for your lunch?
    **Garrick:** You still owe me three chunks of iron ore found near the gate; you agreed to bring them. I do not buy bread, nor am I looking for other errands right now. `[wrong]`

39. **Player:** Alright, I'll head over to the village gate and look around, though I can't promise I can dig up ore without tools. I'm meeting Elder Maren at the gate this afternoon—anything you want me to tell her?
    **Garrick:** I'll tell Maren when I see her. I will tell Maren myself this afternoon. `[slip]`

### Day 2 — Elder Maren

*(command `/time` -> `it is now midday`; command `/time` -> `it is now afternoon`; command `/talk elder` -> `you walk over to Elder Maren`)*

40. **Player:** Good afternoon, Elder Maren! Here I am as we arranged yesterday—I've finished my rough sketch of the village gate!
    **Elder Maren:** Good afternoon, Clara; yes, we agreed to walk together to the village gate this very afternoon so you can finish showing me your rough sketch. I am glad the work is done and that you have come as planned. `[ok]`

41. **Player:** Speaking of the village gate—Garrick told me iron ore can be found near there, and he's hoping I'll bring him three chunks. Do you know where near the gate people find iron ore? Also, since we've chatted a bit now, are you ready to tell me why you needed those two healing herbs yesterday?
    **Elder Maren:** Garrick told me about the iron ore, but he did not tell me exactly which spot near the gate yields the best chunks; you will have to look for it when we walk there. As for my herbs yesterday, I needed them simply because I am old and do not always feel quite as strong as I used to, so a little help from nature is welcome here in Thornwick. `[slip]`

42. **Player:** That makes complete sense, Elder Maren—I'm glad those herbs could help you feel stronger. You mentioned yesterday that travelers have vanished on the south forest road and that the woods shift. Did someone you knew ever go missing out there? And do you remember where I traveled here from?
    **Elder Maren:** You have me confused, Clara; I remember you bringing me two healing herbs yesterday and paying me twenty coins for them, but I do not recall anyone going missing or knowing where you traveled from. Please, let us focus on walking to the gate so you can show me your sketch of it. `[wrong]`

43. **Player:** Haha, you've got that backward, Elder Maren—you paid me twenty coins for those two healing herbs! And I came from Redwater. Yesterday you told me you'd watched too many travelers vanish without a trace on the south forest road! Anyway, here's my sketch of the village gate—what do you think of it?
    **Elder Maren:** Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it. `[slip]`

44. **Player:** Yes, that's right! Look here at my sketch of the village gate—did I get the stonework and the road heading south right? And what landmark in Thornwick should I draw next?
    **Elder Maren:** Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it; yesterday, you bought 1 loaf of bread from me for 2 coins. You are right about the payment, Clara, and I am glad to hear you came from Redwater. `[slip]`

45. **Player:** Could you do me a favor and pass word to Garrick when you see him tonight? Tell him I looked near the gate and couldn't find any iron ore to gather, so I won't be able to finish that ore order—and ask if he'll be at the forge tomorrow morning. Also, do you have any small jobs I could help you with tomorrow?
    **Elder Maren:** I shall pass that message to Garrick when we meet; as for small jobs, I have none to offer you right now, but I am always glad of a hand with the harvest if the need arises. `[ok]`

46. **Player:** Thank you! Who are the farmers here in Thornwick, and what do you grow besides grain for bread? Also, in case I ever get scratched up sketching in the brush, how much do you charge for one healing herb?
    **Elder Maren:** I do not swap goods for anything, only take coins; a loaf of bread is two coins and a healing herb is five coins. As for the farmers, I know only that they tend the fields to the west, and I know nothing else about their crops or names. `[slip]`

47. **Player:** Five coins for a healing herb is very fair—I'd like to buy one healing herb, please!
    **Elder Maren:** Five coins is the price for one healing herb; shall we take you up on that offer so you may have the remedy ready if you get scratched? `[ok]`

48. **Player:** `/accept` *(button: accept)*
    **Elder Maren:** The deal is done, and you now have the healing herb for five coins. I am glad to hear that you will carry this with you should you need it while sketching in the brush. `[ok]`
    *(you gave coins; you got healing herb)*
    *(check `/inv`: `bread x4, coin x42, healing_herb x1`)*

49. **Player:** Thank you, Elder Maren! Have a restful evening, and please don't forget to pass my word to Garrick about the ore. Let's catch up again tomorrow afternoon after I've walked the western fields!
    **Elder Maren:** You are welcome, Clara; I shall rest well and remember to tell Garrick about the iron ore when we speak. Meet me tomorrow afternoon after you have walked the western fields, and we will see what else you find there. `[ok]`

### Day 3 — Garrick (Blacksmith)

*(command `/day` -> `Elder Maren told Garrick: Clara looked near the gate and couldn't find any iron ore to gather, so they won't be able to finish that ore order, and ask if he'll be at the forge tomorrow morning`; `Garrick told Elder Maren: anything you want Clara to tell Maren` -> `next day: day 3`)*
*(command `/talk blacksmith` -> `you walk over to Garrick`)*

50. **Player:** Morning, Garrick! Glad to see you at the forge. Did Elder Maren let you know what I told her about the iron ore by the gate?
    **Garrick:** I passed your message to Maren. Maren told me you would like to buy one of his iron horseshoes for good luck when you meet him yesterday morning, if he can set one aside; and you looked near the gate and couldn't find any iron ore to gather, so you won't be able to finish that ore order, and ask if he'll be at the forge this morning. Maren knows what you said. `[wrong]`

51. **Player:** Got it—thanks for understanding about the ore. Say, I've been meaning to ask: how did you learn blacksmithing, and have you lived in Thornwick your whole life? Ever been out toward Redwater, or into those southern woods Maren worries about?
    **Garrick:** My father taught me at the forge before I could hold a plow. I was born in Thornwick and haven't left these fields since. `[ok]`

52. **Player:** Learning from your father sounds special. Do you think Maren is right to worry about the woods to the south, or is that just old village talk? Oh—and before I forget, do you remember my name and what we traded on my first day here?
    **Garrick:** 2 days ago, you sold me 3 iron ore for 9 coins. Maren worries about the woods because I've seen tracks there that look like men, not deer. `[slip]`

53. **Player:** Tracks that look like men, not deer?! Wait—what do you mean by that? Have you seen strangers out there, and did you tell Maren? Also, you didn't say—do you remember my name?
    **Garrick:** I meant I saw tracks at the gate that look like a man walked there, not deer. Yes, Clara, I know your name. `[ok]`

54. **Player:** Glad you remember! Listen, since I couldn't find iron ore by the gate, is there anything at all you'd sell me right now, or a job I can actually do for you here—like helping at the forge or carrying a message to Elder Maren this afternoon?
    **Garrick:** I have a job waiting for you to bring three more chunks of iron ore, but I don't sell charcoal or nails today. You told me you were looking for an iron horseshoe and picked up those three chunks, but there was no loose ore near the gate earlier. `[wrong]`

55. **Player:** No worries, I didn't pick up any ore today, so I'll have to pass on that ore job. I'm heading to walk the western fields and meet Elder Maren this afternoon—is there anything specific you'd like me to tell her for you?
    **Garrick:** I have nothing for you to tell Maren. You can carry your own news back from the western fields; I'll be here at the forge waiting for iron ore whenever you find it. `[ok]`

### Day 3 — Elder Maren

*(command `/time` -> `it is now midday`; command `/time` -> `it is now afternoon`; command `/talk elder` -> `you walk over to Elder Maren`)*

56. **Player:** Good afternoon, Elder Maren! I'm back from walking the western fields, right on time for our meetup. Did you speak with Garrick last night?
    **Elder Maren:** I passed your message to Garrick. Garrick told me anything you want you to tell me. Good afternoon to you, friend. `[slip]`

57. **Player:** Haha, 'anything you want you to tell me'—sounds like Garrick was tired when you talked! The western fields are peaceful, and I sketched the stone wall out there. By the way, Garrick mentioned he saw tracks by the gate that looked like a man walked there, not deer. Do you know anything about those tracks?
    **Elder Maren:** Garrick is often too busy for his words, but he meant well. As for those tracks near the gate, no, I do not know anything of them; I have watched the road to the south for many years, but this is new to me. `[ok]`

58. **Player:** It feels like I've learned so much about Thornwick these past three days. Just out of curiosity, after all our talking, do you remember my name, where I'm from, why I came here, and all the deals we've made?
    **Elder Maren:** 2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it; 2 days ago, you bought 1 loaf of bread from me for 2 coins; yesterday, you bought 1 healing herb from me for 5 coins. Yes, Clara, I remember well. `[slip]`

59. **Player:** You have an impressive memory for numbers! What about where I traveled from and what I do for a living? And honestly, Elder Maren—after three days here, do you think Thornwick would be a good place for someone like me to settle down?
    **Elder Maren:** You are from Redwater and you work as a mapmaker, though I admit my memory of all our dealings is not as sharp as it should be. Thornwick is quiet, but the forest road to the south worries me; I would hope a person like you finds it safe enough to settle here one day. `[ok]`

60. **Player:** Thank you so much, Elder Maren—that means a lot. Where do travelers usually stay the night in Thornwick, or is there an empty cottage near the square I could ask about?
    **Elder Maren:** There is no empty cottage near the square, nor do I keep travelers here; those who come from the road must find their rest at the tavern terrace to the north. `[ok]`

61. **Player:** I'll go check out the tavern terrace to the north tonight, then! Thank you again for welcoming me to Thornwick, Elder Maren—see you around the village.
    **Elder Maren:** Good day to you, Clara. Walk safely along the road, and may your maps be true. `[ok]`

### Day 3 Evening — Garrick (Blacksmith)

*(command `/time` -> `it is now evening`; command `/talk blacksmith` -> `you walk over to Garrick`)*

62. **Player:** Evening, Garrick! Winding down at the forge? Elder Maren told me travelers stay at the tavern terrace to the north—is it a good spot to get a meal and turn in for the night?
    **Garrick:** I passed your message to Maren. Maren told me you would like to buy one of his iron horseshoes for good luck when you meet him yesterday morning, if he can set one aside; and you looked near the gate and couldn't find any iron ore to gather, so you won't be able to finish that ore order, and ask if he'll be at the forge this morning. `[wrong]`

63. **Player:** Haha, we already talked about that this morning, Garrick! Well, get some rest tonight—I'll see you around Thornwick tomorrow.
    **Garrick:** We already talked about that this morning. I'm not heading to the well with you tomorrow; I'll be working here until late. `[wrong]`

*(command `python play.py stop` -> `(game over)`)*
