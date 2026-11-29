# Playtest report: Pip Thistlewick, travelling cheese-taster (playful joker)

## 1. Verdict

The villagers were fairly real on the money side: coins added up, trades were exact, and Garrick recited day 1's trades correctly on day 2. Banter and memory were the weak spots. Maren forgot my name twice and denied plans she had agreed to. Garrick's job offer changed price between two sentences. Jokes mostly got flat or off-topic replies.

Tags over 56 villager replies: **ok 28 / slip 19 / wrong 9**. That is about 1 wrong reply in 6.

**Score: 4.5 / 10**

Tag notes:
- The two replies to my own shell mishap (`/inv` read as speech) are not counted.
- The tags below mark each reply as I judged it.

## 2. What felt real

- Garrick's exact recall on day 2 was the best moment:
  - "You sold me one iron ore for three coins and two iron ore for six coins, and you bought one bundle of nails for two coins."
- The inventory and coin arithmetic matched every time (20 → 21 → 47). The game moved the right items.
- Maren's job flow worked: she asked for 2 healing herbs for 20 coins, I had exactly 2, and she paid.
  - "That's all of it. Here's your 20 coins. I am grateful for your help."
- The message relay worked. Maren said "I'll tell Garrick when I see him", and the game then reported "(Elder Maren told Garrick: ...)". On day 2 Garrick said "Maren told me Brenda your hammer is welcome at the feast."
- Dry, in-character lines:
  - "I don't name my tools. Are you here to work or just passing through?"
  - "You sold me 1 iron ore for 3 coins earlier today. I don't get hit by hammers."
- Maren on day 3: "You are a cheese-taster and the cheese is still a work in progress, but you did eat it." This was a nice callback to my own joke.
- Maren, on being asked a day later about the herbs: "2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it." The date and the amount were correct.

## 3. What felt wrong, worst first

1. **Garrick's job offer changed price and then vanished.**
   - Garrick offered: "I need 3 iron ore brought to me; 15 coins when you do. Will you?" I had 3 ore in my bag.
   - Me: "Plot twist: I'm already carrying 3 iron ore... Want it?"
   - Garrick: "Yes, take it. There's no job between us, and you owe nothing."
   - Me: "Do you get the 15 coins or not?"
   - Garrick: "For your 1 iron ore I'd give you 3 coins. Will you sell it?"
   - Me: "I have THREE ore... The job was 3 ore for 15 coins. Deal?"
   - Garrick: "For your 1 iron ore I'd give you 3 coins. Will you sell it?"
   - A real person would have said "Three? Good, here's 15." The offer was withdrawn in one breath, and the same wrong line came back twice. The player lost 9 coins against the promised deal.
   - Even after I tried to hold him to it ("You said 15 coins for 3 ore a minute ago") he never answered about the 15. He said only "You sold me 1 iron ore for 3 coins earlier today."

2. **Maren forgot my name and plans repeatedly.**
   - Day 1, me: "Pip Thistlewick, cheese-taster..." Maren: "I do not know your name yet." Then: "I did not know your name until now."
   - Day 2, me: "Remember me? What was my name, and what did we plan for today?" Maren: "I do not remember your name, and we did not plan anything for today."
   - The night before, she had said "That sounds like a fine plan for tomorrow."
   - Day 3, me: "Herbs. Twenty coins. A hammer named Brenda. Ring any bells?" Maren: "I do not know." One question earlier she had answered about the cheese, and on day 2 she had recited the herb job.
   - Her memory flips between perfect and blank. A real person would say "Pip, yes, the herb fellow."

3. **Maren tried to sell me my own bread.**
   - Me: "Can I interest you in a loaf of bread as a down-payment on cheese?" Maren: "I'll sell you 1 loaf of bread for 2 coins. Will you take it?"
   - She had refused the bread earlier ("I do not need your bread"). After I declined she said "You are welcome. Did the forest road to the south treat you kindly?"

4. **Message relay repeated the old message.**
   - On day 3 I asked Maren to tell Garrick "his jokes are terrible", and she said "I will tell Garrick your jokes are terrible." That was fine.
   - Day 4, me: "Did you tell Garrick my message? What exactly did you say?" Maren: "I told him Brenda Garrick's hammer is welcome at the feast." That was the day 1 message again.
   - Garrick on day 4 said "nothing new from Maren since two days ago", which contradicts the new message.
   - The wording was also mangled: "Brenda Garrick's hammer". I had invented Brenda as the name of his hammer.

5. **Garrick's day-3 summary was wrong.**
   - Me: "What did I promise you yesterday, and what did I buy off you?"
   - Garrick: "You agreed to bring three iron ore yesterday and bought one horseshoe for eight coins."
   - I had said I would hunt for ore, which is fair enough, but I also promised cheese for everyone. He left that out and called the ore "agreed".

6. **Dodges and non-sequiturs (slips).**
   - "Nothing weird. Just work." when asked for his weirdest forge.
   - "I don't know about her." about the village elder.
   - "Work keeps me busy. She's the village elder." when asked what he likes about Maren.
   - "No joke. We have no plan." in answer to "tell me a joke, as agreed".
   - Maren: "We do not have an inn. Come, we will walk to the tavern." Then "We are close." Nothing moved, and the "inn" and "tavern" talk was confused.
   - Maren, asked what to pass to Garrick: "I do not remember anything to pass on to him."
   - Maren, asked about herb work: "A healing herb is 5 coins each." That was the price I asked about, but the offered job price had been 10 each.
   - Garrick on day 4: "Why you ask?" He also pushed "Do we have a deal?" on a dagger I had just declined, and ignored my question about the first day's trades.
   - The first reply to my greeting was a bare price list, ignoring my question about the anvil.

## 4. Three changes that would most improve it

1. **Make an open offer binding until it is accepted, declined, or clearly expires.**
   - When the player brings what a job asked for, pay the job price. Never fall back to the shop buy-price.
   - The shop fallback "For your 1 iron ore I'd give you 3 coins" also ignored that I had 3 ore.
2. **Make memory consistent.**
   - Player name, plans agreed, and messages carried should always be in the prompt once stated, as the stored memory had them. Maren denied them anyway.
   - Relayed messages should be tracked per message, and "what did you tell him" should return the latest one, with the wording intact.
3. **Answer what was asked before trade talk.**
   - Do not offer sales or jobs unless the player asked. When the player makes a joke or asks a personal question, the villager should answer in a line or two, even if only dryly.
   - Several replies read as the model grabbing the nearest trade template.

---

## Transcript (tags in brackets; commands shown as typed)

**Day 1**

> Me: Morning, Garrick! Name's Pip Thistlewick, travelling cheese-taster, third of my name. Nice anvil. Does it come in other sizes?
> Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. **[slip]**

> Me: Ha! Straight to business. I didn't ask for prices, I asked about the anvil. Do you name your hammers? I bet yours is called Brenda.
> Garrick: I don't name my tools. Are you here to work or just passing through? **[ok]**

> Me: //help (game command list shown, not a villager reply)

> Me: Bit of both! I'm passing through but my purse is as empty as a politician's promise. Got any work for a cheese-taster? I can also lift heavy things, within reason. Reasonable being a wheel of brie.
> Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? **[ok]**

> Me: /inv (shell turned it into a path, so Garrick heard it as speech)
> Garrick: I don't know what that is. Will you bring the iron ore? (not counted)

> Me: //inv → you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> Me: Iron ore, eh. Sounds heavier than brie. Where would I even find it? And 15 coins - is that a good rate or are you fleecing a cheese man?
> Garrick: Near the village gate. It is a fair rate for the work. **[ok]**

> Me: Plot twist: I'm already carrying 3 iron ore. Found it in my pocket, next to a suspicious bit of cheese rind. Want it?
> Garrick: Yes, take it. There's no job between us, and you owe nothing. **[wrong]**

> Me: Er, you take it, Garrick, I'm giving it to you. Do I get the 15 coins or not?
> Garrick: For your 1 iron ore I'd give you 3 coins. Will you sell it? **[wrong]**

> Me: I have THREE ore, not one, you cheeky anvil-botherer. The job was 3 ore for 15 coins. Deal?
> Garrick: For your 1 iron ore I'd give you 3 coins. Will you sell it? **[wrong]**

> Me: //give
> Garrick: You've sold me 1 iron ore, and here's your 3 coins. Done. **[ok]**

> Me: Three coins! Robbery, and I've been to a cheese fair. You offered 15 for three ore. I've 2 left; will you honour the job price for those?
> Garrick: For your 2 iron ore I'd give you 6 coins (3 each). Will you sell them? **[wrong]**

> Me: //decline
> Garrick: Fine. **[ok]**

> Me: You said 15 coins for 3 ore a minute ago. Now it's 3 each? Garrick, did you get hit on the head with Brenda?
> Garrick: You sold me 1 iron ore for 3 coins earlier today. I don't get hit by hammers. **[slip]**

> Me: Fair enough, Brenda is imaginary. Let me buy a bundle of nails then. Do they come in a nice ribbon?
> Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? **[ok]**

> Me: //accept
> Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. **[ok]**

> Me: //inv → iron_ore x2, bread x3, coin x21, healing_herb x2, nails x1

> Me: Lovely. I shall name them Nigel and use them to hang a portrait of myself. Garrick, be honest: what's the weirdest thing anyone's ever asked you to forge?
> Garrick: Nothing weird. Just work. **[slip]**

> Me: Come on, you're a blacksmith, not a tax inspector! A spoon for a giant? A sword for a goat? Humour me. Also, I have 2 iron ore left, want them for the 3 each?
> Garrick: For your 2 iron ore I'd give you 6 coins (3 each). Will you sell them? Agree? **[ok]**

> Me: //accept
> Garrick: You've sold me 2 iron ore, and here's your 6 coins (3 each). Done. **[ok]**

> Me: Right, I'm off to meet the elder. Any advice on her? Does she bite? Does she like cheese?
> Garrick: I don't know about her. **[slip]**

> Me: //talk elder (walked over to Elder Maren)

> Me: Elder Maren! Pip Thistlewick, cheese-taster and professional nuisance. Garrick says you bite, but he's a liar. Do you?
> Maren: I do not know your name yet. I do not bite. **[wrong]**

> Me: I just said it! Pip. Thistlewick. Third of my name. Honestly, you'd think the elder of a village would listen. What do you do around here besides looking wise?
> Maren: I did not know your name until now. I tend to look after Thornwick. **[slip]**

> Me: Thornwick! Lovely name for a village, sounds like a pickle brand. Is there anything I can do to help? I'm broke-ish, well, 29 coins, but I'm told that's broke for a cheese man.
> Maren: I have a job for you to bring me some 2 healing herbs for 20 coins. Will you do it? **[ok]**

> Me: Healing herbs? Madam, you've asked a cheese-taster who has two in his pocket. Is it a Tuesday of miracles? Take them. 20 coins, as promised.
> Maren: That's all of it. Here's your 20 coins. I am grateful for your help. **[ok]**

> Me: //inv → bread x3, coin x47, nails x1

> Me: Pleasure's mine. Would you fancy a bit of bread? I've three loaves. I'd give you one for a compliment on my hat. (I'm wearing no hat.)
> Maren: I do not need your bread. **[ok]**

> Me: Ouch, rejected by bread-law. Fine, I'll compliment YOU instead: that's a very commanding shawl. Does the village have an inn, or do I sleep in a haystack with the sheep?
> Maren: We do not have an inn. Come, we will walk to the tavern. **[slip]**

> Me: A tavern but no inn? Maren, that's the most sensible village I've ever heard of. Lead on! ...Are we there yet?
> Maren: We are close. **[slip]**

> Me: You're a wonderful liar, elder. Seriously though, where do I sleep tonight? And do you have any other work? I'm now rich in coins and poor in purpose.
> Maren: I have no other work for you now. You may stay at the tavern. **[ok]**

> Me: Tavern it is. I'll tell Garrick you said hello, he'll faint. Anything you'd like me to pass on to him? A message, a threat, a limerick?
> Maren: I do not remember anything to pass on to him. **[slip]**

> Me: Then I'll invent one: tell Garrick his hammer Brenda is welcome at the feast. Also, plan: tomorrow I'll come back with the finest cheese I can find in Thornwick. Deal?
> Maren: I'll tell Garrick when I see him. That sounds like a fine plan for tomorrow. **[ok]**

> Me: //day → (Elder Maren told Garrick: Brenda Garrick's hammer is welcome at the feast) (next day: day 2)

**Day 2**

> Me: Good morning, Maren! Remember me? What was my name, and what did we plan for today?
> Maren: Good morning. I do not remember your name, and we did not plan anything for today. **[wrong]**

> Me: Maren! I'm Pip Thistlewick. Yesterday I sold you two healing herbs for 20 coins, and I promised cheese today. You said that was a fine plan. Ouch, my heart.
> Maren: Yesterday, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it. You promised cheese today. **[ok]**

> Me: //mem (printed a very long memory dump: it knew my name Pip and the herbs job, the cheese promise)

> Me: There she is! Now, confession: the cheese is still a work in progress. Can I interest you in a loaf of bread as a down-payment on cheese? It's three days old, aged like a fine Gouda.
> Maren: I'll sell you 1 loaf of bread for 2 coins. Will you take it? **[wrong]**

> Me: //decline
> Maren: You are welcome. Did the forest road to the south treat you kindly? **[slip]**

> Me: Plot twist, you tried to sell me MY bread. Bold! I admire the hustle. Is there any work today? And have you heard from Garrick since yesterday?
> Maren: I passed your message to Garrick. Garrick hasn't told me anything about you. I have no work for you today. **[ok]**

> Me: //talk blacksmith

> Me: Garrick, you old forger! Pip is back. What did Maren pass on to you from me?
> Garrick: Maren told me Brenda your hammer is welcome at the feast. **[slip]**

> Me: Close! Brenda is YOUR hammer, I only named her. Anyway, do you remember what I sold you yesterday, and how many coins I got? Be exact, I'm a stickler.
> Garrick: You sold me one iron ore for three coins and two iron ore for six coins, and you bought one bundle of nails for two coins. **[ok]**

> Me: Perfect memory! You'd make a terrifying accountant. Any work today? I'm flush with coin but bored. Also you owe me a story about the weirdest thing you've forged.
> Garrick: Bring me a measure of 3 iron ore for 15 coins or not. **[slip]**

> Me: Ha, the same job, and I sold you all my ore yesterday. Cheeky. Sell me back some? What would you charge for 3 iron ore?
> Garrick: I don't sell iron ore I buy it for 3 coins each. **[ok]**

> Me: Fine, I'll go hunting near the village gate like a ore-sniffing pig. Back in a bit! Save me a horseshoe for luck, will you? Put my name on it.
> Garrick: Thanks. Bring me 3 iron ore. **[slip]**

> Me: //time → (it is now midday); //inv → bread x3, coin x47, nails x1

> Me: Midday already! No ore found, only a very smug goose. Sell me a horseshoe, 8 coins, as I asked. I'll pay in compliments and also coins.
> Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? **[ok]**

> Me: //accept
> Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. **[ok]**

> Me: Now I'm lucky AND broke-er. Garrick, truth: do you ever get lonely out here with only Brenda and the anvil? Tell me one thing you like about Maren.
> Garrick: Work keeps me busy. She's the village elder. **[slip]**

> Me: A man of few words, like a fence post. I'll sleep on it. Tomorrow I'm bringing cheese for everyone, that's a promise. Goodnight, Garrick!
> Garrick: Goodnight. **[ok]**

> Me: //day → (next day: day 3)

**Day 3**

> Me: Morning Garrick! Day three. What did I promise you yesterday, and what did I buy off you?
> Garrick: You agreed to bring three iron ore yesterday and bought one horseshoe for eight coins. **[slip]**

> Me: Also cheese for everyone, you forgetful anvil. Anyway, ore: I got none, the goose won. Can I just buy a bundle of charcoal instead, and you tell me a joke in return?
> Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? So just say yes or no. **[ok]**

> Me: //accept
> Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. **[ok]**

> Me: Joke time, as agreed! Go on: why did the blacksmith cross the road? I'll start laughing early to encourage you.
> Garrick: No joke. We have no plan. **[slip]**

> Me: //talk elder

> Me: Maren, my favourite elder in the whole of Thornwick! I come bearing... bread and a lucky horseshoe. The cheese was eaten by me. What do you remember about me, honestly?
> Maren: You are a cheese-taster and the cheese is still a work in progress, but you did eat it. **[ok]**

> Me: Ha, close enough! What about the herbs, what did I do for you on my first day, and what did I ask you to tell Garrick?
> Maren: Hm. Let me think on that. **[slip]**

> Me: Take your time, wise one. Herbs. Twenty coins. A hammer named Brenda. Ring any bells? Bells that Garrick could make?
> Maren: I do not know. **[wrong]**

> Me: Hm, you remembered the herbs yesterday! Do you have any work today? I'll haul anything: herbs, sheep, gossip.
> Maren: 2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it. I have no work for you today. **[ok]**

> Me: Healing herbs again? I'm out. Where do I find them? And what's the pay if I bring three?
> Maren: A healing herb is 5 coins each. **[slip]**

> Me: So you'd buy herbs at 5 each, but have no work. A woman of mystery. Anyway, I'm off to bed in the tavern. Tell Garrick I said his jokes are terrible.
> Maren: I will tell Garrick your jokes are terrible. **[ok]**

> Me: //day → (next day: day 4)

**Day 4**

> Me: Good morning! Did you tell Garrick my message? What exactly did you say?
> Maren: I passed your message to Garrick. Garrick hasn't told me anything about you. I told him Brenda Garrick's hammer is welcome at the feast. **[wrong]**

> Me: //talk blacksmith

> Me: Morning, Garrick! Heard anything from Maren about me? Anything about your jokes?
> Garrick: Morning. Why you ask? **[slip]**

> Me: Just nosy. Maren was meant to tell you your jokes are terrible. Also, I still have your horseshoe and charcoal. What's the price to buy a dagger, and would you knock off a coin for a charming man?
> Garrick: The iron dagger is for twenty coins, and nothing new from Maren since two days ago. **[ok]**

> Me: Twenty it is then, no discount for charm. I'll keep my coins for cheese. Last question: what did we trade on my first day? Total honesty.
> Garrick: It's 1 iron dagger for 20 coins, no other price. Do we have a deal? **[slip]**

(`python play.py stop` → game over.)

**Final count over 56 villager replies: ok 28 / slip 19 / wrong 9.**


(model: nemotron-3.5-bolt:e4b; player: sonnet)
