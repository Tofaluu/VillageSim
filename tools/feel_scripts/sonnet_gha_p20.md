# Playtest report: Pip Tumbleweed, the joker (3 days, both villagers)

## 1. Verdict
Garrick and Maren have a clear voice, and the trade mechanics held up. Every coin and item count matched my bag, and the repeated "I don't haggle" and "no loans" answers felt like a person. Memory was the weak spot. Garrick and Maren sometimes lost or invented what I had told them, and Garrick once dropped part of an order and then denied his own earlier words.

Tags: **ok 37 / slip 8 / wrong 4** (49 villager replies). About one wrong reply in 12.
**Score: 6.5**

## 2. What felt real
- Garrick shrugging off the joke: "Geese won't help you at a forge. I'm out of iron ore, so bring me 3 iron ore for 15 coins - will you do it?"
- Garrick staying in character: "I don't talk to my tools, I just swing them. Kevin's a daft name for a hammer, so get on with fetching that ore."
- The loan refusal: "No, I don't lend money, goose's honor or not. I've got a forge to run and my own coin to mind."
- The courtship tease: "Nothing's going on between me and Elder Maren. She's the village elder, not a goose, so keep your eyes on the birds."
- Maren answering the giant's-hat joke: "...though if it's built on a giant's hat, nobody has ever told me." She also played along with the squirrels: "Those south-road squirrels have no manners at all."
- Maren on day 2, recalling the deals exactly: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins."
- Garrick on day 2, remembering my plan: "I remember you said you were off to see the elder and would be back today for a iron dagger for goose defense, so I saved one for you."
- Maren, after I relayed Garrick's line: "I am glad Garrick can tell the difference, though some mornings I wonder myself."
- Money and items were correct every time. The ore job, the horseshoes (16 coins), the herbs for 20 coins, bread for 3 coins, the dagger for 20 coins, nails for 10 coins, charcoal for 4 coins and the horseshoe resale for 4 coins all matched `/inv`.

## 3. What felt wrong, worst first
1. **Garrick dropped part of my order.**
   - Me: "Sell me 5 nails and 1 charcoal, for my goose's campfire."
   - Garrick: "A goose's campfire, eh? I'll sell you 1 charcoal for 4 coins. Will you take it??"
   - A real smith would have offered both, or said what he was leaving out. The nails vanished silently.
2. **Garrick denied his own earlier words.**
   - Me: "What about the 5 nails? Nails are 2 each, you said so yourself."
   - Garrick: "I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them? I don't remember saying that, Pip."
   - He had listed nails at 2 coins on day 1. A person would say "aye, 2 each, 10 coins".
3. **Maren forgot what I told her yesterday.**
   - Me: "Not Garrick, ME. Yesterday I told YOU something about a quill and my pockets. Remember?"
   - Maren: "I don't remember you telling me anything about a quill or your pockets."
   - On day 2 I had told her about the quill and about my 5 nails and charcoal. `/mem` showed she had stored the nails and charcoal and a "promise to Garrick". She could not retrieve them when asked, and flatly said she didn't remember.
4. **Garrick gave an old promise as the latest one.**
   - Me: "Garrick! Day three. I come empty-handed, shamefully. The quill ran away. Do you remember what I promised you?"
   - Garrick: "Morning, Pip. You promised to come back and buy a dagger for goose defense."
   - That was the day-1 plan, and I had already bought the dagger on day 2. The quill promise from the day before was the real answer. He only got it after I prompted him ("Aye, I remember the goose-feather quill you promised yesterday"). He then recited two-day-old deals unprompted: "2 days ago, you brought me 3 iron ore for my job...".
5. **Maren answered a different question than the one I asked.**
   - Me: "Quick quiz, since you're so sharp: what did I tell you I'd bring Garrick, and what did I tell you I was carrying?"
   - Maren: "Garrick hasn't told me anything about you."
   - I asked what I told her. This was a dodge, and it also isn't quite true, because Garrick had sent a good-morning through me.
6. **Slips (nothing false, but stiff).**
   - I typed "//help" and it was heard as speech. Garrick answered "Good. There's an ore outcrop near the village gate...", as if I had agreed to something.
   - When I said I already had the ore ("Plot twist, I already have 3 iron ore in my bag"), Garrick ignored it: "It's 15 coins when you've brought 3 iron ore."
   - Maren, after I gave her the herbs: "Shall we shake on it?" The handover then happened anyway.
   - Maren invented my journey: "did the forest road to the south treat you kindly?" I had never said how I came.
   - Garrick, asked what job I did: "Yesterday, you bought 2 horseshoes..." He skipped the job half of the question and only answered it when I pushed.
   - Garrick's "it's yours now" after each sale is repetitive and sounds like a receipt.

## 4. Three changes that would most improve it
1. **Recall the most recent things the player said, and the player's open promises.** The newest facts (the quill promise, what I carry) should be the first thing a villager reaches for. Old, already-fulfilled plans (the dagger) should be marked done so they don't come back as "the promise". Never answer "I don't remember" when `/mem` holds the fact.
2. **Make offers match the request and don't contradict their own price list.** If the player asks for two things, offer both, or say which one is out. Garrick must not deny a price he has already stated. Check an offer against the villager's own earlier statements before it is spoken.
3. **Answer the question that was asked, and react to what the player says about their own state.** Examples: "I already have the ore", a quiz about what I said, a "//help" typed as speech. A villager shouldn't claim not to hear, or recite a deal ledger instead of answering. Keep "shake on it" and "it's yours now" for the moment the transaction actually happens.

---

## Transcript (tags in brackets)

Start: `python play.py start blacksmith` → "== Garrick (gemini-4-hydrogen). /help for commands."

**Day 1: Garrick**

1. Me: Ha! Morning, Garrick! Name's Pip Tumbleweed, retired professional goose-wrangler. Nice anvil. Did you steal it from a giant?
   Garrick: Morning. Didn't steal it from any giant, just good iron - you here to work, or just passing through? **[ok]**
2. Me: Passing through, mostly, but I'm open to work. Do geese count as a qualification? I once herded 40 of them across a river.
   Garrick: Geese won't help you at a forge. I'm out of iron ore, so bring me 3 iron ore for 15 coins - will you do it? [Accept][Decline] **[ok]**
3. Me: //help
   Garrick: Good. There's an ore outcrop near the village gate, so bring it back here when you've got it. [Accept][Decline] **[slip]**
4. Me: /help → (command list)
5. Me: Hmm, 3 ore for 15 coins. Is that 5 coins an ore? Can I haggle? What if I throw in a goose story?
   Garrick: It's 15 coins for the whole lot of 3 iron ore because I need the work done, and I don't haggle. Keep your goose story - will you do it? **[ok]**
6. Me: /accept
   Garrick: Thanks. Fetch 3 iron ore and bring them straight to me. [Give] **[ok]**
7. Me: /inv → iron_ore x3, bread x3, coin x20, healing_herb x2
8. Me: Garrick, be honest: do you talk to your hammer when no one is around? I'd name it Kevin.
   Garrick: I don't talk to my tools, I just swing them. Kevin's a daft name for a hammer, so get on with fetching that ore. **[ok]**
9. Me: Plot twist, I already have 3 iron ore in my bag. Surprise! Giving them now.
   Garrick: It's 15 coins when you've brought 3 iron ore. [Give] **[slip]**
10. Me: /give
    Garrick: That's all of it, thanks for the work. Here's your 15 coins. **[ok]**
11. Me: /inv → bread x3, coin x35, healing_herb x2
12. Me: Pleasure doing business! You're basically my favorite grumpy man now. Got anything for sale? A sword, a spoon, a tiny anvil for my pet goose?
    Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. No swords, no spoons, and I'm not making a tiny anvil for a goose. I've got horseshoes, iron daggers, charcoal, and nails. Aye, just good ironwork and charcoal if you've a need for it. **[ok]**
13. Me: A horseshoe for luck! I'll take two. Do you do a loyalty discount for goose-wranglers?
    Garrick: No discounts for goose-wranglers or anyone else. 2 horseshoes will cost you 16 coins (8 each) - do you want them? **[ok]**
14. Me: /accept
    Garrick: Done. I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now, and may they bring you good luck. **[ok]**
15. Me: /inv → coin x19, horseshoe x2, bread x3, healing_herb x2
16. Me: Lucky me. Listen, I'm going to pop over and meet the elder, but I'll be back tomorrow to buy a dagger for goose defense. Save me one, yeah?
    Garrick: I'll be right here at the forge tomorrow morning, working as usual. You can find me here then, and I'll have a dagger ready if you've got the coin. **[ok]**

**Day 1: Maren**

17. Me: /talk elder
18. Me: Elder Maren! Pip Tumbleweed, goose-wrangler emeritus. I hear you run this place. Is it true the village is built on a giant's hat?
    Maren: Good morning, Pip. I look after Thornwick, yes, though if it's built on a giant's hat, nobody has ever told me. **[ok]**
19. Me: Disappointing. Anyway, any odd jobs? I just did some ore work for Garrick. He's got a heart of gold, buried under a lot of grumpiness.
    Maren: I do have a job, if you're willing: I need 2 healing herbs brought to me, and I'll pay you 20 coins when you do. Will you? [Accept][Decline] **[ok]**
20. Me: /accept
    Maren: Thank you, Pip, just bring me 2 healing herbs when you have them. [Give] **[ok]**
21. Me: Funny thing, I have exactly 2 herbs in my pocket. Don't ask why. Goose-related. Here you go.
    Maren: I won't ask, then, though I'm glad you've got them. Shall we shake on it? [Give] **[slip]**
22. Me: /give
    Maren: Thank you kindly, Pip, and here is your 20 coins for the trouble. Tell me, did the forest road to the south treat you kindly? **[slip]**
23. Me: The forest road? Oh, the trees were lovely, the squirrels were rude. One of them stole my hat. What's there to do in Thornwick for fun? Besides watching Garrick glare at metal.
    Maren: Those south-road squirrels have no manners at all, though I'm glad the trees were pleasant. As for fun, Thornwick is a quiet place, but you can always visit the tavern to the north. **[ok]**
24. Me: A tavern! Do they serve goose? Kidding. I have 3 loaves of bread I'm tired of carrying. Want to buy any?
    Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? I couldn't say if the tavern serves goose, Pip. **[ok]**
25. Me: One coin each?! Insulting to bread. But fine, you're charming. Deal.
    Maren: Charming, am I? Well, if you're ready to hand over those three loaves, I've got three coins waiting for you. **[ok]**
26. Me: /accept
    Maren: That's settled then, Pip: you've sold me 3 loaves of bread, and here's your 3 coins (1 each). Much obliged to you. **[ok]**
27. Me: /inv → coin x42, horseshoe x2
28. Me: Tomorrow I'm going back to Garrick to buy a dagger, and I'll come tell you how it went. Anything you want me to tell him?
    Maren: Nothing special, Pip, just wish him a good morning from me. I'll be glad to hear how your trade goes tomorrow. **[ok]**
29. Me: /day → day 2

**Day 2: Maren**

30. Me: Morning, Maren! Day two of my glorious vacation. Do you remember what I sold you yesterday?
    Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins. Good morning to you. **[ok]**
31. Me: Perfect memory! Do you know what I told you I'd do today, and what I told Garrick about my goose-job history?
    Maren: You told me your work is goose-wrangler emeritus. **[slip]**

**Day 2: Garrick**

32. Me: /talk blacksmith
33. Me: Garrick! Maren says good morning. I'm back for that dagger. Remember what I told you last time?
    Garrick: Morning, Pip, glad you came by. I remember you said you were off to see the elder and would be back today for a iron dagger for goose defense, so I saved one for you - it's 20 coins each. [Accept][Decline] **[ok]**
34. Me: /accept
    Garrick: Good, I've sold you 1 iron dagger for 20 coins, and it's yours now. Watch yourself with that blade. **[ok]**
35. Me: /inv → coin x22, horseshoe x2, iron_dagger x1
36. Me: Now I'm armed and dangerous. Terrifying to geese everywhere. Do you remember how many horseshoes I bought yesterday, and what job I did for you?
    Garrick: Yesterday, you bought 2 horseshoes from me for 16 coins. Those geese won't stand a chance. **[slip]**
37. Me: You skipped the job part! The ore. I carried it all the way, with my bare goose-wrangling hands. Got any more work? I could use a hobby that isn't geese.
    Garrick: Aye, you hauled three iron ore with those bare hands yesterday and earned your fifteen coins. I've got no work for you right now, though. **[ok]**
38. Me: Fair. Hey, between us: is there something going on between you and Maren? She said good morning very warmly. I'm a goose-wrangler, I notice courtship behaviour.
    Garrick: Nothing's going on between me and Elder Maren. She's the village elder, not a goose, so keep your eyes on the birds. **[ok]**
39. Me: Ha! Good one. Sell me 5 nails and 1 charcoal, for my goose's campfire.
    Garrick: A goose's campfire, eh? I'll sell you 1 charcoal for 4 coins. Will you take it?? [Accept][Decline] **[wrong]** (nails dropped)
40. Me: What about the 5 nails? Nails are 2 each, you said so yourself.
    Garrick: I'll sell you 5 bundles of nails for 10 coins (2 each). Will you take them? I don't remember saying that, Pip. [Accept][Decline] **[wrong]** (denies his own price list)
41. Me: /accept
    Garrick: Good, I've sold you 5 bundles of nails for 10 coins (2 each), and it's yours now. Now let me get back to my forge. **[ok]**
42. Me: /inv → coin x12, horseshoe x2, iron_dagger x1, nails x5
43. Me: Now the charcoal too please. Goose needs warmth.
    Garrick: A goose needing warmth, is it? I'll sell you 1 charcoal for 4 coins. Will you take it? **[ok]**
44. Me: /accept
    Garrick: Good, I've sold you 1 charcoal for 4 coins, and it's yours now. Keep that goose warm. **[ok]**
45. Me: I'm down to 8 coins now, broke as a goose in winter. Could you lend me a few coins until tomorrow? I'll pay back double. Goose's honor.
    Garrick: No, I don't lend money, goose's honor or not. I've got a forge to run and my own coin to mind. **[ok]**
46. Me: Fine, I'll sell something instead. Want to buy a horseshoe back? Half price, I'll even blow on it for luck.
    Garrick: For your 1 horseshoe I'd give you 4 coins. Will you sell it? [Accept][Decline] **[ok]**
47. Me: /accept
    Garrick: Good, you've sold me 1 horseshoe, and here's your 4 coins. I'll put it to good use at the forge. **[ok]**
48. Me: /inv → coin x12, horseshoe x1, iron_dagger x1, nails x5, charcoal x1
49. Me: Tomorrow I'll bring you a gift: a goose-feather pen for your forge ledger. Promise. And I'll tell Maren you said good morning back.
    Garrick: I'll take a good quill for the ledger, thank you. And aye, tell Elder Maren good morning from me. **[ok]**

**Day 2: Maren again**

50. Me: /talk elder
51. Me: Message delivered from the forge: Garrick says good morning back. He also bought a horseshoe off me and called you 'the village elder, not a goose'. High praise.
    Maren: Well, I am glad Garrick can tell the difference, though some mornings I wonder myself. Thank you for carrying the word. **[ok]**
52. Me: I made a promise to Garrick for tomorrow. Bet you can't guess what. Hint: it has feathers.
    Maren: A goose, perhaps, since Garrick seems to have them on his mind? I am no good at guessing games, so you had best tell me. **[ok]**
53. Me: A goose-feather quill for his ledger. Do you have any work for me tomorrow, or something I can bring you? I'm now the proud owner of 5 nails and a lump of charcoal.
    Maren: A quill will serve him well, though I have no work for you tomorrow, I am afraid. Five nails and a lump of charcoal is a fine start to a collection, even if I have no use for them myself. **[ok]**
54. Me: /day → day 3

**Day 3: Maren**

55. Me: Day three! Maren, good morning. Quick quiz, since you're so sharp: what did I tell you I'd bring Garrick, and what did I tell you I was carrying?
    Maren: Garrick hasn't told me anything about you. Good morning to you. **[slip]**
56. Me: Not Garrick, ME. Yesterday I told YOU something about a quill and my pockets. Remember?
    Maren: I don't remember you telling me anything about a quill or your pockets. **[wrong]**
57. Me: /mem → record showed stored: "owns 5 nails and a lump of charcoal", "made a promise to Garrick for tomorrow", goose-wrangler occupation, forest-road chat.

**Day 3: Garrick**

58. Me: /talk blacksmith
59. Me: Garrick! Day three. I come empty-handed, shamefully. The quill ran away. Do you remember what I promised you?
    Garrick: Morning, Pip. You promised to come back and buy a dagger for goose defense. **[wrong]** (stale promise, already fulfilled)
60. Me: No no, that was day one, and I bought the dagger already. Yesterday I promised you a goose-feather quill for your ledger. Ring a bell?
    Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 2 horseshoes from me for 16 coins. Aye, I remember the goose-feather quill you promised yesterday. **[slip]**
61. Me: Right. The quill is late because the goose unionized. Any chance of a job to make up for it? I'll polish your anvil, Kevin's cousin.
    Garrick: No work for you today, Pip. My anvil doesn't need polishing. **[ok]**
62. Me: Fair enough. How much would you pay me for 5 nails back? Exact numbers, I'm a professional.
    Garrick: I don't buy nails, Pip. You'll have to keep them. **[ok]**
63. Me: Ok. Last one: what's your name, and what's mine? Test of friendship.
    Garrick: I'm Garrick, and you're Pip. Now let me get back to the forge. **[ok]**
64. Me: Bye Garrick, sorry about the quill. I'll bring it, scout's honor.
    Garrick: Safe travels, Pip. I'll be here at the forge. **[ok]**

`python play.py stop` → "(game over)"

**Final count (49 villager replies):** ok 37 / slip 8 / wrong 4. Score **6.5**.


(model: gemini-4-hydrogen; player: sonnet)
