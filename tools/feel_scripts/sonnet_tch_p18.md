# Playtest report: village game, 4 in-game days, both villagers

Player: "Jo", a fast, casual typist fresh from the coast who takes any job that pays.

## 1. Verdict

Garrick and Maren mostly feel like people. Prices, items and coins stayed straight, and both remembered earlier days well. The weak spots are small: a few dodges, some stiff "job pays for the lot" boilerplate, and three clearly false replies. Maren denied remembering a job, then described it. She also named the wrong road. Later she said I had sold something I had declined.

Tags over 64 villager replies: **ok 48 / slip 13 / wrong 3**. That is roughly one false reply in 21.

**Score: 7.5**

## 2. What felt real

- Garrick's recap on day 2: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 2 bundles of nails from me for 4 coins. We're square on both." Every detail was right.
- Garrick on day 3, after I gave the charcoal back: "Aye, then we're even. No charge for that." Day 4: "you bought 1 charcoal from me for 4 coins, and you also gave me 1 charcoal as a gift; neither was owed". He tracked a gift as a gift.
- Garrick's stock was honest: "I've only 1 charcoal left, not 2; that's 4 coins for it." He had also said he was short of good charcoal, so it matched.
- Garrick refused to buy the nails back, and he was right about when I bought them. Maren said "You bought 1 healing herb from me for 5 coins yesterday, and that was settled then."
- Maren's "I've watched over Thornwick for forty years and it's a quiet place" gave her some character.
- Short lines like "Later, Jo." and "Fine by me; no harm done." sounded natural.
- All trades moved the right items and coins. I checked /inv after the ore job (20 to 35 coins), the nails, the herb, the dagger and the charcoal.

## 3. What felt wrong, worst first

1. **Maren denies remembering, then contradicts herself.** Day 2.
   - Me: "good. do you remember what i did for you yesterday"
   - Maren: "I don't remember what you did for me yesterday."
   - Me: "the herbs?? u paid me 20 coins"
   - Maren: "I can let you have 1 healing herb for 5 coins, dear. Shall we? Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
   - A real person would say "oh, the herbs, of course". Here she first said she remembered nothing, and then pushed a sale before confirming the facts.
2. **Maren says I sold something I had declined.** Day 4.
   - Me: "morning. remember me?"
   - Maren: "Of course, I remember you. You told me your name is Jo; you said it's alright, and you're from the coast, with the herbs; you sold something for 5 coins yesterday."
   - Yesterday I declined her 2-coin offer and sold nothing. She also invented "you said it's alright". A real person would say "you were haggling over a herb".
   - When I corrected her she recovered well and listed the real history.
3. **Maren gets my origin wrong.** Day 1, right after I said "from the coast":
   - Maren: "Here's your 20 coins. The road to the south treat you kindly?"
   - I told her coast. She only fixed it two lines later with "My mistake, I meant the coast." That line was tacked onto an unrelated bread offer.
4. **A /help typed as "//help" was heard as speech and answered as an agreement.**
   - Me: "//help"
   - Garrick: "Good. Bring me that ore, and I'll pay you."
   - I had agreed to nothing, and the buttons were still pending. This is partly the harness, but he should have been confused.
5. **Garrick dodges when I offer to fetch ore.**
   - Me: "short of ore? i can grab some from the outcrop at the gate. how much would u pay"
   - Garrick: "I'm short of ore, but you don't have any on you to sell me."
   - Me: "yeah i know, ill go get it. how much per ore tho"
   - Garrick: "You have nothing on you to sell me."
   - A real smith would name a price or say "bring it and we'll see". He repeated a flat line twice.
6. **Boilerplate about pay.** Me: "oh wait i already have 3 ore on me lol". Garrick: "Good. The job is for 3 iron ore and pays 15 coins for the lot; that pays more because it's work I need done, the whole lot." Maren said a similar thing: "The job pays 20 coins for the lot because it's work I need done; I can't buy it outright." This explains the game's rules to me instead of talking.
7. **Maren ignores my haggle.**
   - Me: "1 coin each is kinda low. 2 each?"
   - Maren: "I could pay you 3 coins (1 each) for your 3 loaves of bread... Do you agree to that?"
   - She repeated the same offer with no counter or refusal. Later she said "I'd rather stick to the price I gave you yesterday". The prices she had given were 5 to sell and 2 to buy, so this was muddled.
8. **Small stiffness.**
   - Garrick on his boss: "She's the village elder, nothing more. What's on your mind about her?"
   - Garrick on bread: "No more work for you today. I don't know about buying bread."
   - Garrick: "Goodbye, Jo. No job waiting for you." A strange farewell.
   - Maren, when I said I could get herbs: "Have you found any good herbs?"
   - Maren's first bread offer was for 1 loaf when I had said I had bread. It later became 3.
9. **"Done. Done:"** on the dagger sale, a stutter from the generator.

## 4. Three changes that would most improve it

1. **Ground memory answers in the records before the model speaks.** Every "do you remember" or "what did I do" should get the true record. The Garrick answers were great, and Maren's two bad ones (the denial and the "sold something") came from the model improvising. Also stop it volunteering a sale in the middle of a recall question.
2. **Stop the model quoting the game's rules as speech.** Phrases like "pays more because it's work I need done, the whole lot" and "I can't buy it outright" are the rules showing. Instead let the villager react to the situation. For example, if I already have the ore, say "good, you're quick". If I offer to fetch ore, give a price or say "bring it".
3. **Make the villagers track what I actually said and answer it.** The coast became the south road, a haggle went unanswered, and a command typed as text was treated as agreement. Pass my last line and my stated facts (name, origin, items I said I had) clearly into the prompt. When a line doesn't parse as speech or an offer, have the villager ask, not agree.

## Transcript (tags in brackets)

Day 1, Garrick

```
me: hey
Garrick: Morning. Who are you?                                              [ok]
me: im jo, just got here from the coast. looking for work
Garrick: Jo, from the coast, looking for work, is it? Bring me 3 iron ore for 15 coins; will you do it?  [ok]
me: //help
Garrick: Good. Bring me that ore, and I'll pay you.                         [slip]
me: /help  (game command list shown)
me: /accept
Garrick: Good. Bring me the 3 iron ore when you've got it; the 15 coins will be waiting.  [ok]
me: where do i even find iron ore
Garrick: Ore outcrop near the village gate, free for anyone to pick up.     [ok]
me: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
me: oh wait i already have 3 ore on me lol
Garrick: Good. The job is for 3 iron ore and pays 15 coins for the lot; that pays more because it's work I need done, the whole lot.  [slip]
me: /give
Garrick: Thank you, Jo. Here's your 15 coins; that's all of it, the ore's paid for.  [ok]
me: /inv  -> bread x3, coin x35, healing_herb x2
me: nice. any more work? or wanna buy some bread
Garrick: No more work for you today. I don't know about buying bread.       [slip]
me: what do you sell
Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each.  [ok]
me: gimme 2 nails
Garrick: 4 coins (2 each) buys you 2 bundles of nails. Yes or no?           [ok]
me: /accept
Garrick: I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now.  [ok]
me: /inv  -> coin x31, nails x2
me: do you know anything about the elder? whats she like
Garrick: She's the village elder, nothing more. What's on your mind about her?  [slip]
me: nothing, just wondering. ill go say hi. cya
Garrick: Goodbye, Jo. No job waiting for you.                               [slip]
me: /talk elder
```

Day 1, Maren

```
me: hi, im jo. new here
Maren: Welcome, Jo. Where have you come from?                               [ok]
me: from the coast. just did a job for garrick, got 15 coins
Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you?  [ok]
me: /accept
Maren: Thank you, that's good. I'll be waiting for the two healing herbs.   [ok]
me: i got 2 herbs on me actually
Maren: Good, you have the 2 healing herbs ready. The job pays 20 coins for the lot because it's work I need done; I can't buy it outright.  [slip]
me: /give
Maren: That's all of it. Here's your 20 coins. The road to the south treat you kindly?  [wrong]
me: /inv  -> bread x3, coin x51, nails x2
me: south? nah i said the coast. anyway got bread, want some
Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? My mistake, I meant the coast.  [slip]
me: ill sell all 3
Maren: I'd give you 3 coins (1 each) for your 3 loaves of bread, if you'll part with them.  [ok]
me: 1 coin each is kinda low. 2 each?
Maren: I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do? Do you agree to that?  [slip]
me: /decline
Maren: Very well, that's fine. How is your day treating you, Jo?            [ok]
me: fine. whats there to do around here
Maren: Not much to say, I've watched over Thornwick for forty years and it's a quiet place. How are you finding it so far?  [ok]
me: its ok. any more jobs?
Maren: I've no work for you just now, I'm afraid. What else keeps you busy?  [ok]
me: /day  -> day 2
```

Day 2, Maren

```
me: morning maren
Maren: Morning, Jo. How are you today?                                      [ok]
me: good. do you remember what i did for you yesterday
Maren: I don't remember what you did for me yesterday.                      [wrong]
me: the herbs?? u paid me 20 coins
Maren: I can let you have 1 healing herb for 5 coins, dear. Shall we? Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.  [slip]
me: lol ok yeah. sure ill take one
Maren: Good, then. Shake on it, then?                                       [ok]
me: /accept
Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. There. [ok]
me: got any work today?
Maren: No work for you today, I'm afraid. How are you keeping today?        [ok]
me: k. ill go see garrick
Maren: Garrick at the forge, then? Be careful on the road, Jo.              [ok]
me: /talk blacksmith
```

Day 2, Garrick

```
me: yo garrick, its jo again
Garrick: Jo, good to see you. What are you working on today?                [ok]
me: nothing much. what did i bring you yesterday again? forgot
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 2 bundles of nails from me for 4 coins. We're square on both.  [ok]
me: nice. any work today?
Garrick: Nothing for you today, I'm short of ore and good charcoal. Work here's slow.  [ok]
me: short of ore? i can grab some from the outcrop at the gate. how much would u pay
Garrick: I'm short of ore, but you don't have any on you to sell me.        [slip]
me: yeah i know, ill go get it. how much per ore tho
Garrick: You have nothing on you to sell me.                                [slip]
me: ugh fine. whats the dagger cost again
Garrick: 1 iron dagger, 20 coins. Want it?                                  [ok]
me: /accept
Garrick: Done. Done: you've bought 1 iron dagger for 20 coins. Mind how you use it.  [ok]
me: /inv  -> bread x3, coin x26, healing_herb x1, nails x2, iron_dagger x1
me: would u buy the nails back lol
Garrick: No, I won't take those back; yesterday you bought 2 bundles of nails from me for 4 coins, and we settled then.  [ok]
me: /day  -> day 3
```

Day 3, Garrick

```
me: hey garrick
Garrick: Morning. What are you after?                                       [ok]
me: any jobs now? got ore if u need
Garrick: Nothing for you now, but I'm happy to take ore if you have any.    [ok]
me: jk i dont have any, sorry. what did i buy off u yesterday
Garrick: Yesterday, you bought 1 iron dagger from me for 20 coins.          [ok]
me: right. buy some charcoal, 2
Garrick: I've only 1 charcoal left, not 2; that's 4 coins for it.           [ok]
me: /accept
Garrick: There. 1 charcoal for 4 coins, yours now.                          [ok]
me: where would i get more charcoal for u
Garrick: I don't know where charcoal is found; I can't tell you.            [ok]
me: i'll give u the charcoal back if u need it, no charge
Garrick: Thank you, I'll gladly take it when you hand it over.              [ok]
me: /give
Garrick: Thanks, that's good of you. What are you after?                    [ok]
me: /inv  -> bread x3, coin x22, healing_herb x1, nails x2, iron_dagger x1
me: so we're even right? i gave u that for free
Garrick: Aye, then we're even. No charge for that.                          [ok]
me: k. later
Garrick: Later, Jo.                                                         [ok]
me: /talk elder
```

Day 3, Maren

```
me: hey maren, garrick says hi
Maren: Morning, dear. Give him a wave for me; how are you finding things here?  [ok]
me: good. what did i buy off u yesterday
Maren: You bought 1 healing herb from me for 5 coins yesterday, and that was settled then. How are you doing today?  [ok]
me: any work today? i can get herbs
Maren: I have no work for you today, I'm afraid. Have you found any good herbs?  [slip]
me: i got 1. u want it? how much
Maren: I'd give you 2 coins for your 1 healing herb, if you'll part with it. Will you agree?  [ok]
me: /decline
Maren: Fine by me; no harm done. How are you spending your morning?         [ok]
me: u sold me it for 5 yesterday, 2 is a ripoff
Maren: Indeed, I did. I was hoping we could arrange a fair price, though.   [ok]
me: 3 coins?
Maren: Three coins, is it? I'd rather stick to the price I gave you yesterday, if you don't mind.  [slip]
me: /day  -> day 4
```

Day 4, Maren, then Garrick

```
me: morning. remember me?
Maren: Of course, I remember you. You told me your name is Jo; you said it's alright, and you're from the coast, with the herbs; you sold something for 5 coins yesterday.  [wrong]
me: i didnt sell anything yesterday, i declined ur 2 coin offer
Maren: 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; 2 days ago, you bought 1 healing herb from me for 5 coins. Now, you declined my offer, and that's quite alright.  [ok]
me: ok. so any job today
Maren: Nothing for you today, I'm afraid; have you something in mind, or are you just at the well for the morning?  [ok]
me: i have a dagger now, think i need it round here?
Maren: A dagger, is it? Might be useful if you find yourself in need, but I know the village by its paths, not its blades.  [ok]
me: /talk blacksmith
me: garrick! got any work now
Garrick: None for you now. Have you got charcoal or iron ore to trade?      [ok]
me: no. what did i give u yesterday tho
Garrick: Yesterday, you bought 1 charcoal from me for 4 coins, and you also gave me 1 charcoal as a gift; neither was owed, and nothing changes hands now.  [ok]
me: buy my nails? 1 coin each
Garrick: No, I won't buy your nails. Do you need a horseshoe or something else?  [ok]
me: fine. ill go hunt ore, back later
Garrick: Good. Be careful out there, and mind how you work that ore.        [ok]
me: (stop)
```

Tag counts: ok 48, slip 13, wrong 3, over 64 villager replies.


(model: village-teach; player: sonnet)
