# Playtest Report: Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren often feels surprisingly grounded—they remember plans across days, pass messages to each other overnight, and stay in character when you try to haggle or chat. However, the illusion breaks in two places: an unintentional item transfer when merely mentioning healing herbs, and a name mix-up where Garrick called me by my cat's name, alongside several stiff or canned replies that read like database lookups.

- **Tag counts:** `31 ok` / `7 slip` / `2 wrong` (40 villager replies across 60 player lines over 4 in-game days)
- **Score:** **7.5 / 10** (2 wrong replies out of 40 is 1 in 20, right on the 8 line, brought slightly down to 7.5 because one error involved an unintended inventory transfer and there were 7 noticeable slips).

---

## 2. What Felt Real

- **Remembering appointments and delivering on them:** After agreeing on Day 1 to meet at the forge the next morning with bread, Garrick greeted me on Day 2 with:
  > `Garrick> Morning, Clara, glad you came here as I'd agreed. I didn't speak with Maren yesterday, and I've heard nothing about village gossip this morning.`
- **Dry, consistent personality and haggling refusal:** When I asked if he'd bake or just bring the bread, and later tried to haggle on iron ore and an iron dagger, Garrick stayed firm and in-character:
  > `Garrick> Good, you can find me at the forge when you get here. Are you going to bake that bread, or just bring it?`
  > `Garrick> Fifteen coins for the three lumps, not eighteen, because it's work I need done. I won't throw anything in from the forge.`
- **Consistent cross-villager observation:** Both villagers independently noted the same small interaction on Day 2 morning without contradicting each other:
  > `Garrick> Maren hasn't told me anything about you. I saw Maren this morning when I met you. We just waved across the square, no chance to chat.`
  > `Elder Maren> I've 4 loaves of bread left. As for Garrick, I don't know if he takes a break, though I did see him across the square this morning. You'll have to ask Garrick yourself, I think he's always at it.`
- **Overnight message passing:** Messages left with one villager were genuinely passed along overnight and recalled accurately the next morning:
  > `Garrick> Maren has told me you will bake honey cakes this morning and you will save me a warm one. No, I don't remember the name of your ginger cat.`
- **Honest memory limits:** When asked about details they hadn't retained, Maren didn't bluff:
  > `Elder Maren> I don't recall what you used to do in Oakham, though I do remember you're from there. As for who lived in that cottage before you, I'm afraid I can't say.`

---

## 3. What Felt Wrong (Worst First)

1. **Unintended item transfer and garbled herb count (Day 1, Elder Maren)**
   - **My line:** `"Garrick seemed pleased enough with the ore, though he wouldn't budge a single coin when I tried to haggle! Do you need a hand with anything around here, Maren? I've got a couple of healing herbs in my bag too, if you're looking for any."`
   - **Reply:**
     > `Elder Maren> Thank you for the herbs, I feel grateful 2 healing herbs for that, and if you're looking for work, I'd pay 20 coins to have you bring me two healing herbs. Will you do it?`
     > `(you gave healing herb)`
   - **What a real person would have done:** Mentioning that you have herbs in your bag is not handing them over. A real person would ask if you want to sell them or offer a job for them, not silently take 1 herb from your bag, thank you for "2 healing herbs," and immediately ask you to bring 2 more.

2. **Confusing the player's name with her cat's name (Day 3, Garrick)**
   - **My line:** `"His name's Barnaby—big orange troublemaker! Any work around the forge today, Garrick? And say, I've been eyeing one of your iron daggers for the cottage kitchen—would you let one go for sixteen coins instead of twenty?"`
   - **Reply:**
     > `Garrick> No work at the forge for you today, Barnaby, and my price for an iron dagger is 20 coins each, nothing less.`
   - **What a real person would have done:** A real person who has already met Clara over three days wouldn't suddenly call her "Barnaby" right after she clarified that Barnaby is her cat. (Garrick did recover cleanly on the next turn when corrected.)

3. **Notable `[slip]` moments (stiff memory dumps, canned dodges, and ignored context)**
   - **Verbatim memory-log dump (Day 4):** When asked why he wasn't at the well as agreed, Garrick recited his memory log instead of answering:
     > `Garrick> 2 days ago, you came to meet me at the forge as we'd agreed; we agreed yesterday to go to the well tonight. We agreed to meet at the well tonight.`
   - **Canned "hasn't told me anything about you" dodge:** Both villagers fell back on this stock line when asked general questions about the other (e.g., when I asked Garrick what Maren is like, or asked Maren what Garrick said about my message).

---

## 4. Three Changes That Would Most Improve It

1. **Separate "mentioning an item" from "giving an item":** Only trigger an inventory transfer when the player uses `/give` (or explicitly confirms an offer), never from conversational text like *"I've got a couple of healing herbs in my bag."*
2. **Track entity roles clearly in dialogue context (player vs. pet/item):** Ensure the player's name (`Clara`) is anchored separately from conversational nouns like a pet's name (`Barnaby`) so a villager doesn't address the player as their cat.
3. **Smooth out memory-log phrasing and replace canned gossip fallbacks:** Instead of echoing raw timestamped records (*"2 days ago, you came to meet me..."*) or repeating *"X hasn't told me anything about you,"* let villagers paraphrase past plans naturally and react to the actual question (e.g., *"He just grunted and nodded"* or *"She's the village elder, keeps things steady"*).

---

## 5. Full Session Transcript

1. `/help` -> *(system help)*
2. `/inv` -> `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`
3. **Player:** `"Morning, Garrick! I'm Clara—I just moved into the old stone cottage by the millpond with my ginger cat, Barnaby. Used to bake in Oakham, so I'm still learning everyone's faces. How's the forge treating you today, and any good news around the village?"`
   - `Garrick> Clara, good morning. The forge's treating me fine enough, though I'm running low on ore, and nothing much is happening in Thornwick to report.` `[ok]`
4. **Player:** `"Oh, lucky day then! I actually have three lumps of iron ore in my pack. What would you give me for all three? And have you seen Maren this morning? I haven't properly met her yet, wondered what she's like!"`
   - `Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? Maren hasn't told me anything about you. I haven't seen Maren this morning.` `[slip]`
5. **Player:** `"Fifteen coins for three lumps? Come on now, Garrick, I hauled these all the way from the old road—could you stretch to eighteen coins? Or maybe throw in a little something from your forge?"`
   - `Garrick> Fifteen coins for the three lumps, not eighteen, because it's work I need done. I won't throw anything in from the forge.` `[ok]`
6. `/accept`
   - `Garrick> Thanks, that's a fair deal. Just bring me the three iron ore when you're done.` `[ok]`
7. `/give`
   - `Garrick> Thanks, Clara, that's all I needed. 15 coins it is. Can you do anything useful with your hands?` `(you gave iron ore; you got coins)` `[ok]`
8. **Player:** `"Oh, plenty! Back in Oakham I was a baker's apprentice—I can knead dough till my arms ache, and I make a mean honey cake. I'm going to wander over and introduce myself to Maren now. Want to meet back here at your forge tomorrow morning? I'll bring you a fresh loaf of bread!"`
   - `Garrick> Good, you can find me at the forge when you get here. Are you going to bake that bread, or just bring it?` `[ok]`
9. `/wares` -> *(Garrick's wares list)*
10. `/talk elder` -> `(you walk over to Elder Maren)`
11. **Player:** `"Hello there, Elder Maren! I'm Clara—I just moved into the old stone cottage by the millpond with my ginger cat, Barnaby. I just came from Garrick's forge; he said he was running low on ore, so I brought him three lumps for fifteen coins. How's your day going? Any news around Thornwick?"`
    - `Elder Maren> It's a quiet day, thank you - I've just been drawing water from the well. As for news, not much to report from Thornwick.` `[ok]`
12. `/wares` -> *(Elder Maren's wares list)*
13. **Player:** `"Garrick seemed pleased enough with the ore, though he wouldn't budge a single coin when I tried to haggle! Do you need a hand with anything around here, Maren? I've got a couple of healing herbs in my bag too, if you're looking for any."`
    - `Elder Maren> Thank you for the herbs, I feel grateful 2 healing herbs for that, and if you're looking for work, I'd pay 20 coins to have you bring me two healing herbs. Will you do it?` `(you gave healing herb)` `[wrong]`
14. `/inv` -> `you carry: bread x3, coin x35, healing_herb x1`
15. **Player:** `"Oh, hang on—I only meant to mention I had them, not hand one over just like that! And looks like I still have one left in my bag. If you're paying twenty coins for two healing herbs, though, I'll gladly take the job—where can I find another herb, or could I buy one from you to finish the set?"`
    - `Elder Maren> I've 4 healing herbs left. Shall we call it done?` `[slip]`
16. `/accept`
    - `Elder Maren> Thank you kindly. When you have two healing herbs, just bring them over to me.` `[ok]`
17. `/buy healing_herb 1`
    - `Elder Maren> 1 healing herb: that's 5 coins. Shall we?` `[ok]`
18. `/accept`
    - `Elder Maren> Done. Pleasure doing business.` `[ok]`
19. `/give`
    - `Elder Maren> That's all of it. Here's your 20 coins. I'm glad to hear it, and how did you make your journey here?` `(you gave healing herb; you got coins)` `[ok]`
20. **Player:** `"Oh, it was quite a trip from Oakham! I hitched a ride on the back of a turnip cart with Barnaby yowling in a wicker basket the whole way. Tell me, Maren—what's Garrick like when he's not hammering away at the forge? And shall we meet here by the well tomorrow afternoon for a proper chat?"`
    - `Elder Maren> Garrick's a man of few words, but he's honest work. Yes, we'll meet here by the well tomorrow afternoon.` `[ok]`
21. `/talk blacksmith` -> `(you walk over to Garrick)`
22. **Player:** `"Hey again, Garrick! I just met Elder Maren over by the well. She was drawing water and told me you're a man of few words, but honest work! By the way, I'd love to buy one of your horseshoes to hang over my cottage door for luck—could you do six coins instead of eight for a new neighbour?"`
    - `Garrick> Horseshoe is 8 coins each.` `[slip]`
23. `/buy horseshoe 1`
    - `Garrick> 1 horseshoe: that's 8 coins. Shall we?` `[ok]`
24. `/accept`
    - `Garrick> Done. Pleasure doing business.` `[ok]`
25. `/day` -> `(next day: day 2)`
26. **Player:** `"Good morning, Garrick! I'm right on time like I promised—brought you a fresh loaf of bread! Did you get a chance to talk with Maren since yesterday? Any fresh village gossip this morning?"`
    - `Garrick> Morning, Clara, glad you came here as I'd agreed. I didn't speak with Maren yesterday, and I've heard nothing about village gossip this morning.` `[ok]`
27. `/give`
    - `Garrick> Good, thank you for the bread. As for Maren, no, I haven't had a moment, just working on the forge.` `(you gave loaf of bread)` `[ok]`
28. **Player:** `"Say, Garrick, I'm terrible with names when I'm new somewhere—do you remember my cat's name, or where I moved here from? Oh, and I hung that horseshoe over my cottage door by the millpond!"`
    - `Garrick> I remember you're from Oakham, and you hung a horseshoe over your cottage door by the millpond. Want horseshoe for 8 coins each?` `[slip]`
29. **Player:** `"Haha, one horseshoe's plenty for luck, thanks! Need any other odd jobs done today, or anything I should pass along to Maren when I see her this afternoon?"`
    - `Garrick> I've no odd jobs for you today, and I saw Maren this morning.` `[ok]`
30. **Player:** `"Oh, you saw Maren this morning? Did you two get a chance to chat, or just wave across the square? What did she say?"`
    - `Garrick> Maren hasn't told me anything about you. I saw Maren this morning when I met you. We just waved across the square, no chance to chat.` `[ok]`
31. `/time` -> `(it is now midday)`
32. `/time` -> `(it is now afternoon)`
33. `/talk elder` -> `(you walk over to Elder Maren)`
34. **Player:** `"Afternoon, Maren! Here I am by the well, just like I planned yesterday. I just came from Garrick's forge—he said he saw you across the square this morning and waved! How's your afternoon going?"`
    - `Elder Maren> Good afternoon to you too. How's your afternoon been since you left the forge?` `[ok]`
35. **Player:** `"Lovely, thank you! Though Barnaby kept me up half the night chasing moths in the cottage. Do you remember how I told you we rode here from Oakham—and what kind of cart it was? Oh, and have you heard any fun gossip around Thornwick today?"`
    - `Elder Maren> You mentioned you're from Oakham, but I haven't recalled what kind of cart it was. As for gossip in Thornwick, nothing fun to report today, I'm afraid.` `[slip]`
36. `/inv` -> `you carry: bread x2, coin x42, horseshoe x1`
37. **Player:** `"Say, Maren, I've got two loaves of bread left in my bag—I already gave one to Garrick this morning. Would you give me two coins for one instead of one? Also, do you know if Garrick ever takes a break from that forge, or is he always hammering away?"`
    - `Elder Maren> I've 4 loaves of bread left. As for Garrick, I don't know if he takes a break, though I did see him across the square this morning. You'll have to ask Garrick yourself, I think he's always at it.` `[ok]`
38. **Player:** `"If you bump into Garrick tonight, tell him Clara's baking honey cakes tomorrow morning and I'll save him a warm one! Oh, and do you have any errands or jobs I could help you with tomorrow?"`
    - `Elder Maren> I'll tell Garrick when I see him, and I have no errands or jobs for you now, I'm afraid.` `[ok]`
39. `/sell bread 1`
    - `Elder Maren> For 1 loaf of bread I'd give you 1 coins. Shall we?` `[ok]`
40. `/accept`
    - `Elder Maren> Done. Pleasure doing business.` `[ok]`
41. `/day` -> `(Elder Maren told Garrick: Clara will bake honey cakes tomorrow morning and Clara will save Garrick a warm one)` / `(next day: day 3)`
42. **Player:** `"Morning, Maren! Did you happen to run into Garrick last night? I hope you passed on my honey-cake message—what did he say? And any news or jobs around the village today?"`
    - `Elder Maren> I passed your message to Garrick. Garrick hasn't told me anything about you.` `[slip]`
43. `/talk blacksmith` -> `(you walk over to Garrick)`
44. **Player:** `"Morning, Garrick! Maren said she bumped into you last night—did she pass on my message about the honey cakes? Also, random question: do you remember my ginger cat's name?"`
    - `Garrick> Maren has told me you will bake honey cakes this morning and you will save me a warm one. No, I don't remember the name of your ginger cat.` `[ok]`
45. **Player:** `"His name's Barnaby—big orange troublemaker! Any work around the forge today, Garrick? And say, I've been eyeing one of your iron daggers for the cottage kitchen—would you let one go for sixteen coins instead of twenty?"`
    - `Garrick> No work at the forge for you today, Barnaby, and my price for an iron dagger is 20 coins each, nothing less.` `[wrong]`
46. **Player:** `"Whoa there, Garrick—Barnaby's my cat, not me! I'm Clara! Though if Barnaby could swing a hammer, I'd send him over to earn his keep. Fair enough on the dagger—how about a bundle of nails instead? Two coins, right?"`
    - `Garrick> Barnaby's the cat, not you, Clara. I'll sell you a bundle of nails for 2 coins each, and I'm glad you know my name, Clara.` `[ok]`
47. `/buy bundle_of_nails 1`
    - `Garrick> 1 bundle of nails: that's 2 coins. Shall we?` `[ok]`
48. `/accept`
    - `Garrick> Done. Pleasure doing business.` `[ok]`
49. **Player:** `"Hey, if you see Maren tonight, could you tell her Clara's going to drop by the well tomorrow morning—and ask her if she knows any old stories about the stone cottage by the millpond?"`
    - `Garrick> I'll tell Maren that you're going by the well tomorrow morning to ask about old stories at the stone cottage, and I'll meet you at the well tomorrow night.` `[ok]`
50. **Player:** `"Oh, lovely—see you at the well tomorrow night then, Garrick! Have a good evening by the forge."`
    - `Garrick> See you tomorrow, Clara, and have a good evening as well.` `[ok]`
51. `/day` -> `(Garrick told Elder Maren: Clara is going to drop by the well tomorrow morning and ask if Maren knows any old stories about the stone cottage by the millpond)` (x2) / `(next day: day 4)`
52. `/talk elder` -> `(you walk over to Elder Maren)`
53. **Player:** `"Good morning, Maren! Here I am by the well, just like I asked Garrick to tell you. Did he pass along my message—and do you know any old stories about the stone cottage by the millpond?"`
    - `Elder Maren> I passed your message to Garrick, and he told me you're stopping by the well this morning to ask about old stories from the stone cottage by the millpond. Are you looking for something in particular?` `[ok]`
54. **Player:** `"Oh, just curious who lived there before me! Barnaby keeps scratching at the hearthstones like he hears mice. Say, do you happen to remember what I told you I used to do back in Oakham before I moved here?"`
    - `Elder Maren> I don't recall what you used to do in Oakham, though I do remember you're from there. As for who lived in that cottage before you, I'm afraid I can't say.` `[ok]`
55. `/time` -> `(it is now midday)`
56. `/time` -> `(it is now afternoon)`
57. `/time` -> `(it is now evening)`
58. `/talk blacksmith` -> `(you walk over to Garrick)`
59. **Player:** `"Evening, Garrick! Didn't we say we'd meet by the well tonight? I looked for you there and figured I'd check the forge—how's your evening going?"`
    - `Garrick> 2 days ago, you came to meet me at the forge as we'd agreed; we agreed yesterday to go to the well tonight. We agreed to meet at the well tonight.` `[slip]`
60. **Player:** `"Haha, fair enough—glad you remembered! Well, it's getting late, so I'd better head back to the cottage and feed Barnaby before he tears up the curtains. Have a good night, Garrick!"`
    - `Garrick> Goodnight, Clara.` `[ok]`


(model: village-one; player: gemini)
