# Playtest report: Pip the cooper's apprentice (4 in-game days)

## 1. Verdict
The villagers sound like villagers, and Garrick remembered plain past deals well. The trouble is that deals and messages kept going wrong. Garrick's ore price changed, Maren swapped the buyer and seller roles, and the game itself moved the wrong goods. Tags over 55 villager replies: **ok 28 / slip 12 / wrong 15**. That is something false about once in 3.7 replies, so **score 3.3 / 10**.

## 2. What felt real
- Maren on the village: "There is a tavern to the north, but I don't know if they have a room for you to sleep in. As for the winter, it gets very quiet and the frost settles deep into the stones."
- Garrick's memory of earlier days was accurate: "You bought one charcoal yesterday for 4 coins. That's all." and "The day before that, you got two bundles of nails for 4 coins."
- Garrick refusing: "I don't set things aside." Maren refusing a gift: "I'm afraid I haven't asked for anything, dear heart."
- Maren admitting a mistake: "I seem to have gotten my wires crossed there, as I often do these days."
- The relay of my set-time arrangement worked. Garrick told Maren "Pip will be back at Maren's house at noon tomorrow...", and on day 4 Maren said "Garrick told me that you would be coming to my house at noon today".
- The mechanics worked in most deals. Nails, the charcoal, the single herb and the "/inv" counts matched what was said.

## 3. What felt wrong (worst first)
1. **Role reversal and the wrong goods moved (Maren, bread).**
   - Me: "Only one loaf, please, the rest are for my supper. What for one?" Maren: "That will be 2 coins for the 1 loaf of bread. Do you agree to that?"
   - After "/accept" the game took 2 coins from me and gave me a 4th loaf. I had been trying to sell one.
   - When I asked her to put it right, she said "I'll sell you 1 loaf of bread for 2 coins". After my "/decline" she said "I'll keep my loaf for my own supper", though she held no loaf.
   - A real person would have bought my loaf, or at least kept straight who was selling.
2. **Maren's herb offer flipped from buying to selling.**
   - Day 1 she offered "I'd give you 4 coins (2 each)" for my 2 herbs.
   - Me: "Hm, I thought you offered 4 coins for the two herbs. Is that offer still open?" Maren: "I'll sell you 2 healing herbs for 10 coins (5 each)." When I corrected her ("I'm the one with the herbs!"), she repeated it word for word. Earlier that day she had said "I don't recall offering you anything for them yesterday."
   - A person would have remembered "four coins" or asked me to remind her. They would not have started selling herbs I own.
3. **Garrick changed the ore price.**
   - Garrick first offered "I can pay you 15 coins if you bring me 3 iron ore". Me: "Good, then deal: 3 iron ore for 15 coins." Garrick: "For your 3 iron ore I'd give you 9 coins (3 each)."
   - Me: "Hang on, you said 15 coins... Now it's 9?" He repeated the same 9-coin line. A person would have said "that was for a rush job" or kept to 15.
4. **Messages got scrambled in relay.**
   - I told Maren: "Master Hobb sends his greetings." She said she would "pass those greetings along to Garrick". The game later logged "Master Hobb... sends Garrick's greetings".
   - Garrick said "I passed your message to Maren. She said Master Hobb the cooper of Thornby sends his greetings" when I asked about the barrels.
   - Maren said "I did pass your message along to Garrick... He asked me if you know whether the village needs any new barrels", which handed my own question back to me.
   - The barrel question did reach Maren, but she never answered it. Both villagers kept confusing who was the sender and who was the receiver.
5. **Garrick's prices and offers drifted.**
   - Me: "20 coins?! ... Would you do it for 10?" Garrick: "I'll sell you 1 iron dagger for 20 coins." I had asked about charcoal.
   - After I asked for charcoal for 10 coins: "I'll sell you 1 charcoal for 4 coins." The price had been 20 a moment earlier.
6. **Counts and items drifted.**
   - I offered one loaf and Maren offered "those three loaves off your hands for 3 coins".
   - I said "I have two herbs, both for 4 coins." She answered "For your 1 healing herb I'd give you 2 coins", twice.
   - After I sold her one herb, she said goodbye with "you were keeping those two healing herbs for him."
7. **Dodging and parroting.**
   - Garrick answered the hoops question with an ore job. When I asked about a hundred nails, he went back to the ore job.
   - Both villagers kept tacking on lines like "I remember you're the apprentice to Master Hobb the cooper, and he wants a small hammer head and charcoal...". Real people don't recite your errand list unprompted.
   - My "//help" was taken as speech, which confused Garrick. The game says the doubled slash is the workaround, but here it did not work.

## 4. Three changes that would most improve it
1. **Fix the direction and facts of a deal before the villager speaks.** Keep who sells what to whom, and the price, in the game's state, and put it in the prompt as a fact. That alone would have stopped the herb flip, the loaf mix-up and the 15-to-9 ore change. "/accept" should only be able to carry out the deal that was actually spoken.
2. **Give relayed messages a structure.** Store sender, receiver and content, and tell the receiving villager "Pip asked you to tell X" or "Y says...". Garbling who is greeting whom, and returning my own question as an answer, is the worst thing for a "pass a message" errand. A villager with no answer should say "I haven't asked yet", not echo the question.
3. **Cut the memory recitations and let villagers answer the question asked.** Drop the "I remember you are Pip, apprentice to..." lines and the repeated offers when I ask something else. Add a short rule that a direct question gets a direct answer, such as "I don't make hoops. Try the cooper's supplier", not a swerve back to a standing job.

---

## Full transcript (tags in brackets)

**Day 1, Garrick**
- Pip: Good morning! I'm Pip, apprentice to Master Hobb the cooper over in Thornby. He sent me with some errands.
- Garrick: Morning. I remember you're Pip, an apprentice to Master Hobb the cooper from Thornby, and he sent you here with errands. [slip]
- Pip: First thing, Master Hobb needs iron hoops for barrels. Do you make those? How much for a dozen?
- Garrick: I don't make hoops. I can pay you 15 coins if you bring me 3 iron ore, will you do that? [slip]
- Pip: Ha, I'm not here to fetch ore, I'm the one buying! Then what about nails? Master wants a hundred nails. What's your price?
- Garrick: The offer still stands; will you bring me the 3 iron ore for 15 coins? A bundle of nails is 2 coins, but I don't know the price for a hundred. [slip]
- Pip: //help
- Garrick: I don't have a price for a hundred nails. You still want to take that job for the 15 coins and bring me the ore? [slip]
- Pip: /help (game command list, no villager reply)
- Pip: No ore for now, sorry. I'll take two bundles of nails then. Here is what I owe?
- Garrick: I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them? Fine by me. [ok]
- Pip: /inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- Pip: Yes, two bundles please, 4 coins.
- Garrick: I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. That's settled. Take 'em and get going. [ok]
- Pip: /inv (coin x16, nails x2: correct)
- Pip: Thanks. Oh, looking in my bag I do have 3 iron ore after all. Did you still want those for the 15 coins?
- Garrick: Earlier today, you bought 2 bundles of nails from me for 4 coins. I'm still interested. [slip]
- Pip: Good, then deal: 3 iron ore for 15 coins.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [wrong]
- Pip: Hang on, you said 15 coins for the 3 ore earlier. Now it's 9?
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? [wrong]
- Pip: No, I'll keep the ore then. Master Hobb sends his greetings to you, by the way. He says you once mended a cask for him.
- Garrick: I don't know anything about mending a cask for him. Tell him I'm busy with the forge. [ok]
- Pip: Will do. Could you do me a favour? When you see Maren, ask her if the village needs any new barrels before winter. I'll be back tomorrow at noon to hear her answer.
- Garrick: I'll tell Maren when I see her. [ok]

**Day 1, Maren**
- Pip: /talk elder
- Pip: Good day, Elder Maren. I'm Pip, apprentice to Master Hobb the cooper of Thornby. He sends his greetings.
- Maren: Good day to you, Pip. I shall be sure to pass those greetings along to Garrick when I next see him. [wrong]
- Pip: Oh no, the greetings are for you, Elder! Garrick I only bought nails from. Master Hobb wants to know: does the village need new barrels before winter?
- Maren: Oh, my apologies, I misunderstood your meaning. I'm afraid I haven't any knowledge of the village's need for barrels, but I do know that you are an apprentice to Master Hobb and that you bought some nails from Garrick. [ok]
- Pip: Fair enough. Do you know anyone who buys iron ore? I've got 3 on me and Garrick offered a muddled price.
- Maren: I'm afraid I don't know of anyone else who buys iron ore. I've only ever seen Garrick work with it. [ok]
- Pip: I see. Is there an inn or somewhere I can sleep tonight? And what's the village like in winter?
- Maren: There is a tavern to the north, but I don't know if they have a room for you to sleep in. As for the winter, it gets very quiet and the frost settles deep into the stones. [ok]
- Pip: Thank you. I've two healing herbs in my bag too. Would you have use for them?
- Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? I remember you told me you are an apprentice to Master Hobb the cooper of Thornby. [ok]
- Pip: Let me keep them for now, Master may want them. I'll come back tomorrow morning to ask again about the barrels.
- Maren: I understand you are keeping those two healing herbs for Master Hobb. As for your return, I cannot promise I will have any news for you by then. That is quite all right, you are welcome to come back. [ok]
- Pip: /day (log: Maren told Garrick "Master Hobb ... sends Garrick's greetings"; Garrick told Maren the barrel question)

**Day 2, Maren**
- Pip: Good morning, Elder. Did Garrick pass on my question about the barrels?
- Maren: I passed your message to Garrick. Garrick told me do you know if the village needs any new barrels before winter. Good morning to you. [slip]
- Pip: Right, that was my question for you, via Garrick. So, does the village need barrels?
- Maren: I'm not certain. I'd have to ask around the square to see if the others have a need for them. [ok]
- Pip: That's kind. Do you remember what I said yesterday about the herbs, and what you offered?
- Maren: You told me you were keeping two healing herbs for Master Hobb. I don't recall offering you anything for them yesterday. [wrong]
- Pip: Hm, I thought you offered 4 coins for the two herbs. Is that offer still open?
- Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? Would you like to take that offer? [wrong]
- Pip: Wait, I'm the one with the herbs! You'd buy mine, not sell me yours. 4 coins for my 2 herbs?
- Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? I'm afraid I can't go that low. [wrong]
- Pip: /decline
- Maren: That is quite alright. There is no rush in these matters, and it's best to wait until the time is right. [ok]
- Pip: Never mind the herbs. Tell me about yourself, Elder. Have you always lived here?
- Maren: I've spent my life tending to this village and its folk. I have lived here for many years, though I cannot say if it was my very first home. [slip]

**Day 2, Garrick**
- Pip: /talk blacksmith
- Pip: Morning again, Garrick. It's Pip. Did you manage to ask Maren about the barrels?
- Garrick: I passed your message to Maren. She said Master Hobb the cooper of Thornby sends his greetings. [wrong]
- Pip: Ha, that's my greeting to her, not her answer. Never mind. Do you remember what I bought from you yesterday, and what I paid?
- Garrick: You bought two bundles of nails yesterday and paid four coins. We're even. [ok]
- Pip: Right. Master Hobb also wants a hammer head, a small one. Do you sell those and for how much?
- Garrick: I don't sell hammer heads. I only sell horseshoes, iron daggers, charcoal, and bundles of nails. [ok]
- Pip: Pity. How much is charcoal? Master needs some for steaming barrel staves.
- Garrick: Charcoal is 20 coins each a bundle. You're the apprentice to Master Hobb the cooper, and he sent you here with errands for a small hammer head. [slip]
- Pip: 20 coins?! That's steep, I only have 16. Would you do it for 10?
- Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [wrong]
- Pip: /decline
- Garrick: Fair enough. Let me know if you change your mind or need anything else. [ok]
- Pip: I asked about charcoal, not a dagger! Could I have a bundle of charcoal for 10 coins?
- Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? You want it for less than I can take. [wrong]
- Pip: /accept
- Garrick: That's settled. I've sold you 1 charcoal for 4 coins, and it's yours now. [ok]
- Pip: Thanks. Master might want more nails. Please set aside 2 more bundles for me; I'll come by tomorrow morning and pay then.
- Garrick: I don't set things aside. You're the apprentice to Master Hobb, and he needs charcoal for steaming barrel staves and a small hammer head. [slip]
- Pip: Fair enough. Do you have bread on you? I've got 3 loaves, happy to swap one for a bundle of nails.
- Garrick: I don't have bread. I only sell the things I've told you. [ok]
- Pip: /day

**Day 3, Garrick**
- Pip: Morning Garrick, Pip again. Quick check: what did I buy from you yesterday and what did it cost?
- Garrick: You bought one charcoal yesterday for 4 coins. That's all. [ok]
- Pip: Right. And the day before that? I mean the nails, what was that?
- Garrick: The day before that, you got two bundles of nails for 4 coins. Yesterday, you bought one charcoal for 4 coins. [ok]
- Pip: Good memory. One more bundle of nails then, 2 coins?
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? You want it? [ok]
- Pip: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. [ok]
- Pip: Do you know whether Maren has an answer about the barrels? I'm heading to her next.
- Garrick: I don't know. You'll have to ask her yourself. [ok]
- Pip: Then please tell Maren I'll be back at her house at noon tomorrow, with Master Hobb's reply on the herbs.
- Garrick: I'll tell Maren you'll be back at her house at noon tomorrow with Master Hobb's reply on the herbs. I remember you're the apprentice to Master Hobb the cooper, and he wants a small hammer head and charcoal for steaming barrel staves. [ok]

**Day 3, Maren**
- Pip: /talk elder
- Pip: Good morning, Elder. Did you hear anything from the square about barrels?
- Maren: Good morning to you. No, I haven't heard a peep about any barrels from the square this morning. [ok]
- Pip: No matter. Master Hobb also asked what bread sells for here. I've 3 loaves. Would you buy one?
- Maren: I'd be happy to take those three loaves off your hands for 3 coins. Do you agree to that? [slip]
- Pip: Only one loaf, please, the rest are for my supper. What for one?
- Maren: I can do that for you. A loaf of bread is 2 coins each. [ok]
- Pip: Good, one loaf for 2 coins. Here you are.
- Maren: That will be 2 coins for the 1 loaf of bread. Do you agree to that? [wrong]
- Pip: /accept
- Maren: Thank you. I've sold you 1 loaf of bread for 2 coins, and it's yours now. (game: I gave coins and got a loaf, the wrong way round) [wrong]
- Pip: Hold on, I was selling you the loaf, not buying one! My bag now has 4 loaves and fewer coins. Please put that right.
- Maren: Oh, my apologies. I seem to have gotten my wires crossed there, as I often do these days. [ok]
- Pip: So can you buy a loaf from me for 2 coins now? Then we're square.
- Maren: I see the mix-up now. I'll sell you 1 loaf of bread for 2 coins. Will you take it? If you'd like. [wrong]
- Pip: /decline
- Maren: Fair enough. We shall leave it as it is then, and I'll keep my loaf for my own supper. [wrong]
- Pip: /give
- Maren: I'm afraid I haven't asked for anything, dear heart. You're a kind soul for offering, but I'll have to pass. [ok]
- Pip: Alright, enough of that. Garrick said he'd tell you I'm back at noon tomorrow. Did he?
- Maren: I did pass your message along to Garrick just as I promised. He asked me if you know whether the village needs any new barrels before the winter sets in. [wrong]
- Pip: /day (log: Garrick told Maren "Pip will be back at Maren's house at noon tomorrow...")

**Day 4, Maren**
- Pip: Good morning Elder, I'm back as promised. What did Garrick tell you about me?
- Maren: Good morning to you. Garrick told me that you would be coming to my house at noon today with the reply from Master Hobb regarding the herbs. [ok]
- Pip: That's right. Master Hobb says keep your coin for the herbs: I'll sell them for 4 coins like you first offered. Deal?
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Pip: I have two herbs, both for 4 coins.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]
- Pip: /accept
- Maren: You've sold me 1 healing herb, and here's your 2 coins. (inventory correct: herb x1, coin x10) [ok]
- Pip: Thank you, Elder. I'll head home to Thornby now and tell Master Hobb you were kind. Farewell!
- Maren: Farewell to you. I remember you are from Thornby and working as an apprentice to Master Hobb the cooper, and that you were keeping those two healing herbs for him. [wrong]

**Tag counts: ok 28 / slip 12 / wrong 15 (55 villager replies). Score 3.3**
