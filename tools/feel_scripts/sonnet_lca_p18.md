# Playtest report: village game (player "Jonno", fast casual typer)

## 1. Verdict
Deals, items and coins all moved correctly through the buttons. Maren (the elder) felt like a person who remembers things. Garrick (the blacksmith) kept losing the thread. He forgot my name, misread offers, and contradicted himself. Several replies were flatly false about what I had said or what he had just told me.

Tags (53 villager replies): **ok 34 / slip 14 / wrong 5**. That is about 1 wrong reply in 10.6.

**Score: 5.8 / 10**

## 2. What felt real
- Garrick's job offer: "Bring me 3 iron ore for 15 coins or not?" is short and a bit rude, which suits a blacksmith. Giving him the ore paid out 15 coins and the ore left my bag correctly.
- Garrick's memory of the deal on day 4: "3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; earlier today, you bought 1 iron dagger from me for 20 coins." The day count was right and so were the amounts.
- Maren remembered all of day 2 on day 3: "You brought me two healing herbs for twenty coins, and you also gave me one loaf of bread as a gift." She also gave my name when asked: "Your name is Jonno."
- Maren haggled like a person: "For your 1 loaf of bread I'd give you 1 coin. Will you sell it?" I had asked 3 coins. She counter-offered and the sale went through at her price.
- Short replies suit a fast typist: "No work now." "None for you now."

## 3. What felt wrong (worst first)
1. **Maren's coin count.** Me: "lol cheap. whats my coin count". Maren: "You have 1 coin left." I had 36 coins (/inv showed 36). She read the 1-coin sale price as my whole purse. A real person would say they didn't know, or would not answer.
2. **Maren forgot the herbs.** Day 5, after she had recalled them on day 3. Me: "and the herbs?" Maren: "I do not know." A real person would say "the two herbs, for twenty coins". Even when the memory worked a day earlier, a follow-up question broke it.
3. **Garrick contradicting himself.** Me: "how much did u pay me for it". Garrick: "I don't know." The previous reply had said "I paid you 15 coins". He gave the right answer once and then denied knowing it.
4. **Garrick forgot my name.** Day 1: I said "im Jonno" and he replied "Jonno." On day 2 I asked "whats my name then" and he said "I don't remember your name." On day 3 he said "Jonno." again only after I told him. He remembers the ore deal but not my name, which feels odd.
5. **Garrick's garbled day-2 greeting.** Me: "remember me?" Garrick: "Yeah. You're from town and just got into town." This is self-contradictory, and I never said I was from town. He opened with "Morning. Need anything done?" and then said "No work for you today."
6. **Slips that made the exchange stiff:**
   - Me: "got the ore already lol". Garrick: "The job asks for 3 iron ore and pays 15 coins for the whole lot." He recited the job at me instead of saying "good, hand it over".
   - Me: "got any bread? or want some of mine". Garrick: "I don't sell bread. Yes, I'll take it, thanks." That is two answers in one reply, and it came before any price was set.
   - Me: "how much for a healing herb". Garrick: "I don't sell healing herbs." I had meant selling my own herbs. This one was my own phrasing, but a person would have asked what I meant.
   - Me: "15 for 3 ore? ok fair. where exactly". Garrick: "Bring the 3 iron ore over here, I'll give you 15 coins for the whole lot." He dodged where.
   - Me: "ok whatever. want bread? 2 coins". Garrick: "I don't sell bread." He misread my offer to sell as asking him to sell.
   - Me: "can u sharpen this for free". Garrick: "No work for you now." This is a dodge. A real person would say yes or no.
   - Me: "yea 20 ok". Garrick: "Shake on it then?" Before that: "20 coins buys you 1 iron dagger. Yes or no? Yes or no?" The repeated phrase looks like a glitch, and the final "Done: ... Mind how you use it. Done." repeats it again.
7. **Maren invents things.** Me: "whats this village like". Maren: "...Whether the forest road to the south treated you kindly?" I never said I came by any road. When I pushed back she said "I only worry for the road to the south, not where you came from." She also said "Nothing about Garrick to tell you, I have a job..." which is a stilted non-answer.

## 4. Three changes that would most improve it
1. **Stop the villagers answering from the wrong facts.** Give both of them the player's real name, coins and bag, and the deals made, as hard facts in every prompt. Then "what's my name", "how much did you pay me" and "my coin count" all come out right. Today the memory is there but unreliable: Garrick got the 15 coins right once and "I don't know" the next time. Maren said 1 coin when I had 36.
2. **Answer the question that was asked.** Quick, impatient lines like "where exactly", "can u sharpen this for free" and "want bread? 2 coins" should get a direct answer or a "no, because...". They got a repeated job pitch or "No work for you now". A short rule such as "if asked a direct question, answer it first" would fix most of the slips.
3. **Fix the repeated phrases, and keep the job and offer state straight.** Garrick says "Yes or no? Yes or no?" and "Done... Done." Strip duplicate sentences. Tie "do you have a job for me" to whether a job is actually open, so he does not greet me with "Need anything done?" and then say "No work for you today."

---

## Transcript (with tags)

Note: my first "//help" was heard as speech; "/help" typed plainly later worked.

```
> start blacksmith
me: hey. im Jonno, just got into town
Garrick> Jonno. Are you here to work or just passing through?            [ok]
me: work if it pays. whats going
Garrick> Bring me 3 iron ore for 15 coins or not?  [Accept][Decline]      [ok]
me: //help
Garrick> You'll get the ore from near the village gate.                   [ok]  (heard as speech)
me: /help   -> command list shown
me: 15 for 3 ore? ok fair. where exactly
Garrick> Bring the 3 iron ore over here, I'll give you 15 coins for the whole lot.  [slip]
me: /accept
Garrick> Bring it when you've got it.                                     [ok]
me: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
me: /time  -> midday
me: got the ore already lol
Garrick> The job asks for 3 iron ore and pays 15 coins for the whole lot. [slip]
me: /give
Garrick> Thanks. The work is done and you have your 15 coins.            [ok]
me: /inv  -> bread x3, coin x35, healing_herb x2
me: got any bread? or want some of mine
Garrick> I don't sell bread. Yes, I'll take it, thanks.                   [slip]
me: how much for a healing herb
Garrick> I don't sell healing herbs.                                      [slip]
me: no i mean id sell u my herbs. 5 coins each?
Garrick> I don't need your herbs.                                         [ok]
me: k. any more work?
Garrick> No more work for you right now.                                  [ok]
me: /day  -> day 2
me: morning garrick
Garrick> Morning. Need anything done?                                     [ok]
me: remember me?
Garrick> Yeah. You're from town and just got into town.                   [wrong]
me: any work today
Garrick> No work for you today.                                           [slip]
me: you asked if i need anything done lol. whats my name then
Garrick> I don't remember your name.                                      [wrong]
me: what did i bring you yesterday
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.  [ok]
me: /talk elder
me: hi. im Jonno, new here
Elder Maren> Hello Jonno. I am Elder Maren.                               [ok]
me: garrick said nothing for me. u got any jobs?
Elder Maren> Nothing about Garrick to tell you, I have a job for you to bring me 2 healing herbs for 20 coins.  [slip]
me: i have 2 herbs on me. 20 coins yea?
Elder Maren> The job asks for 2 healing herbs and the pay is 20 coins for the whole lot. Will you do it?  [ok]
me: /accept
Elder Maren> Thank you. Bring me those 2 healing herbs.                   [ok]
me: /give
Elder Maren> That's all of it. Here's your 20 coins. I am grateful for this.  [ok]
me: /inv  -> bread x3, coin x55
me: nice. whats this village like
Elder Maren> It is a small place, quiet enough for a steady life. Whether the forest road to the south treated you kindly?  [slip]
me: want some bread? free
Elder Maren> Yes, I would gladly take that, thank you.                     [ok]
me: /give
Elder Maren> I feel grateful for this gift.                               [ok]
me: /inv  -> bread x2, coin x55
me: forest road? i never said where i came from
Elder Maren> I only worry for the road to the south, not where you came from.  [slip]
me: anyway anything else i can do for you
Elder Maren> No, that is all for now.                                     [ok]
me: /day  -> day 3
me: hey maren, its me again
Elder Maren> Hello again. How fares your morning?                         [ok]
me: what did i do for you yesterday
Elder Maren> You brought me two healing herbs for a job.                  [ok]
me: did i give u anything else
Elder Maren> You brought me two healing herbs for twenty coins, and you also gave me one loaf of bread as a gift.  [ok]
me: nice memory. any job today?
Elder Maren> I have no jobs for you today.                                [ok]
me: whats my name btw
Elder Maren> Your name is Jonno.                                          [ok]
me: /talk blacksmith
me: yo garrick. maren knew my name, u still dont?
Garrick> Jonno.                                                           [slip]
me: its jonno. got any work now
Garrick> No work now.                                                     [ok]
me: /time  -> midday
me: any work
Garrick> None for you now.                                                [ok]
me: can i buy a sword or smth
Garrick> No sword. I have iron daggers.                                   [ok]
me: how bout a knife, i got 55 coins
Garrick> You can have 1 iron dagger for 20 coins. Deal?  [Accept][Decline]  [ok]
me: /day  -> day 4
me: morning. about that dagger
Garrick> 20 coins buys you 1 iron dagger. Yes or no? Yes or no?           [slip]
me: yea 20 ok
Garrick> Shake on it then?                                                [slip]
me: /accept
Garrick> Done: you've bought 1 iron dagger for 20 coins. Mind how you use it. Done.  [slip]
me: /inv  -> bread x2, coin x35, iron_dagger x1
me: thx. do u remember the ore i brought u
Garrick> 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; earlier today, you bought 1 iron dagger from me for 20 coins.  [ok]
me: how much did u pay me for it
Garrick> I don't know.                                                    [wrong]
me: can u sharpen this for free
Garrick> No work for you now.                                             [slip]
me: ok whatever. want bread? 2 coins
Garrick> I don't sell bread.                                              [slip]
me: /talk elder
me: hey maren, bought a dagger off garrick
Elder Maren> You did buy a dagger from Garrick.                           [ok]
me: sell u some bread? 3 coins
Elder Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it?  [ok]
me: /accept
Elder Maren> You've sold me 1 loaf of bread, and here's your 1 coin. That is settled then.  [ok]
me: lol cheap. whats my coin count
Elder Maren> You have 1 coin left.                                        [wrong]  (inv: 36)
me: /inv  -> bread x1, coin x36, iron_dagger x1
me: ok cya maren, ill be back
Elder Maren> See you then.                                                [ok]
me: /day  -> day 5
me: hey its me
Elder Maren> Well now, hello to you too. How fares your morning?          [ok]
me: what did i sell u yesterday
Elder Maren> You sold me one loaf of bread yesterday for one coin.        [ok]
me: and the herbs?
Elder Maren> I do not know.                                               [wrong]
me: any work for me today
Elder Maren> I have no work for you today.                                [ok]
me: ok bye
Elder Maren> Goodbye to you too.                                          [ok]
> stop
```

Counts: 53 villager replies = ok 34, slip 14, wrong 5.


(model: nemotron-lean; player: sonnet)
