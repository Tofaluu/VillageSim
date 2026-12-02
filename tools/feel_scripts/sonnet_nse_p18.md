# Playtest report: Thornwick (player "pip", 4 in-game days, Garrick and Maren)

## 1. Verdict
The villagers mostly felt like short-spoken villagers, and the game kept the books straight. Every coin and item count matched my inventory, and both villagers recalled earlier days well. What broke the spell was haggling that got ignored, a few garbled sentences, and three replies that were plainly false. Two of those were about what I'd said or done.

Tags over 54 villager replies: **43 ok / 8 slip / 3 wrong**. That is about 1 false reply in 18.

**Score: 7.5**

## 2. What felt real
- Garrick on day 2 when I asked what I'd bought: "Yesterday, you bought 2 bundles of nails from me for 4 coins, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins." Every detail was right, though it was long.
- Maren on day 3: "You brought me two healing herbs yesterday."
- Garrick on day 3: "You brought three iron ore two days back." The day count was right.
- "I don't sell iron ore. You did a job for me yesterday." It tied my joke about doing the job again to the real history.
- "I've only 1 charcoal left, not 3; that's 4 coins for it." Limited stock felt real.
- Short, gruff lines fit a blacksmith: "hey you.", "Aye. Need something?", "Fine.", "Bye."
- The job flow worked. I said I needed coin, Garrick offered a job I could do right away, and I got paid.
- The bread buy-back went through correctly. Money totals were right throughout (11 → 34 → 28).

## 3. What felt wrong, worst first

1. **Forgot a purchase from the day before (wrong).**
   - Me: `whats the last thing i bought from you`
   - Garrick: `Nothing yet.`
   - I had bought charcoal the day before. A real person would say "the charcoal, yesterday". When I pushed back, he agreed ("You bought one charcoal from me yesterday for four coins"), so the memory exists but the first answer ignored it.

2. **Said I hadn't relayed a message I had just relayed (wrong).**
   - Me: `hi maren! garrick says hi. im pip`, then later `what did garrick tell you to say? i mean what did i say from him`
   - Maren: `Garrick hasn't told me anything about you.`
   - I had told her Garrick said hi. She also answered only "Hello." at the time, so the greeting wasn't acknowledged. A real person would say "Ah, he sent his greetings, did he?"

3. **Turned my offer to sell into me buying (wrong).**
   - Me: `i have 3 bread, want to buy?`
   - Maren: `You ask for 3 loaves of bread for 6 coins (2 each) coins.`
   - I was offering my bread to her. She flipped it into an offer of 3 loaves for 6 coins and put an Accept button on it. A real person would have asked "you want to sell me those?"

4. **Ignored haggling (slip, 3 times).**
   - Me: `3 each is low. 5?`
   - Garrick: `For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?`
   - Me: `1 each?? u sell them for 2. make it 2`
   - Maren: `For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?`
   - The same offer came back word for word. A real person would refuse, give a reason, or meet me halfway. Haggling is what a casual player tries first, so this one hurts.

5. **Garbled or stiff lines (slip).**
   - `For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? You have.`
   - `Will you sell them? Do you?`
   - `Will you take it??`
   - `The charcoal is for charcoal at 4 coins each.` I had asked about a discount. I got a fake offer for an unspecified amount, and no answer on the discount.
   - `You ask for 3 loaves of bread for 6 coins (2 each) coins.`

6. **Odd or dodging answers (slip).**
   - Me: `does she pay for stuff? i got healing herbs`
   - Garrick: `I don't know if she pays for things. Those herbs are free to pick up.` The second sentence came from nowhere.
   - Me: `i already have them lol`
   - Garrick: `The job is for you to bring me 3 iron ore and I'll pay you 15 coins when it's done.` He didn't react to me already holding them.
   - Me: `sell me the dagger back? i'll give you 10`
   - Garrick: `2 days ago, you bought 1 iron dagger from me for 20 coins.` It was a history recital where a yes/no was needed. My wording was muddled, and when I clarified he answered fine.

## 4. Three changes that would most improve it
1. **Answer counter-offers in character.** When the player haggles ("5?", "make it 2"), the villager should accept, refuse with a reason, or split the difference. Right now the same offer comes back unchanged, which makes them feel like menus.
2. **Fix the memory and the who-sells-what check on direct questions.** "What did I buy?" went wrong once, "garrick says hi" was forgotten, and "I have X, want to buy?" was read backwards. The villager should look at the real history before denying something, and should read "I have X" as the player selling.
3. **Clean up the sentence templates and fake offers.** Fix trailing fragments ("You have.", "Do you?", "coins) coins", "??") and the "charcoal is for charcoal" line. Don't attach Accept/Decline buttons when the player asked a question and no deal was proposed. Let villagers mention limited stock before the player asks for 3.

## Transcript (tags in brackets)

```
[start blacksmith]
pip: hey garrick, im new here. name's pip
Garrick> hey you.                                                   [ok]
pip: what do you sell
Garrick> I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each.   [ok]
pip: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
pip: gimme 2 nails
Garrick> I'll sell you 2 bundles of nails for 4 coins (2 each). Will you take them? [Accept][Decline]   [ok]
pip: /accept
Garrick> I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. done.   [ok]
pip: /inv -> coin x16, nails x2 ...
pip: do you buy iron ore? i got 3
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them? You have.   [slip]
pip: 3 each is low. 5?
Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?   [slip]
pip: /decline
Garrick> right.                                                      [ok]
pip: any work going? need coin
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?   [ok]
pip: /accept
Garrick> thanks. bring me 3 iron ore.  [Give]                        [ok]
pip: i already have them lol
Garrick> The job is for you to bring me 3 iron ore and I'll pay you 15 coins when it's done.  [Give]   [slip]
pip: /give
Garrick> That's all of it. Here's your 15 coins. thanks.              [ok]
pip: nice. buy a dagger? 20 right
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it?   [ok]
pip: /accept
Garrick> I've sold you 1 iron dagger for 20 coins, and it's yours now.   [ok]
pip: /inv -> coin x11, nails x2, iron_dagger x1 ...
pip: who else is around here worth talking to
Garrick> Elder Maren is around, she's in her cottage west of here.    [ok]
pip: does she pay for stuff? i got healing herbs
Garrick> I don't know if she pays for things. Those herbs are free to pick up.   [slip]
pip: /day -> day 2
pip: morning garrick, its pip again
Garrick> Morning. You here again.                                    [ok]
pip: yeah. remember what i bought yesterday?
Garrick> Yesterday, you bought 2 bundles of nails from me for 4 coins, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins.   [ok]
pip: any more work today?
Garrick> No work for you today.                                      [ok]
pip: got any iron ore to sell me? wanna do the job again lol
Garrick> I don't sell iron ore. You did a job for me yesterday.       [ok]
pip: can i get a discount on charcoal, im a regular now
Garrick> The charcoal is for charcoal at 4 coins each.  [Accept][Decline]   [slip]
pip: /decline
Garrick> Fine.                                                       [ok]
pip: ok i'll tell maren you say hi
Garrick> Tell her I said hi.                                          [ok]
pip: /talk elder
pip: hi maren! garrick says hi. im pip
Maren> Hello.                                                        [ok]
pip: u need anything? got spare healing herbs
Maren> I need you to bring me two healing herbs for the pay of twenty coins. Will you do it?   [ok]
pip: /accept
Maren> Thank you. Bring me two healing herbs when you are done.  [Give]   [ok]
pip: /give
Maren> That is all of it. You have your twenty coins.               [ok]
pip: what did garrick tell you to say? i mean what did i say from him
Maren> Garrick hasn't told me anything about you.                   [wrong]
pip: i literally said garrick says hi, he told me to tell u
Maren> I only heard you say he said hi.                             [ok]
pip: whats the deal with this village? anything going on
Maren> There is nothing much going on here in Thornwick.            [ok]
pip: any more jobs?
Maren> I have no more work for you at this time.                    [ok]
pip: /day -> day 3
pip: hey maren its me again
Maren> Well now, hello again. How are you this morn?                [ok]
pip: good. what did i do for you yesterday?
Maren> You brought me two healing herbs yesterday.                  [ok]
pip: right. got any work today
Maren> No work for you today.                                       [ok]
pip: do you sell anything? bread maybe
Maren> I have a loaf of bread for two coins.                        [ok]
pip: i have 3 bread, want to buy?
Maren> You ask for 3 loaves of bread for 6 coins (2 each) coins.  [Accept][Decline]   [wrong]
pip: /decline
Maren> Very well then.                                              [ok]
pip: no no, i want to SELL you my 3 bread
Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? Do you?  [Accept][Decline]   [slip]
pip: 1 each?? u sell them for 2. make it 2
Maren> For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?   [slip]
pip: /accept
Maren> You've sold me 3 loaves of bread, and here's your 3 coins (1 each).   [ok]
pip: /inv -> coin x34, nails x2, iron_dagger x1
pip: can i buy my bread back for 2 lol
Maren> I'll sell you 1 loaf of bread for 2 coins. Will you take it??   [slip]
pip: /accept
Maren> I've sold you 1 loaf of bread for 2 coins, and it's yours now.   [ok]
pip: how old are you maren
Maren> I am about seventy years old.                                 [ok]
pip: /talk blacksmith
pip: yo garrick, maren says hi back
Garrick> Aye. Need something?                                        [ok]
pip: got any work for me today
Garrick> Not now.                                                    [ok]
pip: what did i do for you the first day
Garrick> You brought three iron ore two days back.                   [ok]
pip: sell me the dagger back? i'll give you 10
Garrick> 2 days ago, you bought 1 iron dagger from me for 20 coins.  [slip]
pip: i mean i sell you the dagger. what would u pay
Garrick> For your 1 iron dagger I'd give you 10 coins. Will you sell it?   [ok]
pip: /decline
Garrick> Fine.                                                       [ok]
pip: buy 3 charcoal
Garrick> I've only 1 charcoal left, not 3; that's 4 coins for it.  [Accept][Decline]   [ok]
pip: /accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. Done.   [ok]
pip: /inv -> bread x1, coin x28, nails x2, iron_dagger x1, charcoal x1
pip: /day -> day 4
pip: morning. any work now?
Garrick> No work for you now.                                        [ok]
pip: whats the last thing i bought from you
Garrick> Nothing yet.                                                [wrong]
pip: huh? i got charcoal from you yesterday
Garrick> You bought one charcoal from me yesterday for four coins. That was settled then.   [ok]
pip: ok. bye garrick
Garrick> Bye.                                                        [ok]
[stop]
```

Counts: 54 villager replies = 43 ok, 8 slip, 3 wrong.


(model: nemotron-lean; player: sonnet)
