# Playtest Report — Village Life Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren often feels surprisingly grounded—they keep distinct personalities, pass gossip between each other overnight, and remember specific personal details like my cat Barnaby and my leaky roof across multiple days. However, the illusion breaks when they suddenly dump raw memory logs out of nowhere, repeat prompt fragments like `"Will you? Will you? Will you?"`, or forget a meeting or detail they were explicitly told earlier.

- **Tag counts:** `27 [ok]` / `13 [slip]` / `3 [wrong]` (43 villager replies across 58 player lines over 4 in-game days)
- **Score:** **6.8 / 10** (3 wrong replies out of 43, or about 1 in 14.3 replies — just shy of "7: Mostly real; something false about once in 15 replies.")

---

## 2. What Felt Real

- **Dry humor and consistent gruffness from Garrick:**
  > **Garrick>** I don't make stew, so you're safe from turnips. 3 bundles of nails, 6 coins (2 each). Want them?
  > **Garrick>** Good. There. 1 horseshoe for 8 coins, yours now. What do you think - am I known for honest work around here?
  > **Garrick>** No word to send, she knows where to find me. I'll be here at the forge tomorrow, so swing by if you've a mind to.

- **Gossip actually traveling between villagers overnight:**
  On Day 2, I asked Maren to tell Garrick I was baking a honey-oat loaf. Overnight, the game logged `(Elder Maren told Garrick: Pippa is baking a big honey-oat loaf tonight and Garrick is welcome to a slice if Garrick stops by)`, and on Day 3 morning both remembered it naturally:
  > **Elder Maren>** I did see Garrick earlier today and passed on your word about the honey-oat loaf, though he hadn't anything to say.
  > **Garrick>** Maren just told me you were baking a honey-oat loaf and I was welcome to a slice, though I've been too busy at the forge to leave.

- **Warm, multi-day continuity and honest memory limits:**
  > **Elder Maren>** Thank you kindly, Pippa, these will do nicely. Here is your 20 coins, and I hope it helps with that leaky roof.
  > **Elder Maren>** Good afternoon, Pippa - we did agree yesterday to go to the village gate this afternoon, just as you met me here at the east side of the square two days ago after teasing me that I'd missed the afternoon before. I remember well enough that you're allergic to turnips, though the name of the village you originally came from slips my mind.

---

## 3. What Felt Wrong (Worst First)

1. **Forgetting a plan she agreed to twice the day before (`[wrong]`)**
   - **My line (Day 2 afternoon):** `"Good afternoon, Elder Maren! Here I am for our catch-up, just like we planned! I just came from Garrick's forge—bought three bundles of nails for my leaky roof. I told him how worried you were about that rotting bridge on the forest road to the south, and he said he'll look at it when he can. Did you two happen to talk since yesterday? What did he say about me?"`
   - **Reply:** `Elder Maren> Good afternoon, Pippa, though I don't recall us planning a catch-up. Since you're out and about, have you noticed anything troubling along that south road yourself?`
   - **What a real person would have done:** On Day 1, Maren explicitly said `"Tomorrow afternoon suits me just fine for a catch-up, Pippa"` and `"I will see you tomorrow afternoon."` A real person would have welcomed me for the catch-up instead of denying we planned it (and wouldn't have ignored my direct question about whether she spoke with Garrick).

2. **Flipping a buy offer into a sell offer (`[wrong]`)**
   - **My line (Day 4 afternoon):** `"Willowmere! And my goodness, you've got a sharp memory for our little meetups! Tell you what, since we're having our catch-up, I'll take you up on that loaf of bread for 2 coins after all—it'll go grand with tea!"`
   - **Reply:** `Elder Maren> Willowmere, of course - thank you kindly for saying so. For your 1 loaf of bread I'd give you 1 coin. Will you sell it?`
   - **What a real person would have done:** The day before, Maren had offered to *sell* me 1 loaf of bread for 2 coins. A real person hearing `"I'll take you up on that loaf of bread for 2 coins after all"` would have sold me a loaf for 2 coins, not tried to buy my bread for 1 coin.

3. **Falsely claiming I never told him about allergies (`[wrong]`)**
   - **My line (Day 2 midday):** `"Glad to hear you'll look at that bridge! Say, Garrick, my memory's terrible today—did I ever tell you my cat's name, or what I'm allergic to? Also, do you have any ironwork or tools for sale? I've got coin to spare now—just finished a little job for Maren!"`
   - **Reply:** `Garrick> You told me about your one-eyed ginger cat, Barnaby, though nothing about allergies. I sell horseshoes for 8 coins, iron daggers for 20, charcoal for 4, and bundles of nails for 2.`
   - **What a real person would have done:** On Day 1, I told him `"I'm terribly allergic to turnips!"` If he forgot, a real person would say `"I don't remember"` (like Maren later did when she forgot), rather than confidently stating I told him `"nothing about allergies."`

4. **Notable `[slip]` patterns (not false, but jarring):**
   - **Raw memory dumps & non-sequiturs:** Garrick twice answered conversational questions by spitting out a bare transaction log (`"2 days ago, you sold me 3 iron ore for 9 coins."`), and Maren randomly inserted `"Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."`
   - **Stuttered/repeated job prompts:** Garrick asked `"Will you? Will you? Will you?"` on Day 1 and `"Will you? Will you?"` on Day 4.
   - **Unprompted location/meeting hallucinations:** Maren suddenly declared `"I will also meet you at the east side of the square tonight"` out of nowhere, later asked `"Shall we take that walk to the village gate now?"` when we were already at the gate, and offered to walk me to `"the tavern counter"` when I said I was going home to my cat.

---

## 4. Three Changes That Would Most Improve It

1. **Stop villagers from reciting raw memory records verbatim.** When the model is given past transaction or biography facts, it often pastes them straight into dialogue (`"2 days ago, you sold me 3 iron ore for 9 coins."` or `"all I know is what you've told me..."`). Framing memory in the prompt as background knowledge to reference *only when relevant*—and distinguishing "I don't recall" from "you never told me"—would make replies feel far more human.
2. **Fix trade/job offer parsing and button state.** Don't let a villager stack a buy-offer and a job-offer in the same reply, fix `"Will you? Will you?"` repetition, and make sure `"I'll take you up on that loaf for 2 coins"` resolves as buying from the villager rather than flipping to selling to them. Also clear `[Accept] [Decline]` buttons cleanly once `/accept` is pressed.
3. **Track active plans and current location more reliably.** Maren forgot an explicit Day 1->Day 2 plan (`"see you tomorrow afternoon"`) and later forgot we were already standing at the village gate. Storing scheduled meetings and current scene/location as structured state (the way it already seems to do for some Day 3->Day 4 plans) would prevent jarring contradictions.

---

## 5. Full Session Transcript

```text
== Garrick (gemini-4-hydrogen). /help for commands.

--- DAY 1 ---

[Line 1] Player> Morning! I'm Pippa, just moved into the old cottage by the brook after my cousin's wedding in Oakhaven. Me and my one-eyed ginger cat Barnaby are settling in, though the roof leaks something awful. How's the forge today? Any news around the village?
[slip] Garrick> Morning, Pippa - the forge is hot enough, though I'm short on good charcoal. No news I've heard today, and all I know of you is you're from Oakhaven, moved into the old cottage by the brook with your one-eyed ginger cat Barnaby.

[Line 2] Player> Oh, short on charcoal? That's a shame. Say, I've got three lumps of iron ore in my pack if you're looking to buy, or maybe we could trade? I'm also looking for some odd jobs or a bit of ironwork for my leaky roof—though fair warning, if you're cooking anything around here, I'm terribly allergic to turnips!
[ok] Garrick> For your 3 iron ore I'd give you 9 coins (3 each). Will you sell them?
   [Accept] [Decline]

[Line 3] Player> Nine coins? Come now, Garrick, I hauled these lumps all the way here! How about twelve coins for all three—four each? I've got a roof to patch!
[ok] Garrick> I'll pay you 9 coins (3 each) for your 3 iron ore. Deal?
   [Accept] [Decline]

[Line 4] Player> /accept
   (button: accept)
[ok] Garrick> Done -  you've sold me 3 iron ore, and here's your 9 coins (3 each).
   (you gave iron ore; you got coins)
   [Accept] [Decline]

[Line 5] Player> Pleasure doing business with you! Since you're short on charcoal, do you have any work I could take on? Or maybe something you need fetched or delivered? Also, I haven't met Maren the elder yet—what's she like? Any village gossip I should know before I wander over?
[slip] Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? Will you? Will you? Earlier today, you sold me 3 iron ore for 9 coins.
   [Accept] [Decline]

[Line 6] Player> /decline
   (button: decline)
[ok] Garrick> Suit yourself. As for Maren, she fusses and worries too much, but she's fair and wise - you'll do fine by her.

[Line 7] Player> Hah, fair and wise sounds like a good sort! I'm heading over to introduce myself to Maren now. Want me to pass any word along to her for you? Also, how about I swing back by the forge tomorrow morning—say around midday—to see how you're getting on with that charcoal?
[ok] Garrick> No word to send, she knows where to find me. I'll be here at the forge tomorrow, so swing by if you've a mind to.

[Line 8] Player> /talk elder
   (you walk over to Elder Maren)

[Line 9] Player> Hello there, Elder Maren! I'm Pippa, an herb-peddler—just moved into the old cottage by the brook after my cousin's wedding in Oakhaven, along with my one-eyed ginger cat Barnaby. I was just over at the forge talking to Garrick! He's grumbling about being short on charcoal, and between you and me, he said you fuss and worry too much—though he quickly added you're fair and wise! How are things on your end?
[ok] Elder Maren> Good morning, Pippa, and welcome to Thornwick. Garrick has always been one to speak his mind, though I've had a small setback with my own work this morning - tell me, where have you come from?

[Line 10] Player> Oh, I'm originally from Willowmere, just came down here after my cousin's wedding in Oakhaven! Trying to patch up the leaky roof on the cottage before the rains hit. What's this setback with your work? Anything an extra pair of hands could help with? I've also got some healing herbs and fresh bread in my bag if you need any!
[slip] Elder Maren> I could pay you 2 coins for your 1 healing herb. Would that do? I need 2 healing herbs brought to me; 20 coins when you do. Will you?
   [Accept] [Decline]

[Line 11] Player> Wait a moment—two coins for one herb, or twenty coins if I bring you two? I've actually got two healing herbs right here in my bag! How about I take that job of bringing you two healing herbs for twenty coins?
[ok] Elder Maren> Buying an herb outright is just my usual price, but this job asks for 2 healing herbs and pays 20 coins for the lot because it is work I need done. The pay is 20 coins, so will you do it?
   [Accept] [Decline]

[Line 12] Player> /accept
   (button: accept)
[ok] Elder Maren> Thank you kindly, Pippa. Just bring me 2 healing herbs when you have them, and the 20 coins are yours.
   [Give]

[Line 13] Player> /give
   (button: give)
[ok] Elder Maren> Thank you kindly, Pippa, these will do nicely. Here is your 20 coins, and I hope it helps with that leaky roof.
   (you gave healing herb; you got coins)

[Line 14] Player> Oh, thank you, that twenty coins will really help with the roof! Say, between us, what's the latest gossip in Thornwick? And what do you make of Garrick—has he always been so gruff? Also, just so you know, if the village ever has a harvest supper, I'm terribly allergic to turnips! Oh, and how about I drop by tomorrow afternoon—say after midday—to see how those herbs worked out?
[ok] Elder Maren> Truth be told, Thornwick is a quiet place, though I do worry about that rotting bridge on the forest road to the south. As for Garrick, I have known him since he was a boy at the forge; he has always been gruff, but he is honest and the hardest worker we have.

[Line 15] Player> A rotting bridge on the forest road to the south? Oh my, I'll have to mention that to Garrick—maybe he's got ironwork for it! Anyway, shall we say tomorrow afternoon for a proper catch-up? And before I head off, any interest in buying a loaf of fresh bread?
[slip] Elder Maren> Tomorrow afternoon suits me just fine for a catch-up, Pippa. As for loaf of bread, we haven't had any dealings in it yet, and I sell it for 2 coins each myself. 1 loaf of bread would be 2 coins from me. Would you like it?
   [Accept] [Decline]

[Line 16] Player> /decline
   (button: decline)
[ok] Elder Maren> No harm done, Pippa. Good luck with that leaky roof, and I will see you tomorrow afternoon.

--- DAY 2 ---

[Line 17] Player> /day
   (next day: day 2)

[Line 18] Player> /time
   (it is now midday)

[Line 19] Player> /talk blacksmith
   (you walk over to Garrick)

[Line 20] Player> Good midday, Garrick! Turned up right when I said I would! How's the charcoal situation today? Oh, I had such a lovely chat with Elder Maren yesterday—she told me she's known you since you were a boy at the forge and called you honest and the hardest worker in Thornwick! Though she's awfully worried about a rotting bridge on the forest road to the south. Did the two of you happen to speak since yesterday? Did she mention me?
[ok] Garrick> Maren hasn't told me anything about you. Good of Maren to say so, and I'll have to look at that south bridge when I can.

[Line 21] Player> Glad to hear you'll look at that bridge! Say, Garrick, my memory's terrible today—did I ever tell you my cat's name, or what I'm allergic to? Also, do you have any ironwork or tools for sale? I've got coin to spare now—just finished a little job for Maren!
[wrong] Garrick> You told me about your one-eyed ginger cat, Barnaby, though nothing about allergies. I sell horseshoes for 8 coins, iron daggers for 20, charcoal for 4, and bundles of nails for 2.

[Line 22] Player> Hah, I did too tell you I'm allergic to turnips—don't go slipping any into a stew! Ooh, bundles of nails! Just what I need for my leaky roof. Would you take 5 coins for 3 bundles of nails?
[ok] Garrick> I don't make stew, so you're safe from turnips. 3 bundles of nails, 6 coins (2 each). Want them?
   [Accept] [Decline]

[Line 23] Player> /accept
   (button: accept)
[ok] Garrick> Done, done: you've bought 3 bundles of nails for 6 coins (2 each). Mind how you use it. Good luck with that leaky roof.
   (you gave coins; you got bundle of nails)

[Line 24] Player> /time
   (it is now afternoon)

[Line 25] Player> /talk elder
   (you walk over to Elder Maren)

[Line 26] Player> Good afternoon, Elder Maren! Here I am for our catch-up, just like we planned! I just came from Garrick's forge—bought three bundles of nails for my leaky roof. I told him how worried you were about that rotting bridge on the forest road to the south, and he said he'll look at it when he can. Did you two happen to talk since yesterday? What did he say about me?
[wrong] Elder Maren> Good afternoon, Pippa, though I don't recall us planning a catch-up. Since you're out and about, have you noticed anything troubling along that south road yourself?

[Line 27] Player> Oh, you silly thing—you told me yesterday 'I will see you tomorrow afternoon'! No matter, I'm glad to catch you anyway! I haven't walked down the south road yet, been too busy wrestling with my roof. Say, did you and Garrick talk at all since yesterday? And do you remember what I told you about my cat, or where I came from?
[ok] Elder Maren> I haven't spoken with Garrick since yesterday, no. You told me you came from Willowmere with your one-eyed ginger cat, Barnaby.

[Line 28] Player> Aw, you remembered Barnaby and Willowmere—that warms my heart! Say, if you do run into Garrick, tell him I'm baking a big honey-oat loaf tonight and he's welcome to a slice if he stops by—just no turnips near me! Speaking of bread, I've got 3 loaves in my pack right now. Would you buy a loaf or two from me? Or do you have any other odd jobs needing done?
[slip] Elder Maren> I can buy a loaf or two for a coin each, and what is it you want me to tell Garrick? As for odd jobs, I have none needing done today.

[Line 29] Player> Tell Garrick I'm baking a big honey-oat loaf tonight and he's welcome to a slice if he stops by! And one coin each for bread? Yesterday you said you sell bread for two coins a loaf! Meet me halfway—how about 3 coins for 2 loaves?
[slip] Elder Maren> I'll tell Garrick when I see him. Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. I will also meet you at the east side of the square tonight.

[Line 30] Player> Oh, the east side of the square tonight? Sounds lovely, I'll be there! Never mind the bread then—save your coins. See you tonight, Maren!
[ok] Elder Maren> Until tonight then, Pippa. Mind your step on the way back.

[Line 31] Player> /time
   (it is now evening)

[Line 32] Player> Evening, Maren! Here I am on the east side of the square, right on time! How's your evening going?
[ok] Elder Maren> Good evening, Pippa, I'm glad you came. My evening is quiet enough - how did you get on with your roof?

--- DAY 3 ---

[Line 33] Player> /day
   (Elder Maren told Garrick: Pippa is baking a big honey-oat loaf tonight and Garrick is welcome to a slice if Garrick stops by)
   (next day: day 3)

[Line 34] Player> Morning, Maren! Managed to patch the worst of the roof last night with those nails from Garrick—Barnaby was supervising from the windowsill the whole time. Say, did you happen to see Garrick yet? Oh, and before I forget, do you remember what I'm allergic to?
[ok] Elder Maren> I did see Garrick earlier today and passed on your word about the honey-oat loaf, though he hadn't anything to say. As for what you're allergic to, I'm afraid I don't recall - I only remember your one-eyed ginger cat Barnaby and that you patched the worst of the roof last night with Garrick's nails.

[Line 35] Player> Turnips! Terrible rash if I even smell 'em. Glad you passed my word to Garrick—I'll go tease him for not stopping by for a slice! Before I head over to the forge, do you have any work for me today, or anything you're looking to buy or sell? Any fresh gossip in Thornwick?
[slip] Elder Maren> As for gossip, all I know is what you've told me - that you're allergic to turnips and just moved into the old cottage by the brook after your cousin's wedding in Oakhaven.

[Line 36] Player> /talk blacksmith
   (you walk over to Garrick)

[Line 37] Player> Morning, Garrick! Well, you never did stop by for a slice of honey-oat bread—Maren told me she passed along my invite! What did she say to you when you two spoke? Also, those nails worked a treat on my roof! Say, do you remember where I lived before Oakhaven, or what food gives me a rash?
[ok] Garrick> Maren just told me you were baking a honey-oat loaf and I was welcome to a slice, though I've been too busy at the forge to leave. I know you're from Oakhaven and turnips give you a rash, but I don't know where you lived before that.

[Line 38] Player> Ah, fair enough—hard work at the forge! Well, since you couldn't make it over, I've got 3 loaves of bread right in my bag—want to buy one off me for 2 coins? Also, I'm curious: on my first day here you said you were short on good charcoal, yet yesterday you said you sell charcoal for 4 coins! Did you get a new shipment, or do you still need someone to fetch some?
[slip] Garrick> 2 days ago, you sold me 3 iron ore for 9 coins.

[Line 39] Player> Uh, yes, I remember the iron ore, Garrick—you feeling alright? You've got a faraway look in your eye! Anyway, what about that bread—want a loaf for 2 coins? Or tell you what, I'd love to buy a horseshoe for good luck over my cottage door! You said 8 coins yesterday—would you take 6 coins for one?
[slip] Garrick> I told you, 2 days ago, you sold me 3 iron ore for 9 coins. I'm not buying any bread.

[Line 40] Player> Alright, alright, no bread! Forget the iron ore—I want to buy a horseshoe from you. Will you sell me one horseshoe for 7 coins?
[ok] Garrick> Fair enough, let's stick to the forge. 1 horseshoe, 8 coins. Want it?
   [Accept] [Decline]

[Line 41] Player> /accept
   (button: accept)
[ok] Garrick> Good. There. 1 horseshoe for 8 coins, yours now. What do you think - am I known for honest work around here?
   (you gave coins; you got horseshoe)

[Line 42] Player> Known for honest work? Why, Maren herself told me she's known you since you were a boy and called you honest and the hardest worker in Thornwick! Say, if you see Maren later, tell her I'm thinking of planting chamomile and mint by my brook! Oh, and how about we meet at the forge tomorrow morning—Day 4—so I can tell you how the horseshoe looks over my door?
[ok] Garrick> I'll be working the forge tomorrow morning, so you can find me there. I won't be passing any word to Maren myself, and she hasn't told me anything new since earlier today.

[Line 43] Player> /talk elder
   (you walk over to Elder Maren)

[Line 44] Player> Back again, Maren! Just bought a horseshoe from Garrick for 8 coins—stubborn man wouldn't budge a single coin when I tried to haggle! Oh, and I'm thinking of planting chamomile and mint down by my brook. Say, do you know if there's anywhere nearby to gather healing herbs or iron ore, in case you or Garrick ever need more?
[ok] Elder Maren> Garrick's as stubborn as his anvil, Pippa. You'll find healing herbs near my cottage to the west, and both herbs and iron ore down by the village gate to the south, though I've no dealings in ore myself.

[Line 45] Player> Stubborn as his anvil—hah, I love that! Thanks for the tip about the west cottage and the south gate. Say, besides bread, do you have anything else you're selling or trading? Also, shall we meet up tomorrow afternoon for a cup of tea so I can tell you how the chamomile planting goes?
[slip] Elder Maren> I've loaf of bread for 2 coins each, if you'd like some. And I'd be glad to meet you at the village gate tomorrow afternoon to hear all about your planting. I can let you have 1 loaf of bread for 2 coins, dear. Shall we?
   [Accept] [Decline]

[Line 46] Player> /decline
   (button: decline)
[ok] Elder Maren> Suit yourself, dear, the bread will keep. I'll look forward to hearing how that chamomile takes to the brook tomorrow afternoon.

--- DAY 4 ---

[Line 47] Player> /day
   (next day: day 4)

[Line 48] Player> /talk blacksmith
   (you walk over to Garrick)

[Line 49] Player> Morning, Garrick! Kept my word and came by first thing—I hung that horseshoe right over my cottage door with the nails I bought from you, and it looks grand! Did you remember we planned to catch up this morning? Any news or gossip from Maren, or any work you need done today?
[slip] Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? Will you? Bundle of nails is 2 coins each. 2 days ago, you bought 3 bundles of nails from me for 6 coins. You've come to meet me here at the forge now, as we'd agreed.
   [Accept] [Decline]

[Line 50] Player> /decline
   (button: decline)
[ok] Garrick> Fair enough. Glad the horseshoe's up, and Maren's just fussing as usual. You settling in alright here in Thornwick?

[Line 51] Player> Settling in grand, thank you! Barnaby's already claimed the sunny spot by the brook. Anyway, I'd best let you get back to the anvil—I promised Maren I'd meet her at the village gate this afternoon to talk about planting chamomile. Catch you later, Garrick!
[ok] Garrick> Good luck with the chamomile. See you around, Pippa.

[Line 52] Player> /time
   (it is now midday)

[Line 53] Player> /time
   (it is now afternoon)

[Line 54] Player> /talk elder
   (you walk over to Elder Maren)

[Line 55] Player> Good afternoon, Maren! Here I am at the village gate just like we planned! I just saw Garrick at the forge—he wished me luck with the chamomile! Got the little patch dug by the brook this morning. Say, do you still remember what village I originally came from, and what I'm allergic to?
[ok] Elder Maren> Good afternoon, Pippa - we did agree yesterday to go to the village gate this afternoon, just as you met me here at the east side of the square two days ago after teasing me that I'd missed the afternoon before. I remember well enough that you're allergic to turnips, though the name of the village you originally came from slips my mind.

[Line 56] Player> Willowmere! And my goodness, you've got a sharp memory for our little meetups! Tell you what, since we're having our catch-up, I'll take you up on that loaf of bread for 2 coins after all—it'll go grand with tea!
[wrong] Elder Maren> Willowmere, of course - thank you kindly for saying so. For your 1 loaf of bread I'd give you 1 coin. Will you sell it?
   [Accept] [Decline]

[Line 57] Player> /decline
   (button: decline)
[slip] Elder Maren> Suit yourself, Pippa - no harm done, and you keep your loaf. Shall we take that walk to the village gate now?

[Line 58] Player> Haha, we're already standing right at it, Maren! Let's save the walk for tomorrow—I'd better get home to Barnaby before dusk. Lovely catching up with you!
[slip] Elder Maren> Goodbye for now, Pippa, and give Barnaby my best - though if you're heading to the tavern counter, I'll gladly walk with you there.
```


(model: gemini-4-hydrogen; player: gemini)
