# Playtest Report — Village Life Prototype

## 1. Verdict

Talking with Garrick and Elder Maren has brief flashes of warmth and distinct personality, especially when reacting to everyday small talk or declining an inconvenient plan, so it does occasionally feel like speaking with real people rather than a pure 2. However, the illusion breaks constantly: both villagers dump raw database/ledger strings verbatim, dodge direct questions, contradict themselves within the same paragraph, and lose track of prices, item quantities, and agreed-upon jobs. Because something false happened in roughly a third of replies and both deals and item transfers went wrong multiple times, it does not sustain the feel of talking to real people.

- **Tag counts:** `ok`: 14 | `slip`: 20 | `wrong`: 16 (50 villager replies across 3 in-game days)
- **Score:** **4 / 10** (*"Something false about once in 5 replies, or the deals and items went wrong more than once."*)

---

## 2. What Felt Real

When the villagers stayed off their trade/memory boilerplate and responded to the emotional or practical situation in front of them, their voices felt distinct and believable:

- **Maren gently defending Garrick's personality (Day 1):**
  > `Elder Maren> I don't swap goods, only coins. Loaf of bread costs 2 coins each; healing herb costs 5 coins each. As for Garrick, he is a steady man who gruffs only because his hammer works hard, not because he means harm.`
  *(Even though the first half of that reply was buggy, that characterization of Garrick sounded genuinely thoughtful and elder-like.)*
- **Garrick noticing my gate and settling in character (Day 1):**
  > `Garrick> You have the horseshoe, and you paid the eight coins for it. Go on then, get back to your gate before I change my mind about selling another one later.`
  > `Garrick> Aye, see you at dawn. Don't be late, Tessa.`
- **Maren giving a grounded reason to turn down a sunrise meeting (Day 2):**
  > `Elder Maren> I will tell Garrick that message when I see him tomorrow morning. As for breakfast at the well at sunrise, I am afraid that is not a plan I can keep; I usually take my afternoon air rather than begin the day so early.`
- **Maren calling back to yesterday's spiced bread (Day 2):**
  > `Elder Maren> Very well, here are two loaves of bread for you, and these four coins settle the matter. I hope they taste as warm to your hands as the spiced ones did yesterday.`
- **Garrick showing gruff concern for Maren (Day 3):**
  > `Garrick> I don't sell ore, Tessa. Tell Maren to eat something warm if she feels queasy; that's better than worrying now.`
- **Maren's warm send-off at the end of Day 3:**
  > `Elder Maren> Goodbye, Tessa. Take care of yourself and your cat on your way home, and may your evening be warm and quiet.`

---

## 3. What Felt Wrong (Worst First)

### 1. Gifting one loaf took all three loaves, Maren denied receiving them, then admitted receiving all three the next day
- **Day 1 — My line:**
  > `Come on now, don't hold out on me—surely there's some news in Thornwick! Has anything exciting happened this week, or has Garrick been grumbling about anything? Also, I brought three loaves of fresh spiced bread in my bag; would you like one as a neighborly gift from a newcomer?`
- **Reply:**
  > `Elder Maren> The well is quiet enough that I can hear my own thoughts, so there is little news other than the usual hum of daily life. As for Garrick, he grumbles at nothing more than a stubborn piece of iron or a missing horseshoe; we do not speak often, but our nods mean 'all is well.' This bread you offer is a welcome gift, and I shall keep it for when my own hunger strikes.`
  > `(you gave loaf of bread)` *(Inventory check showed `bread x3` dropped to `0`.)*
- **Day 1 — My follow-up:**
  > `Wait a second, Maren—I just looked in my bag and all three loaves of bread are gone! I only meant to give you one loaf as a gift! Could you hand back the other two, or did they slip into your basket?`
- **Reply:**
  > `Elder Maren> You are quite right, Tessa; I did not take those loaves. You gave me one as a gift earlier, and that is all I received.`
- **Day 2 — Reply (when buying bread):**
  > `Elder Maren> I don't swap goods, only coins. For loaf of bread you'd pay 1 coins each; healing herb costs 5 coins each. Yesterday, you gave me 3 loaf of bread as a gift.`
- **What a real person would have done:** Taken only the single loaf I offered. And if three loaves had somehow ended up in her basket by mistake, a real person would have checked her basket, laughed at the mix-up, and handed two loaves back—not insisted she only got one and then casually mentioned receiving three the very next day.

### 2. Remembering personal details as a broken database dump, with false slots and immediate self-contradictions
- **Day 2 — My line:**
  > `Yes, here we are at the well! Oh, Garrick promised he'd warn you about a bold fox I saw sniffing around my cottage by the millpond last night—looks like he hasn't caught up with you yet! Say, Maren, since I'm testing how well my new neighbors know me: do you remember my cat's name, where I moved from, or how the spiced bread tasted?`
- **Reply:**
  > `Elder Maren> You told me you're from moved from (unknown); your work: testing neighbors; lives with three-legged ginger cat Marmalade in stone cottage by old millpond. We agreed yesterday to go to the well this afternoon. We are indeed at the well, just as planned.`
- **Day 3 — My line:**
  > `Alright, fair enough! Say, you've been hammering away all morning—what are you actually forging today? And speaking of my cottage, you remembered my leaky gate yesterday—do you remember anything else I told you about myself, like what I love baking or where I came from?`
- **Reply:**
  > `Garrick> I'm fixing up some tools today. As for what I know about you, you told me you're from unknown to Garrick, needs a horseshoe for your cottage door, and owns a cottage.`
- **Day 3 — My line:**
  > `Thanks, Maren! You won't believe what Marmalade did this morning—he chased a huge bullfrog right up to the edge of the millpond and got his paws soaked! Hey, before I head home for supper, let's do one last memory test: do you remember where I moved from, my cat's name, and what I used to do back home?`
- **Reply:**
  > `Elder Maren> You told me you help your aunt at the bakery and herb stall, that you moved here from somewhere, and that you have a cat named Marmalade. I don't know where you came from or what you did back home, but I am glad to see him so lively in tales of bullfrogs!`
- **Day 3 — My line:**
  > `Haha, Maren, you literally just said I helped my aunt at the bakery and herb stall, then told me you don't know what I did back home! And it's Thornfield I moved from—don't forget it! Tell me one last piece of village news before I go: how is the village healer doing with those healing herbs I brought?`
- **Reply:**
  > `Elder Maren> 2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it; earlier today, you bought 1 healing herb from me for 5 coins. You told me you're from Thornfield; your work: helping aunt at bakery and herb stall; moved here from somewhere. You are quite right, I did not know you came from Thornfield or that Marmalade was so adventurous with the bullfrogs until now.`
- **What a real person would have done:** Spoken in natural sentences without reciting raw field labels (`your work: testing neighbors`, `from moved from (unknown)`, `unknown to Garrick`), actually remembered `Thornfield` after being told repeatedly, and not contradicted what they had just said in the previous sentence (`You told me you help your aunt...` followed by `I don't know... what you did back home`).

### 3. Reversing buyer/seller roles, inverting past deals, and contradicting quoted prices
- **Day 1 — My line:**
  > `Three coins a chunk? Come on now, it's good heavy ore, and my aunt taught me never to let a bargain go too easy! How about four coins each, or eleven coins for all three? Tell you what, I'll even throw in a fresh loaf of spiced bread I baked this morning!`
- **Reply:**
  > `Garrick> I only buy ore for three coins a chunk, no more. You keep your bread and your aunt's lessons; I'll trade what I have in you don't buy loaf of bread; for iron ore you'd pay 3 coins each if you want them.`
- **Day 1 — My line:**
  > `Alright, alright, firm on prices as iron! I'll buy one horseshoe for eight coins then, for my cottage door.`
- **Reply:**
  > `Garrick> You already paid three coins for that ore back at the square, and I don't trade goods for coin or swap items with you. A horseshoe is eight coins; if you're buying one now, pay up.`
- **Day 2 — My line (after Maren just quoted 1 coin per loaf):**
  > `Aha! Caught you! Yesterday you told me you only got one loaf, and now you admit I gave you three! Good thing I'm forgiving. Alright, if bread is one coin each today, please sell me two loaves of bread for two coins!`
- **Reply:**
  > `Elder Maren> It comes to 4 coins for 2 loaves of bread. Yesterday, you gave me 3 loaf of bread as a gift.`
- **What a real person would have done:** Known whether they were buying or selling, remembered who paid whom and where (at the forge, not "back at the square"), not claimed "I don't trade goods for coin" right before demanding 8 coins for a horseshoe, and honored the 1-coin-per-loaf price they had literally just stated.

### 4. Agreeing to a job and then denying it exists
- **Day 2 — My line (after Garrick offered 15 coins for 3 iron ore on Day 1):**
  > `Ah, well, I'll have to catch her by the well this afternoon! By the way, I brought the horseshoe home and hung it up, and it got me thinking—do you even remember my cat's name, or where I moved here from? Also, I still have two chunks of iron ore in my bag; if I buy one more from you for three coins, would that count toward the three you need for fifteen coins, haha?`
- **Reply:**
  > `Garrick> I don't swap goods, only coins. A horseshoe is eight coins and ore is three; since you already sold me one yesterday at the price set, there's no deal to finish here.`
- **What a real person would have done:** Remembered offering 15 coins for 3 iron ore to fix his forge, and either asked if I had the 3 ore ready or explained that he'd already fixed it.

### 5. Garbled message relaying, frozen script loops, and time/place confusion
- **Day 1 — My line:**
  > `Back again, Garrick! Happy midday! I just had a lovely chat with Maren—she told me you're a steady man who only grumbles at stubborn iron and missing horseshoes, and that your nods mean 'all is well.' Made me smile! By the way, where around Thornwick can I find another chunk of iron ore for that three-ore job? I've got two left in my bag.`
- **Reply:**
  > `Garrick> I don't swap goods, only coins. Horseshoe costs 8 coins each; for iron ore you'd pay 3 coins each. Maren's words are enough for me; I'll be at the forge soon as promised.`
- **Day 2 — My line:**
  > `Oh, fair enough—no sunrise rush for you! Let's make it tomorrow afternoon by the well instead, then, and you can tell me what Garrick said! Goodnight, Maren!`
- **Reply:**
  > `Elder Maren> We agreed yesterday to go to the well this afternoon. And we will meet by the well again this afternoon before the sun sets; it was already the plan from yesterday, so there is no need to change a thing.`
- **Day 3 — My line:**
  > `Will do—I'll tell her to rest when I see her this afternoon! Say, didn't Maren tell you earlier that I hung your lucky horseshoe over my cottage door? And did she ask you about those three chunks of iron ore?`
- **Reply:**
  > `Garrick> I passed your message to Maren. Maren told me you hung his horseshoe over her cottage door and ask if he still wants three chunks of iron ore. 2 days ago, you sold me 1 iron ore for 3 coins.`
- **Day 3 — My line:**
  > `Good afternoon, Maren! Here I am by the well again—how's your stomach holding up? I saw Garrick at the forge, and he said to tell you to rest and eat something warm if you feel queasy! Sweet of him, isn't it?`
- **Reply:**
  > `Elder Maren> I passed your message to Garrick. Garrick told me warn me about a bold little fox sniffing around the rosemary patch by the millpond last night. Good afternoon to you, friend.`
- **What a real person would have done:** Known they were already standing at the forge; understood the difference between *this afternoon* and *tomorrow afternoon*; paraphrased gossip in natural first/second person instead of pasting raw strings (`you hung his horseshoe over her cottage door`, `told me warn me`); and not repeated the exact same morning speech verbatim three times in one day while ignoring everything just said to them.

---

## 4. Three Changes That Would Most Improve It

1. **Rewrite memory and gossip injection into natural prose instead of raw records.** Right now, villagers constantly leak system formatting verbatim (`from moved from (unknown); your work: testing neighbors`, `Garrick told me warn me...`, `you hung his horseshoe over her cottage door`, `2 days ago, you sold me 1 iron ore for 3 coins`). Giving the model clean, natural-language facts (with pronouns resolved and `unknown` fields omitted rather than printed) and instructing it to only mention memories/messages when relevant would immediately eliminate the robotic ledger dumps and pronoun tangles.
2. **Fix the trade/gift parser and keep active job & price state consistent.** Gifts must parse the *offered* quantity (`one` loaf, not `three` mentioned earlier in the sentence), and shop/quest state needs a single source of truth so a villager doesn't quote `1 coin` then charge `4 coins for 2`, reverse who is buying vs. selling, fire `"I don't swap goods, only coins"` whenever coins are mentioned, or forget a 15-coin job they gave the day before.
3. **Track conversation progress so villagers don't get stuck on yesterday's plans or repeat morning scripts.** Once an event has happened (a meeting at the well, a morning gossip exchange, a completed/superseded plan), mark it done so Maren doesn't repeat the same fox-warning block three times in one day or insist a *tomorrow* plan is *this afternoon*, and so characters acknowledge what the player just said before falling back to topic prompts.

---

## Full Transcript

### Day 1 (Starting at Garrick the Blacksmith)

`> /help`
```
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit
```

`> /inv`
```
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
```

1. **Player:** `Morning! I'm Tessa, just moved into the little stone cottage by the millpond from Thornfield. My three-legged ginger cat Marmalade already tried to chase a crow off your roof! How's business at the forge today?`
   **Garrick:** `Good morning. Business is steady enough, though I'm low on iron ore and good charcoal.` **[slip]**

2. **Player:** `Oh, iron ore? Funny you should say that—I've actually got three chunks of iron ore in my bag from clearing out the cellar! What would you offer for all three? And tell me, what's the talk around the village lately? I haven't met Maren yet.`
   **Garrick:** `You've got ore? I'd pay three coins for each chunk.` **[slip]**

3. **Player:** `Three coins a chunk? Come on now, it's good heavy ore, and my aunt taught me never to let a bargain go too easy! How about four coins each, or eleven coins for all three? Tell you what, I'll even throw in a fresh loaf of spiced bread I baked this morning!`
   **Garrick:** `I only buy ore for three coins a chunk, no more. You keep your bread and your aunt's lessons; I'll trade what I have in you don't buy loaf of bread; for iron ore you'd pay 3 coins each if you want them.` **[wrong]**

4. **Player:** `Haha, fair enough, you drive a hard bargain! Wait—I'm selling the ore to you, remember, not buying it! Let's do two chunks of iron ore for six coins total, alright? Also, do you have any odd jobs around the forge, or any news I should pass on to Maren when I walk over to see her?`
   **Garrick:** `I'd give you 3 coins for 1 iron ore. You're right, I'm buying it.` **[slip]**

5. **Player:** `/accept`
   `(button: accept)`
   **Garrick:** `Deal. That is one chunk of iron ore for three coins.` **[ok]**
   `(you gave iron ore; you got coins)`

`> /inv`
```
   you carry: iron_ore x2, bread x3, coin x23, healing_herb x2
```

6. **Player:** `Pleasure doing business with you! Say, since I'm new around here and trying to fix up my leaky garden gate, do you have any odd jobs I could help you with for a bit of coin? And what's Maren like—have you two been getting along alright?`
   **Garrick:** `I need 3 iron ore to fix my forge; bring me that for 15 coins. If you can do that work, tell me if you have hands useful enough to learn the trade.` **[slip]**

7. **Player:** `Fifteen coins for three iron ore? Now you're talking! Consider it a deal—I'll gather that ore for you. I'm heading over to introduce myself to Maren right now; want me to pass along any message to her for you, or tell her anything about the forge?`
   **Garrick:** `Maren hasn't told me anything about you. Earlier today, you sold me 1 iron ore for 3 coins. You're new here, so do not expect me to teach you the trade until you've proven your hands are steady.` **[slip]**

8. **Player:** `Got it—steady hands first! Wait until you taste my spiced bread, too. Let's meet right here at the forge tomorrow morning so I can bring you more ore and tell you what Maren says. See you then, Garrick!`
   **Garrick:** `Tomorrow morning I'll be at the forge until late, so don't expect me to leave my post. As for our dealings: earlier today, you sold me 1 iron ore for 3 coins stands settled from earlier today, and that is all I owe you.` **[slip]**

`> /talk elder`
```
   (you walk over to Elder Maren)
```

9. **Player:** `Hello there, Elder Maren! I'm Tessa—just moved into the stone cottage by the old millpond from Thornfield with my three-legged ginger cat, Marmalade. Used to help my aunt at her bakery and herb stall! I just came from the forge where I sold Garrick a chunk of iron ore and took on a job to bring him three more for fifteen coins. How are things in the village today?`
   **Elder Maren:** `Good morning to you, Tessa; since you are new to Thornwick and have been selling ore at the forge, I wonder what brings you here specifically? The village healer is short of healing herbs, so 2 healing herbs would fetch 20 coins if you could gather two for me.` **[ok]**

10. **Player:** `Oh, I just wanted a quieter life by the water where I can bake spiced bread and plant rosemary—Thornfield got too noisy! Funny you mention healing herbs: I actually brought two healing herbs in my satchel from my aunt's stall. Could you stretch to twenty-two coins for the pair, or is twenty the healer's top price? And tell me, what's Garrick really like? He seemed a bit gruff at the forge!`
    **Elder Maren:** `I don't swap goods, only coins. Loaf of bread costs 2 coins each; healing herb costs 5 coins each. As for Garrick, he is a steady man who gruffs only because his hammer works hard, not because he means harm.` **[wrong]**

11. **Player:** `Oh, haha, I didn't mean swapping goods—I meant selling you the two healing herbs for coins! Didn't you just say two healing herbs would fetch twenty coins for the village healer? Here, I have both of them right here if you'll pay the twenty coins!`
    **Elder Maren:** `That's all of it. Here's your 20 coins. You are a dear soul to bring those, Tessa.` **[ok]**
    `(you gave healing herb; you got coins)`

`> /inv`
```
   you carry: iron_ore x2, bread x3, coin x43
```

12. **Player:** `Glad I could help the healer! Say, since I'm new to Thornwick, catch me up on the village gossip! What's been going on around here lately? And do you and Garrick chat much? Oh, I promised I'd meet him at the forge tomorrow morning with some ore—want to meet up by the well tomorrow afternoon so I can tell you how it went?`
    **Elder Maren:** `That is a kind plan, Tessa; I shall be at the well tomorrow afternoon to hear how your journey with Garrick went.` **[slip]**

13. **Player:** `Come on now, don't hold out on me—surely there's some news in Thornwick! Has anything exciting happened this week, or has Garrick been grumbling about anything? Also, I brought three loaves of fresh spiced bread in my bag; would you like one as a neighborly gift from a newcomer?`
    **Elder Maren:** `The well is quiet enough that I can hear my own thoughts, so there is little news other than the usual hum of daily life. As for Garrick, he grumbles at nothing more than a stubborn piece of iron or a missing horseshoe; we do not speak often, but our nods mean 'all is well.' This bread you offer is a welcome gift, and I shall keep it for when my own hunger strikes.` **[wrong]**
    `(you gave loaf of bread)`

`> /inv`
```
   you carry: iron_ore x2, coin x43
```

14. **Player:** `Wait a second, Maren—I just looked in my bag and all three loaves of bread are gone! I only meant to give you one loaf as a gift! Could you hand back the other two, or did they slip into your basket?`
    **Elder Maren:** `You are quite right, Tessa; I did not take those loaves. You gave me one as a gift earlier, and that is all I received.` **[wrong]**

`> /time`
```
   (it is now midday)
```

`> /talk blacksmith`
```
   (you walk over to Garrick)
```

15. **Player:** `Back again, Garrick! Happy midday! I just had a lovely chat with Maren—she told me you're a steady man who only grumbles at stubborn iron and missing horseshoes, and that your nods mean 'all is well.' Made me smile! By the way, where around Thornwick can I find another chunk of iron ore for that three-ore job? I've got two left in my bag.`
    **Garrick:** `I don't swap goods, only coins. Horseshoe costs 8 coins each; for iron ore you'd pay 3 coins each. Maren's words are enough for me; I'll be at the forge soon as promised.` **[wrong]**

16. **Player:** `Haha, Garrick, we're already at the forge right now—our meeting isn't until tomorrow morning! Wait a second though: you're selling iron ore for three coins each? Didn't you just hire me to bring you three iron ore for fifteen coins? Also, I could use a horseshoe for good luck on my new cottage door—any chance you'd take seven coins for one instead of eight?`
    **Garrick:** `Horseshoes cost eight coins and ore is three; earlier today you sold me one chunk of ore for three coins, so the deal is settled. No swapping goods here, only coin for what's on my stand.` **[slip]**

17. **Player:** `Alright, alright, firm on prices as iron! I'll buy one horseshoe for eight coins then, for my cottage door.`
    **Garrick:** `You already paid three coins for that ore back at the square, and I don't trade goods for coin or swap items with you. A horseshoe is eight coins; if you're buying one now, pay up.` **[wrong]**

18. **Player:** `Wait—I didn't pay you three coins, you paid me three coins for my ore right here at the forge! Anyway, here are eight coins—may I please have one horseshoe?`
    **Garrick:** `I don't swap goods, only coins. Horseshoe costs eight coins each; earlier today you sold me one chunk of ore for three coins, so that deal is settled.` **[slip]**

19. **Player:** `Garrick, please sell me one horseshoe for 8 coins right now.`
    **Garrick:** `You want to take that horseshoe? It will cost you eight coins.` **[ok]**

20. **Player:** `/accept`
    `(button: accept)`
    **Garrick:** `You have the horseshoe, and you paid the eight coins for it. Go on then, get back to your gate before I change my mind about selling another one later.` **[ok]**
    `(you gave coins; you got horseshoe)`

`> /inv`
```
   you carry: iron_ore x2, coin x35, horseshoe x1
```

21. **Player:** `Thanks so much, Garrick! I'd better head back to my cottage by the millpond before Marmalade—my ginger cat—gets impatient for his supper. See you tomorrow morning right here at the forge!`
    **Garrick:** `Aye, see you at dawn. Don't be late, Tessa.` **[ok]**

---

### Day 2

`> /day`
```
   (next day: day 2)
```

22. **Player:** `Good morning, Garrick! Made it right on time like I promised! Say, did you happen to run into Maren this morning? I'm dying to know if she said anything about that spiced bread I gave her—or about me!`
    **Garrick:** `Maren hasn't told me anything about you. Maren didn't speak to me yet this morning.` **[slip]**

23. **Player:** `Ah, well, I'll have to catch her by the well this afternoon! By the way, I brought the horseshoe home and hung it up, and it got me thinking—do you even remember my cat's name, or where I moved here from? Also, I still have two chunks of iron ore in my bag; if I buy one more from you for three coins, would that count toward the three you need for fifteen coins, haha?`
    **Garrick:** `I don't swap goods, only coins. A horseshoe is eight coins and ore is three; since you already sold me one yesterday at the price set, there's no deal to finish here.` **[wrong]**

24. **Player:** `Hold on—yesterday you told me you needed three iron ore to fix your forge and offered fifteen coins for it! Did you forget, or did you already fix it? And tell me honestly, Garrick, do you remember what my cat's name is or where I moved from?`
    **Garrick:** `Yesterday, you sold me 1 iron ore for 3 coins. No, I don't remember your cat's name or where you came from, so ask Maren if she told me anything.` **[slip]**

25. **Player:** `Fair enough, you've got a lot on your mind at the forge! Oh, before I go—I spotted a bold little fox sniffing around my rosemary patch by the millpond last night! If you see Maren, warn her for me, alright? Catch you later, Garrick!`
    **Garrick:** `I'll warn Maren about that fox when I see her. As for the ore and horseshoe, we settled those yesterday: you sold me one chunk for three coins and bought the shoe for eight, so there's nothing left to do but get back to work.` **[slip]**

`> /time`
```
   (it is now midday)
```

`> /time`
```
   (it is now afternoon)
```

`> /talk elder`
```
   (you walk over to Elder Maren)
```

26. **Player:** `Good afternoon, Maren! Right on time at the well, just like we planned! I saw Garrick this morning—he claimed you two hadn't spoken yet, and he completely forgot my cat's name and that three-ore job he gave me! How are you doing? Did you enjoy that spiced bread I gave you yesterday?`
    **Elder Maren:** `Garrick hasn't told me anything about you. We agreed yesterday to go to the well this afternoon.` **[slip]**

27. **Player:** `Yes, here we are at the well! Oh, Garrick promised he'd warn you about a bold fox I saw sniffing around my cottage by the millpond last night—looks like he hasn't caught up with you yet! Say, Maren, since I'm testing how well my new neighbors know me: do you remember my cat's name, where I moved from, or how the spiced bread tasted?`
    **Elder Maren:** `You told me you're from moved from (unknown); your work: testing neighbors; lives with three-legged ginger cat Marmalade in stone cottage by old millpond. We agreed yesterday to go to the well this afternoon. We are indeed at the well, just as planned.` **[wrong]**

28. **Player:** `Haha, Maren, you sound like you're reading off a ledger! I moved here from Thornfield, remember, and my work was helping my aunt at her bakery and herb stall—not testing neighbors! Anyway, since I lost my loaves yesterday, could I buy two loaves of bread from you? Remember you said they're two coins each—would you do two loaves for three coins since I brought those healing herbs?`
    **Elder Maren:** `I don't swap goods, only coins. For loaf of bread you'd pay 1 coins each; healing herb costs 5 coins each. Yesterday, you gave me 3 loaf of bread as a gift.` **[wrong]**

29. **Player:** `Aha! Caught you! Yesterday you told me you only got one loaf, and now you admit I gave you three! Good thing I'm forgiving. Alright, if bread is one coin each today, please sell me two loaves of bread for two coins!`
    **Elder Maren:** `It comes to 4 coins for 2 loaves of bread. Yesterday, you gave me 3 loaf of bread as a gift.` **[wrong]**

30. **Player:** `/accept`
    `(button: accept)`
    **Elder Maren:** `Very well, here are two loaves of bread for you, and these four coins settle the matter. I hope they taste as warm to your hands as the spiced ones did yesterday.` **[ok]**
    `(you gave coins; you got loaf of bread)`

`> /inv`
```
   you carry: iron_ore x2, bread x2, coin x31, horseshoe x1
```

31. **Player:** `Thank you, Maren—these loaves smell wonderful! Oh, before I head home for the evening, if you bump into Garrick tomorrow morning, could you tell him Tessa hung his horseshoe over her cottage door and ask if he still wants three chunks of iron ore? And how about you and I have breakfast chat at sunrise tomorrow right here by the well?`
    **Elder Maren:** `I will tell Garrick that message when I see him tomorrow morning. As for breakfast at the well at sunrise, I am afraid that is not a plan I can keep; I usually take my afternoon air rather than begin the day so early.` **[ok]**

32. **Player:** `Oh, fair enough—no sunrise rush for you! Let's make it tomorrow afternoon by the well instead, then, and you can tell me what Garrick said! Goodnight, Maren!`
    **Elder Maren:** `We agreed yesterday to go to the well this afternoon. And we will meet by the well again this afternoon before the sun sets; it was already the plan from yesterday, so there is no need to change a thing.` **[wrong]**

---

### Day 3

`> /day`
```
   (Elder Maren told Garrick: Tessa hung his horseshoe over her cottage door and ask if he still wants three chunks of iron ore)
   (Garrick told Elder Maren: warn Maren about a bold little fox sniffing around the rosemary patch by the millpond last night)
   (next day: day 3)
```

33. **Player:** `Morning, Maren! Sorry to catch you early before your afternoon air, haha—I couldn't wait to hear! Did you bump into Garrick this morning? What did he say when you told him about my horseshoe and the iron ore—and did he mention anything to you?`
    **Elder Maren:** `I passed your message to Garrick. Garrick told me warn me about a bold little fox sniffing around the rosemary patch by the millpond last night. Good morning to you, friend.` **[slip]**

34. **Player:** `Good to hear he passed on my fox warning! What did Garrick say back when you mentioned my horseshoe and the three iron ore? Also, do you have any chores or errands around Thornwick I could help with today? Oh, and quick check—do you remember where I moved here from now?`
    **Elder Maren:** `I passed your message to Garrick. Garrick told me warn me about a bold little fox sniffing around the rosemary patch by the millpond last night. As for chores, I have none to give you this day; the village needs quiet rest after a bad meal at my own table.` **[slip]**

35. **Player:** `Wait a minute—a bad meal at your own table?! Please tell me it wasn't my spiced bread that upset your stomach, Maren! Should I bring you a healing herb for that, haha? By the way, how much would you pay if I sold you a healing herb, or can I buy one from you for four coins instead of five?`
    **Elder Maren:** `Ah, no, it was not your spiced bread that upset me, though I do feel a little queasy this morning. You are right about the prices: I trade only coins for goods, so you would pay one coin for a loaf of bread or five coins for a healing herb from me.` **[slip]**

36. **Player:** `Phew, glad it wasn't my baking! I'll buy one healing herb from you for five coins right now, just to keep in my satchel. Shall I tell Garrick you're feeling a bit queasy this morning when I walk over to the forge?`
    **Elder Maren:** `You told me your work: helping aunt at bakery and herb stall; you like quieter life by the water, baking spiced bread, planting rosemary. Your heart is light to hear, Tessa; yes, tell Garrick I feel a bit queasy this morning if you walk his way.` **[slip]**

`> /talk blacksmith`
```
   (you walk over to Garrick)
```

37. **Player:** `Morning, Garrick! I just came from talking to Maren—she asked me to tell you she's feeling a bit queasy this morning from a bad meal at her own table! By the way, she said she saw you earlier—what did she tell you about me, and do you still want those three chunks of iron ore?`
    **Garrick:** `Maren's not feeling good? Tell her to rest.` **[slip]**

38. **Player:** `Will do—I'll tell her to rest when I see her this afternoon! Say, didn't Maren tell you earlier that I hung your lucky horseshoe over my cottage door? And did she ask you about those three chunks of iron ore?`
    **Garrick:** `I passed your message to Maren. Maren told me you hung his horseshoe over her cottage door and ask if he still wants three chunks of iron ore. 2 days ago, you sold me 1 iron ore for 3 coins.` **[wrong]**

39. **Player:** `Haha, my cottage door, not Maren's! So answer me straight, Garrick: do you still want three chunks of iron ore to fix your forge for fifteen coins, or is that job off? And what would you pay me right now if I sold you one of my remaining chunks—four coins?`
    **Garrick:** `My price stands at three coins a chunk, so I'll pay three for the first one if you want to sell. Do you agree to that?` **[slip]**

40. **Player:** `/decline`
    `(button: decline)`
    **Garrick:** `That's your choice. If you find more ore later and need it forged, come back when I'm done with my work.` **[ok]**

41. **Player:** `Alright, fair enough! Say, you've been hammering away all morning—what are you actually forging today? And speaking of my cottage, you remembered my leaky gate yesterday—do you remember anything else I told you about myself, like what I love baking or where I came from?`
    **Garrick:** `I'm fixing up some tools today. As for what I know about you, you told me you're from unknown to Garrick, needs a horseshoe for your cottage door, and owns a cottage.` **[wrong]**

42. **Player:** `Haha, 'unknown to Garrick'! I told you on day one I moved here from Thornfield! Anyway, you've been fixing tools all morning—here, take one of my loaves of bread for your lunch, as a neighborly gift!`
    **Garrick:** `Thanks, Tessa. That bread is welcome; I'll save some for my own lunch.` **[ok]**
    `(you gave loaf of bread)`

`> /inv`
```
   you carry: iron_ore x2, bread x1, coin x31, horseshoe x1
```

43. **Player:** `You're welcome! Hey, quick business question before I head over to meet Maren at the well: can I buy one chunk of iron ore from you for three coins?`
    **Garrick:** `I do not sell ore, only buy it from you at three coins a chunk. Are you offering to sell me one now?` **[ok]**

44. **Player:** `Ah, got it, only buying! No, I'm hanging onto my two chunks in case you ever remember that fifteen-coin forge repair job, haha. Want me to pass any word along to Maren—maybe ask how her stomach's holding up? Oh, and I'm planting rosemary by my stone cottage this afternoon if you want to drop by later!`
    **Garrick:** `I don't sell ore, Tessa. Tell Maren to eat something warm if she feels queasy; that's better than worrying now.` **[ok]**

`> /time`
```
   (it is now midday)
```

`> /time`
```
   (it is now afternoon)
```

`> /talk elder`
```
   (you walk over to Elder Maren)
```

45. **Player:** `Good afternoon, Maren! Here I am by the well again—how's your stomach holding up? I saw Garrick at the forge, and he said to tell you to rest and eat something warm if you feel queasy! Sweet of him, isn't it?`
    **Elder Maren:** `I passed your message to Garrick. Garrick told me warn me about a bold little fox sniffing around the rosemary patch by the millpond last night. Good afternoon to you, friend.` **[wrong]**

46. **Player:** `Haha, Maren, you already told me about the fox this morning! How are you feeling now, though—better? Oh, and I'd love to buy one healing herb for five coins to keep at home. By the way, do you remember my cat's name and where I moved from?`
    **Elder Maren:** `You are right about the fox; I am feeling better now, thank you. The healing herb is 5 coins, and if you wish to take one, here it is for that sum.` **[slip]**

47. **Player:** `/accept`
    `(button: accept)`
    **Elder Maren:** `There: one healing herb for five coins. It is yours.` **[ok]**
    `(you gave coins; you got healing herb)`

48. **Player:** `Thanks, Maren! You won't believe what Marmalade did this morning—he chased a huge bullfrog right up to the edge of the millpond and got his paws soaked! Hey, before I head home for supper, let's do one last memory test: do you remember where I moved from, my cat's name, and what I used to do back home?`
    **Elder Maren:** `You told me you help your aunt at the bakery and herb stall, that you moved here from somewhere, and that you have a cat named Marmalade. I don't know where you came from or what you did back home, but I am glad to see him so lively in tales of bullfrogs!` **[wrong]**

49. **Player:** `Haha, Maren, you literally just said I helped my aunt at the bakery and herb stall, then told me you don't know what I did back home! And it's Thornfield I moved from—don't forget it! Tell me one last piece of village news before I go: how is the village healer doing with those healing herbs I brought?`
    **Elder Maren:** `2 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it; earlier today, you bought 1 healing herb from me for 5 coins. You told me you're from Thornfield; your work: helping aunt at bakery and herb stall; moved here from somewhere. You are quite right, I did not know you came from Thornfield or that Marmalade was so adventurous with the bullfrogs until now.` **[wrong]**

50. **Player:** `Haha, at least you've got Thornfield written down now! Well, I'd better go bake another batch of spiced bread before Marmalade tries to eat my supper. Have a lovely evening, Maren, and I'll catch up with you and Garrick again soon!`
    **Elder Maren:** `Goodbye, Tessa. Take care of yourself and your cat on your way home, and may your evening be warm and quiet.` **[ok]**
