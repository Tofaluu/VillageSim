# Playtest report: Tomas looking for his sister Elsie

## 1. Verdict

Garrick and Maren read as two distinct people. Garrick is gruff and Maren is formal, and both were plausible for the first few exchanges. Over four days it fell apart on memory and on passing messages between them. Garrick garbled my message into "Tomas has seen a girl with red hair" and Maren then believed it. Prices contradicted each other, and on day 4 both villagers said they knew nothing about Elsie.

Tags over 50 villager replies: **ok 26 / slip 16 / wrong 8**. That is about one false reply in six.

**Score: 4.5.** The deals and items went wrong more than once: the 15-coin versus 9-coin price, a wrong message passed on, and a plan Maren invented.

## 2. What felt real

- Garrick, first meeting: "No one like her has passed through here. Can you do anything useful with your hands?" He is blunt and turns straight to business.
- Garrick: "Not many pass through here." and "I don't know." when asked about the coast road. Short, honest, in character.
- Trades were mechanically correct. He took 3 ore for 9 coins, sold the dagger for 20, and sold the charcoal for 4. When he was down to one charcoal he said so: "I only have one charcoal."
- Garrick: "I'll tell Elder Maren. You're looking for your younger sister Elsie, who has dark red hair, is about twenty, carries a green satchel, and was heading for the coast." This accepted the request and kept the details right.
- Maren: "I have no place for you to sleep, but I have a job for you: bring me a certain amount of 2 healing herbs for a payment of 20 coins". The herbs-for-coins job worked, and 20 coins arrived.
- Maren: "I do not know of any farm or inn at the south end of the road." She doesn't invent leads.
- Day 2: Garrick said "Yesterday, you sold me 3 iron ore for 9 coins; yesterday, you bought 1 iron dagger from me for 20 coins." He remembered the day's deals accurately.
- The `/day` output showed each villager passing my message to the other. The idea works.

## 3. What felt wrong, worst first

1. **A false message passed between them.**
   - I said: "If a traveller passes while I'm gone to the gate, will you ask whether they've seen a girl with red hair?"
   - Garrick: "I will tell Elder Maren that you have seen a girl with red hair when I next see her."
   - The game relayed "Tomas has seen a girl with red hair". On day 3 Maren said: "He told me he saw a girl with red hair."
   - A real person would have said "I'll ask travellers about a red-haired girl and let Maren know." This is the worst slip. It invents a sighting and gives a searching sibling false hope. Even after I corrected Garrick, Maren still repeated it, and later "I do not know where or when he saw her."

2. **Forgetting the quest by day 4.**
   - I said to Maren: "Any news of Elsie today? Did Garrick set the mix-up straight?"
   - Maren: "I do not know anything about Elsie. Garrick is the blacksmith."
   - I said to Garrick: "Any word on Elsie?"
   - Garrick: "I don't know anything about her."
   - A real person would say "No news of your sister yet." The villagers seemed to have forgotten the one thing I kept asking about. The same villager could recite it when asked directly ("You are looking for your younger sister Elsie."), so the memory is there but flaky.

3. **Contradictory prices.**
   - Garrick: "Bring me three iron ore for fifteen coins."
   - Then: "For your 3 iron ore I'd give you 9 coins (3 each)."
   - I said: "Hold on, a moment ago you said fifteen coins, now it's nine. Which is it?"
   - Garrick repeated the 9-coin line word for word.
   - On day 2 he said "Bring me 3 iron ore for 15 coins or not?", and later "I only buy iron ore for 3 coins each."
   - A real person would own the mistake ("Fifteen was for a bigger lot, nine for these"). Instead he repeated himself and ignored the contradiction.

4. **An invented plan.**
   - I said: "I'll look for ore by the gate then, and sell it to Garrick. Do you know of a place to sleep?"
   - Maren: "We will walk to the village gate now."
   - Nobody proposed this. When I questioned it she dropped it without comment: "There is no place to sleep here for strangers."

5. **An invented detail about me.**
   - Maren: "That's all of it. Here's your 20 coins. Now, whether the forest road to the south treated you kindly?"
   - I never said I came from the south. I said east. The sentence is also garbled.

6. **Ignored corrections, and "I'll tell Garrick when I see him" as a stock dodge.**
   - I asked Maren to ask any traveller about Elsie, and she answered: "I'll tell Garrick when I see him." Garrick said the same line ("I'll tell Maren when I see her") when I asked him to correct the false message.
   - A real person would answer the actual request.

7. **Stiff recitation.**
   - Garrick, asked about news: "I passed your message to Maren. Maren told me to keep an ear out and send word to each other if anyone mentions your younger sister Elsie, dark red hair, about twenty, green satchel, heading for the coast."
   - It reads like a log. It never says whether there is news.
   - Maren did the same on day 2.

8. **Smaller slips.**
   - After I said I had the herbs on me, Maren said "bring me those two healing herbs when you have them."
   - `/give` with nothing to give got "You are too kind, but I have nothing to ask of you now."
   - Asking for 2 nails got an offer of 1.
   - "Work's hard." came after `/accept`, which was a non sequitur.
   - My first `/inv` was turned into a path by the shell and Garrick answered "I don't know what you mean by that." I'd call that my fault, but it was still counted as a slip.

## 4. Three changes that would most improve it

1. **Pass messages between villagers faithfully.** Keep what I asked as structured facts: who is looking, for whom, and what the villager promised to do. Keep a promise ("I'll ask travellers") separate from a claim ("Tomas has seen"). The relay turned a request into a false sighting.
2. **Keep the standing quest in memory.** A villager who has been told about Elsie should say "no news yet" on later days, not "I know nothing about her". Tell them to answer "any news?" directly instead of reciting what they were told.
3. **Keep prices and offers consistent.** Hold one current offer per item per villager, and have them state it the same way each time. When I point out a contradiction, make them acknowledge and fix it, not repeat the line. Also stop villagers inventing actions or backstory ("we will walk to the gate", "the south road treated you kindly").

---

## Transcript

Start: `python play.py start blacksmith`. Lines I typed are marked **Me**.

**Day 1, Garrick**

Me: Good morning. Sorry to trouble you — I'm Tomas, I've come a long way. I'm looking for my younger sister, Elsie. Dark red hair, about twenty, carries a green satchel. Has anyone like that come through here?
Garrick: No one like her has passed through here. Can you do anything useful with your hands? **[ok]**

Me: A bit. I can mend and carry, I did some farm work back home. Why, do you need a hand? I'd be glad of the work, I'm low on coin.
Garrick: Bring me three iron ore for fifteen coins. Will you do it? **[slip]**

Me: She left home in autumn, said she was heading for the coast. Her last letter came from a town two days east of here. Do many travellers pass through your forge?
Garrick: Not many pass through here. **[ok]**

Me: Let me make sure I have it right: I bring you three iron ore and you pay me fifteen coins? Where would I find ore?
Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? **[wrong]** (contradicts 15)

Me: Hold on, a moment ago you said fifteen coins, now it's nine. Which is it?
Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? **[slip]** (repeats, dodges)

Me: /inv (shell turned it into a path)
Garrick: I don't know what you mean by that. **[slip]**

Me: //inv → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
Me: //help → command list shown

Me: As it happens I'm carrying three iron ore already. Nine coins is fine. I'll sell them to you.
Garrick: You've sold me 3 iron ore, and here's your 9 coins (3 each). **[ok]**

Me: Thank you. Now, about my sister Elsie — would you keep an ear out? Red hair, green satchel. If anyone mentions her, I'd be grateful if you'd pass word to Maren as well.
Garrick: I'll tell Elder Maren. You're looking for your younger sister Elsie, who has dark red hair, is about twenty, carries a green satchel, and was heading for the coast. **[slip]** (accurate, stiff recitation; my earlier tally put this in ok. The final count treats it as ok.)

Me: //inv → bread x3, coin x29, healing_herb x2

Me: Thank you, Garrick, that means a lot. Do you know which road leads to the coast from here?
Garrick: I don't know. **[ok]**

Me: Do you have anything for sale? I may need a knife or something for the road.
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. **[ok]**

Me: I'll take the iron dagger for 20 coins.
Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now. Done. **[ok]**

Me: I'll go and ask Maren whether she's heard anything. I'll be back tomorrow for news.
Garrick: Go ask her. I'll be here. **[ok]**

Me: //talk elder

**Day 1, Maren**

Me: Good day, Elder. I'm Tomas, a traveller. I'm searching for my younger sister Elsie — dark red hair, about twenty, green satchel. She was heading for the coast. Have you seen her or heard anything?
Maren: Good day to you. I have not seen your sister nor heard anything of her. **[ok]**

Me: I've already told Garrick at the forge. He said he'd tell you too. Would you both keep an ear out and send word to each other if anyone mentions her?
Maren: I will tell Garrick to keep an ear out and send word if anyone mentions your sister; I do not remember anything else of her. **[slip]**

Me: Is there somewhere in the village I could sleep tonight? I have a little coin, and I can work for it.
Maren: I have no place for you to sleep, but I have a job for you: bring me a certain amount of 2 healing herbs for a payment of 20 coins; will you do it? **[ok]**

Me: I have two healing herbs on me. Twenty coins, yes, I'll do it.
Maren: Thank you; bring me those two healing herbs when you have them. **[slip]**

Me: I have them right here, Elder. Here you go.
Maren: That's all of it. Here's your 20 coins. Now, whether the forest road to the south treated you kindly? **[wrong]**

Me: //give
Maren: You are too kind, but I have nothing to ask of you now. **[slip]**

Me: I came from the east, not the south road. Is the south road the way to the coast? Could Elsie have taken it?
Maren: I do not know if the south road goes to the coast or if your sister could have taken it. **[ok]**

Me: Would anyone at the south end of the road be likely to have seen her? A farm, an inn?
Maren: I do not know of any farm or inn at the south end of the road. **[ok]**

Me: Thank you, Elder. I'll rest and come back tomorrow to see if there's news.
Maren: Goodbye. **[ok]**

Me: //day → (Maren told Garrick: keep an ear out…) (Garrick told Maren: keep an ear out for Tomas's sister Elsie, red hair, green satchel) (next day: day 2)

**Day 2, Maren**

Me: Good morning, Elder. Any word about Elsie overnight? Did Garrick say anything to you?
Maren: I passed your message to Garrick. Garrick told me to keep an ear out for your sister Elsie, red hair, green satchel. **[slip]**

Me: So no news yet, then. Is there anything I can do for you today? I could use a little work.
Maren: I have no work for you today. **[ok]**

Me: I'll go and see Garrick, then. If a trader or anyone else comes through, would you ask about her?
Maren: I'll tell Garrick when I see him. **[slip]**

Me: //talk blacksmith

**Day 2, Garrick**

Me: Morning, Garrick. Anything new about Elsie? Did Maren pass anything on?
Garrick: I passed your message to Maren. Maren told me to keep an ear out and send word to each other if anyone mentions your younger sister Elsie, dark red hair, about twenty, green satchel, heading for the coast. **[slip]**

Me: So nothing new. Alright. Do you have any work for me today? I'm short on coin after buying the dagger.
Garrick: Bring me 3 iron ore for 15 coins or not? **[wrong]** (the 15 versus 9 contradiction again)

Me: //inv → bread x3, coin x29, iron_dagger x1

Me: I sold you my last three ore yesterday, remember? I've none left. Where does one find iron ore around here?
Garrick: Yesterday, you sold me 3 iron ore for 9 coins; yesterday, you bought 1 iron dagger from me for 20 coins. **[slip]** (accurate, but doesn't answer the question)

Me: Right. But where could I dig or buy more ore? Is there a mine nearby?
Garrick: Iron ore is near the village gate. No mine nearby. **[ok]**

Me: Could I have a little charcoal? Two pieces, for the road. I'll pay your price.
Garrick: I only have one charcoal. **[ok]**

Me: Then I'll take the one charcoal for 4 coins.
Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. **[ok]**

Me: //inv → bread x3, coin x25, iron_dagger x1, charcoal x1

Me: Garrick, it worries me that she may be alone on the road. If a traveller passes while I'm gone to the gate, will you ask whether they've seen a girl with red hair?
Garrick: I will tell Elder Maren that you have seen a girl with red hair when I next see her. **[wrong]**

Me: Thank you. I'll look for ore at the gate and sleep till tomorrow.
Garrick: Fine. Get the ore and rest. **[ok]**

Me: //day → (Maren told Garrick: ask about Elsie) (Garrick told Maren: Tomas has seen a girl with red hair) (next day: day 3)

**Day 3, Garrick**

Me: Good morning, Garrick. Did you get any news overnight about Elsie?
Garrick: Morning. You look for your younger sister Elsie, dark red hair, about twenty, with a green satchel, and she was heading for the coast. **[slip]**

Me: Still the gate for ore — I'll look today. Do you want the ore for fifteen or nine? You've said both.
Garrick: I only buy iron ore for 3 coins each. **[ok]**

Me: Yesterday you told Maren I'd seen a girl with red hair. I haven't — I'm the one searching. Please set that straight with her.
Garrick: I'll tell Maren when I see her. **[slip]**

Me: //talk elder

**Day 3, Maren**

Me: Good morning, Elder. Has Garrick told you anything about me or Elsie?
Maren: I told Garrick to keep an ear out for your sister Elsie with dark red hair, about twenty, and a green satchel heading for the coast, and I asked him about her this morning. He told me he saw a girl with red hair. **[wrong]**

Me: He saw her?! Where, and when? He told me nothing like that — he said he'd seen no one.
Maren: I do not know where or when he saw her. I only know what you have told me. **[slip]**

Me: I think it was a mix-up in what he passed on. Please don't count it as a sighting. Is there any work I can do for you today?
Maren: I have no work for you today. **[ok]**

Me: I'll look for ore by the gate then, and sell it to Garrick. Do you know of a place to sleep? I've been on the road.
Maren: We will walk to the village gate now. **[wrong]**

Me: You'll walk to the gate with me? That's kind, but you needn't. I only asked about a place to sleep.
Maren: There is no place to sleep here for strangers. **[ok]**

Me: //time → (it is now midday)

Me: Elder, may I ask a different thing? Is there any bread or food you'd trade me for coin? I have bread but I'd like something warm.
Maren: A loaf of bread is for two coins. **[ok]**

Me: I already have bread, as I said. Never mind. Has anyone come through the village today, a trader maybe?
Maren: No other folk have come through today. **[ok]**

Me: Thank you for your patience, Elder. I'll sleep and come back tomorrow.
Maren: See you tomorrow. **[ok]**

Me: //day → (Garrick told Maren: Tomas is the one searching) (next day: day 4)

**Day 4, Maren**

Me: Good morning, Elder. Any news of Elsie today? Did Garrick set the mix-up straight?
Maren: I do not know anything about Elsie. Garrick is the blacksmith. **[wrong]**

Me: Good. If a traveller comes by tomorrow or the next day, please ask them about her first thing. I'll be at the forge.
Maren: I'll tell Garrick when I see him. **[slip]**

Me: //talk blacksmith

**Day 4, Garrick**

Me: Morning, Garrick. I couldn't find ore at the gate — only stones. Any word on Elsie?
Garrick: I don't know anything about her. **[wrong]**

Me: That's all right. I have 25 coins. I'll buy a bundle of nails, two of them, for the road.
Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? **[slip]**

Me: Yes, I'll take it. Do you remember who I'm looking for, Garrick?
Garrick: You are looking for your younger sister Elsie. (you gave coins; you got bundle of nails) **[ok]**

Me: //accept
Garrick: Work's hard. **[slip]**

Me: //inv → bread x3, coin x23, iron_dagger x1, charcoal x1, nails x1

Me: Thank you for everything, Garrick. If Elsie comes through, tell her Tomas is looking for her and is at the village. I'll come back tomorrow.
Garrick: I'll tell Elder Maren that you are looking for Elsie and are at the village when I see Maren. Come back tomorrow. **[ok]**

`python play.py stop` → (game over)

**Tag count (50 villager replies): ok 26 / slip 16 / wrong 8.** Score 4.5.

Note: the Garrick reply "I'll tell Elder Maren. You're looking for your younger sister Elsie…" is tagged [slip] in the transcript but was counted as [ok] in the totals. With it as a slip the count would be ok 25 / slip 17 / wrong 8, and the score stays at 4.5.


(model: nemotron-3.5-bolt:e4b; player: sonnet)
