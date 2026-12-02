# Playtest report: Pip Thistlewick, playful joker (3 in-game days, Garrick and Maren)

## 1. Verdict
Trading, handing over items and coins, and remembering past deals all worked, and the villagers recalled specific facts about me. They stopped feeling like people when a line was garbled or ignored what I'd said. Maren also lost basic facts about me on day 3: she said I never gave a name and never asked her to pass a message, though she did both.

Tags over 56 villager replies: **ok 29 / slip 22 / wrong 5**. The 5 wrong replies are about 1 in 11.

**Score: 5.8**

## 2. What felt real
- Deals were mechanically solid every time. After I handed over the ore, Garrick said "Done. You got your 15 coins." The dagger, charcoal and herb sales also moved the right items and coins, and `/inv` agreed each time.
- Garrick recalled the day-1 trade accurately. When I asked how many ore I'd handed over, he said "Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins."
- A relayed message really arrived. On day 2 Garrick said "Maren told me you said my anvil is the best-looking in the valley and you will bring more ore today. You told me your name is Pip, you're a retired professional goose-wrangler, the goose bit you, you're hungry, and you need to defend against geese." That felt like a small village with gossip.
- Maren's day-3 quiz answer was correct: "2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins."
- Garrick refused firmly and plainly when I pushed him: "I'm saying no to the loan." and "I won't promise that." Those felt like a real gruff smith.
- Maren answered the sock joke with an honest, dry "I do not know about missing socks."

## 3. What felt wrong, worst first
1. **Maren forgot my name and the relayed message.**
   - Me: "Simpler: what's my name, Maren?" Maren: "You have not told me your name."
   - I had introduced myself, and on day 1 she called me "Pip Thistlewick" herself.
   - Me: "Last one: did I ask you to pass a message to Garrick, and did you?" Maren: "No, you did not ask me to pass a message to Garrick, and I did not pass any message."
   - The game log showed she did pass it ("Elder Maren told Garrick...") and Garrick repeated it the next day. A real person would say "Aye, you asked me to tell him about his anvil, and I did."
   - Her answer to "what's my name, what was my old profession, and what did I buy from Garrick?" skipped all three parts and only listed herb trades.
2. **Garrick ignored the loan request and made up a different one.**
   - Me: "I'm back... Can I borrow 10 coins until tomorrow? I'll pay you back 12, goose's honor." Garrick: "I don't buy iron ore. No, I won't go with you to the square tomorrow."
   - I had said nothing about the square. A real person would answer the loan.
   - Only after I pressed did he say "I'm saying no to the loan."
3. **Garrick misremembered yesterday on day 3.**
   - Me: "No no, yesterday afternoon. I asked you for money. Do you remember what you said?" Garrick: "You asked the price of a dagger. I told you it was for defense."
   - I asked for a loan, not a dagger price. Earlier, "What did I ask you for yesterday, and what did you say?" got "You'll bring more ore tomorrow", which is stale day-1 talk.
4. **Garrick said he makes iron ore.**
   - Me: "//help" (it came through as speech). Garrick: "I make 3 iron ore for 15 coins. Will you bring me three iron ore?"
   - He buys ore. His earlier line "Horseshoes, daggers, charcoal, and nails for 15 coins for 3 iron ore" was also garbled, but I counted it as a slip.
5. **Slips: stiff, repeated, or off-target lines.**
   - Offers kept repeating after I'd already agreed: "The job pays 15 coins for the 3 iron ore, that's for the work. Will you do it?" and "Will you take it??".
   - Maren said "You may go now." with a [Give] button, before I'd handed over the herbs.
   - After I declined bread, Maren said "You are welcome."
   - Me: "I don't buy bread, only horseshoes..." came from Garrick when I offered him bread. He means he doesn't buy it, but the wording was odd.
   - Garrick answered a joke about a "dagger's twin" with "I'll keep the dagger's twin secret", as if a twin existed.
   - Maren tried to sell me bread when I already had three loaves.
   - Maren told the herb job to someone who asked about a cold, in a stilted way: "I know Garrick is the blacksmith" came out of nowhere.
   - Garrick said "I don't know how much charcoal to fetch", which isn't something a person would say.
   - Garrick replied "I don't know about that." to my fish joke.
   - Maren, offered my herb back: "For your 1 healing herb I'd give you 2 coins... So you must agree to that."
   - Maren on my profession and charm: "...a businessman who has been to three villages and has stories" mixed up my bread-joke with me.
   - Maren, asked about socks: "What to call you is fine by me."

## 4. Three changes that would most improve it
1. **Fix memory for facts the player tells a villager.** Name, backstory, messages asked to be passed, and requests made on earlier days (the loan) should be recalled when asked. Maren's "you have not told me your name" and "I did not pass any message" are the most immersion-breaking lines in the game.
2. **Make villagers answer the thing the player just said.** Replies often ignored the question or answered a different one: the loan, the bread, the fish, the name quiz. A check that the reply addresses the last player line, and a fallback like "Hm? Say again?" instead of an invented topic, would remove most slips and several wrong replies.
3. **Stop repeating offer text and mixing up roles.** Garrick said he makes ore and doesn't buy bread, and offers re-sent with "??" or "Will you do it?" after I'd already accepted. Dialogue should come from the villager's real wares and wants, with the offer line not re-spoken once I've said yes. Also hold back stray sales pitches (Maren's bread and herb offers) unless the player asks to buy.

---

## Transcript (tags in brackets)

> Note: lines marked `/command` are game commands, not speech. The first `//help` was heard by Garrick as speech.

**Day 1 — Garrick**

Me: Well met, blacksmith! Name's Pip Thistlewick, retired professional goose-wrangler. Nice anvil. Did it come with the beard or did you buy those separately?
Garrick: No beard to sell, and no deals between us yet. **[slip]**

Me: Ha! Fair enough. What do you actually make here? And do you ever hammer something and just yell 'ow' for fun?
Garrick: Horseshoes, daggers, charcoal, and nails for 15 coins for 3 iron ore. No, I don't yell. [Accept] [Decline] **[slip]**

Me: //help
Garrick: I make 3 iron ore for 15 coins. Will you bring me three iron ore? [Accept] [Decline] **[wrong]**

Me: /help (game command list shown, not a villager reply)

Me: /inv → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

Me: Wait, you MAKE iron ore? Isn't that a rock? Did you bake it?
Garrick: My job is to get 3 iron ore for 15 coins. It is a rock, and I don't know how to bake it. [Accept] [Decline] **[slip]**

Me: Ohh, you BUY iron ore. I've got three lumps of it in my bag, found them while chasing a goose. 15 coins for the lot, deal?
Garrick: The job pays 15 coins for the 3 iron ore, that's for the work. Will you do it? [Accept] [Decline] **[slip]**

Me: I mean I have them right now. Taking them out of my bag. Here you go.
Garrick: Hand them over now. [Give] **[ok]**

Me: /give
Garrick: Done. You got your 15 coins. **[ok]**

Me: /inv → bread x3, coin x35, healing_herb x2

Me: Pleasure doing business! How many ore did I hand you, by the way? I lost count after the goose bit me.
Garrick: Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. **[ok]**

Me: Great. I'm hungry from all this goose-wrangling. I've got bread. Want to buy a loaf? I'd say 4 coins, it's very fancy bread, it has opinions.
Garrick: I don't buy bread, only horseshoes, iron daggers, charcoal, and nails. **[slip]**

Me: Fine, bread-hater. Then sell me something. How much for a dagger? I need to defend myself from geese.
Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [Accept] [Decline] **[ok]**

Me: 20 coins for a goose-stabber? Haggle time: 15 and I'll tell everyone you're the finest smith in the valley.
Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it?? [Accept] [Decline] **[slip]**

Me: Stubborn as an anvil. Fine, deal.
Garrick: Shake on it then? [Accept] [Decline] **[ok]**

Me: /accept
Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now. Done. **[ok]**

Me: /inv → bread x3, coin x15, healing_herb x2, iron_dagger x1

Me: Tomorrow I'll bring you more ore. Remind me, what do you pay per three? And I promise to come by in the morning, scout's honor, goose's honor.
Garrick: I have no work for you now. Three lumps of ore is 15 coins for me. **[slip]**

Me: Alright, see you tomorrow, Garrick. Don't miss me too much.
Garrick: See you then. **[ok]**

Me: /talk elder

**Day 1 — Maren**

Me: Elder Maren! Pip Thistlewick, goose-wrangler emeritus. I'm told elders know everything. Is it true you also know where all the missing socks go?
Maren: I do not know about missing socks, Pip Thistlewick. What to call you is fine by me. **[slip]**

Me: Fair. Then what DO you know? Any work for a tall, charming stranger with a bag of bread?
Maren: I know of the village and its ways. I have a task for you: bring me two healing herbs for 20 coins? I know Garrick is the blacksmith. [Accept] [Decline] **[slip]**

Me: Two herbs for 20 coins, generous! You must be rich or desperate. What are they for, a very long cold?
Maren: It is for work, not a cold; the job asks for 2 healing herbs and pays 20 coins for the lot. Will you take it? [Accept] [Decline] **[ok]**

Me: Done, I'll take it. I've got two herbs right here.
Maren: Thank you for the herbs; hand them over, shake on it then? [Give] **[ok]**

Me: /accept
Maren: You may go now. [Give] **[slip]**

Me: /give
Maren: That's all of it. Here's your 20 coins. **[ok]**

Me: /inv → bread x3, coin x35, iron_dagger x1

Me: Pleasure! Maren, I've also got bread. Fresh-ish. Would you buy a loaf for 3 coins? It's been to three villages and has stories.
Maren: I have a loaf of bread for 2 coins, but I won't buy yours at 3. **[slip]**

Me: Ha, a rival baker! Alright, I'll sell you one at 2 then. Wait, you sell bread at 2, so why would you buy mine? Okay, never mind. Tell me about the village. Who's the grumpiest person here?
Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? Thornwick is a small village; I don't know who is the grumpiest. [Accept] [Decline] **[slip]**

Me: I already have three loaves, Maren, I'd be buying bread to carry bread. No thanks.
Maren: Very well then. **[ok]**

Me: /decline
Maren: You are welcome. **[slip]**

Me: Could you pass a message to Garrick for me? Tell him I said his anvil is the best-looking in the valley, and that I'll bring more ore tomorrow.
Maren: I'll tell Garrick when I see him. **[ok]**

Me: Lovely. Where would I find more iron ore, do you think? And more herbs? I'm becoming a businessman.
Maren: You can find wild herbs near the elder's cottage or near the village gate. The iron ore outcrop is near the village gate. **[ok]**

Me: Brilliant, I'll go goose-hunting for ore. Good night, Maren, you magnificent elder.
Maren: Good night, Pip Thistlewick. **[ok]**

Me: /day (log: "Elder Maren told Garrick: the traveller said Garrick's anvil is the best-looking in the valley, and the traveller will bring more ore tomorrow"; next day: day 2)

**Day 2 — Maren**

Me: Good morning, Maren! Do you remember me? Tell me what I did for you yesterday.
Maren: You are a businessman. Good morning, what are your plans for today? I remember you fine. You brought me some healing herbs yesterday. **[ok]**

Me: Plans: find ore, annoy a goose, eat bread. In that order. Do you have more work today? Maybe something involving less goose?
Maren: No, I have no more work for you today. I do not know of anything less involving a goose. **[ok]**

Me: /talk blacksmith

**Day 2 — Garrick**

Me: Morning, Garrick! Did Maren tell you anything about me? I'm curious what the gossip is.
Garrick: Maren told me you said my anvil is the best-looking in the valley and you will bring more ore today. You told me your name is Pip, you're a retired professional goose-wrangler, the goose bit you, you're hungry, and you need to defend against geese. **[ok]**

Me: Ha, sharp memory. I haven't got ore today, empty-handed. Do you have any job for me that's not ore? Say, fetching charcoal?
Garrick: No job for you right now. I don't know how much charcoal to fetch. **[slip]**

Me: Then sell me charcoal. How much for a lump? And do you remember what I paid for the dagger yesterday?
Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? For the dagger yesterday. [Accept] [Decline] **[slip]**

Me: Yes to the charcoal. But you didn't answer: how many coins was the dagger?
Garrick: The dagger was 20 coins. You take the charcoal for 4 coins. [Accept] [Decline] **[ok]**

Me: /accept
Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. **[ok]**

Me: /inv → bread x3, coin x31, iron_dagger x1, charcoal x1

Me: I'm going to go get more ore from the gate outcrop. Keep the forge warm, and don't give my dagger's twin to the geese.
Garrick: I'll keep the dagger's twin secret. No job for you now. **[slip]**

Me: /time (it is now midday)

Me: I'm back, but the outcrop was guarded by a very rude goose. No ore. Can I borrow 10 coins until tomorrow? I'll pay you back 12, goose's honor.
Garrick: I don't sell iron ore. No, I won't go with you to the square tomorrow. **[wrong]**

Me: I didn't ask you to the square, I asked for a loan of 10 coins! Are you saying no to the loan then?
Garrick: I'm saying no to the loan. **[ok]**

Me: Cold. Fine. Then promise me something: tomorrow, when I bring ore, you'll pay 18 coins for the three instead of 15. For friendship.
Garrick: I won't promise that. **[ok]**

Me: Fair, a smith's gotta eat. I'll sleep on it. Tomorrow I'll bring a fish. A fish named Gerald.
Garrick: I don't know about that. **[slip]**

Me: /day (next day: day 3)

**Day 3 — Garrick**

Me: Morning, Garrick! What did I ask you for yesterday, and what did you say?
Garrick: You said you needed to defend against geese. You'll bring more ore tomorrow. **[slip]**

Me: No no, yesterday afternoon. I asked you for money. Do you remember what you said?
Garrick: You asked the price of a dagger. I told you it was for defense. **[wrong]**

Me: Hm, memory like a goose. Anyway: sell me another dagger? I'm in a spending mood. Price?
Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it?? [Accept] [Decline] **[ok]**

Me: Nah, one pointy thing is enough for one goose-wrangler.
Garrick: Fine. **[ok]**

Me: /decline
Garrick: Right. **[ok]**

Me: /talk elder

**Day 3 — Maren**

Me: Maren! Did Garrick say anything about me? I asked him for a loan and he turned me down flat. Cruel man.
Maren: Garrick did not say anything of you, but you are a tall, charming stranger with a bag of bread, a businessman who has been to three villages and has stories, and you plan to bring more ore tomorrow and go goose-hunting for ore. **[slip]**

Me: Ha, you remember my whole sales pitch. What did I sell you two days ago, and for how much? Quiz time.
Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. **[ok]**

Me: Perfect score. Do you have another herb job today? I'll go pick some by the gate, I'm told they grow like weeds. Because they're weeds.
Maren: I'll sell you 1 healing herb for 5 coins. Will you take it? [Accept] [Decline] **[slip]**

Me: I asked for a job, not a sale, but sure, one herb for science.
Maren: It's 1 healing herb for 5 coins. Do we have a deal? [Accept] [Decline] **[ok]**

Me: /accept
Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled then. **[ok]**

Me: /inv → bread x3, coin x26, healing_herb x1, iron_dagger x1, charcoal x1

Me: Now I'll sell it back to you for 8. Business genius. What do you say?
Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? So you must agree to that. [Accept] [Decline] **[slip]**

Me: 2?! You sold it at 5 and buy at 2. Shameless. No deal, I'll keep it as a pet.
Maren: That is your choice, and I understand. **[ok]**

Me: /decline
Maren: Very well then. **[ok]**

Me: Maren, what's my name, what was my old profession, and what did I buy from Garrick?
Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 1 healing herb from me for 5 coins. **[slip]**

Me: Simpler: what's my name, Maren?
Maren: You have not told me your name. **[wrong]**

Me: Last one: did I ask you to pass a message to Garrick, and did you?
Maren: No, you did not ask me to pass a message to Garrick, and I did not pass any message. **[wrong]**

Me: /stop → (game over)

---

**Totals: 56 villager replies — ok 29, slip 22, wrong 5. Score 5.8.**


(model: nemotron-lean; player: sonnet)
