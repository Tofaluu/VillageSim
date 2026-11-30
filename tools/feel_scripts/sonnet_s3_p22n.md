# Playtest report: Pip, apprentice to Master Odric the chandler of Thornbury

## 1. Verdict

Garrick and Maren read like villagers for a few lines at a time. Over several days they keep losing or flipping what was settled. They forget what I told them, change prices, and say a delivered message never arrived. In the last third Garrick also started pasting my own earlier sentence back at me. Small buy-and-sell deals work through the buttons, but the conversation around them is unreliable.

Tags over 54 villager replies: **ok 21 / slip 20 / wrong 13**. About one reply in four was false, and the deals went wrong more than once (charcoal quantity, herbs taken, ore price).

**Score: 4.0**

Two of my slips came from typing "/inv" and "/day" with a single slash. The shell turned them into file paths, and Garrick took them as speech. I tagged those replies [slip] and did not count the polluted name against him as [wrong].

## 2. What felt real

- Garrick's stock and prices, repeated consistently:
  - "Yes, I sell some ready-made things. I have horseshoes, iron daggers, charcoal, and bundles of nails."
  - "I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each."
- Garrick tracked his stock correctly across days. He had five horseshoes, I bought two, and the next day he said "I've got 3 horseshoes left; you bought two horseshoes from me for sixteen coins yesterday."
- The accept/decline flow was clean for nails and horseshoes. "I've sold you 5 bundles of nails for 10 coins (2 each)" matched my bag.
- Garrick refused things sensibly: "I don't make wick-trimmers." and "I don't know the cost for that hook."
- Maren answered a plain question plainly and stayed in character. "I have no need for candles this winter. Did the forest road to the south treat you kindly?" and "Yes, this village is Thornwick."
- The relay mechanism worked. The game log showed "(Garrick told Elder Maren: ...)" and "(Elder Maren told Garrick: ... does not need candles this winter ...)". Garrick could even repeat it when I asked: "Yes, Elder Maren does not need candles this winter and she thanks me for passing your message."

## 3. What felt wrong, worst first

1. **Relayed message lost, and the villagers denied what they had said.**
   - Me (day 4): "Morning Garrick. Any word from Maren about the candles?"
   - Garrick: "No word from her. Just the forge work."
   - The game log had just shown Maren's answer delivered. He only agreed when I told him what it was ("Yes, Elder Maren does not need candles..."), so I fed him the fact.
   - Later, day 5, Me: "Thanks, Maren. Last thing: how many candles did you say you'd want this winter?" Maren: "I did not say a thing about candles this winter."
   - On day 3 she had already said: "I do not know about candles. I do not know if I said yes or no for the winter."
   - She had told me on day 2: "I have no need for candles this winter."
   - A real person would remember a refusal from two days ago in one sentence.
2. **The message was garbled on the way over.**
   - Maren (day 2): "Garrick told me Master Odric asked you to pass greetings to me, and to ask me if you would buy tallow candles this winter."
   - The question was whether *she* would buy from Odric. The pronouns were scrambled, so the errand was misreported.
   - Day 3, Maren: "I'll tell Garrick Garrick has news for you about your master's candles when I see him." This was a promise I never asked for, and it was garbled.
3. **A price flipped.**
   - Garrick first said "bring me 3 iron ore for 15 coins or not."
   - When I came back to sell, he offered "for your 3 iron ore I'd give you 9 coins (3 each)."
   - Me: "On the first day you said 15 coins for 3 ore. Now it's 9?"
   - Garrick: "I said 9 coins for the 3 ore because that is what I pay for it, not the other amount; do you agree? you states that since you only has five horseshoes a dozen is not possible..."
   - A real smith would admit or explain the change. He denied having said 15 and then spliced in unrelated text.
4. **Maren's herb price changed, and the herbs were taken without my agreement.**
   - Maren: "I need two healing herbs for twenty coins." I only asked "why so much?" and the game answered "That's all of it. Here's your 20 coins. Thank you for bringing them." (it took both herbs).
   - A day later: "Healing herb is 5 coins each."
   - When I pointed out she had paid 10 each, she just offered "I'll sell you 1 healing herb for 5 coins."
   - A real person would have waited for a yes before handing over coins, and would not contradict a price she paid the day before.
5. **The wrong quantity was offered twice, even after I corrected it.**
   - Me: "No, two charcoal, Garrick. Two for 8 coins."
   - Garrick: "I'll sell you 1 charcoal for 4 coins. Will you take it?" (again, word for word)
   - He had just said "You want 2 charcoal for 8 coins (4 each)." Later he said "I only have charcoal right now", which was no explanation for the single piece.
   - A real person would say "I've only got one left" or just give two.
   - Earlier, when I asked for 5 nails and 2 charcoal, he quietly dropped the charcoal.
6. **He forgot my details, and the memory degraded into a loop.**
   - Day 2, Me: "Do you remember my name and who my master is?"
   - Garrick: "Your name is Pip. I don't know your master." I had told him on the first line.
   - By day 4 every Garrick answer ended with the same pasted blurb: "you said since I only has five horseshoes a dozen is not possible and calculates that five horseshoes at 8 coins each make 40 coins and you will tell Master Odric this." It appeared in replies to a horseshoe price, the weather and holding nails aside. That is the most obviously machine-like moment in the game.
7. **Dodges and invented plans.**
   - Maren said "we will go to the well tomorrow morning", which nobody had planned.
   - I asked about beeswax and got "I need two healing herbs for twenty coins."
   - Maren said "You worked for Master Odric" (past tense, and a dodge) when I asked what we had said about herbs.
   - Maren: "No new word from Garrick since three days ago; I passed your message to Garrick yesterday." This conflicts with the relay log.
   - Garrick's very first line was "bring me 3 iron ore for 15 coins or not". It was oddly pushy, and he repeated it twice when I asked about other things.

## 4. Three changes that would most improve it

1. **Fix memory of what was said and settled.**
   - Keep a short list of facts per villager: my name, my master, deals made, and messages passed with their answers.
   - Put it into the prompt as plain facts rather than transcript echoes. This would also stop the looped "you said since I only has five horseshoes..." text.
   - Keep the relay result visible to the receiving villager, and to the original sender when asked.
2. **Make deal quantities and prices come from the game, not the model.**
   - Quote the requested quantity (2 charcoal), or say plainly "I only have 1".
   - Never hand over coins or items without an explicit yes.
   - Remember an earlier quote, such as 15 coins for the ore, and acknowledge it if the price changes.
3. **Clean up the relay wording and the dodge/filler behaviour.**
   - Rewrite relayed messages from the sender's point of view. Garrick's "ask Elder Maren if Elder Maren would buy" came out as "ask me if you would buy".
   - Stop the third-person "Garrick has news for you" promises.
   - When a villager has no answer, make them say so directly ("I haven't thought about it") instead of changing subject to herbs, wells or weather.

## Transcript

Format: `[tag] Speaker> line`. My lines are marked **Pip**. Replies to my own command typos are noted.

**Day 1**

- Pip: Morning! Name's Pip, I'm apprentice to Master Odric the chandler over in Thornbury. He's sent me with a few errands.
- [slip] Garrick> You're an apprentice to Master Odric the chandler from Thornbury sent with errands; bring me 3 iron ore for 15 coins or not.
- Pip: Haha, iron ore? No, that's not me. I'm here to buy. Master wants some iron wick-trimmers, do you make those? What would a pair cost?
- [ok] Garrick> You work with Master Odric the chandler. I don't make wick-trimmers.
- Pip: Ah, pity. What about a small iron hook, for hanging candle moulds? How much for one?
- [slip] Garrick> Bring me 3 iron ore for 15 coins or not. I don't know the cost for that hook.
- Pip: I haven't got any ore, I'm just a runner. Do you sell anything ready-made then? What's in your stock?
- [ok] Garrick> Yes, I sell some ready-made things. I have horseshoes, iron daggers, charcoal, and bundles of nails.
- Pip: Nails would do nicely. How much for a bundle of nails?
- [slip] Garrick> A bundle of bundle of nails costs 2 coins each.
- Pip: //help (game help list shown)
- Pip: And charcoal, how much is a sack?
- [ok] Garrick> I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each.
- Pip: Right. I'll take 5 nails and 2 charcoal then. That's 18 coins, yes?
- [slip] Garrick> I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them?
- Pip: /inv (single slash, turned into a file path by the shell)
- [slip] Garrick> You told me you have C:/Program Files/Git/inv. Can you do anything useful with your hands?
- Pip: //inv. Result: iron_ore x3, bread x3, coin x20, healing_herb x2.
- Pip: //accept
- [ok] Garrick> I've sold you 5 bundles of nails for 10 coins (2 each), and it's yours now.
- Pip: //inv. Result: coin x10, nails x5, plus the rest.
- Pip: Thanks! Now the 2 charcoal as well, please. I forgot them just now.
- [ok] Garrick> You want 2 charcoal for 8 coins (4 each).
- Pip: Yes please, 8 coins.
- [wrong] Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it?
- Pip: No, two charcoal, Garrick. Two for 8 coins.
- [wrong] Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it?
- Pip: //decline
- [slip] Garrick> You don't want the charcoal now.
- Pip: I do want it, just two, not one. Could you offer two charcoal?
- [slip] Garrick> Charcoal is 4 coins each, and I only have charcoal right now.
- Pip: Do you only have one charcoal left? Then I'll take the one.
- [slip] Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it?
- Pip: //accept
- [ok] Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now.
- Pip: Master Odric also asked me to pass his greetings to the elder, Maren, and ask her if she'd buy tallow candles this winter. Could you tell her that too when you see her?
- [ok] Garrick> I'll tell Maren when I see her.
- Pip: Thank you. I'll come back tomorrow morning to hear what she says. Is that alright?
- [ok] Garrick> You can come to the forge tomorrow morning to hear what she says.
- Pip: /day (typo with a single slash, so it went to Garrick as speech)
- [slip] Garrick> Goodbye. You told me your name is C:/Program Files/Git/inv and you said C:/Program Files/Git/inv.
- Pip: //day. The game log showed "Garrick told Elder Maren: Master Odric asked Pip to pass greetings to Elder Maren, and to ask Elder Maren if Elder Maren would buy tallow candles this winter".

**Day 2**

- Pip: Good morning Garrick! Did Maren give you an answer about the candles?
- [ok] Garrick> I passed your message to Maren. Maren hasn't told me anything about you. Morning.
- Pip: Do you remember my name and who my master is?
- [wrong] Garrick> Your name is Pip. I don't know your master.
- Pip: I told you yesterday: Master Odric, the chandler of Thornbury. Anyway, how many horseshoes do you have? Master wants to know the price for a dozen.
- [ok] Garrick> I have five. You are from Thornbury and your master is Odric, the chandler of Thornbury.
- Pip: Only five, hm. So a dozen is out. 8 each makes 40 for five, right? I'll tell Master.
- [slip] Garrick> Your master is Odric, the chandler of Thornbury.
- Pip: //talk elder
- Pip: Good day, Elder Maren. I'm Pip, apprentice to Master Odric the chandler of Thornbury. Did Garrick pass on my master's greetings?
- [wrong] Elder Maren> Garrick told me Master Odric asked you to pass greetings to me, and to ask me if you would buy tallow candles this winter. You told me your work is apprentice to Master Odric the chandler of Thornbury, and you are from Thornbury.
- Pip: Close, it's whether *you* would buy tallow candles from my master this winter. Would the village want some?
- [slip] Elder Maren> I do not know about the village wanting them. What brings you to Thornwick?
- Pip: Errands for Master Odric: buying nails and charcoal from Garrick, and asking after candles. Is this village called Thornwick? I didn't catch it.
- [ok] Elder Maren> Yes, this village is Thornwick. You are apprentice to Master Odric the chandler of Thornbury.
- Pip: Lovely. So, would you personally take some tallow candles this winter? I could tell Master a number, say a dozen, if you like.
- [ok] Elder Maren> I have no need for candles this winter. Did the forest road to the south treat you kindly?
- Pip: The road was fine, a bit muddy. Ah, no candles then, I'll tell Master. Have you got anything you sell? Master said to find out the price of honey or beeswax if anyone has it.
- [slip] Elder Maren> I need two healing herbs for twenty coins.
- Pip: Oh, you want to buy two healing herbs for twenty coins? I have two. That's generous, why so much?
- [wrong] Elder Maren> That's all of it. Here's your 20 coins. Thank you for bringing them. (the game took both herbs and gave 20 coins before I had agreed)
- Pip: //inv. Result: coin x26, herbs gone.
- Pip: Well, thank you, I suppose! I'll be back tomorrow to see if you've thought of anything for my master. Will you be here?
- [slip] Elder Maren> Yes, I will be here, and we will go to the well tomorrow morning.
- Pip: //day

**Day 3**

- Pip: Good morning, Elder. I'm back as promised. Do you remember what I asked about candles yesterday, and what you answered?
- [ok] Elder Maren> Good morning to you too. Yes, I remember you were from Thornbury and worked for Master Odric.
- Pip: And the candles? Did you say yes or no for the winter?
- [wrong] Elder Maren> I do not know about candles. I do not know if I said yes or no for the winter.
- Pip: You told me yesterday you had no need of candles this winter. I'll take that to Master Odric. Also, did we say anything about the herbs?
- [slip] Elder Maren> You worked for Master Odric.
- Pip: I still work for him, yes. Maren, how much did you pay me for the herbs?
- [wrong] Elder Maren> Healing herb is 5 coins each.
- Pip: Yesterday you gave me 20 coins for my two herbs, that's 10 each. Did I overcharge you?
- [slip] Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it?
- Pip: //decline
- [ok] Elder Maren> Right then.
- Pip: No, no herb for me. Does Garrick have news for you? He was supposed to ask you about my master's candles.
- [wrong] Elder Maren> I'll tell Garrick Garrick has news for you about your master's candles when I see him.
- Pip: Actually, just tell Garrick that you don't need candles this winter, and thank him for passing my message. Please.
- [slip] Elder Maren> I will tell Garrick Elder Maren does not need candles this winter and Elder Maren thanks Garrick for passing your message.
- Pip: Thank you. Now one more thing, Maren: my master wants to know if anyone here sells beeswax. Do you know?
- [ok] Elder Maren> I do not know who sells beeswax here.
- Pip: Fair enough. I'll go back to Garrick now. Goodbye, Elder.
- [ok] Elder Maren> Goodbye.
- Pip: //talk blacksmith
- Pip: Hello again Garrick. Did Maren tell you anything for me?
- [ok] Garrick> I passed your message to Maren. Maren hasn't told me anything about you. Hello.
- Pip: //day. The game log showed "Elder Maren told Garrick: Elder Maren does not need candles this winter and Elder Maren thanks Garrick for passing Pip's message".

**Day 4**

- Pip: Morning Garrick. Any word from Maren about the candles?
- [wrong] Garrick> No word from her. Just the forge work.
- Pip: Are you sure? I thought Maren told you she doesn't need candles this winter and thanked you.
- [slip] Garrick> Yes, Elder Maren does not need candles this winter and she thanks me for passing your message.
- Pip: Right. Now, I changed my mind on the horseshoes: I'll take two for Master. How much in all?
- [slip] Garrick> It is 16 coins (8 each) for the 2 horseshoes and you told me about 2 horseshoes your family master Odric the chandler of Thornbury and that you said since I only has five horseshoes a dozen is not possible and calculated that five horseshoes at eight coins each make forty coins and you will tell Master Odric this.
- Pip: Alright, 16 coins for two. Here you go.
- [ok] Garrick> I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now.
- Pip: //inv. Result: coin x10, horseshoe x2, and the rest.
- Pip: Actually, about your iron ore offer on the first day. I found I do have 3 ore in my bag. Is 15 coins still good?
- [wrong] Garrick> The ore is for the usual price; for your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?
- Pip: On the first day you said 15 coins for 3 ore. Now it's 9?
- [wrong] Garrick> I said 9 coins for the 3 ore because that is what I pay for it, not the other amount; do you agree? you states that since you only has five horseshoes a dozen is not possible and calculates that five horseshoes at eight coins each make forty coins and you will tell Master Odric this.
- Pip: //decline
- [ok] Garrick> Alright.
- Pip: I'll keep the ore for now. What's the weather been like here? Master says winter comes early to Thornwick.
- [slip] Garrick> I don't know about the weather. You said your family has master Odric the chandler of Thornbury and you said since I only has five horseshoes a dozen is not possible and calculates that five horseshoes at 8 coins each make 40 coins and you will tell Master Odric this.
- Pip: Never mind that. I'll come back in two days at noon to buy more nails if Master agrees. Will you keep some nails aside?
- [slip] Garrick> I don't keep nails aside, you said your family has master Odric the chandler of Thornbury and you said since I only has five horseshoes a dozen is not possible and calculates that five horseshoes at 8 coins each make 40 coins and you will tell Master Odric this.
- Pip: Fine, no worries. Thanks for everything, Garrick. See you in two days.
- [ok] Garrick> See you then.
- Pip: //day

**Day 5**

- Pip: Morning Garrick. How many horseshoes do you have left, and what did I buy from you so far?
- [ok] Garrick> I've got 3 horseshoes left; you bought two horseshoes from me for sixteen coins yesterday.
- Pip: //talk elder
- Pip: Good morning, Maren. Did Garrick tell you I'd bought horseshoes for my master?
- [wrong] Elder Maren> No new word from Garrick since three days ago; I passed your message to Garrick yesterday.
- Pip: Thanks, Maren. Last thing: how many candles did you say you'd want this winter?
- [wrong] Elder Maren> I did not say a thing about candles this winter.
- Pip: //stop (game over)

**Counts: ok 21, slip 20, wrong 13, total 54 replies. Score 4.0.**
