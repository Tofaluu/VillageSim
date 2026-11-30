# Playtest report: village talk prototype

Played as Pell, apprentice to Master Tobren, a saddler from Hollin Ford. I played 3 in-game days with both villagers (about 56 lines from me, 46 villager replies).

## 1. Verdict

Moment to moment, the villagers sound like plausible villagers. They are short and polite, and they stay in role. The trouble is memory and consistency. Both of them invented things I had supposedly agreed to, changed prices without noticing, and garbled the greeting and question I wanted passed along. After a few of these it felt like talking to a program that keeps a plausible-sounding ledger and sometimes writes in it wrongly.

Tags: **ok 27 / slip 10 / wrong 9** (46 villager replies). That is roughly one false reply in five.

**Score: 4.0.** The coin and item mechanics were correct (inventory and coin totals always matched). Deals and promises went wrong more than once, though, and the same wrong claim came back after I corrected it.

## 2. What felt real

- Garrick on an unknown name: "Aye, I'm Garrick. I don't know any man named Tobren or a place called Hollin Ford." A real stranger would say this.
- Garrick on his stock: "I don't sell buckles or rivets. I only sell horseshoes, daggers, charcoal, and nails."
- Maren on herbs: "We've made no deals, you and I. You told me yesterday that your master had enough of them." This was correct recall across a day.
- Maren on lodging: "As for a place to sleep, I'm afraid I have nothing to offer you."
- Garrick on his history: "I'm just a man who works the iron. I've been at this forge since I was a lad."
- Garrick on who I am, on day 3: "You're Pell. Your master is Tobren."
- Maren on my handwriting joke: "You'd best make sure your handwriting is clear enough for him to read."
- The buy and sell flows worked. The ore sale paid 15 coins and the inventory went 18 to 33. The bread sale paid 1 coin and the inventory went 33 to 34. The nails purchase took 2 coins.
- The game carried the greeting between the villagers overnight, and both told me about it on day 2.

## 3. What felt wrong, worst first

1. **A promise I never made.**
   - Me: "I have three iron ore on me already, actually. Is that 15 coins paid to me for them?"
   - Garrick: "Earlier today, you agreed to bring me 3 iron ore. Hand them over and we'll settle it."
   - He had put up an offer that I never accepted, and I had not agreed to anything. A real smith would say "I'd pay 15 for them, if you want to sell."
   - The next day, when I asked what I bought, he said "Yesterday, you bought 1 bundle of nails from me for 2 coins and you agreed to bring me 3 iron ore."
   - I told him I never agreed. He said: "Yesterday, you agreed to bring me 3 iron ore. You told me you'd bring the ore yesterday, and I'm still waiting on it." A person would take the correction. He repeated the false claim twice and added a fresh detail.

2. **Maren contradicted herself about market day.**
   - Day 1 she said "Yes, it is still the fifth."
   - Day 2, me: "What did I ask you about the market day, and what did you answer?"
   - Maren: "I believe you asked if there was a market day here, and I told you that we don't have one in the way you might be used to."
   - Then: "Right. So to be clear for my master: market day is still the fifth, yes?"
   - Maren: "I'm afraid I can't give you a firm yes on that. I don't know for certain, and I'd best wait for Garrick to tell me what he heard before I give you a straight answer."
   - She had told me plainly the day before. This is a quest-relevant fact, and she lost it.

3. **The message was passed to the wrong person.**
   - Me, to Maren: "He sends his greetings, and asks whether market day is still the fifth of the month."
   - Maren: "I will tell Garrick those greetings and your question about the market day when I see him." She treated the message as mine to pass on, though I had addressed it to her.
   - The game's overnight report said "Elder Maren told Garrick: Master Tobren the saddler of Hollin Ford sends Garrick's greetings and asks whether market day is still the fifth". A real person would not have sent that.
   - Garrick later said "Maren told me Master Tobren ... sends my greetings and asks whether market day is still the fifth". On day 3 Maren said "I passed your message to Garrick, and he told me that Master Tobren sends a greeting and asks...". Neither villager ever relayed an answer, only the question coming back round.

4. **Prices changed without notice.**
   - Day 1, me: "what's a horseshoe cost?" Garrick: "A horseshoe is 2 coins each." The same line also said "A bundle of nails is 2 coins each."
   - Day 2, me: "Could you set aside two horseshoes for me? I'll come by tomorrow at noon and pay then." Garrick: "I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them?"
   - I said: "Eight each? Yesterday you said two coins each. And I said tomorrow, not now." He repeated the identical line. A real smith would say "Prices went up" or "I misspoke". He also could not hold goods for tomorrow, and could not say so.
   - The ore price also shifted: "15 coins" for three, then "I pay 3 coins each", then "15 coins for the three pieces". I asked for a dagger price in between, and he did not answer until the third try.

5. **Questions were ignored and replaced by offer buttons.**
   - I asked for the price of a dozen nails and got "A bundle of nails is 2 coins each" with an Accept/Decline.
   - I asked how many nails are in a bundle and got "I'll sell you 1 bundle of nails for 2 coins. Will you take it?" The size of a bundle was never given.
   - I asked about sharpening a knife and got "I need 3 iron ore brought to me for 15 coins. Will you do that? I don't do sharpening for folks."
   - On day 3 I asked how much he paid me for the ore and got "You sold it to me." and no number. I asked about the horseshoe price and got another offer.
   - The offers popped up when I only asked questions, which felt pushy and robotic.

6. **Smaller slips.**
   - Maren answered "where could I buy buckles?" with "I'm sorry, but I don't have any iron buckles or rivets here. I don't sell charcoal either, I'm afraid." I had not asked her to sell any of it.
   - Maren, after being corrected: "Oh, I see. My apologies, I'm a bit slow this morning." and "my mind isn't as sharp as it used to be some days". This is an excuse she reuses, and it covers for real memory failures.
   - Day 3, me: "what did we settle yesterday?" Garrick: "You said you'd be back at noon tomorrow." That is true, but it left out the actual ore sale.

## 4. Three changes that would most improve it

1. **Make a deal ledger the source of truth.** Record every offer with a status: offered, accepted, declined, refused. Only accepted deals may be called "agreed". The villager's prompt should be fed that list, so that "you agreed to bring ore" cannot appear when I declined. Nothing should be added to it from the villager's own wording, because that is where the false promises came from. When the player disputes a claim, the villager should check the ledger instead of repeating it.

2. **Fix the message relay.** Store a relayed message as who it is from, who it is to, and its text. Reply to the person it is addressed to when they are in front of you. Carry the answer back to the sender too. Today the message bounced between the two villagers as a question and never got answered. Facts the villager has already told the player, like "it's the fifth", should be stored and used when asked again.

3. **Answer the question before offering a deal, and keep prices fixed.** Give each item one fixed price per day and put it in the prompt. Offers should only appear when the player actually asks to buy or sell, not whenever a price comes up. A villager should also say something about what they cannot do, such as "I can't hold goods overnight", instead of turning the request into an immediate sale.

---

## Transcript with tags

(I = my line, V = villager reply)

**Day 1, with Garrick**

- I: Good morning! Are you Garrick? Master Tobren the saddler in Hollin Ford sent me. I'm Pell, his apprentice.
- V Garrick: Aye, I'm Garrick. I don't know any man named Tobren or a place called Hollin Ford. **[ok]**
- I: Ah, no matter, it's a few hours down the road. He wants me to buy some iron buckles and a few rivets. Do you sell those?
- V Garrick: I don't sell buckles or rivets. I only sell horseshoes, daggers, charcoal, and nails. **[ok]**
- I: Hm. Nails then, how much for a dozen? And what's a horseshoe cost?
- V Garrick: A bundle of nails is 2 coins each. A horseshoe is 2 coins each. [Accept] [Decline] **[slip]** (unasked offer, "dozen" ignored)
- I: /inv
- (you carry: iron_ore x3, bread x3, coin x20, healing_herb x2)
- I: /help
- (command list)
- I: /decline
- V Garrick: Fair enough. You want to look around for something else, or you're done for now? **[ok]**
- I: I only wanted the prices, thanks. So two coins a horseshoe, and the nails are two coins for a bundle? How many nails in a bundle?
- V Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? [Accept] [Decline] **[slip]** (never said how many)
- I: /accept
- V Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. That's right. You're all set then. **[ok]**
- I: /inv
- (you carry: iron_ore x3, bread x3, coin x18, healing_herb x2, nails x1)
- I: Thanks. Master Tobren also asked me to pass a greeting to the elder, and ask her if the market day is still the fifth of the month. Do you know her?
- V Garrick: I know Elder Maren. I'll tell her Tobren sends his greetings and ask about the market day. **[ok]**
- I: Oh, you'd do that? Kind of you. I'll go see her myself too. Could you sharpen a knife of mine tomorrow? I'll come back around noon.
- V Garrick: I need 3 iron ore brought to me for 15 coins. Will you do that? I don't do sharpening for folks. [Accept] [Decline] **[slip]** (non sequitur)
- I: I have three iron ore on me already, actually. Is that 15 coins paid to me for them?
- V Garrick: Earlier today, you agreed to bring me 3 iron ore. Hand them over and we'll settle it. [Give] **[wrong]** (I never agreed)
- I: I didn't agree to that, I only asked a question. Those ore are my master's anyway. Let's leave it. I'll be off to see Maren now, back tomorrow.
- V Garrick: Suit yourself. I'll pass the message to Maren for you. [Give] **[ok]**
- I: /talk elder

**Day 1, with Maren**

- I: Good day, Elder Maren. I'm Pell, apprentice to Master Tobren the saddler of Hollin Ford. He sends his greetings, and asks whether market day is still the fifth of the month.
- V Maren: Good day to you, Pell. I will tell Garrick those greetings and your question about the market day when I see him. **[wrong]** (the message was for her)
- I: No no, the greetings and the question are for you, Elder. Is market day still the fifth?
- V Maren: Oh, I see. My apologies, I'm a bit slow this morning. **[slip]**
- I: Haha no trouble. So, the fifth?
- V Maren: Yes, it is still the fifth. I'm afraid my mind wandered for a moment there. **[ok]**
- I: Good, I'll tell him. Where could I buy iron buckles and rivets around here? Garrick only sells horseshoes, daggers, charcoal and nails.
- V Maren: I'm sorry, but I don't have any iron buckles or rivets here. I don't sell charcoal either, I'm afraid. **[slip]**
- I: I wasn't asking you to sell, just if you knew another place. What do you keep here, Elder? And is there somewhere I could sleep tonight?
- V Maren: I keep a few loaves of bread and some healing herbs here. As for a place to sleep, I'm afraid I have nothing to offer you. **[ok]**
- I: That's fine, I'll manage. How much for a healing herb? Master Tobren's hands are bad in the cold, he uses them for a salve.
- V Maren: I have a healing herb for 5 coins each. It's a good thing for a salve, I'm sure of it. [Accept] [Decline] **[ok]**
- I: /decline
- V Maren: That is quite alright. It's a fine herb, but there is no need to rush into a purchase. **[ok]**
- I: Five is steep, I already have two herbs anyway. Tell me, Elder, did Garrick say anything to you about me or my master?
- V Maren: All I know is what you've told me yourself about being an apprentice to Master Tobren. **[ok]**
- I: Fair enough. I'll come back to you tomorrow morning, Elder, to tell you whether my master wants the herbs after all. Is that all right?
- V Maren: That will be just fine. I shall meet you here at the well tomorrow morning. **[ok]**
- I: /day
- (Elder Maren told Garrick: Master Tobren the saddler of Hollin Ford sends Garrick's greetings and asks whether market day is still the fifth of the month) (Garrick told Elder Maren: Master Tobren sends a greeting and asks if the market day is still the fifth of the month) (next day: day 2) **[game: the relayed message was garbled and no answer carried]**

**Day 2, with Maren**

- I: Good morning, Elder. I'm back as I said. Do you remember what we spoke about yesterday?
- V Maren: Good morning to you. I do remember our talk, though my mind isn't as sharp as it used to be some days. **[ok]**
- I: What did I ask you about the market day, and what did you answer?
- V Maren: I believe you asked if there was a market day here, and I told you that we don't have one in the way you might be used to. **[wrong]**
- I: Hm, I thought you told me yesterday it was still the fifth of the month. Did Garrick pass anything to you?
- V Maren: Garrick did give me a message saying Master Tobren sends a greeting and asks if the market day is still the fifth of the month. I have passed your message along to Garrick as I promised. **[slip]**
- I: Right. So to be clear for my master: market day is still the fifth, yes?
- V Maren: I'm afraid I can't give you a firm yes on that. I don't know for certain, and I'd best wait for Garrick to tell me what he heard before I give you a straight answer. **[wrong]**
- I: Yesterday you said yes, plainly. Never mind. About the herbs: my master has enough, so no herbs. I'll go see Garrick now.
- V Maren: I don't believe we've actually traded any herbs yet, but I understand if your master has his fill. You're welcome to see Garrick at his forge. **[ok]**
- I: /talk blacksmith

**Day 2, with Garrick**

- I: Morning again, Garrick. It's Pell. Do you remember what I bought from you yesterday?
- V Garrick: Yesterday, you bought 1 bundle of nails from me for 2 coins and you agreed to bring me 3 iron ore. [Give] **[wrong]**
- I: The nails yes, but I never agreed to the ore, I told you that. Did you talk with Maren about the market day?
- V Garrick: I passed your message to Maren. Maren told me Master Tobren the saddler of Hollin Ford sends my greetings and asks whether market day is still the fifth of the month. Yesterday, you agreed to bring me 3 iron ore. You told me you'd bring the ore yesterday, and I'm still waiting on it. [Give] **[wrong]**
- I: Garrick, I really didn't promise that. I said the ore was my master's. Please let it go. Maren said it's still the fifth, by the way. What does a dagger cost?
- V Garrick: I don't sell iron ore, but I pay 3 coins each for it. [Give] **[wrong]** (dagger question ignored; price different from "15 for 3")
- I: Earlier you offered 15 coins for three, now 3 each? Anyway, I asked about daggers. How much?
- V Garrick: Yes, I'll pay 15 coins for the three pieces once you hand them over. An iron dagger is 20 coins. [Give] **[ok]**
- I: Hm, 20 is too much for my master. Well, I've thought it over: my master wouldn't mind coin more than ore. I'll sell you the three ore for the 15.
- V Garrick: That's fair enough. Hand 'em over then, and I'll get your 15 coins. [Give] **[ok]**
- I: /give
- V Garrick: That's all of it. Here's your 15 coins. **[ok]**
- I: /inv
- (you carry: bread x3, coin x33, healing_herb x2, nails x1)
- I: Good, thanks. Could you set aside two horseshoes for me? I'll come by tomorrow at noon and pay then.
- V Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [Accept] [Decline] **[wrong]** (was 2 each; ignored "tomorrow")
- I: Eight each? Yesterday you said two coins each. And I said tomorrow, not now.
- V Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [Accept] [Decline] **[slip]** (identical repeat)
- I: /decline
- V Garrick: Fair enough. You're free to go. **[ok]**
- I: Never mind then. I'll see you tomorrow, maybe. Goodbye Garrick.
- V Garrick: Goodbye. **[ok]**
- I: /day
- (next day: day 3)

**Day 3, with Garrick**

- I: Morning, Garrick. Noon already? Let's see, what did we settle yesterday?
- V Garrick: You said you'd be back at noon tomorrow. **[slip]**
- I: Right. And the ore, did I sell it to you? What did you pay me?
- V Garrick: You sold it to me. **[slip]** (no amount)
- I: How much did you pay me, I mean? And what's a horseshoe today, two coins or eight?
- V Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [Accept] [Decline] **[slip]** (amount unanswered)
- I: /decline
- V Garrick: Fair enough. Just let me know if you change your mind. **[ok]**
- I: I'll pass on the horseshoe. Tell me about yourself instead, Garrick. How long have you worked this forge? My master Tobren has been a saddler for thirty years.
- V Garrick: I'm just a man who works the iron. I've been at this forge since I was a lad. **[ok]**
- I: Nice. What's my name again, and who's my master? Just checking you've got me right.
- V Garrick: You're Pell. Your master is Tobren. **[ok]**
- I: /talk elder

**Day 3, with Maren**

- I: Good morning Elder. Pell again. Did Garrick tell you anything about the market day?
- V Maren: Good morning to you. I passed your message to Garrick, and he told me that Master Tobren sends a greeting and asks if the market day is still the fifth of the month. **[wrong]** (circular, no answer, who said what is mixed up)
- I: That was my message to you, Elder, and you told me the fifth. So the answer is the fifth, correct? I'll write it down for Master Tobren.
- V Maren: That is correct, it is indeed the fifth. You'd best make sure your handwriting is clear enough for him to read. **[ok]**
- I: Ha, my handwriting is dreadful, you're right. Last thing: I told you I'd come back to ask about herbs. Did I buy any from you?
- V Maren: We've made no deals, you and I. You told me yesterday that your master had enough of them. **[ok]**
- I: Good. I eat too much of my own bread. Would you buy a loaf of bread from me? I have three.
- V Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [Accept] [Decline] **[ok]**
- I: /accept
- V Maren: There we are. You've sold me 1 loaf of bread, and here's your 1 coin. **[ok]**
- I: /inv
- (you carry: bread x2, coin x34, healing_herb x2, nails x1)
- I: Thank you Elder, I'll head home tomorrow. Safe days to you.
- V Maren: Safe travels to you tomorrow. May your journey be a steady one. **[ok]**
- I: /stop → (game over)

**Final count: ok 27 / slip 10 / wrong 9, 46 villager replies. Score 4.0.**
