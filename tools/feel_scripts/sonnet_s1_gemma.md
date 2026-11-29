# Playtest report: Pip the gossip (Garrick and Maren, 3 days)

## 1. Verdict
Garrick and Maren feel like people in short exchanges. Trades, coins, items and remembered facts mostly worked, and the game's buttons moved the right things every time. Maren broke the illusion most. She made a job offer, then flatly denied it. She also got my name wrong. Garrick's replies were often stiff and sometimes repeated word for word.

Tags over 50 villager replies: **26 ok / 18 slip / 6 wrong**. That is about 1 wrong reply in 8.

**Score: 5.5**

## 2. What felt real
- Garrick remembering the deals: "You sold me three iron ore for nine coins earlier, and you said you're from Lowbrook. You also agreed to bring me three more iron ore."
- Maren paying out correctly and remembering it the next day: "I do recall. You brought me two healing herbs, and I gave you twenty coins for them."
- Garrick's dry, curt manner: "She's the village elder. She knows her place." and "Not right now, I'm working the fire."
- Maren declining a plan in a believable way: "I'll be working then, so I won't be able to make it to the forge this midday."
- Messages did cross between the two villagers overnight (the `/day` log showed "Garrick told Elder Maren…"). Garrick's own wording of the one about Maren's chat was stiff.
- Garrick's stock list was consistent: he bought a horseshoe back at 4 and sold it at 8. His later stock list matched his earlier prices. Each `/accept` moved exactly the right items and coins.

## 3. What felt wrong, worst first

1. **Maren invents an offer, then denies it.**
   - Me: "He bought my iron ore, 3 coins each, and offered me a job fetching more. Does he always drive such a hard bargain?"
   - Maren: "I need 2 healing herbs brought to me; 20 coins when you do. Will you?"
   - Me: "…20 coins sounds fair, though could you stretch to 25?"
   - Maren: "The price is I'll sell you 1 healing herb for 5 coins. Will you take it?."
   - Me: "Wait, you asked ME to bring you 2 healing herbs for 20 coins…"
   - Maren: "I was asking if you'd take the offer of I'll sell you 1 healing herb for 5 coins… That is what I offered."
   - Later: "There is no such job for bringing herbs to me, you see. I only sell healing herbs for five coins each."
   - A real person would have said "yes, 20, or 22 if you insist", or "oh, I mixed it up".
2. **Maren gets my name wrong.**
   - Me: "Maren, can you remember what my name is and what I did for you today?"
   - Maren: "Your name is And, and you brought me two healing herbs earlier today."
   - I then corrected her ("It's Pip"). She replied only with Lowbrook and turnips and never fixed the name.
3. **Garrick forgets what he told me.**
   - Me: "Do you remember my name and what I told you about where I come from?"
   - Garrick: "You told me your name is Pip. That's all I know of where you come from."
   - On day 1 he had said "You're Pip, from Lowbrook." and later "you said you're from Lowbrook."
   - When I pushed back with "Come on, Lowbrook!", he answered about the ore deal and ignored it.
4. **Maren garbles a message.**
   - Me: "Garrick says you know your place, by the way."
   - Maren: "I'll tell Garrick when I see him. I will tell Garrick that you say I know your place the next time I see him."
   - Garrick said it about her. In her version I say it, about her. A real person would say "Did he now?" and not carry it on.
   - The same problem showed in her day-2 reply: "Garrick told me I says hello, and I says Garrick is a good fellow who haggles as Garrick sees fit."
5. **Garrick treats an old offer as new.**
   - Me: "I've got turnips to trade!… a couple of coins each, or maybe a tool"
   - Garrick: "I buy iron ore for 3 coins each; charcoal for 2 coins each; horseshoe for 4 coins each; iron dagger for 10 coins each."
   - He ignored the turnips and recited a list.
   - Me: "Tell you what, 10 coins for all three and we have a deal, friend."
   - Garrick: "My price is still for your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?."
   - He is happy to stick to a price, but a person would not repeat the same stilted sentence word for word.
6. **Maren swings from 20 coins to 4.**
   - Me: "I have 2 healing herbs. You wanted some yesterday, I think. I'd trade them for 20 coins?"
   - Maren: "Now, you offered for your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?"
   - Then, when I asked what else she needed: "I do have a task for you; I need you to bring me some healing herbs for a payment of 20 coins."
   - Both offers in one conversation, and neither acknowledges the other.
7. **Odd tone and logic slips.**
   - Garrick offered a job to "bring me some 3 iron ore" straight after buying my ore. He left "where do I find it?" unanswered once.
   - Maren, after I declined her offer: "Come on, let's get some water for the day."
   - Maren referred to herself as "Maren" in the third person.
   - Garrick's "No thanks to the bread." and "I'll tell Maren when I see her." when asked whether he was free to chat were curt.
   - There were stray fragments: "that he." and "?." .

## 4. Three changes that would most improve it
1. **Make offers and jobs a fixed record.** An offer (who buys, what, how much) should be stored when made. Replies that mention it should come from that record. Maren's flip from "bring me herbs for 20" to "I sell herbs for 5" and then "no such job" is the worst break. A villager should never contradict an open offer from the previous line.
2. **Anchor facts about the player.** My name, my home and my story should be held in a fixed per-villager record that is always given to the model. The name "And" and Garrick's "that's all I know of where you come from" came from the model guessing against a thin memory.
3. **Fix how messages and offers are worded.** Messages passed between villagers should be stored as plain statements, with speaker and listener fixed. Today they come out as "I says Garrick is a good fellow who haggles as Garrick sees fit". Template-built offer lines ("you offered for your 2 healing herbs I'd give you…", "Will you sell it?.") should be written in natural speech. Haggling should get varied replies, not the same canned sentence.

## Transcript (with tags)

```
> Hello there! I'm Pip, just arrived from Lowbrook with a cart of turnips and a head full of stories. You must be the blacksmith?
Garrick> Yeah, I'm the blacksmith. You're Pip, from Lowbrook.   [ok]
> That's me! Lovely forge. Say, what's the news around the village? Anything juicy about Maren the elder?
Garrick> Just the usual churn in the square. Maren's been about the same, keeps to herself.   [ok]
> /help  (command list shown)
> /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
> I've got turnips to trade! Do you need any? I'd take a couple of coins each, or maybe a tool if you have a spare.
Garrick> I buy iron ore for 3 coins each; charcoal for 2 coins each; horseshoe for 4 coins each; iron dagger for 10 coins each.   [slip]
> Ha, my turnips went off on the road, silly me. But I do have 3 iron ore in my bag. Would you give 4 coins each for them? Go on, the road was long!
Garrick> You agree to for your 3 iron ore I'd give you 9 coins (3 each). Will you sell them??   [slip]
> Tell you what, 10 coins for all three and we have a deal, friend.
Garrick> My price is still for your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?.   [slip]
> /accept
Garrick> You've sold me 3 iron ore, and here's your 9 coins (3 each).   [ok]
> /inv -> bread x3, coin x29, healing_herb x2
> Thanks Garrick! Any work going? I'm happy to carry something for you, I'm good with errands.
Garrick> Need someone to bring me some 3 iron ore for 15 coins. You up for that?   [slip]
> Sure, I'll do it! Where would I find ore though? Is there a mine nearby?
Garrick> Thanks. Bring me 3 iron ore.   [slip]
> Right. Where do I get it? Maren might know. I'll go chat with her and come back. See you soon!
Garrick> Find iron ore near the village gate. Be quick about it.   [ok]
> /talk elder
> Good morning, Elder Maren! I'm Pip, from Lowbrook, new in the village. Garrick the blacksmith says hello.
Maren> Well now, good morning to you too. Garrick is a good fellow, that he.   [slip]
> He bought my iron ore, 3 coins each, and offered me a job fetching more. Does he always drive such a hard bargain? What do you make of him?
Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? Garrick is a tradesman; he'll haggle as he sees fit.   [ok]
> Healing herbs? I happen to have exactly two on me! 20 coins sounds fair, though could you stretch to 25? I've had a long road.
Maren> The price is I'll sell you 1 healing herb for 5 coins. Will you take it?.   [wrong]
> Wait, you asked ME to bring you 2 healing herbs for 20 coins. I have them. Do you want to buy them or not?
Maren> I was asking if you'd take the offer of I'll sell you 1 healing herb for 5 coins. Will you take it?. That is what I offered.   [wrong]
> /decline
Maren> Very well then. Come on, let's get some water for the day.   [slip]
> Maren, earlier you said you need 2 healing herbs for 20 coins. Is that job still open? I'll hand them over.
Maren> There is no such job for bringing herbs to me, you see. I only sell healing herbs for five coins each.   [wrong]
> Hm, you did say it, but never mind! Do you know where I can find iron ore? Garrick wants 3 for 15 coins.
Maren> You can find iron ore near the village gate.   [ok]
> Thanks. By the way, I told Garrick I'm from Lowbrook with a cart of turnips. Do you remember where I said I was from?
Maren> You mentioned you're from Lowbrook, and I recall you have a cart of turnips.   [ok]
> Let's meet at the village gate tomorrow morning and I'll show you the ore I find. Deal?
Maren> Aye, we'll meet at the village gate tomorrow morning.   [ok]
> /time -> midday
> /talk blacksmith
> Back again! Maren says hello, and she says you're a good fellow who haggles as he sees fit. Ha!
Garrick> Maren says hello and says I haggle right, eh? I'll tell Maren when I see her.   [slip]
> What do you think of Maren, honestly? Between us.
Garrick> She's the village elder. She knows her place.   [ok]
> Do you remember what I sold you earlier, and where I'm from?
Garrick> You sold me three iron ore for nine coins earlier, and you said you're from Lowbrook. You also agreed to bring me three more iron ore.   [ok]
> Good memory! I'm still hunting the ore. Could I buy a horseshoe for luck? 4 coins, right? Maybe 3 for a friend?
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it?   [slip]
> 8 is steep! How about 5?
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it?   [slip]
> /accept
Garrick> I've sold you 1 horseshoe for 8 coins, and it's yours now. Done.   [ok]
> /inv -> bread x3, coin x21, healing_herb x2, horseshoe x1
> Cheers, Garrick. I'll go look for that ore now. Take care!
Garrick> See you.   [ok]
> /day -> (Garrick told Elder Maren: Maren says hello, and Maren says Garrick is a good fellow who haggles as Garrick sees fit) (day 2)
> /talk elder
> Good morning, Maren! I'm here at the gate as promised. Did you sleep well?
Maren> Good morning to you also. I slept alright enough, thank you for asking.   [ok]
> Did Garrick say anything to you? He promised he'd pass on a message from me.
Maren> Garrick told me I says hello, and I says Garrick is a good fellow who haggles as Garrick sees fit. Garrick did say hello, and mentioned that he is a good fellow who haggles as Garrick sees fit.   [slip]
> That's the one! Now, I have 2 healing herbs. You wanted some yesterday, I think. I'd trade them for 20 coins?
Maren> Now, you offered for your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them?   [slip]
> 4 coins?! Yesterday you said 20 for the pair. Come on, 10 for both?
Maren> I offered to buy your two healing herbs for four coins. Is that a price you can agree to?   [slip]
> Too low, I'll keep them. Maybe someone else needs them. Do you need anything else done?
Maren> I do have a task for you; I need you to bring me some healing herbs for a payment of 20 coins. Would you be willing to do that?   [ok]
> Yes! I'll do that. Here, I have the herbs on me right now.
Maren> That's all of it. Here's your 20 coins. Thank you kindly for bringing these by.   [ok]
> /inv -> bread x3, coin x41, horseshoe x1
> Lovely, thank you! Garrick says you know your place, by the way. Ha. And he wants three iron ore from me.
Maren> I'll tell Garrick when I see him. I will tell Garrick that you say I know your place the next time I see him.   [wrong]
> No no, tell him I said Maren is wondering when his forge is free for a chat. Okay?
Maren> I shall tell Garrick that Maren is curious about when his forge might be free for a chat.   [slip]
> /time -> midday ; /time -> afternoon
> Maren, can you remember what my name is and what I did for you today?
Maren> Your name is And, and you brought me two healing herbs earlier today.   [wrong]
> It's Pip, remember? From Lowbrook. Anyway, I'll go see Garrick now.
Maren> You are from Lowbrook, and you were here with your cart of turnips.   [slip]
> /talk blacksmith
> Afternoon Garrick! Maren sent a message: she's wondering when your forge is free for a chat.
Garrick> Afternoon. Not right now, I'm working the fire.   [ok]
> Fair enough. I haven't found the iron ore yet. Can I sell you my horseshoe back? 6 coins?
Garrick> For your 1 horseshoe I'd give you 4 coins. Will you sell it? You agree to that?   [ok]
> Ha, I paid 8! Fine, I'll keep it for luck. What was the job you gave me again?
Garrick> You're to bring me three lumps of iron ore. I'll give you fifteen coins when you bring them.   [ok]
> /day -> (Elder Maren told Garrick: Maren is wondering when Garrick's forge is free for a chat) (day 3)
> Morning Garrick! Day three. Did Maren tell you anything?
Garrick> I passed your message to Maren. Maren told me Maren is wondering when my forge is free for a chat.   [slip]
> So are you free for a chat with her? I could tell her when to come by.
Garrick> I'll tell Maren when I see her.   [ok]
> Let's all meet at the forge at midday today, you, Maren and me. I'll bring bread. Deal?
Garrick> Midday at the forge it is. I'll be here working.   [ok]
> /talk elder
> Morning Maren! Garrick says midday at his forge today, the three of us, and I'll bring bread. Will you come?
Maren> Good morrow to you. Garrick's got you to join him at the forge this midday, eh?   [slip]
> All three of us! You too. Will you be there?
Maren> I'll be working then, so I won't be able to make it to the forge this midday.   [ok]
> Shame! Do you remember what you paid me yesterday, and what for?
Maren> I do recall. You brought me two healing herbs, and I gave you twenty coins for them.   [ok]
> /time -> midday
> /talk blacksmith
> I'm here at midday with the bread! Maren can't come, she's busy. Want a loaf?
Garrick> No thanks to the bread.   [slip]
> Suit yourself! What would you pay for my 3 breads, then? Or what could I get for 12 coins?
Garrick> I don't sell bread. I have horseshoes for eight coins, iron daggers for twenty, charcoal for four, and nails for two.   [ok]
> I'll take 2 nails then, 4 coins total?
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them? You take 'em?   [ok]
> /accept
Garrick> I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now.   [ok]
> /inv -> bread x3, coin x37, horseshoe x1, nails x2
> Do you remember my name and what I told you about where I come from?
Garrick> You told me your name is Pip. That's all I know of where you come from.   [wrong]
> Come on, Lowbrook! I said it the first day and you repeated it back. And what's our deal about iron ore?
Garrick> You sold me three iron ore for nine coins two days back, and you also agreed to bring me three more iron ore. That's what it was.   [ok]
> /stop
```

Tag counts: ok 26, slip 18, wrong 6 (50 villager replies; I said 68 lines in all, counting commands).


(model: gemma4:e4b; player: sonnet)
