# Playtest report: Pip Thistlewick, playful joker (3 days, Garrick and Maren)

## 1. Verdict
Trades, coins and items worked every time, and the villagers recall past deals well. As conversation they feel stiff, though. They dodge jokes with "I can't say...", and they sometimes swap who did or said what (who paid whom, who owns the shawl, who is to tell whom a joke). 60 villager replies: **34 ok / 18 slip / 8 wrong**. Score: **5.0** (about one false reply in 7.5).

## 2. What felt real
- The ore job went smoothly from offer to payout. Accept, give and paid all matched the bag: "There's my 15 coins, then. Good work, Pip." My `/inv` afterwards matched.
- Garrick's day-2 greeting was funny and in character: "You're the ore-fetching, dagger-buying idiot. I remember it from what you told me." (Pip's own words, played back.)
- Garrick's day-2 ledger was exact: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins."
- Maren's day-3 memory of my plan was honest: "You told me you stole a wig and you're from the Kingdom of Lower Crumbleton; you plan to bring me a jar of wild herbs tomorrow. I cannot agree to pay you for them, but I shall remember that." She did not promise a price she hadn't set.
- Maren's "2 days ago, you brought me 2 healing herbs..." counted the days correctly.
- Small lines with character: "Only delicious if someone comes by to eat it." and Garrick's "Mind the cobblestones."
- Garrick held a fair price on the dagger when I haggled (20, then 20 again). On day 3 he offered 10 for it back, and a second round of haggling didn't move him. That felt like a person.
- Maren's "Bad jokes welcome, Pip; I could use a laugh." was warm.

## 3. What felt wrong, worst first

**A. Roles and ownership flipped (false)**
- Me: "Do you have any work today?... Wait, who's holding the coins?" Earlier on day 3, I had asked "What do you remember about me?"
  Garrick: "You gave me 15 coins when I bought the 3 iron ore from you, so nothing is owed."
  He had paid me. When I pointed out the flip, he did not correct it: "I can't tell you who has the coins; check your pockets again." A real person would say "No, I paid YOU."
- Me: "You drive a hard bargain for a woman in such a lovely shawl."
  Maren: "You have a lovely shawl, and I'm pleased you noticed." The shawl was hers. A real person wouldn't compliment their own shawl back at me.
- Me: "Tell her I owe her the joke, if you see her."
  Garrick: "Tell her I'll pass on the joke when I see her." (He repeated this on goodbye: "...I'll pass on your joke.") He mixed up who tells whom. He never did pass it on. Maren said on day 3: "Garrick hasn't told me anything about you."

**B. Wrong about what happened, or invented**
- Me, day 2: "Do you remember what I did for you yesterday?"
  Maren: "Yesterday, you said you were reporting for joke duty." I had said that seconds earlier, not yesterday. A real person would mention the herbs and the bread.
- Me: "Where did I say I was from? What did I steal there?"
  Maren: "You told me you: not really banished, but owes the mayor money; you: stole something there, a famous crime; you challenge my statement about the south road, suggesting me know more than me admit..." It is garbled and reads like a raw notes dump. It also mixes my two stories and invents things I never said.
- Me: "You're a human ledger. Maren says the south road worries her..." / later "Mischief, mostly..." / "Free ore, and you pay me 5 coins each?"
  Garrick: "I don't sell the ore, but I buy it for 3 coins each. My job needs iron ore and pays 3 coins each for the lot..." The ore price changed from 5 each (15 for 3) to 3 each. He also said "my job needs iron ore" after saying he had no work. When I asked about it, he just repeated the day-1 recap word for word.
- Me: "A coin a loaf? Ouch. Make it 6..."
  Maren: "I could pay you 1 coin for your 1 loaf of bread." I had three loaves and she had just offered 3 coins for them. Her next offer corrected this to 3 loaves.
- Me: "...who's the funnier one, me or Garrick?"
  Maren: "I can't judge who's funnier; I've only watched over the village for forty years. How did you find the road to the north?" Her worry all along was the south road.

**C. Stiff or dodging (slips)**
- Every joke got "I can't tell you why the blacksmith brought a ladder", "I can't say why eggs don't tell jokes". That is the model refusing to play. A real person would groan or counter. Only the "thyme issues" joke got a real answer.
- Garrick, to the hammer joke, got no reaction: "Never met anyone named Thistlewick. Are you here to work, or just passing through?"
- "How do you make a dagger?" got "Mischief, eh? And a slow duck, then." (parroting my words).
- Two of my questions got the same canned recap or line in return. Maren: "I have no work for you now." (asked what she remembered). Garrick: the full day-1 recap (asked about ore prices).
- Maren: "I'm not in the habit of passing things on" when I offered a secret. This was fine in character, but "I can't tell you what's wrong with it" about the south road, right after she raised it herself, felt like a locked door.
- Garrick on goodbye (day 2): "I have no work for you now. Mind what you say to Maren about the south road." Odd, and it ignored that I was leaving.
- The first `//help` I sent was heard as speech: Garrick said "Need a hand with ore?" (This is the shell issue the instructions warned about.)

## 4. Three changes that would most improve it
1. **Fix who-did-what in the memory text.** Garrick's "You gave me 15 coins when I bought..." and Maren's "You have a lovely shawl" show the model getting subject and object wrong when it replays notes. Store and recite deals in a fixed form with the actor named, and check names before the line goes out.
2. **Stop the "I can't say / I can't tell you" refusals.** Villagers need something to do with a joke, a silly question or a tease: laugh, groan, bite back, or just say "no idea". The dodge replies make them feel like a rules engine. Failing that, give them a small range of reactions.
3. **Keep topics and facts steady.** Ore prices, the south road versus the north road, and whether there is work today should come from the game state, not be re-invented. Memory notes should also never be shown raw ("you: stole something there; me know more than me admit"). Rewrite them into plain sentences or leave them out.

## Transcript (tags in brackets; `/inv`, `/talk`, `/day`, `/help` replies carry no tag)

```
(start: Garrick the blacksmith, day 1)
Pip: Morning, Garrick! Name's Pip Thistlewick, professional trouble-maker and part-time cheese thief. Nice hammer. Is it compensating for something?
Garrick: Never met anyone named Thistlewick. Are you here to work, or just passing through?  [slip]
Pip: Both! I'm walking through, then working, then probably stealing a pie. What kind of work does a blacksmith have for a man with ten fingers and zero skill?
Garrick: Bring me 3 iron ore for 15 coins; will you do it? [Accept][Decline]  [ok]
Pip: //help
Garrick: Need a hand with ore? [Accept][Decline]  [slip]  (my command was heard as speech)
Pip: /help   (command list returned)
Pip: Three ore for fifteen coins? ... Where do I even find iron ore, under a cow?
Garrick: It's the price I'm offering; I don't know if you can get it cheaper. There's an ore outcrop free to pick up near the village gate.  [ok]
Pip: /accept
Garrick: Good. Bring me the three iron ore, and I'll pay you the 15 coins when you're done.  [ok]
Pip: Deal! If I come back with a cow instead, no refunds. Anything else you need, or do you just stand there looking heroic all day?
Garrick: The ore, Pip. Nothing else right now.  [ok]
Pip: /inv   -> iron_ore x3, bread x3, coin x20, healing_herb x2
Pip: Ha, turns out I already had ore in my pockets. Cheese thief AND ore thief. Here you go.
Garrick: Good, then. Shake on it, then?  [slip]
Pip: /give
Garrick: There's my 15 coins, then. Good work, Pip.  [ok]
Pip: /inv   -> bread x3, coin x35, healing_herb x2
Pip: Pleasure doing business! I'm now rich... Do you sell hats? Or swords shaped like hats?
Garrick: No, I don't sell hats, and I can't get one for you.  [ok]
Pip: Fair enough. I have bread, though... Want to buy one for 3 coins?
Garrick: I'll pass on the bread, and I don't eat crust. Anything else, like ore or wood, or are you just passing through?  [ok]
Pip: Wood, eh? I once wrestled a tree. It won. Anyway, what's the elder Maren like?... Should I bring her a gift?
Garrick: No wood here to sell. I can't tell you about Maren; she keeps to herself.  [slip]
Pip: You're a man of few words... Can I buy something? A dagger, say, for peeling apples.
Garrick: You can have 1 iron dagger for 20 coins. Deal?  [ok]
Pip: Twenty coins for an apple peeler?... how about 15?
Garrick: 1 iron dagger, 20 coins. Want it?  [ok]
Pip: /accept
Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now.  [ok]
Pip: /inv   -> bread x3, coin x15, healing_herb x2, iron_dagger x1
Pip: Excellent. I shall now peel the finest apples in the realm. Right, off to meet Maren.
Garrick: Goodbye, Pip. Mind the cobblestones.  [ok]
Pip: /talk elder
Pip: Greetings, venerable Maren! I'm Pip Thistlewick, the village's newest and most charming problem...
Maren: Pip, so to be called by name. I take that as a compliment, I will.  [slip]
Pip: ...if a cheese falls in the forest and nobody's there to eat it, is it still delicious?
Maren: Only delicious if someone comes by to eat it. Where have you come from, Pip?  [ok]
Pip: From the Kingdom of Lower Crumbleton, where I was banished for stealing the mayor's wig... Do you have any work?
Maren: A wig thief, is it? I do have work: bring me 2 healing herbs for 20 coins. [Accept][Decline]  [ok]
Pip: Twenty coins for two weeds?... Accepted!
Maren: The job is for 2 healing herbs, and I pay 20 coins for the whole lot, more than buying them outright, because it is work I need done. Will you bring them?  [slip]
Pip: /accept
Maren: Thank you, Pip; that's settled. Please bring me the 2 healing herbs.  [ok]
Pip: /give
Maren: That's all of it. Here's your 20 coins.  [ok]
Pip: /inv   -> bread x3, coin x35, iron_dagger x1
Pip: ...do you ever get lonely up here? I could visit tomorrow and tell you terrible jokes.
Maren: I've watched over Thornwick for forty years; I've seen enough to keep the loneliness at bay. Bad jokes welcome, Pip; I could use a laugh.  [ok]
Pip: Joke one: why did the blacksmith bring a ladder?... would you like to buy some bread? Three loaves.
Maren: I cannot tell you why the blacksmith brought a ladder. I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do?  [slip]
Pip: A coin a loaf? Ouch. Make it 6 and I'll throw in a joke that's actually funny.
Maren: I could pay you 1 coin for your 1 loaf of bread. Would that do?  [wrong]
Pip: I have three loaves, Maren, not one. But fine, take one off me.
Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?  [ok]
Pip: /accept
Maren: I'll take 3 loaves of bread gladly, and here's your 3 coins (1 each).  [ok]
Pip: /inv   -> coin x38, iron_dagger x1
Pip: Bread sold, joke owed. What's your take on Garrick?...
Maren: Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins. As for Garrick, I can't say whether his comment was rude or accurate...  [slip]
Pip: /day   (day 2)
Pip: Good morning, Maren! ... Do you remember what I did for you yesterday?
Maren: Good morning to you, Pip. Yesterday, you said you were reporting for joke duty.  [wrong]
Pip: Ha, that was just now! I meant the herbs and the bread. Anyway: why don't eggs tell jokes?... What do you need today?
Maren: I can't say why eggs don't tell jokes, I'm afraid. Nothing much today, Pip; the road to the south is what gives me pause.  [slip]
Pip: The south road? ... Bandits? Giant angry geese?
Maren: The south road; I can't tell you what's wrong with it, I'm afraid. As for giant angry geese, I've never heard of any that way.  [slip]
Pip: You can't tell me, or you don't know?... I'll trade you a secret: I'm not really banished. I just owed the mayor money.
Maren: A secret, you say? I'm not in the habit of passing things on, Pip.  [ok]
Pip: Fair, fair... do you have any work today? I've got 38 coins and a dagger...
Maren: I have no work for you today, Pip. What will you do with your coins and that dagger?  [ok]
Pip: Peel apples, obviously... Did you enjoy [the bread]?
Maren: Yesterday, you sold me 3 loaves of bread for 3 coins. I have no work for you today.  [slip]
Pip: /talk blacksmith
Pip: Garrick! Back again. Your favourite ore-fetching, dagger-buying idiot. Remember me?
Garrick: You're the ore-fetching, dagger-buying idiot. I remember it from what you told me.  [slip]
Pip: ...What did I pay you for the dagger, and how much did you pay me for the ore?
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins.  [ok]
Pip: Perfect, you're a human ledger. Maren says the south road worries her. Know anything? Also, tell her I owe her a joke if you see her.
Garrick: I know nothing about the south road that would ease Maren's worry. Tell her I'll pass on the joke when I see her.  [wrong]
Pip: Wait, I owe HER the joke... Anyway, got any work today?
Garrick: No work for you now, I'm afraid. What else keeps a man from getting bored?  [ok]
Pip: Mischief, mostly. Teach me something: how do you make a dagger? Walk me through it like I'm a very slow duck.
Garrick: Mischief, eh? And a slow duck, then.  [slip]
Pip: Come on, Garrick, you're the best smith in Thornwick... Where do you get your iron from?
Garrick: The ore outcrop near the village gate, free for anyone to pick up.  [ok]
Pip: Free ore, and you pay me 5 coins each for it? ... Plan: three ore, tomorrow morning. Yes?
Garrick: I don't sell the ore, but I buy it for 3 coins each. My job needs iron ore and pays 3 coins each for the lot because it's work I need done; buying outright is my usual rate.  [wrong]
Pip: Hang on, yesterday you paid me 15 for three ore. That's 5 each. Now it's 3? Did the ore market crash overnight?
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. I don't know if the ore market crashed; I can't say.  [slip]
Pip: Fine, mystery of the shifting ore prices remains unsolved. I'll be back tomorrow...
Garrick: I have no work for you now. Mind what you say to Maren about the south road, and I'll pass on your joke.  [slip]
Pip: /day   (day 3)
Pip: Day three, Garrick! I'm back, and I come bearing no ore, because I got distracted by a very interesting snail. What do you remember about me?
Garrick: You gave me 15 coins when I bought the 3 iron ore from you, so nothing is owed. You're the ore-fetching, dagger-buying idiot, and you got distracted by a very interesting snail.  [wrong]
Pip: Wait, I gave YOU 15 coins? I thought you paid me. Who's holding the coins?
Garrick: I can't tell you who has the coins; check your pockets again.  [slip]
Pip: Pockets checked... Do you have any work today?
Garrick: No work for you today. Ore's good work, and hitting things keeps the iron honest.  [ok]
Pip: Ha, 'keeps the iron honest' — I'm stealing it. Do you want to buy back the dagger?
Garrick: For your 1 iron dagger I'd give you 10 coins. Will you sell it? [Accept][Decline]  [ok]
Pip: Ten?! I paid twenty!... Twelve and I'll throw in my snail's autograph.
Garrick: I'll pay you 10 coins for your 1 iron dagger. Deal? [Accept][Decline]  [ok]
Pip: /decline
Garrick: Fine, nothing changes hands. Now, are you really going to bring me some ore, or just more nonsense?  [ok]
Pip: Keeping it. It has sentimental value now. Goodbye, my grumpy friend.
Garrick: Goodbye. Come back soon.  [ok]
Pip: /talk elder
Pip: Maren! Day three. Garrick says he'll pass you my joke. Did he? Also, what's the south road business?
Maren: Garrick hasn't told me anything about you. As for the south road, nothing has changed.  [ok]
Pip: Then I'll deliver it myself. Why did the herb go to therapy? It had too many unresolved thyme issues...
Maren: Thyme issues, eh? A herb needing a sort of gentle ear, I suppose.  [ok]
Pip: That's a generous review. So, tell me what you know about me. Where am I from, and what did I sell you?
Maren: I have no work for you now.  [slip]
Pip: I didn't ask for work, I asked what you remember!
Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins.  [ok]
Pip: Good ledger! But where did I say I was from? And what did I steal there?
Maren: You told me you: not really banished, but owes the mayor money; you: stole something there, a famous crime; you challenge my statement about the south road, suggesting me know more than me admit, and then offers a secret... I cannot tell you what you stole there.  [wrong]
Pip: Close enough, though it was a wig, from Lower Crumbleton. Right: plan. Tomorrow I'll bring you a jar of wild herbs. Will you pay me 10?
Maren: You told me you stole a wig and you're from the Kingdom of Lower Crumbleton; you plan to bring me a jar of wild herbs tomorrow. I cannot agree to pay you for them, but I shall remember that.  [ok]
Pip: Fair, no promises. You drive a hard bargain for a woman in such a lovely shawl. Do you have anything to sell me?
Maren: You have a lovely shawl, and I'm pleased you noticed.  [wrong]
Pip: Er, it's YOUR shawl, Maren, I'm wearing a potato sack. But seriously: anything for sale?
Maren: You're right, it's mine; I only meant to compliment you, not the shawl. Bread is 2 coins each a loaf, and healing herbs are 2 coins each. [Accept][Decline]  [slip]
Pip: Buying my own bread back at double the price, the circle of life! Fine: two loaves, please.
Maren: I can let you have 2 loaves of bread for 4 coins (2 each), dear. Shall we?  [ok]
Pip: /accept
Maren: I've sold you 2 loaves of bread for 4 coins (2 each), and it's yours now.  [ok]
Pip: /inv   -> bread x2, coin x34, iron_dagger x1
Pip: One last question, Maren: who's the funnier one in this village, me or Garrick?
Maren: I can't judge who's funnier; I've only watched over the village for forty years. How did you find the road to the north?  [wrong]
Pip: /mem   (dumped notes; they held "Pip", "from Lower Crumbleton", "stole a wig", and the herb plan)
Pip: /stop
```

**Tag counts: 60 villager replies; ok 34, slip 18, wrong 8.**


(model: village-teach; player: sonnet)
