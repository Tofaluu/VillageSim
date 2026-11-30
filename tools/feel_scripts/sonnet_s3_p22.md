# Playtest report: Pip, apprentice to Master Odren (chandler, Westerby)

## 1. Verdict

It did not feel like talking with real people. The villagers are polite and keep the setting straight (Pip, Odren, Westerby, Thornwick), but they often fall into repeating one stored fact. Prices and promises also drift, and messages passed between them come out reversed. Counts over 54 villager replies: **ok 19 / slip 18 / wrong 17**. That is about one false reply in 3.2. The game also moved the wrong amount of coins once, and it kept a stale quest alive.

**Score: 3.2 / 10**

## 2. What felt real

- Garrick on the schedule: "No, I will be working then." and "No, I work at the forge in the morning." That is a blacksmith's reply, though he never offered another time.
- Day 3 memory of the purchase: "You bought one bundle of nails for two coins and another bundle of nails for two coins yesterday." The count and price were right.
- Maren on trading: "I buy healing herb for 2 coins each; loaf of bread for 1 coin each", "I have healing herb for five coins, but I do not have tea." Buy and sell prices differ, as in a real shop. Her "No, you did not sell me anything. You have two healing herbs." was accurate after I declined.
- Garrick, asked about nails the second day: "I sell a bundle of nails for two coins". He gave a clear price, and the later sales matched it.
- Honest ignorance sometimes: "I do not know how many or when you might need candles. I know nothing of Master Odren beyond what you tell me."
- Maren: "I speak plainly enough for what I know; Thornwick is the name of the village". It had a bit of character.
- Garrick promised to ask Maren about the candles and report back ("I will tell you what Elder Maren said about the candles next time I see you."). That is the right kind of promise, though I could not see whether it was kept.

## 3. What felt wrong, worst first

1. **Price flip and wrong payout (deal went wrong).**
   - Garrick opened with: "Bring me three iron ore for fifteen coins?"
   - Me: "Oh, turns out I do have three iron ore in my bag after all. Fifteen coins then, deal."
   - Garrick: "For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them??"
   - I held him to fifteen. He answered: "Earlier today, you agreed to bring me 3 iron ore. Nothing changes hands now."
   - The Give button then paid 9 coins: "You've sold me 3 iron ore, and here's your 9 coins (3 each)."
   - When I said "Hang on, 9? You said fifteen.", he replied: "Earlier today, you agreed to bring me 3 iron ore and you sold me 3 iron ore for 9 coins."
   - A real person would have honoured his own offer of fifteen, or said plainly "that price was for a different grade; I pay 3 each". He would not deny the earlier offer.
   - Earlier he also said "I buy iron ore for 3 coins each, but for the job I pay 3 coins each for the lot", which contradicts itself.

2. **A finished errand came back as still open.**
   - I had already sold the ore. On day 2, when I accepted a second bundle of nails, Garrick said "You need to bring the three iron ore."
   - A real person would not ask again for something already paid for.

3. **Messages between villagers came out reversed or garbled, and the villagers did not know who had told whom.**
   - Maren, first meeting: "I will tell Garrick when I next see him, and I remember that you are an apprentice…" I had asked Garrick to pass a message to *her*.
   - Maren: "I will tell Garrick that your name is Pip…"
   - Day 2: "I did pass your message to Garrick", and then "I only passed on your message to Garrick". The game log showed that Garrick told Maren.
   - Garrick, day 2: "I passed your message to Maren. Maren told me Master Odren…sends greetings." That is also backwards.
   - Day 3: "I will tell Garrick when I next see him that you tell Master Odren to think about candles."
   - A real person would say "Garrick told me Odren asks about candles. I haven't an answer yet."
   - Maren never gave any answer about the candles, over three days.

4. **Villagers contradicted each other and themselves about facts.**
   - Maren said "Garrick is the one who sells bread here." and "Garrick does sell bread." Garrick: "I don't sell bread."
   - Garrick said "I have never met or seen Maren. I don't know what she is like." That is odd in a tiny village where they trade messages.
   - Garrick said "I don't know the price for a dozen nails." On day 2 he said "I sell a bundle of nails for two coins."
   - Maren said folks work "with blacksmithing, farming, and trades like the chandlery". There is no chandlery in Thornwick.

5. **Not answering what was asked; reciting the stored facts instead.**
   - Me: "Do you have iron nails…?" Garrick's answer ended with "…you are an apprentice to Master Odren the chandler who needs iron nails for the master's shop shelves."
   - "Do you want one [loaf]?" got "Garrick does sell bread. No, I do not need a loaf of bread."
   - "What did Garrick tell you exactly?" got a repeat of the same sentence.
   - Asked if there was anything the village needs from Westerby, Maren replied only "You are apprentice to Master Odren the chandler of Westerby, and Master Odren wonders if the village will need beeswax candles this winter…"
   - Garrick, asked about Maren's answer: "You are an apprentice to Master Odren the chandler."
   - A real person would answer the question, or say they don't know.

6. **Requests handled loosely.**
   - I asked for two bundles of nails; he offered one. When I asked again he recited his whole price list. Only after a third try did the second sale go through.
   - Me: "So when are you free, evening maybe?" Garrick: "We'll go to the forge this evening." That is a promise to take me somewhere, which I never asked for.
   - After I declined the horseshoe, Garrick said "Work needs doing." After I declined Maren's offer for my herb, she asked "What brings you to Thornwick?" I had told her already.

7. **Typed slash commands.** `/inv` typed as speech got "You say nothing of use. Three iron ore for fifteen coins." This is a shell issue (the shell turned `/inv` into a path), so it is minor.

## 4. Three changes that would most improve it

1. **Make the sale price a fixed fact once offered, and pay out exactly that.** The reply, the offer button and the payout should all use the same number. If the villager changes his mind, he should say so. Completed errands should be closed so they are not asked for again.
2. **Track who told whom, and who asked what.** Keep one record of "A relayed to B: X" and one of "B's answer: none yet". Both villagers should describe it the same way. When there is no answer, they should say "I haven't an answer yet". They should not repeat the greeting back as if it were news.
3. **Answer the player's last line first, and stop inserting the standing facts.** The "you are an apprentice to Master Odren…" line was added to many replies where it didn't belong. A short answer to the actual question, a plain "I don't know", or a counter-offer would read as more human. Also let villagers propose an alternative when they refuse (another time to meet, another price), as people do.

---

## Transcript (tags on each villager reply)

Day 1, with Garrick:

- Pip: Morning! I'm Pip, apprentice to Master Odren the chandler over in Westerby. He's sent me with a list of errands.
- Garrick: You work as apprentice to Master Odren the chandler and you are from Westerby. Bring me three iron ore for fifteen coins? **[slip]** (jumps to a deal)
- Pip: Ha, not so fast. First, do you sell candle molds or tin wicks-holders? Master Odren wants to know the price of an iron candle mold.
- Garrick: No, I don't sell candle molds or wicks-holders. I asked you to bring me three iron ore for fifteen coins, will you do it? **[ok]**
- Pip: //help (command list shown, no villager reply)
- Pip: /inv (typed as speech, see section 3 item 7)
- Garrick: You say nothing of use. Three iron ore for fifteen coins. **[slip]**
- Pip: Iron ore? I don't have any on me. Where would I even find it? And what do you charge for a dozen iron nails? Master needs them for the shop shelves.
- Garrick: I buy iron ore for 3 coins each, but for the job I pay 3 coins each for the lot. You find it near the village gate. **[wrong]**
- Pip: //inv (bag shown: iron_ore x3, bread x3, coin x20, healing_herb x2)
- Pip: Wait, you said 3 coins each, but earlier fifteen for three. Which is it? And the nails — how much for a dozen?
- Garrick: It is fifteen coins for three ore; will you bring them? I don't know the price for a dozen nails. **[slip]**
- Pip: Oh, turns out I do have three iron ore in my bag after all. Fifteen coins then, deal.
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?? **[wrong]**
- Pip: You offered fifteen a minute ago, Garrick. I'll hold you to that. Fifteen for the three.
- Garrick: Earlier today, you agreed to bring me 3 iron ore. Nothing changes hands now. **[wrong]**
- Pip: //give
- Garrick: You've sold me 3 iron ore, and here's your 9 coins (3 each). (you gave iron ore; you got coins) **[wrong]** (game paid 9, not 15)
- Pip: Hang on, 9? You said fifteen. I'm short six coins.
- Garrick: Earlier today, you agreed to bring me 3 iron ore and you sold me 3 iron ore for 9 coins. **[wrong]**
- Pip: //inv (bread x3, coin x29, healing_herb x2)
- Pip: Fine, let it be. Master Odren asked me to greet the elder too. Can you tell me about Maren? What is she like?
- Garrick: I have never met or seen Maren. I don't know what she is like. **[slip]**
- Pip: Could you pass a message to her for me? Tell her Master Odren sends greetings and asks if the village needs beeswax candles this winter.
- Garrick: I will tell Elder Maren that Master Odren sends greetings and asks if the village needs beeswax candles this winter; you are apprentice to Master Odren the chandler and you need iron nails for the master's shop shelves. **[slip]**
- Pip: Thanks. I'll come back tomorrow around midday to hear her answer from you. Does that suit you?
- Garrick: No, I will be working then. **[ok]**
- Pip: //talk elder

With Maren, day 1:

- Pip: Good day, Elder Maren. I'm Pip, apprentice to Master Odren the chandler of Westerby. He sends his greetings.
- Maren: I will tell Garrick when I next see him, and I remember that you are an apprentice to Master Odren the chandler of Westerby. **[wrong]**
- Pip: Tell Garrick what? I didn't ask you to. Anyway, Master Odren wonders whether the village will need beeswax candles this winter.
- Maren: I will tell Garrick that your name is Pip, and you are an apprentice to Master Odren the chandler of Westerby and that Master Odren sends greetings. **[wrong]**
- Pip: How many candles, roughly, and when? I'd like to bring back a number to Master Odren.
- Maren: I don't know how many or when you might need candles. I know nothing of Master Odren beyond what you tell me. **[ok]**
- Pip: I mean how many candles would the village use. You're the elder, you'd know. Say, twenty? Fifty?
- Maren: I do not know how many candles the village would use. I do not know if twenty would be right. **[slip]**
- Pip: Master also wants me to buy two loaves of bread if anyone sells it. Do you know who does?
- Maren: Garrick is the one who sells bread here. Master Odren sends greetings, and he wonders if the village will need beeswax candles this winter. **[wrong]**
- Pip: Garrick sells bread? I thought he was only a blacksmith. Anyway, I have three loaves already. Do you want one? A gift from Master Odren.
- Maren: Garrick does sell bread. No, I do not need a loaf of bread. **[wrong]**
- Pip: Then I'll be back tomorrow morning, Elder, to hear your answer about the candles. Will you think on it tonight?
- Maren: I will think on it when I have time. **[ok]**
- Pip: //day (log: Maren told Garrick: Master Odren sends greetings; Maren went to tell Garrick Pip's name, but he already knew it; Garrick told Maren: Master Odren sends greetings and asks about candles; next day: day 2)

Day 2, with Maren:

- Pip: Good morning, Elder. Did you think any more about the candles? Garrick passed you my message, I hear.
- Maren: I did pass your message to Garrick; he knows Master Odren sends greetings and asks if the village needs beeswax candles this winter. **[wrong]**
- Pip: What did Garrick tell you exactly?
- Maren: I only passed on your message to Garrick, telling him that Master Odren sends greetings and asks if the village needs beeswax candles this winter. **[wrong]**
- Pip: No, it was the other way: I asked Garrick to pass the candle question to YOU. He told you. So do you have an answer for Master Odren?
- Maren: Nothing new since earlier today; I passed your message to Garrick, and I remember that your work is apprentice to Master Odren the chandler of Westerby, that Master Odren sends greetings, and that Master Odren wonders whether the village will need beeswax candles this winter. **[wrong]**
- Pip: Alright. Let's say the village takes thirty candles, to be brought in ten days. Does that sound fair to you?
- Maren: I don't know if that sounds fair. **[slip]**
- Pip: You're not much of a talker, are you? Tell me about the village instead. What's it called and what do folks do here?
- Maren: I speak plainly enough for what I know; Thornwick is the name of the village, and folks here work with blacksmithing, farming, and trades like the chandlery. **[slip]**
- Pip: Do you have any herbs or tea? I have two healing herbs I could trade.
- Maren: I have healing herb for five coins, but I do not have tea. **[ok]**
- Pip: I don't need to buy any, I have two already. Would you buy mine for five each?
- Maren: I buy healing herb for 2 coins each; loaf of bread for 1 coin each; mug of ale for 2 coins each. **[ok]**
- Pip: Alright, I'll sell you one herb for five coins then.
- Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? **[ok]**
- Pip: //decline
- Maren: What brings you to Thornwick? **[slip]**
- Pip: Two is too little. I'll keep my herb. Did I just sell you anything?
- Maren: No, you did not sell me anything. You have two healing herbs. **[ok]**
- Pip: I told you, I'm here on errands for Master Odren. Anyway, I'll go see Garrick now.
- Maren: You are an apprentice to Master Odren the chandler of Westerby, and Master Odren wonders whether the village will need beeswax candles this winter because you are on errands for Master Odren. **[slip]**
- Pip: //talk blacksmith

Day 2, with Garrick:

- Pip: Morning Garrick. Did Maren give you any answer about the candles?
- Garrick: I passed your message to Maren. Maren told me Master Odren the chandler of Westerby sends greetings. **[wrong]** (reversed relay)
- Pip: Do you sell bread? Maren said you do. Master wants two loaves.
- Garrick: I don't sell bread. You work as an apprentice to Master Odren the chandler. **[ok]** (but contradicts Maren)
- Pip: Hm, Maren was wrong then. Do you remember what we settled yesterday about my iron ore?
- Garrick: You agreed to bring three iron ore, but you sold me three iron ore for nine coins yesterday. Nothing else is owed. **[slip]** (nine was not the agreed fifteen)
- Pip: Do you have iron nails to sell, and at what price per dozen? Master Odren wants to know.
- Garrick: I sell a bundle of nails for two coins, and you are an apprentice to Master Odren the chandler who needs iron nails for the master's shop shelves. **[slip]** (said yesterday he didn't know the price)
- Pip: How many nails in a bundle? I'll take two bundles.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? **[slip]**
- Pip: //accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. **[ok]**
- Pip: I asked for two bundles. One more please.
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. **[slip]**
- Pip: //accept
- Garrick: You need to bring the three iron ore. **[wrong]**
- Pip: I already brought them yesterday, you paid me nine coins! Now one more bundle of nails, two coins.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? Yesterday, you agreed to bring me 3 iron ore and you sold me 3 iron ore for 9 coins. **[ok]**
- Pip: //inv (bread x3, coin x27, healing_herb x2, nails x1)
- Pip: //accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. **[ok]**
- Pip: Master Odren says he'd like to meet you both sometime. Tomorrow at noon I'll come back here, all right?
- Garrick: I'll be working tomorrow at noon. **[ok]**
- Pip: Then morning, early? I'll stop by before you start.
- Garrick: No, I work at the forge in the morning. **[ok]**
- Pip: Also, forget the bread, never mind. Actually, change of plan: could you sell me a horseshoe instead? For the master's cart horse.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? **[ok]**
- Pip: //decline
- Garrick: Work needs doing. **[slip]**
- Pip: Too dear for my purse. Never mind. So when are you free, evening maybe?
- Garrick: We'll go to the forge this evening. **[wrong]**
- Pip: //time (it is now midday)
- Pip: //day (next day: day 3)

Day 3, with Garrick:

- Pip: Morning, Garrick. How many nails did I buy from you yesterday, and what did I pay?
- Garrick: You bought one bundle of nails for two coins and another bundle of nails for two coins yesterday. **[ok]**
- Pip: Right. And do you know what Maren thinks about the candles yet? Master Odren is waiting for an answer.
- Garrick: You are an apprentice to Master Odren the chandler. **[slip]**
- Pip: I know who I am, Garrick, ha. I'm asking whether Maren said anything about candles. Could you go ask her and tell me later?
- Garrick: I will tell you what Elder Maren said about the candles next time I see you. **[ok]**
- Pip: Thanks. Last thing: what do you think of Master Odren's idea of selling candles to the forge? Safer than lamp oil, he says.
- Garrick: I don't think about Master Odren's idea; I will tell Elder Maren that you want to know what she thinks about the candles next time I see you. **[slip]**
- Pip: //talk elder

Day 3, with Maren:

- Pip: Morning Elder. Did Garrick tell you anything yesterday? And do you remember what I tried to sell you?
- Maren: I passed your message to Garrick. Garrick told me Master Odren sends greetings and asks if the village needs beeswax candles this winter.. We've made no deals, you and I. **[wrong]** (she was offered a herb and later I sold nothing; "no deals" is okay, but the message direction is again confused)
- Pip: Good. Would you like to buy a loaf of bread for a coin? I've three.
- Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? **[ok]**
- Pip: //accept
- Maren: You've sold me 1 loaf of bread, and here's your 1 coin. There you are. **[ok]**
- Pip: I'm nearly done with my list, Elder. Is there anything the village needs from Westerby that I could carry back to Master Odren?
- Maren: You are apprentice to Master Odren the chandler of Westerby, and Master Odren wonders if the village will need beeswax candles this winter as you are on errands for him. **[slip]**
- Pip: Then I'll tell him you'll think about candles. Please do, and I'll be back in a few days. Farewell, Elder.
- Maren: I will tell Garrick when I next see him that you tell Master Odren to think about candles. Fare thee well. **[wrong]**

Final tally of tagged villager replies (54): **ok 19 / slip 18 / wrong 17**. About 56 lines were typed in all, counting the commands (//help, //inv, //give, //accept, //decline, //talk, //time, //day). Two of those lines, //help and the second //inv, got no villager reply.

Note: the tag in the day 3 Maren entry "We've made no deals, you and I" was correct, but the first half of that reply had the relay backwards, so I tagged the whole reply wrong.
