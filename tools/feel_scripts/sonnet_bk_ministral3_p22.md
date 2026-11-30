# Playtest report: village game, Pip the cooper's apprentice

I played Pip, apprentice to Master Odo the cooper of Harrowgate, over 4 in-game days and 62 lines, with both Garrick and Maren.

## 1. Verdict

The villagers talk in a believable voice and the shop mechanics were solid. Coins, bread, nails, charcoal and herb all came out right, and the day-to-day memory of purchases was good. Anything beyond buying and selling went wrong often. Messages and promises got garbled, prices and offers contradicted themselves, and questions were dodged by reciting a stock list.

Tags over 50 villager replies: **ok 21 / slip 19 / wrong 10**. That is one wrong reply in five.

**Score: 4.0** (the 1-in-5 band; the two flatly contradictory price/offer replies and the garbled message-carrying come on top of that).

## 2. What felt real

- Item and coin bookkeeping held up. /inv after the purchases matched: 20 coins, then 14 after nails and bread, then 5 after the herb and charcoal.
- Garrick remembered the previous day's deal once asked: "Yesterday, you bought one bundle of nails from me for two coins. Nothing left to do."
- Maren recalled my purchases: "two loaves of bread the other day for four coins, and yesterday one of those healing herbs for five."
- The villagers did relay the messages between themselves overnight, and Maren reported it accurately: "Garrick told me the same thing twice - Master Odo sends his regards and asks if I still have oak barrel staves to sell."
- Garrick remembered my detail about the four years: "You're bound to Odo four years more".
- Gruff, short speech suited a blacksmith: "Take 'em or leave 'em." "Nothin' to thank. Goodbye."
- Garrick caught that I couldn't afford the horseshoe, and he was right: "You've got five coins. That's three short."
- Maren held her ground about not selling staves, and it read like a person's no.

## 3. What felt wrong (worst first)

1. **Price and offer contradictions about the iron ore.**
   - Day 1, Garrick: "Bring me three iron ore, and I'll pay you fifteen coins."
   - Day 2, Garrick: "For your 3 iron ore I'd give you 9 coins (3 each)." I pointed out the change and he answered "And no, I didn't change nothing."
   - Same exchange: "No, three bits of ore ain't enough" and then "I'd need three bits and a full day's work."
   - A real person would own the change ("fifteen, was it? Prices dropped"), or say that I'd misheard.

2. **Hoops: yes, no, "straight coin", no.**
   - Day 1: "Ask the elder - she's the one to ask for hoops."
   - Day 2: "I make barrel hoops."
   - Day 3: "Hoops? Aye, can do."
   - Day 4, me: "What's your price for one iron hoop?" Garrick: "My price's a straight coin."
   - Then I tried to order one: "I don't sell hoops."
   - The agreed midday meeting on day 4 produced no price and a flat contradiction of the day before. A real smith would name a number or say it's too much work.

3. **Garrick's false history.**
   - Me, after buying the nails: "I'll come back tomorrow morning to hear what she says." Garrick: "You bought one bundle of nails yesterday... You didn't come back, so no new deal."
   - It was the same day, and he said I hadn't returned.
   - I corrected him; he only repeated "Bundle of nails is 2 coins each."

4. **Message-carrying garbled, with roles flipped.**
   - Me: "Tell Maren that Odo the cooper sends his regards, and ask if she still has barrel staves." Garrick: "You'll tell Maren the message."
   - Later he said "he'll have to pay me", which makes no sense.
   - Day 3: "Maren told me you will return to me and ask whether me will forge iron hoops for them... Aye, Maren passed along your last word to Master Odo." The pronouns are mangled, and Maren cannot reach Odo in Harrowgate.
   - Maren, day 2: "I'll ask him plain as it is - whether Master Odo will take his measure for hoops, as he spoke of." That is not what I asked.
   - Maren, day 3: "I'll let your master know you're still looking for those barrel staves too." She has no way to do that.
   - Both did deliver the messages in the end, so the underlying mechanic works.

5. **Maren invents a deal.**
   - Me: "Do you have oak staves for Master Odo, yes or no?"
   - Maren: "Pip's the one Master Odo apprenticed to, and they're the one looking for staves and hoops - plain as day. I've no staves myself, but if you find them - and can pay half now, half when the barrels're done - we'll talk."
   - I asked her to explain. She said "You pay me for the staves and hoops I'm to fetch, not for barrels... no half-paying the foreman."
   - A real elder would say "no staves, sorry" and be done. She also said "I won't [answer] until you speak for yourself", though I had spoken to her the day before.

6. **Questions answered with the stock list.**
   - Me, to Maren (staves and hoops): "I sell loaf of bread for 2 coins each; healing herb for 5 coins each."
   - Me, asking the price of a loaf and an herb together: "Loaf of bread is 2 coins each." Then "I'll sell you 1 loaf of bread for 2 coins. Will you take it?" The herb was ignored twice.
   - Me, to Garrick (a day-4 meeting): "I sell horseshoe for 8 coins each; iron dagger for 20..."
   - Me, to Garrick (the hoop price again): "Horseshoe is 8 coins each. You told me: you're bound to Master Odo for four more years."
   - Garrick never said whether he agreed to the meeting time. He only confirmed it a day later, when I asked "Remember?"

7. **Odd lines.**
   - Maren, when I asked about an inn: "No need to play a part, child."
   - Maren, on day 3, a made-up claim: "Garrick's still got that new anvil... says it's not up to his usual craftsmanship."
   - Maren, on day 1: "Master Odo's name's not familiar to me".
   - Garrick offering to take me as an apprentice was fine and in character.
   - Maren, day 1: "Ah, Pip - well, I remember you've got a master who's a cooper, then." The "remember" is wrong, because I had just told her.

## 4. Three changes that would most improve it

1. **Pin down quoted prices, offers and capabilities in code.** The ore price changed from 15 to 9 and then to "3 each", and hoops went from "ask the elder" to "can do" to "I don't sell hoops". Facts like these should be stored and fed back to the model, and the model should not be able to contradict them or deny what it said. If a price list exists, the villager should apply it.
2. **Fix message relay and promises.** Put "who asked whom what" into the relay as a clean structured line, and keep the speaker, listener and third party straight. Villagers should not promise to reach people who are out of reach (Odo in Harrowgate), and should not rewrite the asker's question.
3. **Stop answering off-topic questions with a shop list.** When a question isn't about stock, the villager should answer it, or say "I don't know". The model should also check that the day matches before saying "yesterday" or "you didn't come back".

## Transcript (with tags)

Day 1, Garrick
- Me: Good morning! I'm Pip, apprentice to Master Odo the cooper over in Harrowgate. He sent me with a few errands.
- Garrick: Morning. Name's Garrick. [ok]
- Me: First thing: Master Odo needs iron hoops for barrels. Do you sell those? How much for a dozen?
- Garrick: Hoops? Ask the elder - she's the one to ask for hoops. [slip]
- Me: Really? I thought a smith would make them. Well, what do you sell then? Nails maybe?
- Garrick: Bring me three iron ore, and I'll pay you fifteen coins. Sound fair? Nails'll rust or split. [slip]
- Me: /inv  ->  iron_ore x3, bread x3, coin x20, healing_herb x2
- Me: Ha, I happen to have three iron ore on me actually. But they're Master Odo's, not mine to sell. What would you charge for a dozen nails?
- Garrick: Six bundles of nails is twelve coins, two each. Take 'em or leave 'em. [ok]
- Me: Just one bundle for now please. Master Odo only wanted a small batch to try.
- Garrick: Bundle of nails is 2 coins each. [ok]
- Me: /help
- Me: Yes, one bundle, here you go. Two coins.
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. [ok]
- Me: Thanks. Master Odo also wants me to pass a greeting to the elder and ask her a question through you... Tell Maren that Odo the cooper sends his regards, and ask if she still has barrel staves of oak to sell.
- Garrick: You'll tell Maren the message. And what I know is - you're Odo's apprentice, sent on errands. [wrong]
- Me: No no, I'm asking YOU to tell Maren, when you see her. Will you?
- Garrick: Tell her for Odo. And if you ever want to learn smithing, I might have room. [slip]
- Me: Kind of you, but I'm bound to Master Odo for four more years. So you'll pass it on to Maren? Regards from Odo, and are her oak staves still for sale?
- Garrick: I'll tell Maren what you want. You're bound to Odo four years more - he'll have to pay me. Tell her Odo's regards, but the staves? [slip]
- Me: Yes, the oak staves. Whether she still has any to sell, and the price. Thanks Garrick. I'll come back tomorrow morning to hear what she says.
- Garrick: You bought one bundle of nails yesterday, paid me right there - 2 coins. You didn't come back, so no new deal. [wrong]
- Me: Er, that was just now, today. Anyway, I'll be back tomorrow morning for Maren's answer. Is that all right?
- Garrick: Bundle of nails is 2 coins each. [slip]
- Me: /talk elder

Day 1, Maren
- Me: Good day, Elder Maren. I'm Pip, apprentice to Master Odo the cooper of Harrowgate. He sends his regards.
- Maren: Ah, Pip - well, I remember you've got a master who's a cooper, then. And Harrowgate's a goodly town, though I've never been there myself. [ok]
- Me: He wants to know if you have oak barrel staves to sell, and at what price. Also, do you know who sells iron hoops? Garrick sent me to you for those.
- Maren: I sell loaf of bread for 2 coins each; healing herb for 5 coins each. [slip]
- Me: Ah, no staves then? Fine. I'll take two loaves of bread, one for my journey home.
- Maren: Aye, that's plain - two loaves'll be 4 coins. That'll do for your journey, then. [ok]
- Me: /give
- Maren: I've sold you 2 loaves of bread for 4 coins (2 each), and it's yours now. Right enough. [ok]
- Me: /inv -> iron_ore x3, bread x5, coin x14, healing_herb x2, nails x1
- Me: Garrick says he'll pass you a message from me too, but I'll tell you myself: the oak staves question, and Master Odo's greetings. Did you hear anything of it from him yet?
- Maren: Master Odo's name's not familiar to me, but if you're his apprentice, then you'd know his work. Oak staves are a cooper's matter, not mine. [ok]
- Me: Fair enough. Tell me, is there an inn or a place to sleep in the village tonight? And I'll be back tomorrow morning to talk with you again.
- Maren: No need to play a part, child. There's the tavern - ask for a bed there, if you must. [slip]
- Me: /day -> (Garrick told Elder Maren: Master Odo the cooper sends his regards and asks if she still has oak barrel staves to sell) x2; next day: day 2

Day 2, Maren
- Me: Good morning, Elder. Did Garrick tell you anything yesterday evening?
- Maren: Good morning, child. Garrick told me the same thing twice - Master Odo sends his regards and asks if I still have oak barrel staves to sell. [ok]
- Me: Ha, so he did. And your answer about the staves?
- Maren: Not yet, and I won't until you speak for yourself, child. Oak wood's a good deal of work - best not to be hasty. [slip]
- Me: I'm speaking for myself now. So: do you have oak staves for Master Odo, yes or no? And roughly what price?
- Maren: Pip's the one Master Odo apprenticed to, and they're the one looking for staves and hoops - plain as day. I've no staves myself, but if you find them - and can pay half now, half when the barrels're done - we'll talk. No price to guess, child. [wrong]
- Me: I'm confused, Maren. Why would I pay you for barrels? Master Odo makes barrels. I only wanted to know if you sell staves, and you say you don't. Is that right?
- Maren: Master Odo takes the whole order, I take parts of it - half now, half when done. You pay me for the staves and hoops I'm to fetch, not for barrels. You're right - no staves to sell, and no half-paying the foreman. [wrong]
- Me: Alright, never mind. I'd like another loaf of bread, and one healing herb. How much together?
- Maren: Loaf of bread is 2 coins each. [slip]
- Me: And the herb? Earlier you said five coins. So seven for both?
- Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? [slip]
- Me: Changed my mind, I have plenty of bread. Just the one healing herb then.
- Maren: Healing herb is 5 coins each. [ok]
- Me: /give
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. A fair day to you, child. [ok]
- Me: Maren, one more thing for Master Odo: ask Garrick, when I go back to him, whether he'll forge iron hoops for us. You've heard what he said about hoops?
- Maren: I'll give Garrick your message the next time I pass the forge. [ok]
- Me: Thank you. I'll go see him now.
- Maren: I'll pass on your words to Garrick, child. And I'll ask him plain as it is - whether Master Odo will take his measure for hoops, as he spoke of. [wrong]
- Me: /talk blacksmith

Day 2, Garrick
- Me: Morning again, Garrick. Maren says she has no oak staves. Did she say anything to you about hoops?
- Garrick: I passed your message to Maren. Maren hasn't told me anything about you. Marenshake her head and huffed - no oaks left to spare. [slip]
- Me: Right. Do you remember what I bought from you yesterday?
- Garrick: Yesterday, you bought one bundle of nails from me for two coins. Nothing left to do. [ok]
- Me: Good memory. Now, Master Odo might want iron hoops made. Could you forge a ring of iron about this wide, for a small cask? What would it cost?
- Garrick: You want hoops? I make barrel hoops - no plain rings. That'd take more time than a nail bundle. I'd need a half-day's work and Maren's scrap iron. [slip]
- Me: I have three iron ore here from Master Odo. Would that be enough for one hoop? And what do you charge for the work?
- Garrick: No, three bits of ore ain't enough. That'd just be scrap for a hoop. [ok]
- Me: Hm. Then what would you charge me for one hoop, using your own iron?
- Garrick: I don't sell iron ore, but I pay 3 coins each for it. For the hoop, I'd need three bits and a full day's work. [wrong]
- Me: Earlier you said three ore isn't enough, now you say three bits will do. Which is it? And yesterday you offered fifteen coins for my three ore, now it's three coins each?
- Garrick: For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? And no, I didn't change nothing. Elder Maren's the one with the sharp tongue - she'd call both of us liars if she heard. Maren would call both of us fools if we messed up that clear. [wrong]
- Me: No, I won't sell the ore, it's Odo's. But yesterday it was fifteen, I'm sure of it. Never mind. Can you make one hoop if I bring the right iron? Say in two days?
- Garrick: 1. I forge what I'm asked to, if the iron's right. Maren'd call me daft to promise work I ain't sure of. [slip]
- Me: Fair. Let's settle this: I come back on day 4 at midday, and you'll tell me then what a hoop costs. Agreed?
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. I ain't sellin' neither iron nor promises. [slip]
- Me: I'll buy a bit of charcoal then, one piece. And I'll be back on day 4 at midday regardless.
- Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? That's all. [ok]
- Me: /accept
- Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Right then. [ok]
- Me: /day -> (Maren told Garrick: Pip will return to Garrick and ask whether Garrick will forge iron hoops for them...) x2; next day: day 3

Day 3, Garrick
- Me: Morning, Garrick. Did Maren tell you anything last night? And do you remember when I said I'd come back?
- Garrick: I passed your message to Maren. Maren told me you will return to me and ask whether me will forge iron hoops for them, referencing what me said about hoops; and to ask Master Odo whether me will forge iron hoops for them, referencing my earlier comment about hoops. Aye, Maren passed along your last word to Master Odo. [wrong]
- Me: Maren can't have passed anything to Odo, he's in Harrowgate. Never mind. Yes, I'm asking: will you forge an iron hoop, and what price?
- Garrick: Hoops? Aye, can do. [ok]
- Me: And the price, Garrick? Coins, I mean.
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; bundle of nails for 2 coins each. [slip]
- Me: I understand, hoops aren't on your list. Just name a price you'd want for one hoop, I'll tell Master Odo.
- Garrick: Horseshoe is 8 coins each. You told me: you're bound to Master Odo for four more years. [slip]
- Me: Right, I did say that. OK, one horseshoe for Master Odo's mare then. I'll take it.
- Garrick: You've got five coins. That's three short. [ok]
- Me: /inv -> iron_ore x3, bread x5, coin x5, healing_herb x3, nails x1, charcoal x1
- Me: Oh, you're right, I've spent too much. Never mind the horseshoe. I'll come back at midday tomorrow, day 4, like I said. Remember?
- Garrick: Aye. Midday tomorrow. [ok]
- Me: /talk elder

Day 3, Maren
- Me: Hello again, Maren. Do you remember what I bought from you, and what I told you about my master?
- Maren: Well now, it's good to see you again, is it? Aye, I remember clear as day - two loaves of bread the other day for four coins, and yesterday one of those healing herbs for five. [ok]
- Me: Good memory. Garrick says he can forge hoops but won't name a price. Can you tell him I'll be back at midday tomorrow, and ask him to have a price ready?
- Maren: Garrick's message is taken care of, then - tell him you'll be back at midday, and to have that price ready. And I'll let your master know you're still looking for those barrel staves too, if he asks again. [wrong]
- Me: You can't tell Master Odo, he's days away in Harrowgate. Just tell Garrick, please. Do you have any news of the village I can bring back to my master?
- Maren: Right, I'll tell Garrick you'll be back at midday with your money in hand - best to keep it simple between us. You're from Harrowgate, working for Master Odo, and he's off there now. Well, Garrick's still got that new anvil - he's been testing it out, but says it's not up to his usual craftsmanship just yet. Master Odo's no fool - he'll want to know Garrick's still got the best edge in these parts, but says his anvil's not yet ready for his usual fine work. [slip]
- Me: /day -> (Maren told Garrick: Pip will be back at midday tomorrow and to have a price ready for the hoops); next day: day 4
- Me: /talk blacksmith

Day 4, Garrick
- Me: /time -> it is now midday
- Me: Midday, Garrick, as promised. What's your price for one iron hoop?
- Garrick: Right, Pip. My price's a straight coin. [slip]
- Me: One coin per hoop? Good. Then I'd like to order one hoop, I'll pay one coin now.
- Garrick: Aye, I know you want one for Master Odo - something fit for barrels, not horses. I don't sell hoops. [wrong]
- Me: Yesterday you said you could forge hoops, and today you've no price and don't sell them. Which is it? I'll just tell Master Odo you can't.
- Garrick: You're bound to Odo for four more years - that's what you said. I told you I could bend iron for barrels, but not just any hoop. [slip]
- Me: Fine. I'll tell Master Odo that Garrick can bend iron for barrels but names no price. Thanks for the nails and charcoal. Goodbye, Garrick.
- Garrick: Nothin' to thank. Goodbye. [ok]

Final tag count over 50 villager replies: ok 21 / slip 19 / wrong 10.
