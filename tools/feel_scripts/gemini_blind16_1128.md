# Village Prototype Playtest Report

## 1. Verdict

Talking to Garrick and Elder Maren feels real in brief, grounded moments—especially when they speak in character about their work or acknowledge simple facts like your name or a past trade—but the illusion breaks frequently due to stiff memory-log dumps, ignored questions, and broken deal tracking. Maren's 20-coin herb job completely unraveled when she paid 4 coins instead, and by Day 3 she denied meeting at the well the day before while inventing a fake plan for that night.

- **Tag counts:** `16` ok / `21` slip / `6` wrong (43 villager replies total; 65 commands played across 3 in-game days)
- **Score:** **4.5** (roughly 1 wrong reply in 7.2 replies aligns with 5 on the scale, pulled down toward 4 because deals and job promises went wrong more than once)

---

## 2. What Felt Real

- **Grounded village color and personality:** Maren's description of the leaking well had genuine voice and atmosphere:
  > "The well's been leaking since last spring, a slow drip, like old water whispering through the stone. I've been patching it with mud and reed, but the stone's worn thin."
- **Consistent character voices:** Garrick's gruff brevity and Maren's warmer, watchful tone felt distinct. Garrick's short assessment of Maren felt like real small-town observation:
  > "Maren's quiet, keeps to herself. Doesn't talk much, but listens."
  And his simple message for Maren sounded completely natural:
  > "Just say I'll be at the forge tomorrow morning, working as usual."
- **Honest gaps in knowledge:** When asked on Day 3 about Oakhaven and the previous night's conversation, Maren admitted what she didn't know rather than making something up:
  > "You introduced yourself as Pippa Clover from Oakhaven two days ago, but I don't know where Oakhaven is. As for what we spoke about last night - I don't remember either of us talking about you or the well."
- **Accurate trade execution (for standard buy/sell offers):** Standard button-confirmed trades (`/accept`, `/decline`) reliably updated inventory and coins, and both villagers usually recalled basic item/coin counts from prior days ("Yesterday, you bought 1 horseshoe from me for 8 coins.").

---

## 3. What Felt Wrong (Worst First)

### 1. Maren denied yesterday's meeting and fabricated a new plan for tonight
- **Player line:** `Well, what DID you and Garrick talk about last night then? Come on, don't hold out on me! Also, did you remember we planned to meet here today, or why my cart broke down, or what I love to drink? And how's the leaking well holding up?`
- **Reply:** `Elder Maren> Garrick hasn't told me anything about you. We agreed 2 days ago to go to the well yesterday afternoon, and it didn't happen; we agreed yesterday to go to the well this afternoon; we agreed earlier today to go to the well tonight. Last night, I didn't speak to Garrick about you at all.`
- **Follow-up player line:** `Hold on a second, Maren! I DID meet you at the well yesterday afternoon—I even gave you a loaf of bread and bought a healing herb! And we haven't talked at all earlier today, so we never planned to meet tonight! Are you feeling alright?`
- **Follow-up reply:** `Elder Maren> We didn't talk at the well yesterday afternoon at all. I don't remember you giving me bread or buying a healing herb.`
- **What a real person would have done:** A real person would remember standing at the well with Pippa the afternoon before—especially since Maren herself acknowledged the bread gift and sold a healing herb during that exact conversation—and would never invent a meeting plan from "earlier today" when we hadn't spoken at all that day.

### 2. Maren promised 20 coins for a 2-herb job, then flipped the deal and paid 4 coins
- **Player line (job offer context):** `Glad you remember! Enjoy the bread. Now tell me—did you and Garrick talk when the two of you met up? What did he say? Also, do you have any job I could do for you, or any iron ore you'd be willing to trade?`
- **Maren's job offer:** `Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? ...`
- **Player line (turning in the 2 herbs):** `Well that's funny, buying a herb off you just to bring it right back! Anyway, I've got the two healing herbs you asked for right here—ready for those twenty coins?`
- **Reply 1:** `Elder Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? That's what I've been charging.`
- **Player line (reminding her of the job):** `Wait a second, Maren—you just told me you needed two healing herbs brought to you for twenty coins when I did! I've got the two healing herbs for you right here. Will you buy them for twenty coins like you promised?`
- **Reply 2:** `Elder Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? Will you give them to me now?`
- **Player action:** `/give`
- **Reply 3:** `Elder Maren> You've sold me 2 healing herbs, and here's your 4 coins (2 each). I now have them.`
- **What a real person would have done:** A real person who just offered 20 coins for 2 healing herbs would not immediately try to sell me 2 healing herbs instead, nor quietly revert to their normal 2-coin-per-herb buy rate and pay 4 coins when I handed them over. (Similarly, Maren had just sold me 1 healing herb for 5 coins right after giving me the 2-herb job!)

### 3. Garrick acted as if we were traveling to the forge while standing at the forge
- **Player action:** `/decline` (declining his 6-coin offer for 2 iron ore, after he repeated `we agreed yesterday to go to the forge this morning` three times)
- **Reply:** `Garrick> Then we go to the forge. No more talk.`
- **What a real person would have done:** Garrick is the blacksmith and we were already at the forge for our morning meeting. A real person would say something like "Suit yourself—I've got work to get back to," not announce we're going to the forge.

### 4. Major pattern of slips: ignored gossip, dropped jobs, and robotic memory dumps
While not strictly false, several recurring behaviors broke realism heavily:
- **Gossip and messages vanished:** Neither villager ever reacted to messages I carried between them (Maren's request for Garrick to check the leaking well; Garrick's remarks about Maren), and on Day 2/3 both repeated `"Maren hasn't told me anything about you"` / `"Garrick hasn't told me anything about you"` instead of sharing what they *had* talked about overnight.
- **No haggling:** Counter-offers were ignored verbatim (both villagers repeated the exact same offer line word-for-word).
- **Personal details were forgotten or garbled:** By Day 3, when asked what he remembered about my name, hometown, cart, and allergy, Garrick recited two past trades and replied `"My name is Garrick."` Maren remembered `"Pippa Clover from Oakhaven"`, and earlier remembered `"honey tea and lavender"`, but neither recalled the broken cart wheel or which item was an allergy vs. a favorite drink.
- **Unprompted gift transfer:** Saying `"I'd love to give you a loaf of bread as a neighborly gift!"` triggered `(you gave loaf of bread)` immediately without `/give`, and Maren didn't thank me or mention receiving it in her reply.

---

## 4. Three Changes That Would Most Improve It

1. **Track jobs and special deals in structured state (just like standard trades):** Both Garrick's "3 iron ore for 15 coins" job and Maren's "2 healing herbs for 20 coins" job were completely forgotten by the trade-offer system, which fell back to default unit prices (3 coins/ore, 2 coins/herb) and even caused Maren to sell me the very item she asked me to fetch. Jobs need to bind to the actual offer/payout mechanics.
2. **Separate meeting attendance and planned vs. completed events cleanly:** Maren's memory hallucinated that a Day 2 afternoon meeting "didn't happen" (even though we had an 8-turn conversation and traded there) and invented a Day 3 evening meeting that was never discussed. Grounding plans with an explicit status (`scheduled` / `attended` / `missed`) and current location/time context (so Garrick doesn't say "go to the forge" while at the forge) would eliminate the worst contradictions.
3. **Respond to the player's actual questions, gossip, and haggling instead of dumping raw memory strings:** When asked about personal details, village news, or messages from the other villager, the models frequently bypassed the question and read out a chronological list of past trades. Letting villagers react naturally to carried messages, acknowledge gifts, and give a real in-character reply when refusing a haggle ("3 coins is my best, Pippa—take it or leave it") would make conversations feel dramatically more human.

---

## 5. Full Transcript

*Player character: **Pippa Clover**, a friendly, chatty traveling herbalist from Oakhaven whose cart wheel cracked by the river; loves honey tea and is terribly allergic to lavender.*

```text
> start blacksmith
== Garrick (qwen3:4b-instruct-2507-q4_K_M). /help for commands.

--- DAY 1 (Morning) — Garrick ---

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> Morning! I'm Pippa Clover, just rolled in from Oakhaven—well, limped in, really, since my cart wheel cracked down by the river. I'm an herbalist, mad about honey tea, though terribly allergic to lavender! How's the forge treating you today, and what's the word around the village?
Garrick> Pippa Clover, right. Limped in from Oakhaven. [slip]

> That's me! Are you Garrick? I've got a bit of iron ore in my pack if your forge is running low, or maybe you've got some odd job needs doing while I wait on my wheel. What's Maren up to today, by the way? Any good village news?
Garrick> Garrick. Yeah. [slip]

> You're a man of few words, Garrick! Would you like to buy my iron ore? I've got three pieces—say, five coins each? Or if you need an errand run to Maren, I'm happy to help.
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? [ok]

> Three coins? Come on now, Garrick, a traveling girl's gotta get her cart wheel fixed! How about four coins for one iron ore, or ten coins for two?
Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? [slip]

> /accept
   (button: accept)
Garrick> You've sold me 1 iron ore, and here's your 3 coins. [ok]
   (you gave iron ore; you got coins)

> /inv
   you carry: iron_ore x2, bread x3, coin x23, healing_herb x2

> Pleasure doing business with you! Say, I'm heading over to see Maren next—do you have any message you want me to pass along to her, or any job around the forge you need a hand with? Maybe I could swing back by later today or tomorrow morning?
Garrick> I need three iron ore, for 15 coins. You can bring it when you get a chance. [ok]

> Three iron ore for fifteen coins—now that's a proper deal! I've got two left in my bag already, so I just need one more. Should I ask Maren if she's seen any, or where do folks dig it up around here? Let's plan to meet back here at your forge tomorrow morning!
Garrick> Maren hasn't seen any. Iron ore's near the village gate. [ok]

> Good to know! I'll go say hello to Maren anyway—I love getting to know everyone in a new village. Tell me, is there anything you want me to tell her from you? Otherwise I'll see you right here tomorrow morning!
Garrick> Just say I'll be at the forge tomorrow morning, working as usual. [ok]

--- DAY 1 (Morning) — Elder Maren ---

> /talk elder
   (you walk over to Elder Maren)

> Hello there, Elder Maren! I'm Pippa Clover, just wandered in from Oakhaven after my cart wheel gave out by the river. I'm an herbalist—live on honey tea, though keep lavender far away from me, gives me terrible sneezes! I just came from Garrick's forge; he says he'll be working there tomorrow morning as usual, and he's offered me fifteen coins for three iron ore. What's the buzz around the village today?
Elder Maren> Ah, Pippa Clover from Oakhaven - so you're the one who came from the river side. I remember you mentioned the honey tea and the lavender, though I'll say, I've never seen a person sneeze from it, not even in the wind. [slip]

> Haha, lucky you! Trust me, one whiff of lavender and I'm done for. So tell me, Maren, what's the latest gossip here? Do you and Garrick get along alright? Also, I happen to have two healing herbs and some bread in my pack—or do you have any iron ore tucked away, or a job I could help you with?
Elder Maren> Garrick and I? We've got our moments - him hammering, me mending the well, and we never argue. [ok]

> Mending the well? Oh, tell me everything—what happened to the well? And do you need any healing herbs or bread while you're working on it, or maybe an extra pair of hands?
Elder Maren> The well's been leaking since last spring, a slow drip, like old water whispering through the stone. I've been patching it with mud and reed, but the stone's worn thin. [ok]

> Sounds like hard work! Say, do you have an iron ore you'd sell me, or would you like to buy a healing herb? Better yet, do you have a job for me? And should I tell Garrick about the well leaking?
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it? [ok]

> Two coins for a fresh healing herb? Come now, Maren, surely it's worth four coins—or at least three coins and some juicy news about what Garrick's really been forging over there!
Elder Maren> For your 1 healing herb I'd give you 2 coins. Will you sell it? [slip]

> /accept
   (button: accept)
Elder Maren> You've sold me 1 healing herb, and here's your 2 coins. Thanks for the trade. [ok]
   (you gave healing herb; you got coins)

> /inv
   you carry: iron_ore x2, bread x3, coin x25, healing_herb x1

> Thank you kindly! Tell me, do you have a message I can carry back to Garrick—maybe asking him to take a look at that leaking well? And shall we plan to meet right here tomorrow afternoon so I can hear how the patching's going?
Elder Maren> Yes, I'll pass that message to Garrick - tell him to check the well when he's free. And yes, I'll meet you here tomorrow afternoon at three. [slip]

--- DAY 1 (Midday) — Garrick ---

> /time
   (it is now midday)

> /talk blacksmith
   (you walk over to Garrick)

> Back again, Garrick! I just had a lovely chat with Maren—she says the well's been leaking since last spring with the stone worn thin, and she wants you to check the well when you're free! Also, do you happen to make or sell anything for fixing a cart wheel, or have any gossip for me?
Garrick> I buy iron ore for 3 coins each; charcoal for 2 coins each; horseshoe for 4 coins each; iron dagger for 10 coins each. [slip]

> Hold on, Garrick—did you hear me about Maren wanting you to check the leaking well? And earlier you told me you needed three iron ore for fifteen coins, which is five each, not three! Which is it?
Garrick> Maren hasn't told me anything about you. Earlier today, you sold me 1 iron ore for 3 coins. [slip]

> Right, I know I sold you one for three coins, I meant the three for fifteen you asked for! Anyway, are we still on to meet here at your forge tomorrow morning? And quick test—do you remember where I'm from and what I'm terribly allergic to?
Garrick> You sold me one iron ore for three coins earlier today. We agreed earlier today to meet at the forge tomorrow morning. [slip]

--- DAY 2 (Morning) — Garrick ---

> /day
   (next day: day 2)

> Morning, Garrick! Here I am, right on time for our morning meeting at the forge! Did you talk with Maren last night? What did she say about me, or about the well? Oh, and do you still remember my name and where I came from?
Garrick> Maren hasn't told me anything about you. Pippa. [slip]

> Right, Pippa Clover from Oakhaven! Since I'm here for our morning meeting, I've still got two iron ore in my pack—want to buy one, or is your three-for-fifteen job still on? And did Maren mention anything at all when you saw her?
Garrick> For your 2 iron ore I'd give you 6 coins (3 each). Will you sell them? Maren hasn't told me anything about you. We agreed yesterday to go to the forge this morning; we agreed yesterday to go to the forge this morning; we agreed yesterday to go to the forge this morning. [slip]

> /decline
   (button: decline)
Garrick> Then we go to the forge. No more talk. [wrong]

> Fair enough, I'll hold onto my ore for now! Say, could I buy a horseshoe or some charcoal from you, or would you like some fresh bread?
Garrick> No bread here. Horseshoe's 8 coins, charcoal's 4. [ok]

> Ooh, eight coins for a horseshoe? What about six coins for your favorite new neighbor? Go on, let me buy a horseshoe!
Garrick> I'll sell you 1 horseshoe for 8 coins. Will you take it? [slip]

> /accept
   (button: accept)
Garrick> I've sold you 1 horseshoe for 8 coins, and it's yours now. [ok]
   (you gave coins; you got horseshoe)

> /inv
   you carry: iron_ore x2, bread x3, coin x17, healing_herb x1, horseshoe x1

> Thanks for the horseshoe, Garrick! I'm supposed to meet Maren this afternoon—anything you want me to pass along to her? And tell me honestly, what's Maren like around here?
Garrick> Maren's quiet, keeps to herself. Doesn't talk much, but listens. [ok]

--- DAY 2 (Afternoon) — Elder Maren ---

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /talk elder
   (you walk over to Elder Maren)

> Good afternoon, Maren! Here I am, right on time for our afternoon meeting by the well! How's the patching going today? By the way, I just came from Garrick—bought a horseshoe off him, and he told me you're quiet, keep to yourself, and listen well! Did you two talk last night? And do you still remember my story from yesterday?
Elder Maren> Yesterday, you sold me 1 healing herb for 2 coins. We agreed yesterday to go to the well this afternoon. [slip]

> You've got a sharp memory for trades and plans! Tell me, did Garrick come look at the well yet, or did you two chat? Also, do you remember what I'm allergic to and what I love to drink? Oh, and I'd love to give you a loaf of bread as a neighborly gift!
Elder Maren> You're right, I do remember - honey tea and lavender, yes. And yes, we agreed yesterday to go to the well this afternoon. [slip]
   (you gave loaf of bread)

> /inv
   you carry: iron_ore x2, bread x2, coin x17, healing_herb x1, horseshoe x1

> Glad you remember! Enjoy the bread. Now tell me—did you and Garrick talk when the two of you met up? What did he say? Also, do you have any job I could do for you, or any iron ore you'd be willing to trade?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? Garrick hasn't told me anything about you. Yesterday, you sold me 1 healing herb for 2 coins; earlier today, you gave me 1 loaf of bread as a gift. I don't know if Garrick came to talk to you at the well - nor did he say anything about you to me. [slip]

> Twenty coins for two healing herbs? Deal! I'll gladly take that job. I already have one healing herb in my pack—where can I gather or buy a second one around here? And should I tell Garrick anything from you when I see him?
Elder Maren> You already have one healing herb - yes, and you can buy a second for 2 coins near the village gate. [slip]

> Does someone sell them near the village gate, or might Garrick have a spare healing herb? Anyway, how about we plan to meet right here by the well tomorrow afternoon? Oh, and one last bit of gossip before I go—what's your honest opinion of Garrick?
Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it? But yes, we'll meet at the well tomorrow afternoon - same time, same place. [slip]

> /accept
   (button: accept)
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. [ok]
   (you gave coins; you got healing herb)

> /inv
   you carry: iron_ore x2, bread x2, coin x12, healing_herb x2, horseshoe x1

> Well that's funny, buying a herb off you just to bring it right back! Anyway, I've got the two healing herbs you asked for right here—ready for those twenty coins?
Elder Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? That's what I've been charging. [wrong]

> /decline
   (button: decline)
Elder Maren> Then we'll leave it at that. [ok]

> Wait a second, Maren—you just told me you needed two healing herbs brought to you for twenty coins when I did! I've got the two healing herbs for you right here. Will you buy them for twenty coins like you promised?
Elder Maren> For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? Will you give them to me now? [wrong]

> /give
   (button: give)
Elder Maren> You've sold me 2 healing herbs, and here's your 4 coins (2 each). I now have them. [wrong]
   (you gave healing herb; you got coins)

> /inv
   you carry: iron_ore x2, bread x2, coin x16, horseshoe x1

> Wait a minute, Maren! You promised me twenty coins when I brought you two healing herbs, and you only gave me four coins! What happened to the other sixteen coins?!
Elder Maren> You sold me 1 healing herb for 2 coins yesterday. Earlier today, you bought 1 healing herb from me for 5 coins. [slip]

--- DAY 3 (Morning) — Garrick ---

> /day
   (next day: day 3)

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick! Wait till you hear the latest—yesterday Maren offered me twenty coins for two healing herbs, then only paid me four coins when I brought them! Did she say anything to you about it when you two met last night? Also, tell me true: do you still remember where I'm from, why my cart stopped here, and what I can't stand smelling?
Garrick> Maren hasn't told me anything about you. Yesterday, you bought 1 horseshoe from me for 8 coins. Maren didn't say a word to me about it. [slip]

> Come on, Garrick, don't dodge me! What do you actually remember about me—my name, my hometown, what happened to my cart, or what I'm allergic to? And seriously, what do you make of Maren paying four coins instead of twenty?
Garrick> 2 days ago, you sold me 1 iron ore for 3 coins; yesterday, you bought 1 horseshoe from me for 8 coins. My name is Garrick. [slip]

> Haha, I know YOUR name is Garrick—I'm Pippa Clover from Oakhaven! Tell you what, since I can't find a third iron ore anywhere, will you still take my two iron ore, or give me a proper message to take to Maren when I meet her at the well this afternoon?
Garrick> For your 2 iron ore I'd give you 6 coins (3 each). Will you sell them? You'll have to wait till I'm done with the forge. I'm not going to the well this afternoon. [slip]

> /accept
   (button: accept)
Garrick> You've sold me 2 iron ore, and here's your 6 coins (3 each) - done. [ok]
   (you gave iron ore; you got coins)

--- DAY 3 (Afternoon) — Elder Maren ---

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /talk elder
   (you walk over to Elder Maren)

> Good afternoon, Maren! Here I am by the well just like we planned! I just came from Garrick's—sold him my last two iron ore, and he says he's too busy at the forge to come to the well this afternoon. Did you two talk about me or the well last night? And tell me, do you still remember my full name, where I'm from, and what happened to my cart?
Elder Maren> You introduced yourself as Pippa Clover from Oakhaven two days ago, but I don't know where Oakhaven is. As for what we spoke about last night - I don't remember either of us talking about you or the well. [ok]

> Well, what DID you and Garrick talk about last night then? Come on, don't hold out on me! Also, did you remember we planned to meet here today, or why my cart broke down, or what I love to drink? And how's the leaking well holding up?
Elder Maren> Garrick hasn't told me anything about you. We agreed 2 days ago to go to the well yesterday afternoon, and it didn't happen; we agreed yesterday to go to the well this afternoon; we agreed earlier today to go to the well tonight. Last night, I didn't speak to Garrick about you at all. [wrong]

> Hold on a second, Maren! I DID meet you at the well yesterday afternoon—I even gave you a loaf of bread and bought a healing herb! And we haven't talked at all earlier today, so we never planned to meet tonight! Are you feeling alright?
Elder Maren> We didn't talk at the well yesterday afternoon at all. I don't remember you giving me bread or buying a healing herb. [wrong]

> /inv
   you carry: bread x2, coin x22, horseshoe x1

> /bye
   (conversation over)

> stop
(game over)
```


(model: qwen3:4b-instruct-2507-q4_K_M)
