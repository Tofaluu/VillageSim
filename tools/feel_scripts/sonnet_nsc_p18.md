# Playtest report: Jax (fast, casual typer), 4 in-game days, Garrick and Maren

## 1. Verdict
Deals and memory held up well, and I was never cheated or given the wrong items. Garrick recalled every purchase across days with correct counts and days. Talk was thin and sometimes stiff: odd non-sequiturs, stale Accept/Decline buttons, and a villager who forgot a fact I'd just told them. Only one reply was clearly false, but 15 slips in 52 replies kept it from feeling fully human.

Tags (52 villager replies): **ok 36 / slip 15 / wrong 1**
Score: **8.0**. One wrong in 52 replies is better than 1 in 30. I held it at 8 because the slips were frequent.

## 2. What felt real
- Garrick's memory, day 4: "3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins; 2 days ago, you bought 1 charcoal from me for 4 coins; yesterday, you bought 3 bundles of nails from me for 6 coins." Every item, price and day was right.
- Stock honesty: "Got only one charcoal, I've only 1 charcoal left, not 2; that's 4 coins for it." It corrected my quantity instead of selling something he didn't have.
- Garrick refused things he doesn't deal in: "I don't sell herbs." and "I don't sell iron ore. I don't know what you mean by flip it." This felt like a person with a trade.
- Maren recalled the job when I asked directly: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
- Garrick's gruff voice: "'yo' back. who are you?" and "'Sup. Need anything?"
- The give/accept flow worked and the inventory always matched what was said: ore for 15 coins, herbs for 20 coins, dagger, charcoal, nails, bread.

## 3. What felt wrong, worst first
1. **Wrong about me.**
   - Me: "im jax, just got into town. what do you make here"
   - Garrick: "you're from town. i make shoes and iron things here."
   - He flipped what I said. He repeated it on day 2 with "You're Jax, from town, and you just got into town." (slip: self-contradictory.) A real person would say "new in town, huh?"
2. **Stale buttons and a mismatched reply.**
   - Maren said "I look after the village. What brings you to Thornwick?", "It is just a small village." and "See you then." with [Accept][Decline] buttons still showing, though no offer was open.
   - Earlier I'd asked "what do u do as elder". The question about Thornwick also came after I'd already said where I was from.
3. **Non-sequiturs after a deal.**
   - After I accepted the ore job, Garrick said "can you do anything useful with your hands?" A real smith would say "good, bring it over."
   - Maren said "You may have your payment." before I'd handed over the herbs.
4. **Contradiction on work.**
   - Me: "garrick said ore is by the gate. u need anything?"
   - Maren: "No, I do not need anything."
   - Two lines later she offered me a 20-coin herb job.
5. **Maren's forgotten context.**
   - Me: "what did we do yesterday"
   - Maren: "Your name is Jax, and you are kidding about asking for two more loaves."
   - She dodged the real answer (the herb deal) and made up a framing. She got it right only when I pushed: "i mean the herbs."
   - Me: "ok sell her the other 2 too". She hadn't heard me say 3 loaves earlier. Her "Shake on it, then?" implied a 3-loaf deal, but only 1 loaf sold.
6. **Garrick ignored my news.**
   - Me: "maren paid me 20 for herbs"
   - Garrick: "I don't trade in herbs." A person would say "good for you."
   - Maren answered my dagger-price remark with "I do not know about that. Whether the forest road to the south treated you kindly?" This was off-topic and oddly phrased.
7. **Command mishap.** "//help" was heard as speech. Garrick said "i ain't got no help to give." That was my shell, not the game. "/help" worked.
8. **Rambling questions.** "i don't know nothing 'bout bread." and "I don't know how much coin you have." are fine but evasive when I asked a casual question.

## 4. Three changes that would most improve it
1. **Fix the state of the buttons.** Show Accept/Decline only when an offer is actually open. Don't tie them to ordinary chat lines.
2. **Keep what the player says about themselves.** Don't flip it ("from town" vs "just got into town"). Let each villager's recall of yesterday cover the deal events the way Garrick's does. Maren's recall should work without a pointed prompt. Cross-villager news ("Maren paid me") should be acknowledged.
3. **Keep reactions in order.** After a deal is accepted, the villager should react to it ("good, bring it over") and not ask random questions. Avoid saying "you may have your payment" before the exchange. Don't say "I need nothing" and then offer a job. Make the villager's offered quantity match what was agreed.

---
## Transcript (tags in brackets)

```
> start blacksmith
Garrick> 'yo' back. who are you?                                          [ok]
(me: //help, heard as speech)
Garrick> i ain't got no help to give.                                     [slip]
/help -> command list shown
/inv -> iron_ore x3, bread x3, coin x20, healing_herb x2
me: im jax, just got into town. what do you make here
Garrick> you're from town. i make shoes and iron things here.             [wrong]
me: any work going?
Garrick> Bring me 3 iron ore for 15 coins you do it? [Accept][Decline]    [slip]
me: i got 3 ore on me already lol. 15 coins ok
Garrick> Thanks for the 3 iron ore hand them over and i'll pay you 15 coins. [Give]   [ok]
/accept
Garrick> can you do anything useful with your hands? [Give]               [slip]
/give
Garrick> That's all of it. Here's your 15 coins. thanks.                  [ok]
/inv -> bread x3, coin x35, healing_herb x2
me: nice. whats the bread worth to you
Garrick> i don't know nothing 'bout bread.                                [slip]
me: got any healing stuff? i got herbs
Garrick> i don't sell herbs.                                              [ok]
me: what do you sell
Garrick> I sell horseshoe for 8 coins each; iron dagger for 20; charcoal for 4; bundle of nails for 2.   [ok]
me: ill take a dagger
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it? [Accept][Decline]   [ok]
/accept
Garrick> I've sold you 1 iron dagger for 20 coins, and it's yours now.    [ok]
/inv -> bread x3, coin x15, healing_herb x2, iron_dagger x1
me: cool. anything else need doing? need more ore?
Garrick> i don't need ore right now. i don't know if i need more.         [ok]
me: where do i get ore
Garrick> near the village gate.                                          [ok]
/day -> day 2
me: morning garrick
Garrick> Morning. Need anything?                                         [ok]
me: remember me?
Garrick> Yeah. You're Jax, from town, and you just got into town.        [slip]
me: what did i buy off u yesterday
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins.   [ok]
me: ok ill go find ore at the gate. can i sell u some nails back? kidding. buy 2 charcoal
Garrick> Got only one charcoal, I've only 1 charcoal left, not 2; that's 4 coins for it. [Accept][Decline]   [ok]
/accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. Done.  [ok]
/inv -> bread x3, coin x11, healing_herb x2, iron_dagger x1, charcoal x1
/talk elder
me: hi im jax
Maren> Hello.                                                            [ok]
me: garrick said ore is by the gate. u need anything?
Maren> No, I do not need anything.                                       [ok]
me: whats the village like
Maren> It is a small village.                                            [ok]
me: any jobs around? i need coin
Maren> I need two healing herbs brought to me for twenty coins. Will you? [Accept][Decline]   [ok]
me: what do u do as elder
Maren> I look after the village. What brings you to Thornwick? [Accept][Decline]   [slip]
me: got 2 herbs on me. deal
Maren> Thank you. Please give them to me. [Give]                          [ok]
/accept
Maren> You may have your payment. [Give]                                  [slip]
/give
Maren> That's all of it. Here's your 20 coins. I am grateful.             [ok]
/inv -> bread x3, coin x31, iron_dagger x1, charcoal x1
me: thx. btw garrick sold me a dagger, 20 coins. pricey?
Maren> I do not know about that. Whether the forest road to the south treated you kindly?   [slip]
me: do u want some bread
Maren> For your 1 loaf of bread I'd give you 1 coin. Will you sell it? [Accept][Decline]   [ok]
me: whats thornwick known for
Maren> It is just a small village. [Accept][Decline]                      [slip]
me: i got 3 loaves. 1 coin each fine
Maren> Shake on it, then? [Accept][Decline]                               [slip]
/accept
Maren> You've sold me 1 loaf of bread, and here's your 1 coin.            [ok]
/inv -> bread x2, coin x32
me: ok sell her the other 2 too
Maren> For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them? [Accept][Decline]   [ok]
me: can u sell me 2 more loaves? kidding. gotta go. see u tmrw
Maren> See you then. [Accept][Decline]                                    [slip]
/day -> day 3
me: hey maren its jax
Maren> Hello.                                                            [ok]
me: what did we do yesterday
Maren> Your name is Jax, and you are kidding about asking for two more loaves.   [slip]
me: i mean the herbs. did i bring u herbs
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [ok]
me: sell u my 2 loaves, 1 each
Maren> For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them? [Accept][Decline]   [ok]
/accept
Maren> You've sold me 2 loaves of bread, and here's your 2 coins (1 each). That is settled then.   [ok]
/inv -> coin x34, iron_dagger x1, charcoal x1
me: got any more work?
Maren> No, I have no more work for you now.                               [ok]
me: what does garrick need, u know?
Maren> Garrick hasn't told me anything about you. I don't know what Garrick needs.   [slip]
me: where's the gate ore exactly
Maren> Why do you ask about the ore?                                      [slip]
/talk blacksmith
me: yo garrick, back. maren paid me 20 for herbs
Garrick> I don't trade in herbs.                                          [slip]
me: got any work today
Garrick> None for you today.                                              [ok]
me: what did i buy from u
Garrick> 2 days ago, you brought me 3 iron ore ... dagger for 20 coins; yesterday, you bought 1 charcoal from me for 4 coins.   [ok]
me: how much coin do i have
Garrick> I don't know how much coin you have.                             [ok]
me: buy 3 nails
Garrick> I'll sell you 3 bundles of nails for 6 coins (2 each). Will you take them? Take 'em? [Accept][Decline]   [ok]
/accept
Garrick> I've sold you 3 bundles of nails for 6 coins (2 each), and it's yours now. Done.   [ok]
/inv -> coin x28, iron_dagger x1, charcoal x1, nails x3
me: sell me back an iron ore? i want to flip it
Garrick> I don't sell iron ore. I don't know what you mean by flip it.    [ok]
me: ok forget it. later
Garrick> See you later.                                                  [ok]
/day -> day 4
me: garrick whats up
Garrick> 'Sup. Need anything?                                            [ok]
me: what did i get from u so far
Garrick> 3 days ago, you brought me 3 iron ore ... yesterday, you bought 3 bundles of nails from me for 6 coins.   [ok]
> stop
```

Totals: 52 villager replies. ok 36, slip 15, wrong 1.


(model: nemotron-lean; player: sonnet)
