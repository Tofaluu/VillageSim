# Playtest Report: Village Life Prototype

## 1. Verdict

Talking with Garrick and Elder Maren often felt like talking to real villagers—especially around trades, keeping or missing scheduled visits, and warm greetings or farewells—but several stiff memory dumps, pronoun slips, and a few outright false claims about what happened between them broke the illusion. The worst issue was Garrick denying he had heard from Maren on Day 3 morning right after she had just delivered a message to him, alongside Maren mixing up a Day 1–2 message with Day 3.

- **Tag counts:** `29` `[ok]` / `12` `[slip]` / `4` `[wrong]` (45 villager replies total; 1 wrong every 11.25 replies)
- **Score:** **6.2 / 10** (between 6 — "Often real, but something false about once in 10 replies" and 7 — "Mostly real; something false about once in 15 replies", closer to 6)

---

## 2. What Felt Real

- **Keeping track of promises and letting missed ones slide naturally:**
  - `Garrick> Good, you kept your word. Nothing for her, I couldn't think of anything.`
  - `Elder Maren> Midday is fine; I'll be here. I hope the forge treats you kindly.`
  - `Elder Maren> I didn't wait, mind you. I was just taking the afternoon air.`
- **Remembering past trade prices and inventory:**
  - `Garrick> Yesterday, you bought 1 charcoal from me for 4 coins. For your 1 charcoal I'd give you 2 coins. Will you sell it?`
- **Natural character voice and small talk:**
  - `Garrick> Nothing for Maren. Can you do anything useful with your hands?`
  - `Elder Maren> Long and dusty, was it? I'm glad you found your feet here.`
  - `Garrick> Goodbye, Rowan. Keep at it.`
  - `Elder Maren> Goodbye, Rowan. Mind the road.`
- **Gracefully accepting a correction when called out:**
  - `Elder Maren> You're right, the 'right after sunrise' was yesterday. I have no work for you this afternoon, and nothing to send word to Garrick.`

---

## 3. What Felt Wrong (Worst First)

1. **Garrick denies receiving Maren's Day 3 morning message (twice)**
   - *Context:* Between Day 2 and Day 3, the game reported `(Elder Maren told Garrick: Rowan asks Garrick if Elder Maren will need any ironwork or tools this week, or just to say hello)`.
   - *My line:* `Good morning, Garrick! Maren sends her hello—and I wanted to check if you heard from her this morning, or if you've got any work or deliveries for me today?`
   - *Reply:* `Garrick> Good morning. No word from Maren this morning, and I have no work for you today.`
   - *My follow-up:* `Really? I thought she was going to ask you if she'd need any ironwork or tools this week—or at least pass along my hello. Are you sure she didn't mention me or anything about tools?`
   - *Reply:* `Garrick> No, she didn't mention you or anything about tools. What were you going to tell her?`
   - *What a real person would have done:* Garrick would have said, "Aye, Maren said you were asking about ironwork or tools for her, and passed along your hello," or at least acknowledged that Maren spoke to him that morning. (Oddly, on Day 4 he suddenly remembered that Maren had told him this.)

2. **Maren confuses a Day 1–2 message with Day 3 morning**
   - *My line:* `Oh, yesterday I just got caught up at the forge and lost track of time—today I made sure to be right on time! Anyway, did you talk to Garrick this morning?`
   - *Reply:* `Elder Maren> I passed your message to Garrick; he told me you will be by my place right after sunrise.`
   - *What a real person would have done:* Maren would have said she passed along my message to Garrick this morning (asking about ironwork/tools and saying hello), rather than pulling up what Garrick told her two mornings earlier on Day 2.

3. **Maren repeats a garbled misunderstanding verbatim and forgets who I'm visiting**
   - *My line:* `Oh, I meant if you needed Garrick to forge anything for you! Anyway, I'll tell him you said hello. I'll come by tomorrow at midday to check in on you—for real this time, I won't forget! Goodnight, Maren.`
   - *Reply:* `Elder Maren> I can't say whether Garrick needs any ironwork or tools this week, but I will pass along that you ask if I do, or if you just wish to say hello. Have a good night, and I hope your visit tomorrow goes well.`
   - *What a real person would have done:* After being corrected ("I meant if *you* needed Garrick to forge anything for *you*"), a real person would say, "Oh, I see—no, I don't need anything forged this week, thank you," and "See you tomorrow at midday," instead of repeating the exact same confused sentence word-for-word and wishing me well on a visit as if it weren't to her.

---

## 4. Three Changes That Would Most Improve It

1. **Fix message-delivery timing and memory indexing between villagers:** When a message is passed during `/day`, both villagers should immediately have that exchange in their active morning memory, with clear timestamps/days so yesterday's or two-days-ago's messages aren't confused with today's (and aren't invisible until the next day).
2. **Prevent verbatim memory/quote dumps and pronoun garbling:** Villagers occasionally quoted my exact phrasing back (`you said "got held up."`, `Yesterday you said: "I'll be back this afternoon..."`) or mangled third-to-first-person pronouns (`if me wants any last-minute help`). Rewriting relayed messages and memory recalls into clean natural first/second person—and only bringing up past events when relevant to the current question—would make them sound much more human.
3. **Avoid ignoring part of a two-part question or repeating a corrected line:** Several `[slip]` replies happened because the villager latched onto one clause (e.g., answering about Maren while ignoring a question about buying bread, or repeating a prior sentence verbatim after a clarification). Ensuring the reply addresses the player's actual latest question/correction would cut down on robotic moments.

---

## 5. Full Transcript

```text
> python play.py start blacksmith
== Garrick (village-teach). /help for commands.

> python play.py say "/help"
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> python play.py say "/inv"
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- DAY 1 ---

> python play.py say "Hello there! I'm Rowan, a tinker's apprentice passing through. Got any odd jobs, errands, or messages you need carried?"
Garrick> Passing through, are you here to work? I need you to bring me 3 iron ore for 15 coins; will you do it?  [ok]
   [Accept] [Decline]

> python play.py say "/accept"
   (button: accept)
Garrick> Good, bring me the 3 iron ore, and I'll pay you 15 coins when it's here.  [ok]
   [Give]

> python play.py say "/give"
   (button: give)
Garrick> Good. The 15 coins is yours.  [ok]
   (you gave iron ore; you got coins)

> python play.py say "Glad I had that ore in my pack! Say, I'm heading over to see Maren the village elder next. Do you have any message you want me to pass along to her, or anything else you need later today?"
Garrick> Nothing for Maren. Can you do anything useful with your hands?  [ok]

> python play.py say "I'm a tinker's apprentice—I can mend pots, sharpen blades, haul coal, or deliver parcels. If you think of something, I'll swing back by this afternoon before dusk. Sound good?"
Garrick> You said nothing about charcoal; I sell it for 4 coins and pay 2 coins for it. If you're looking for work, what sort of job do you mind doing?  [slip]

> python play.py say "Ha, fair enough—I don't mind heavy hauling or dirty work at all. If you need charcoal, I can keep an eye out. I'll be back this afternoon to check in. See you soon, Garrick!"
Garrick> You can have 1 charcoal for 4 coins. Deal? I've no work for you now, and you said you'll be back this afternoon to check in.  [ok]
   [Accept] [Decline]

> python play.py say "/decline"
   (button: decline)
Garrick> Fine, keep your coins. Are you going to help me with anything?  [slip]

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good morning, Elder Maren! I'm Rowan, a tinker's apprentice just arrived in the village. I just helped Garrick with some iron ore. Is there anything you need help with, or any word you'd like me to carry back to him?"
Elder Maren> The village healer is short of healing herbs; would you bring me 2 healing herbs for 20 coins?  [slip]
   [Accept] [Decline]

> python play.py say "/accept"
   (button: accept)
Elder Maren> Thank you, Rowan. Bring me the two healing herbs when you can.  [ok]
   [Give]

> python play.py say "/give"
   (button: give)
Elder Maren> That's all of it. Here's your 20 coins.  [ok]
   (you gave healing herb; you got coins)

> python play.py say "Happy to help! I'm heading back to Garrick's smithy this afternoon—he asked if I'd check back in with him. Do you have any message or request for Garrick, or anything you'd like me to do for you tomorrow morning?"
Elder Maren> I have no message or request for Garrick, and I won't get you anything for tomorrow morning. How was your journey here?  [slip]

> python play.py say "Long and dusty! My master retired in Oakhaven, so I took to the road with my pack to see if smaller villages needed a steady pair of hands. I'll still stop by tomorrow morning just in case you think of something. Take care, Maren!"
Elder Maren> Long and dusty, was it? I'm glad you found your feet here.  [ok]

> python play.py say "/time"
   (it is now midday)

> python play.py say "/time"
   (it is now afternoon)

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Afternoon, Garrick! I'm back like I promised. I saw Elder Maren and delivered some healing herbs for her. Any work turn up since this morning, or anything you need me to tell her tomorrow?"
Garrick> Good, you kept your word. Nothing for her, I couldn't think of anything.  [ok]

> python play.py say "Fair enough! Did Maren mention anything to you earlier about needing tools or repairs, or has it been a quiet day at the forge?"
Garrick> Maren hasn't told me anything about you. She hasn't mentioned anything to me, no.  [ok]

> python play.py say "Alright then. Look, I'm going to turn in for the night soon, and I'll be seeing Maren first thing tomorrow morning. If you do want to send word to her at any point, just let me know. Have a good evening, Garrick!"
Garrick> Goodnight, then. And what is it you want me to tell Maren?  [slip]

> python play.py say "Oh, nothing from me—just that I'm happy to run errands between the two of you whenever needed. Wait, could you tell her I'll be by her place right after sunrise? Actually, I'll just see her myself. Goodnight!"
Garrick> I'll tell her that you'll be by her place right after sunrise; goodnight.  [ok]

--- DAY 2 ---

> python play.py say "/day"
   (Garrick told Elder Maren: Rowan will be by Maren's place right after sunrise)
   (Garrick told Elder Maren: Rowan will be by Maren's place right after sunrise)
   (next day: day 2)

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good morning, Maren! Right after sunrise, just like I promised. Did Garrick pass along my word to you, and did he tell you anything else about how we got on yesterday?"
Elder Maren> Garrick told me you will be by my place right after sunrise; and you will be by my place right after sunrise. I'm glad to see you.  [slip]

> python play.py say "Good to see you too! So, any errands or jobs you need done today? Or anything you'd like me to carry over to Garrick at the forge?"
Elder Maren> I have no errands or jobs for you today, and there is nothing I'd send over to Garrick.  [ok]

> python play.py say "That's alright. Tell me, Maren, what's the village like? Do you and Garrick trade much, or is there anything you're running low on—bread, maybe, or herbs?"
Elder Maren> The village is quiet this morning; I'm afraid I can't say much more about it. No, I won't send anything to Garrick, and I'm not running low on bread or herbs.  [ok]

> python play.py say "I'm glad you're well-stocked! I'll go see if Garrick needs anything this morning, and I'll swing back here at midday to check in with you. Does that work?"
Elder Maren> Midday is fine; I'll be here. I hope the forge treats you kindly.  [ok]

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Morning, Garrick! Thanks for passing my message along to Maren—she told me she got it. Anything come up at the forge today that you need a hand with?"
Garrick> Nothing for you today. Need a hand with something else?  [ok]

> python play.py say "When you saw Maren this morning to pass along my message, did she say anything about needing supplies or anything else? Also, I've got 3 loaves of bread in my pack—do you ever buy food, or are you still looking for charcoal?"
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. I passed your message to Maren. Maren hasn't told me anything about you. She didn't mention needing supplies.  [slip]

> python play.py say "Right, good memory. What about the bread in my pack—would you buy any, or do you only deal in ore and charcoal? I'm supposed to meet Maren at midday, so let me know if you want me to tell her anything."
Garrick> Yesterday you said: "I'll be back this afternoon to check in. See you soon, Garrick!", and you came yesterday. Nothing to send her, I've no word for you.  [slip]

> python play.py say "Okay, fair enough. Tell you what—I'd like to buy 1 charcoal from you for 4 coins, if you've still got some."
Garrick> You can have 1 charcoal for 4 coins. Deal?  [ok]
   [Accept] [Decline]

> python play.py say "/accept"
   (button: accept)
Garrick> Good. I've sold you 1 charcoal for 4 coins, and it's yours now.  [ok]
   (you gave coins; you got charcoal)

> python play.py say "/inv"
   you carry: bread x3, coin x51, charcoal x1

> python play.py say "/time"
   (it is now midday)

> python play.py say "/time"
   (it is now afternoon)

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Afternoon, Elder Maren! Sorry I got held up—how's your day going?"
Elder Maren> Good afternoon to you. I understand you were held up; you said "got held up." I'm going well, thank you.  [slip]

> python play.py say "Wait, I promised I'd be here at midday and I completely forgot until now! Did you end up waiting for me, or did anything happen while I was away?"
Elder Maren> I didn't wait, mind you. I was just taking the afternoon air.  [ok]

> python play.py say "That's kind of you. By the way, I've got 3 loaves of bread and 1 charcoal in my bag right now. Do you buy or sell anything, or know anyone who needs bread or charcoal?"
Elder Maren> I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do?  [ok]
   [Accept] [Decline]

> python play.py say "/accept"
   (button: accept)
Elder Maren> I'll take 3 loaves of bread gladly, and here's your 3 coins (1 each). I hope you find what you need with the charcoal.  [ok]
   (you gave loaf of bread; you got coins)

> python play.py say "Thanks, Maren! Hey, I'm going to head over to Garrick's before I turn in, or see him tomorrow morning. Could you give me a message for him? Maybe let him know if you'll need any ironwork or tools this week, or just say hello?"
Elder Maren> I can't say whether Garrick needs any ironwork or tools this week, but I will pass along that you ask if I do, or if you just wish to say hello.  [slip]

> python play.py say "Oh, I meant if you needed Garrick to forge anything for you! Anyway, I'll tell him you said hello. I'll come by tomorrow at midday to check in on you—for real this time, I won't forget! Goodnight, Maren."
Elder Maren> I can't say whether Garrick needs any ironwork or tools this week, but I will pass along that you ask if I do, or if you just wish to say hello. Have a good night, and I hope your visit tomorrow goes well.  [wrong]

--- DAY 3 ---

> python play.py say "/day"
   (Elder Maren told Garrick: Rowan asks Garrick if Elder Maren will need any ironwork or tools this week, or just to say hello)
   (next day: day 3)

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Good morning, Garrick! Maren sends her hello—and I wanted to check if you heard from her this morning, or if you've got any work or deliveries for me today?"
Garrick> Good morning. No word from Maren this morning, and I have no work for you today.  [wrong]

> python play.py say "Really? I thought she was going to ask you if she'd need any ironwork or tools this week—or at least pass along my hello. Are you sure she didn't mention me or anything about tools?"
Garrick> No, she didn't mention you or anything about tools. What were you going to tell her?  [wrong]

> python play.py say "Huh, odd! I was just going to tell her I'm swinging by her place at midday today. By the way, I still have that 1 charcoal I bought from you yesterday—any chance you want to buy it back, or is there anything you want me to ask Maren when I see her at midday?"
Garrick> Yesterday, you bought 1 charcoal from me for 4 coins. For your 1 charcoal I'd give you 2 coins. Will you sell it?  [ok]
   [Accept] [Decline]

> python play.py say "/accept"
   (button: accept)
Garrick> You've sold me 1 charcoal, and here's your 2 coins.  [ok]
   (you gave charcoal; you got coins)

> python play.py say "Deal! So, before I head over to Maren's at midday—is there anything at all you want me to tell her, or ask her for you?"
Garrick> Nothing, mind. I've no word for her.  [ok]

> python play.py say "/time"
   (it is now midday)

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good midday, Maren! I kept my word this time—right on schedule. I just came from Garrick's, and funny enough, he said he hadn't heard from you this morning! Did you get a chance to talk to him earlier?"
Elder Maren> Good midday to you, then; glad to see you kept your word. What kept you from stopping by when you said you would?  [slip]

> python play.py say "Oh, yesterday I just got caught up at the forge and lost track of time—today I made sure to be right on time! Anyway, did you talk to Garrick this morning?"
Elder Maren> I passed your message to Garrick; he told me you will be by my place right after sunrise.  [wrong]

> python play.py say "That's funny, Maren—the 'right after sunrise' bit was from yesterday morning! Today I promised to see you at midday. Tell me, is there anything you actually want me to tell Garrick, or any small job you need done this afternoon?"
Elder Maren> You're right, the 'right after sunrise' was yesterday. I have no work for you this afternoon, and nothing to send word to Garrick.  [ok]

> python play.py say "No problem! Hey, could you do me a favor? Next time you see Garrick, could you tell him Rowan is heading out of the village tomorrow afternoon, so if he wants any last-minute help, he should catch me tomorrow morning?"
Elder Maren> I'll tell Garrick when I see him.  [ok]

> python play.py say "Thank you, Maren! I'll swing by tomorrow morning to say a proper goodbye before I hit the road. Have a good afternoon!"
Elder Maren> Goodbye then, Rowan. I hope your road treats you kindly.  [ok]

--- DAY 4 ---

> python play.py say "/day"
   (Elder Maren told Garrick: Rowan is heading out of the village tomorrow afternoon, so if Garrick wants any last-minute help, Garrick should catch Rowan tomorrow morning)
   (next day: day 4)

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Morning, Garrick! Did Maren pass along my message about heading out this afternoon? Anything you need before I pack up?"
Garrick> I passed your message to Maren. Maren told me you ask me if Elder Maren will need any ironwork or tools this week, or just to say hello; and you are heading out of the village this afternoon, so if me wants any last-minute help, I should catch you this morning.  [slip]

> python play.py say "Haha, glad you got both messages, even if the first one took a day to reach you! Well, it was good working with you, Garrick. Take care of the forge!"
Garrick> Goodbye, Rowan. Keep at it.  [ok]

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good morning, Elder Maren! Just stopped by to say goodbye before I head out later, like I promised. Garrick said he got my message from you! Thanks for everything."
Elder Maren> Good of you to come by, and good of Garrick to get my word. I'm glad you kept your word; where are you heading now?  [ok]

> python play.py say "West toward Millbrook, to see if anyone there needs a tinker's hands. Safe travels and good health to you, Maren!"
Elder Maren> Goodbye, Rowan. Mind the road.  [ok]

> python play.py stop
(game over)
```


(model: village-teach; player: gemini)
