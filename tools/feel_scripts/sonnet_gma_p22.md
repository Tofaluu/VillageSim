# Playtest report: village life prototype (Garrick the blacksmith, Maren the elder)

## 1. Verdict

The villagers have the voices of real people: short, gruff, in character, with prices that stay put. Over four in-game days the facts kept breaking, though. Deals reversed buyer and seller, quantities came out wrong, promises and messages were forgotten or denied, and the same canned line came back after I corrected it. About one reply in 3.5 contained something false.

**Counts (59 villager replies): ok 32 / slip 10 / wrong 17.**

**Score: 3.5**

## 2. What felt real

- Garrick's flat, honest shop talk: "Aye, I'm the smith. What's it you need from me?"
- "Trade's honest work, nothing more. I don't know much about what's happening in Ashbourne." A real smith wouldn't know a far-off town's smiths, and he didn't make anything up.
- Maren's "I haven't a mind for the autumn's needs just yet, and I've never met this Hedda Voss you speak of. You'd best tell her I don't know."
- Maren's "I shall have to speak with the village council to be certain of the final word. I'm afraid I can't give you a plain yes or no just yet." This is how an elder would stall.
- Garrick refusing to claim he'd heard from Maren when he hadn't, and Maren saying "Garrick hasn't told me anything about you" while the message had not yet been delivered.
- The relay worked once, overnight. The game logged "Garrick told Elder Maren: whether the village still wants barrels…". On day 2 Maren said "Yes, Garrick did bring me the word…". That felt great.
- Money and items were handled correctly when a button was involved. Nails, charcoal, ore, herbs and coins all added up in /inv (35 coins at the end, which was correct).
- Garrick's "Horseshoes are 8 coins each." and "Charcoal is 4 coins each." Prices were consistent.
- Maren on day 3: "2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins." It was correct.

## 3. What felt wrong, worst first

1. **The elder turns the deal around, twice. She also ignores my correction.**
   - Me: "Kind of you, but first…" then "Fair enough. About your herbs: I happen to have two healing herbs on me. Twenty coins for both?"
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - Me: "No no, I'm the one with the herbs. You said you'd pay me twenty coins for two. Is that still so?"
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?" (the same line again)
   - Later I said "Do you have bread to spare? I have three loaves I could trade." She answered: "I'll sell you 3 loaves of bread for 6 coins (2 each)."
   - A real person would have said "Yes, twenty coins, as I said", or "I'd rather buy bread from you."

2. **Messages and promises were dropped or denied.**
   - The game log said "Elder Maren told Garrick: pass thanks … no hoops after all". On day 4 I asked "Any word from Maren for me?" and Garrick said "Morning. No, she hasn't said a word to me." When I asked again: "No word on the hoops. She didn't mention the nails neither."
   - A person would have said "Aye, she said you'll not need the hoops."
   - On day 3 I asked Garrick: "It's day three. When did I say I'd come back, and what did I ask you to do?" He answered: "As for a job, there's nothing between us."
   - Maren on day 2 said: "You might expect a word by the end of the week." On day 3 she said "I've no idea when they'll have an answer", and then: "I don't recall saying that."
   - A person would have remembered saying it.

3. **Quantities and the thing I asked for went wrong.**
   - I agreed to "two bundles of nails" and Garrick confirmed "Two bundles of nails will be 2 coins each." After /accept: "I've sold you 1 bundle of nails for 2 coins". Only one bundle changed hands.
   - I said "all three" iron ore, nine coins. He answered "For your 1 iron ore I'd give you 3 coins. Will you sell it??" twice. A person would have said "All three? Nine coins then."
   - I said "Actually, Garrick, could you sell me the nails back? No, wait, never mind. Do you have any horseshoes? How much?" and he offered: "I'll sell you 1 bundle of nails for 2 coins. Will you take it?" The thing I cancelled was the thing I got.

4. **Garrick got stuck when I tried to pay for the second bundle.**
   - Me: "Yes, here you go, another 2 coins."
   - Garrick: "I don't buy nails. I only sell 'em." He said the same line again after my correction, and then, after /give: "I didn't ask you for anything. You're paying for the nails, and that's settled." A person would have just taken the coins, or said "Ah, one more? Right."

5. **He misheard the first request, and his stock claims contradicted each other.**
   - Me: "She needs a dozen barrel hoops, iron. Do you have them, and what would you charge for the dozen?"
   - Garrick: "I don't sell iron ore, but I pay 3 coins each for it. I've got no barrel hoops here."
   - Day 2, charcoal: "I don't have a sack of charcoal for you. I only sell what I've got in stock." But day 1 he had listed charcoal as something he sells, and a moment later: "Charcoal is 4 coins each."

6. **Plans were invented.** Maren said "I will meet you at the well tomorrow morning so we can walk there together." I had agreed to nothing like that. The next day she insisted: "You've come to meet me here at the well now, as we'd agreed."

7. **Slips (true, but stiff).**
   - Answers repeated like a template. "Yesterday, you bought 1 bundle of nails from me for 2 coins and you bought 1 bundle of nails from me for 2 coins." This was appended to unrelated answers three times.
   - "Garrick: I passed your message to Maren. Maren hasn't told me anything about you. Aye, I spoke to her." This is a clumsy sentence.
   - "Will you take it? Do you want it?" and "Will you sell it??" read like machine output.
   - Maren's "foggy memory for the exact count of coins from those days" when it had been two days.
   - Offers kept showing [Accept]/[Decline] buttons on replies that had no offer in them.

## 4. Three changes that would most improve it

1. **Fix the offer and trade logic so it follows who has what and what was agreed.** The villager must not flip buyer and seller when the player says "I have X". It must keep the agreed quantity (two bundles means two bundles). It must respond to a player's own offer ("all three ore", "here are 2 coins") instead of repeating its last offer line verbatim.
2. **Make memory of the conversation and of delivered messages reliable.** When the game log says a message was passed on, the villager should know it and report it. A villager should not deny a promise made yesterday. The same goes for facts it stated about its own stock (charcoal). Feed the last day's conversation and the message log into the prompt, and give priority to the facts a villager has already stated.
3. **Stop villagers inventing commitments, and stop them reciting history.** They should not create plans such as the well meeting, or the "job" with Garrick. Questions that need a summary ("what did I buy?") should get a natural one-line answer, not a re-run of the same sentence tacked onto every other reply. Offer buttons should appear only when a real offer is on the table.

---

## Transcript (with tags)

Note: I ran the first "say /help" in parallel with another command and it got spoken as "//help", so one reply is to that.

```
> Good morning! Are you Garrick the smith? My master Hedda Voss, the cooper in Ashbourne, sent me. I'm Pell, her apprentice.
Garrick> Aye, I'm the smith. What's it you need from me?                       [ok]

> She needs a dozen barrel hoops, iron. Do you have them, and what would you charge for the dozen?
Garrick> I don't sell iron ore, but I pay 3 coins each for it. I've got no barrel hoops here.   [wrong] (misheard; "ore")

> //help (spoken)
Garrick> I ain't got no barrel hoops in stock. I only sell horseshoes, daggers, charcoal, and nails.   [ok]

> /help  -> command list
> /inv   -> iron_ore x3, bread x3, coin x20, healing_herb x2

> Oh, no hoops? I meant hoops, not ore. Well, my master also wanted a pound of nails. How much are the nails?
Garrick> I don't have any hoops. A bundle of nails is 2 coins.                  [ok]

> Fair. I'll take two bundles of nails then.
Garrick> Two bundles of nails will be 2 coins each. Do you agree to that?       [ok]

> /accept
Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now.       [wrong] (agreed two, got one)

> /inv -> coin x18, nails x1

> Hm, I asked for two bundles, I only got one. Can I have the other one too?
Garrick> That'll be another 2 coins for the second bundle.                      [ok]

> Yes, here you go, another 2 coins.
Garrick> I don't buy nails. I only sell 'em.                                    [wrong]

> I'm paying you, not selling. 2 coins for the second bundle of nails.
Garrick> I don't buy nails. I only sell 'em.                                    [wrong]

> /give
Garrick> I didn't ask you for anything. You're paying for the nails, and that's settled.   [wrong]

> Could I buy one more bundle of nails, please?
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it? Do you want it?   [ok]

> /accept
Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now.       [ok]

> Thanks. I also need a message passed on. Could you ask Maren the elder whether the village still wants barrels this autumn? My master wants to know.
Garrick> I'll tell Maren when I see her.                                        [ok]

> Also, how's the smithing trade here? My master says Ashbourne's smiths have gone soft.
Garrick> Trade's honest work, nothing more. I don't know much about what's happening in Ashbourne.   [ok]

> I'll come back tomorrow morning to see if you've got word from Maren. Does that suit you?
Garrick> That suits me. Come back then.                                          [ok]

> /talk elder

> Good day, Elder Maren. I'm Pell, apprentice to Hedda Voss the cooper of Ashbourne. She sent me with some errands.
Maren> Good day to you, Pell. I have a task for you if you're looking for work; I need two healing herbs brought to me, and I'll give you twenty coins when you do.   [ok]

> Kind of you, but first: my master wants to know if the village still needs barrels this autumn. What should I tell her?
Maren> I haven't a mind for the autumn's needs just yet, and I've never met this Hedda Voss you speak of. You'd best tell her I don't know.   [ok]

> Fair enough. About your herbs: I happen to have two healing herbs on me. Twenty coins for both?
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?   [wrong]

> No no, I'm the one with the herbs. You said you'd pay me twenty coins for two. Is that still so?
Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?   [wrong]

> /decline
Maren> That is well and good. It's a long day ahead, and there is no sense in fussing over matters that aren't settled.   [slip]

> Maren, I'll hand you the two healing herbs now for your twenty coins, as you first offered.
Maren> That would be a great help to me. Go ahead and hand them over, and I shall see to it that you have your twenty coins.   [ok]

> /give
Maren> That's all of it. Here's your 20 coins. Thank you, that is very kind of you.   [ok]

> /inv -> iron_ore x3, bread x3, coin x36, nails x2

> Pleasure. Now, Garrick the smith said he'd mention my master's barrel question to you. Also, do you know if anyone in the village makes iron barrel hoops?
Maren> Garrick hasn't told me anything about you. I haven't heard a word from Garrick about your master's barrels.   [ok] (true at that time; did not answer the hoops question)

> Ah, he may not have found you yet. I'll go and ask him tomorrow. Do you have bread to spare? I have three loaves I could trade.
Maren> I'll sell you 3 loaves of bread for 6 coins (2 each). Will you take them?   [wrong]

> /decline
Maren> I understand. There is no harm in a simple no, and we shall leave it as it is.   [ok]

> Tell me, Maren, how long have you been elder here? My master says the village is old.
Maren> I've been the elder for forty years now. It's a long time, but the village has seen many years before me.   [ok]

> I'll come see you again tomorrow, Maren, after I've spoken with Garrick.
Maren> I shall look forward to seeing you again. I will meet you at the well tomorrow morning so we can walk there together.   [wrong] (invented plan)

> /day
  (Garrick told Elder Maren: whether the village still wants barrels this autumn for Pell's master)
  (next day: day 2)

> Good morning, Maren. Did Garrick pass on my master's question?
Maren> Good morning to you. Yes, Garrick did bring me the word about whether the village still wants barrels this autumn for your master.   [ok]

> Good. And what's the answer for my master?
Maren> I shall have to speak with the village council to be certain of the final word. I'm afraid I can't give you a plain yes or no just yet.   [ok]

> When might the council answer? I'll need to tell my master when to expect it.
Maren> They usually gather once a week to discuss such matters. You might expect a word by the end of the week, if the gods are kind.   [ok]

> Then I'll tell her end of the week. By the way, you said yesterday we'd meet at the well. Did you want something there?
Maren> You've come to meet me here at the well now, as we'd agreed. I did not have anything specific to ask of you.   [slip]

> /talk blacksmith

> Morning, Garrick. I'm back as I said. Did you speak to Maren?
Garrick> I passed your message to Maren. Maren hasn't told me anything about you. Aye, I spoke to her.   [slip]

> Good. How many bundles of nails did I buy off you yesterday, and what did they cost?
Garrick> Yesterday, you bought 1 bundle of nails from me for 2 coins and you bought 1 bundle of nails from me for 2 coins.   [slip] (true, clumsy)

> So two bundles, four coins in all. Right. Master also wants charcoal. What's a sack of it?
Garrick> I don't have a sack of charcoal for you. I only sell what I've got in stock.   [wrong] (he listed charcoal as stock)

> Yesterday you said you sell charcoal. Is it out of stock, or what's the price per piece?
Garrick> Charcoal is 4 coins each. Yesterday, you bought 1 bundle of nails from me for 2 coins and you bought 1 bundle of nails from me for 2 coins.   [slip]

> Alright, one charcoal then.
Garrick> Shake on it, then? That'll be 4 coins.                                  [ok]

> /accept
Garrick> I've sold you 1 charcoal for 4 coins, and it's yours now. That's settled.   [ok]

> Actually, Garrick, could you sell me the nails back? No, wait, never mind. Do you have any horseshoes? How much?
Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it?          [wrong]

> /decline
Garrick> Horseshoes are 8 coins each.                                            [ok]

> Too dear for me. You mentioned buying iron ore at 3 coins each. I have three pieces. Will you take them?
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it??            [slip]

> All three, please, not just one. Nine coins for the three.
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it?             [wrong] (ignored the correction)

> /accept
Garrick> You've sold me 1 iron ore, and here's your 3 coins. Done.               [ok]

> Good. How many iron ore do I have left, do you think? And do you remember my master's name?
Garrick> I don't know how many pieces you have left. Your master's name is Hedda Voss.   [ok]

> Right. Sell you the other two ore at 3 each as well?
Garrick> For your 2 iron ore I'd give you 6 coins (3 each). Will you sell them? For those two.   [ok]

> /decline
Garrick> Fair enough. Let me know if you change your mind.                       [ok]

> Tomorrow I'll come back at noon to check on hoops. Could you ask if anyone around makes them? Noon, remember.
Garrick> I'll ask Maren if anyone around makes hoops. I'll see her and let you know.   [ok]

> /day
  (Garrick told Elder Maren: does anyone around make hoops?)
  (next day: day 3)

> Morning Garrick. It's day three. When did I say I'd come back, and what did I ask you to do?
Garrick> As for a job, there's nothing between us.                               [wrong]

> Not a job. I asked you to find out about hoops from Maren. Did you?
Garrick> You said you'd be back at noon to see if I had news. I haven't seen any hoops.   [slip]

> /talk elder

> Morning, Maren. Garrick said he'd ask you whether anyone nearby makes barrel hoops. What did he say, and what's your answer?
Maren> Garrick told me whether the village still wants barrels this autumn for your master, and if anyone around makes hoops. I don't know of anyone who makes them.   [ok]

> Do you remember what I did for you on my first day? And what you paid me?
Maren> You told me you were an apprentice to Hedda Voss the cooper. You brought me two healing herbs for me.   [slip]

> And what did you pay me for them?
Maren> I'm afraid I've a bit of a foggy memory for the exact count of coins from those days. I'm sure we settled it fairly enough when you finished the task.   [slip]

> Twenty coins, as I recall. Now, when did you say the council would answer on the barrels?
Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. As for the council, I've no idea when they'll have an answer for you.   [wrong] (she had said end of the week)

> Yesterday you told me the council meets weekly and I might hear by the end of the week. Is that still so?
Maren> I don't recall saying that. I haven't any news from the council to give you.   [wrong]

> Never mind. I'll tell my master it's undecided. Do you have anything else I can do for you today? I'm short on coin.
Maren> I have no other work for you today, I'm afraid. I'm sorry to hear your coin is running low.   [ok]

> Please pass my thanks to Garrick for the nails, and tell him I'll take no hoops after all, my master will find them elsewhere.
Maren> I'll tell Garrick when I see him.                                         [ok]

> /day
  (Elder Maren told Garrick: pass thanks to Garrick for the nails, and tell Garrick Pell will take no hoops after all, Pell's master will find them elsewhere)
  (next day: day 4)

> /talk blacksmith

> Morning Garrick. Any word from Maren for me?
Garrick> Morning. No, she hasn't said a word to me.                              [wrong] (the game says she did)

> Nothing about hoops, or thanks for the nails?
Garrick> No word on the hoops. She didn't mention the nails neither.             [wrong]

> Then I'll say it myself: thanks for the nails, and forget the hoops, my master will find them elsewhere.
Garrick> Three days ago, you bought one bundle of nails from me for two coins and you bought another bundle of nails from me for two coins.   [slip]

> Yes, I know. Well, farewell Garrick, my master will hear good things of you.
Garrick> Farewell. Get going then.                                               [ok]

> /inv -> iron_ore x2, bread x3, coin x35, nails x2, charcoal x1
> stop
```

Tally: 59 replies. ok 32, slip 10, wrong 17.
