# Playtest Report — Village Life Prototype

## 1. Verdict, Tag Counts, and Score

**Verdict:** Talking to Garrick and Elder Maren feels like talking to real people in short bursts—especially during straightforward trades, haggling, and casual banter—and the underlying inventory/coin mechanics worked reliably. However, the illusion breaks down whenever you ask about past events, pass messages between villagers, or ask a question that doesn't match a trade template: both NPCs regularly contradict themselves, recite memory logs like a ledger, or flat-out forget things that happened minutes or a day earlier.

- **Tag counts (59 villager replies):**
  - `[ok]`: 34
  - `[slip]`: 19
  - `[wrong]`: 6
- **Score:** **6.0 / 10** (6 wrong replies out of 59 ≈ 1 in 9.8 replies, matching "Often real, but something false about once in 10 replies").

---

## 2. What Felt Real

The best moments were when the villagers stayed grounded in their roles, pushed back on haggling, or recalled personal details naturally:

- **Firm, in-character trading and haggling:**
  - `Garrick> Bread ain't my trade, and I'm not buying it. Are you headed to the square or the gate?`
  - `Garrick> 20 coins buys you 1 iron dagger. Yes or no?` (after I tried to haggle him down to 15)
- **Remembering the player's name, backstory, and small details across days:**
  - `Garrick> Yes, I remember you: you're Sam, you fix carts, and you told me yesterday that your cart broke up the road.`
  - `Garrick> You told me you're probably going to fix your cart wheel soon, and that you're headed to Oakvale. Heading that way from the village gate?`
  - `Elder Maren> Good morning to you, Sam - glad you've finally stirred yourself. I haven't got any jobs for you today.`
- **Natural reactions to gossip about the other villager:**
  - `Garrick> She's fair and wise, though she fusses and worries too much. No work over at the elder's cottage for you right now.`
  - `Elder Maren> He does forget things, does he? I hope you're heading well, so be careful on your way.`

---

## 3. What Felt Wrong (Worst First)

1. **Garrick forgot a purchase made two minutes earlier and hallucinated a message from Maren (Day 4):**
   - **My line:** `k no worries. hey do u remember everything i bought from u so far?`
   - **Reply:** `Garrick> You brought me word from Elder Maren: "hey garrick. U get my message from maren?".`
   - **My follow-up:** `what?? i didnt ask that, i asked what i BOUGHT from u. and i never brought u word from maren, that was me asking u!`
   - **Reply:** `Garrick> You never bought anything from me today, just passed word from Maren. Is there something else you need?`
   - **What a real person would have done:** Answered what I bought ("A bundle of nails, an iron dagger, and that charcoal just now") instead of pulling an old quote of *mine* out of context and falsely claiming I hadn't bought anything today.

2. **Elder Maren forgot the destination she herself repeated twice the day before (Day 4):**
   - **My line:** `haha u dont remember the town name do u?`
   - **Reply:** `Elder Maren> Oh, I don't know the name of the town you're heading to. What's it called, then?`
   - **What a real person would have done:** Remembered "Oakvale," or at least said "Slipping my mind—starts with an O?" instead of claiming she never knew it after saying "Safe travels on your way to Oakvale" the day before.

3. **Garrick garbled stock/price state while making an offer (Day 4):**
   - **My line:** `i wanted charcoal not a horseshoe lol. how much for 2 charcoal?`
   - **Reply:** `Garrick> Nothing on charcoal though, I only have 4 coins each left. Need anything else? You can have 1 charcoal for 4 coins. Deal?`
   - **What a real person would have done:** Said "I've only got 1 charcoal left, 4 coins for it—want it?" instead of saying "Nothing on charcoal" and "4 coins each left" in the same breath as offering 1 charcoal.

4. **Garrick contradicted himself in the same sentence about messages from Maren (Days 2 & 4):**
   - **My line (Day 2):** `hey garrick. u get my message from maren?`
   - **Reply:** `Garrick> I haven't had word from Maren today, just Maren saying thanks for the nails.`
   - **My line (Day 4):** `yo garrick! still here lol. did maren tell u i said bye?`
   - **Reply:** `Garrick> No, Maren hasn't said a word, just that you said bye earlier today. What are you up to now?`
   - **What a real person would have done:** Said "Yeah, she told me you said thanks/bye" and kept straight *who* the message was from (Sam, not Maren).

5. **Stiff, ledger-like memory recitations and misread questions (not false, but immersion-breaking `[slip]`s):**
   - **My line (Day 3):** `thx! wait u paid me 20 coins for 2 herbs on day 1 and now u sell em for 5? lol good deal for me`
   - **Reply:** `Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins.`
   - **My line (Day 3):** `oakvale. btw i bought an iron dagger from garrick, think thats enough for the road?`
   - **Reply:** `Elder Maren> I don't trade in iron, and I wouldn't buy it anyway. Are you heading to Oakvale now, or are you looking for something else in Thornwick?`
   - **What a real person would have done:** Laughed off the price difference ("Well, I needed them badly then!") and answered whether a dagger is enough for the road instead of treating every item mention as a buy/sell prompt.

---

## 4. Three Changes That Would Most Improve It

1. **Fix message attribution and self-contradictions in villager-to-villager relays:** When Maren passes a message to Garrick (e.g., `Sam said thanks for the nails`), Garrick shouldn't open with "I haven't had word from Maren" and then immediately quote it, nor confuse *who* sent the message.
2. **Keep structured trade/fact memory separate from raw chat quotes (and paraphrase it):** Garrick quoted my own Day 2 line back as if it were a message from Maren, and Maren recited her transaction log verbatim ("2 days ago, you brought me..."). Separating actual transactions/facts from dialogue snippets—and prompting the model to summarize them casually—would stop both hallucinations and robotic ledger replies.
3. **Don't treat every item mention as a trade request, and clean up template-stitching:** Maren assumed mentioning an iron dagger meant I was trying to sell it, and both NPCs sometimes glued canned clauses together (`"5 coins each apiece"`, `"just none left left"`, `"I buy iron ore for 3 coins each at the outcrop by the gate"`). Checking intent before triggering trade/stock boilerplate would make conversations flow much more naturally.

---

## 5. Full Session Transcript

```text
== Garrick (village-one). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- Day 1 ---

> hey. im sam, cart broke up the road. got any work or need iron ore?
Garrick> The forge is out of ore, so I've got a job for you: bring me 3 iron ore for 15 coins - will you do it?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, thank you. Just bring me 3 iron ore when you can.  [ok]
   [Give]

> /give
   (button: give)
Garrick> Thanks, that does the job - 15 coins for it, done. Can you do anything useful with your hands?  [ok]
   (you gave iron ore; you got coins)

> yeah i fix carts n stuff, got any other jobs or u selling anything?
Garrick> Nothing else today, and I don't need a cart mended. Are you good with iron?  [ok]

> a little. hey u sell tools or nails? need to fix my wheel
Garrick> You can have 1 bundle of nails for 2 coins. Deal?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Done: you've bought 1 bundle of nails for 2 coins. Mind how you use it. Are you fixing your wheel now?  [ok]
   (you gave coins; you got bundle of nails)

> /inv
   you carry: bread x3, coin x33, healing_herb x2, nails x1

> nah later. whats the elder like, maren? got any work over there?
Garrick> She's fair and wise, though she fusses and worries too much. No work over at the elder's cottage for you right now.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> yo. im sam, just rolled in with a busted cart. u need anything done?
Elder Maren> Welcome, Sam, though I'm afraid I can't hand out work to everyone - I need you to bring me 2 healing herbs for 20 coins if you're able to. Is that something you'd be up to?  [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Good to hear, thank you. Just bring me those 2 healing herbs when you have a moment.  [ok]
   [Give]

> /give
   (button: give)
Elder Maren> Thank you kindly, Sam, I'll take these. 20 coins all settled then. How was your journey here?  [ok]
   (you gave healing herb; you got coins)

> rough tbh, lost a wheel a mile back. garrick sold me nails. hey u wanna buy some bread? got extra
Elder Maren> I could pay you 1 coin for your 1 loaf of bread. Would that do?  [ok]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> Very well then, if you're not in the market for bread, is there anything else I can help you with today?  [slip]

> nah 1 coin is too cheap lol. btw whats the deal with this village, quiet place?
Elder Maren> We've never been one for noise, Sam - we're used to the quiet here. Are you finding it peaceful, or do you miss the bustle of a bigger place?  [ok]

> too quiet tbh. hey tell garrick i said thanks for the nails if u see him, im gonna crash for the night
Elder Maren> I'll tell Garrick you said thanks for the nails when I see him. I'll be sure to pass along that thanks to Garrick next time I see him.  [slip]

--- Day 2 ---

> /day
   (Elder Maren told Garrick: Sam said thanks for the nails)
   (next day: day 2)

> mornin. got any new jobs today or anything happening?
Elder Maren> Morning to you, Sam. I'm afraid I have no jobs for you today, no new work at all.  [ok]

> k. did u talk to garrick? also got anything to sell?
Elder Maren> I passed your message to Garrick. Garrick hasn't told me anything about you.  [slip]

> u didnt answer me lol, u got anything to sell or nah?
Elder Maren> Goodness, I did answer you, if not at the moment. I have healing herbs, should you be needing them, or a loaf of bread.  [slip]

> how much for a loaf of bread?
Elder Maren> A loaf of bread is 2 coins each. Shall I sell it to you? 1 loaf of bread would be 2 coins from me. Would you like it?  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Elder Maren> Fair enough, then. Anything else you need, or are you staying right here at the well for a while?  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> hey garrick. u get my message from maren?
Garrick> I haven't had word from Maren today, just Maren saying thanks for the nails.  [wrong]

> wait what? i told maren to tell u thanks from me, not her lol. u remember me right?
Garrick> I meant I hadn't heard from Maren today. Yes, I remember you: you're Sam, you fix carts, and you told me yesterday that your cart broke up the road.  [slip]

> aight cool. u got any work today? or anything new at the forge?
Garrick> No work for you today, and nothing new at the forge - I buy iron ore for 3 coins each at the outcrop by the gate.  [slip]

> wait theres iron ore by the gate? i can go grab some or u got a pickaxe?
Garrick> You can pick it up yourself, though I don't have a pickaxe - I only buy ore for 3 coins each at the outcrop by the gate.  [slip]

> k. hey what do u even sell besides nails?
Garrick> Horseshoes, iron daggers, charcoal, and bundles of nails - what else are you needing?  [ok]

> ooh how much for an iron dagger?
Garrick> Iron dagger is 20 coins each. 1 iron dagger, 20 coins. Want it?  [ok]
   [Accept] [Decline]

> 20?! thats steep man, how bout 15?
Garrick> 20 coins buys you 1 iron dagger. Yes or no?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Done: you've bought 1 iron dagger for 20 coins. Mind how you use it. Now, what are you working on next?  [ok]
   (you gave coins; you got iron dagger)

> /inv
   you carry: bread x3, coin x33, nails x1, iron_dagger x1

> prolly gonna fix my cart wheel soon. hey u ever heard of a place called oakvale? thats where im headed
Garrick> Never heard of it, no. Are you headed there to fix your cart wheel soon?  [ok]

> nah gotta fix it here first lol. anyways see ya tomorrow
Garrick> Right, you'll fix it here first. See you tomorrow, then.  [ok]

--- Day 3 ---

> /day
   (next day: day 3)

> yo garrick. wheel is finally fixed!! u got any new work today?
Garrick> Good to see you. I've no new work for you right now, are you heading out anywhere?  [ok]

> yeah heading out soon. btw remember where i said i was headed?
Garrick> You told me you're probably going to fix your cart wheel soon, and that you're headed to Oakvale. Heading that way from the village gate?  [ok]

> yup! hey u wanna buy 2 loaves of bread? got extra for the road
Garrick> Bread ain't my trade, and I'm not buying it. Are you headed to the square or the gate?  [ok]

> the square first, gonna say bye to maren. u need anything told to her?
Garrick> No, I don't need anything told to her today. Have a good time in the square, Sam.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> hey maren. fixed my cart wheel finally! got any jobs today?
Elder Maren> Nothing for you today, I'm afraid. Still, I'm glad to hear you got that wheel fixed up - what are you heading to next?  [ok]

> oakvale. btw i bought an iron dagger from garrick, think thats enough for the road?
Elder Maren> I don't trade in iron, and I wouldn't buy it anyway. Are you heading to Oakvale now, or are you looking for something else in Thornwick?  [slip]

> im not trying to sell it to u lol, i asked if its enough to keep me safe on the road!
Elder Maren> Sir, Thornwick is a small village, and I'm no expert in self-defense, though I've known Garrick since he was a boy. Are you going to Oakvale, or just passing through?  [slip]

> yeah im going to oakvale, just passing thru. hey u know any healing herbs i should buy for the trip?
Elder Maren> Healing herb are usually good for a long trip; they cost 5 coins each apiece if you'd like to buy them here. Is there anything else I can help you with before you leave? 1 healing herb would be 5 coins from me. Would you like it?  [slip]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. Safe travels on your way to Oakvale.  [ok]
   (you gave coins; you got healing herb)

> thx! wait u paid me 20 coins for 2 herbs on day 1 and now u sell em for 5? lol good deal for me
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins.  [slip]

> ok?? u sound like a ledger lol. anyway im gonna crash one more night before leaving, tell garrick i said bye if u see him
Elder Maren> I'll tell Garrick you said bye when I see him. Goodbye to you, Sam.  [ok]

--- Day 4 ---

> /day
   (Elder Maren told Garrick: Sam said bye)
   (next day: day 4)

> hey maren, still here lol, overslept. u got any jobs today?
Elder Maren> Good morning to you, Sam - glad you've finally stirred yourself. I haven't got any jobs for you today.  [ok]

> k. hey did garrick say anything back when u told him bye?
Elder Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. No, Garrick hasn't spoken to me about it yet.  [slip]

> aight. hey u got any gossip or news bout thornwick?
Elder Maren> No gossip or news from Thornwick at the moment, I'm afraid. How are you getting on today?  [ok]

> doing good, just grabbing my stuff. gonna go say hey to garrick before i actually leave
Elder Maren> Well, I'll leave you to it then. Take care now.  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> yo garrick! still here lol. did maren tell u i said bye?
Garrick> No, Maren hasn't said a word, just that you said bye earlier today. What are you up to now?  [wrong]

> bro u always say she hasnt said a word and then literally say what she told u lol
Garrick> My word, I didn't mean that - I have no news from her either, have you? What are you up to now?  [slip]

> nah. hey u got any charcoal or horseshoes? maybe ill grab some charcoal before i head out
Garrick> 8 coins buys you 1 horseshoe. Yes or no?  [slip]
   [Accept] [Decline]

> /decline
   (button: decline)
Garrick> Fine, nothing changes hands then. Got anything else you need?  [ok]

> i wanted charcoal not a horseshoe lol. how much for 2 charcoal?
Garrick> Nothing on charcoal though, I only have 4 coins each left. Need anything else? You can have 1 charcoal for 4 coins. Deal?  [wrong]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, done: you've bought 1 charcoal for 4 coins. Mind how you use it. Anything else you need before you head out?  [ok]
   (you gave coins; you got charcoal)

> /inv
   you carry: bread x3, coin x24, healing_herb x1, nails x1, iron_dagger x1, charcoal x1

> /time
   (it is now midday)

> oh damn its midday already. hey u got any more charcoal or was that the last one?
Garrick> No more charcoal, just none left left of charcoal, so you're out of luck. Need anything else before you head out?  [slip]

> k no worries. hey do u remember everything i bought from u so far?
Garrick> You brought me word from Elder Maren: "hey garrick. U get my message from maren?".  [wrong]

> what?? i didnt ask that, i asked what i BOUGHT from u. and i never brought u word from maren, that was me asking u!
Garrick> You never bought anything from me today, just passed word from Maren. Is there something else you need?  [wrong]

> dude i literally bought 1 charcoal from u for 4 coins like 2 mins ago!! check ur coin pouch lol
Garrick> You bought 1 charcoal from me for 4 coins earlier today. Anything else you need?  [slip]

> smh. alright im actually leaving for real this time, cya garrick
Garrick> See you around.  [ok]

> /talk elder
   (you walk over to Elder Maren)

> hey maren, garrick is losing his mind lol. he forgot i just bought charcoal from him
Elder Maren> He does forget things, does he? I hope you're heading well, so be careful on your way.  [ok]

> btw u remember my name and where im headed? just checking if ur memory is better than his lol
Elder Maren> Indeed, Sam, and I recall you're headed that way - be careful out there.  [slip]

> haha u dont remember the town name do u?
Elder Maren> Oh, I don't know the name of the town you're heading to. What's it called, then?  [wrong]

> oakvale lol. i told u yesterday! anyway im actually out now, take care maren
Elder Maren> Take care, Sam - be safe on your journey.  [ok]

> /stop
(game over)
```


(model: village-one; player: gemini)
