# Playtest Report — Village Prototype (Rowan)

## 1. Verdict, Tag Counts, and Score

**Verdict:** Talking with Garrick and Elder Maren mostly feels coherent and grounded in the village's items, names, and basic routines, especially when doing straightforward trades or light small talk. However, the illusion breaks whenever conversations lean on multi-turn context—both villagers frequently reverse who is offering work or items, recite memory logs verbatim, dodge follow-up questions, and in a few cases directly contradict what they just said. It feels like talking to polite, memory-assisted shopkeepers rather than fully present people.

- **Tag counts (53 villager replies):**
  - `[ok]`: 33
  - `[slip]`: 17
  - `[wrong]`: 3
- **Wrong rate:** 3 / 53 (about 1 in 17.7 replies)
- **Score:** **7.5 / 10** (between 7 "about once in 15 replies" and 8 "about once in 20 replies or less")

---

## 2. What Felt Real

- **Remembering personal details and promises across days:**
  - `Elder Maren> Good to see you back, Rowan; I do need a hand, if you're free to bring me 2 healing herbs for 20 coins - will you do it?`
  - `Elder Maren> I'll talk to Garrick at midday, and if I find an errand, I'll pass it to you then. Rest easy until the evening, Rowan.`
  - `Garrick> You said you're from Oakhaven, looking to earn a few coins running errands or lending a hand, and you've been in Thornwick a few days now.`
- **Natural world-building and small talk:**
  - `Elder Maren> Thank you for the kind thought; I'm not unwell today. What brings you to Thornwick?`
  - `Elder Maren> Garrick hasn't told me anything about you. Good evening to you too. I'm curious, do you know anything about the old tracks leading past the village gate?`
  - `Garrick> No, I've been in Thornwick since I was born. See you tomorrow midday, then.`
- **Smooth, unforced item handoffs:**
  - `Garrick> Thanks for the bread, I'm set for now. I'll wait until Maren gets here before we chat.` *(after automatically accepting a gifted loaf)*
  - `Elder Maren> You've sold me 1 loaf of bread, and here's your 1 coin. Nothing I'd wish you to remember; I trust you'll be fine on your way to Oakhaven.`

---

## 3. What Felt Wrong (Worst First)

1. **Direct self-contradiction in the same reply, followed by false denial (Day 4 Morning, Garrick)**
   - **My line:** `"Morning, Garrick! Did Elder Maren pass along my message about the outcrop near the gate? Have you got any work for me today?"`
   - **Reply:** `Garrick> Maren told me you said: "Good morning, Elder Maren! You just came from the forgeâ€"me mentioned he's thinking about taking on an apprentice. Did you two talk 2 days ago, in the morning? And do you have any errands you can help with 2 days ago?"; and you are planning to check the outcrop near the gate for iron ore this morning. Maren hasn't mentioned your message about the outcrop to me, and I don't have any work for you today.`
   - **Follow-up my line:** `"Wait—you just said Maren told you I'm checking the outcrop this morning, and then said she hadn't mentioned it! Which is it? Also, do you need me to pass any word back to her when I see her this afternoon?"`
   - **Follow-up reply:** `Garrick> I didn't say Maren mentioned it, I only passed along what you said to her - I have no word for her myself. No, I've no word for her myself, nothing I need sent.`
   - **What a real person would have done:** A real person would either say "Yes, Maren told me you're heading out to the outcrop this morning" or, when called out on contradicting themselves, laugh and correct themselves ("Sorry, my head's in the forge—I meant she *did* tell me about the outcrop, I just don't have extra work for you"). They wouldn't deny saying what they just said or claim they "passed along what you said to her."

2. **Forgetting what she herself told the player (Day 5 Morning, Elder Maren)**
   - **My line:** `"Fair enough! Since I'm seeing Garrick at midday, I've got a little time to chat—how long have you been Thornwick's elder? And did that setback at work from my first day ever get sorted out?"`
   - **Reply:** `Elder Maren> I've been Thornwick's elder for forty years, and I'm afraid I don't know about any setback at your first day.`
   - **What a real person would have done:** On Day 1 morning, Maren herself told Rowan, *"I've had a bit of a setback at work - no job for you today."* A real person might not remember every detail four days later, or might brush it off ("Oh, that old trouble? All sorted now, thank you"), but wouldn't claim they have no idea what setback you're talking about—and wouldn't misread "my first day" as "at your first day."

3. **Notable slips that broke immersion (not strictly false, but robotic):**
   - **Garbled verbatim message relay:** Garrick's quote of Maren (`"You just came from the forgeâ€"me mentioned he's thinking about taking on an apprentice. Did you two talk yesterday morning? And do you have any errands you can help with yesterday?"`) has broken pronoun replacement (`me mentioned`), broken time-shifting (`help with yesterday`), and encoding mojibake (`â€"`). A real person summarizes what someone told them in their own words.
   - **Role reversal on who is offering work/items:** Multiple times Garrick said *"if you've got more work for me"* / *"You've got no work for me today"* and Maren said *"you have no work for me today"* or *"you're welcome to a loaf for supper"* when the player was the one looking for work or offering bread.
   - **Missing scheduled promises:** When I deliberately skipped a promised midday meeting with Maren on Day 3 and showed up in the afternoon apologizing, she didn't react to the missed appointment at all.

---

## 4. Three Changes That Would Most Improve It

1. **Summarize relayed messages instead of injecting raw string-replaced quotes.** When one villager passes a message to another, have them paraphrase the gist naturally rather than reciting the player's exact message with pronoun/day substitutions (which caused `me mentioned`, `help with yesterday`, and `â€”`).
2. **Prevent memory-template collisions with live dialogue.** Garrick's self-contradiction (*"Maren told me ... you are planning to check the outcrop ... Maren hasn't mentioned your message about the outcrop"*) and Maren's *"2 days ago, you gave me 1 loaf of bread as a gift"* read like raw memory facts being pasted alongside default "no news" fallbacks. Unifying the prompt/context so the character checks what they actually know before generating a "haven't heard" line would eliminate both the contradictions and the robotic log-recitations.
3. **Track speaker roles and missed appointments.** Clearly separate who is the buyer/hirer vs. seller/helper (so villagers don't say *"you have no work for me"* or *"you're welcome to a loaf"* when offered one), and give villagers a lightweight reaction when the player actually keeps—or misses—a promised time of day.

---

## 5. Full Session Transcript

*Player character: **Rowan**, an errand-runner and traveler from Oakhaven.*

### Day 1 — Morning (Garrick)
- **Player:** `Morning! I'm Rowan, just walked in from Oakhaven. Looking to earn a few coins running errands or lending a hand. Need anything done around the forge?`
  - **Garrick>** The forge's out of ore, so bring me 3 iron ore for 15 coins - will you do it? `[ok]`
- **Player:** `/accept`
  - **Garrick>** Good, thank you. Just bring me those 3 iron ore when you're done. `[ok]`
- **Player:** `Actually, you're in luck—I picked up three chunks of iron ore on the road from Oakhaven. Want them now?`
  - **Garrick>** You've got the 3 iron ore I need, so bring them over and I'll pay you 15 coins once you hand them over. `[slip]`
- **Player:** `/give`
  - **Garrick>** That's all of it. Here's your 15 coins. `[ok]`
- **Player:** `Thanks, Garrick. I'm heading over to see Elder Maren next—want me to pass along any message to her, or check back with you this afternoon?`
  - **Garrick>** I've no word for her myself, nothing I need sent. I'll be here if you need me later. `[ok]`

### Day 1 — Morning (Elder Maren)
- **Command:** `/talk elder` *(walk over to Elder Maren)*
- **Player:** `Good morning, Elder Maren! I'm Rowan, just arrived from Oakhaven. I just dropped off some iron ore for Garrick at the forge. Do you have any errands or messages I could help with?`
  - **Elder Maren>** Morning to you, Rowan. I've no errands today, though I've had a bit of a setback at work - no job for you today. `[ok]`
- **Player:** `Sorry to hear about the setback—anything serious? I've got bread and healing herbs in my pack if you're unwell, or I could ask Garrick if he can help fix something.`
  - **Elder Maren>** Thank you for the kind thought; I'm not unwell today. What brings you to Thornwick? `[ok]`
- **Player:** `Just passing through Thornwick looking for honest work and maybe a warm meal. Tell you what—I'll check back with you this afternoon in case anything comes up. Anything you want me to tell Garrick in the meantime?`
  - **Elder Maren>** No word for Garrick from me today, thank you. I'll be right here in the square if you can't find me. `[ok]`

### Day 1 — Midday (Garrick)
- **Command:** `/time` *(it is now midday)*, `/talk blacksmith`
- **Player:** `Hey Garrick, back again. I spoke with Elder Maren in the square—she mentioned having a setback at work today, though she didn't say what. Do you know what's troubling her, or need a hand with anything this midday?`
  - **Garrick>** Nothing I can tell you, and I don't need any help right now. `[ok]`
- **Player:** `Fair enough, I won't keep you from the anvil. I've got fresh bread in my pack if you want any, otherwise I'll swing by tomorrow morning to see if you've got more work.`
  - **Garrick>** I don't buy bread, and I'm not in need of it today. Swing by tomorrow morning if you've got more work for me. `[slip]`

### Day 1 — Afternoon (Elder Maren)
- **Command:** `/time` *(it is now afternoon)*, `/talk elder`
- **Player:** `Good afternoon, Elder Maren! Back just like I promised. Anything come up since this morning that you need a hand with?`
  - **Elder Maren>** Good to see you back, Rowan; I do need a hand, if you're free to bring me 2 healing herbs for 20 coins - will you do it? `[ok]`
- **Player:** `/accept`
  - **Elder Maren>** Thank you, dear. In that case, please bring me those 2 healing herbs. `[ok]`
- **Player:** `You're in luck—I still have those two healing herbs in my pack from earlier! Here you go.`
  - **Elder Maren>** Shake on it, then? I'm glad we've settled that. `[slip]`
- **Player:** `/give`
  - **Elder Maren>** Thank you kindly, Rowan; I'll take these for 20 coins and we're done then. `[ok]`
- **Player:** `Glad to help! Earlier you said you weren't unwell—are the herbs for someone else, or for that setback at work? Also, I'm going to see Garrick tomorrow morning; want me to tell him anything?`
  - **Elder Maren>** Healing herb is 5 coins each. I have no word for Garrick today, thank you. I'll sell you 1 healing herb for 5 coins. Will you take it? `[slip]`
- **Player:** `/decline`
  - **Elder Maren>** Quite alright, then. I'll keep them, and you keep your coins, though I'm glad we're settled for today. `[ok]`

### Day 2 — Morning (Garrick)
- **Command:** `/day` *(next day: day 2)*, `/talk blacksmith`
- **Player:** `Morning, Garrick! Just keeping my promise to swing by this morning. Got any work for me today, or did you and Elder Maren talk about anything?`
  - **Garrick>** Maren hasn't told me anything about you. Good to see you, Rowan. What do you think about taking on an apprentice, or if you know anyone who might be worth teaching? `[ok]`
- **Player:** `Taking on an apprentice sounds smart if the forge is busy. I'm mostly a traveler, so I might not stay long enough to learn proper smithing—unless you need short-term help? Want me to ask Elder Maren if anyone in Thornwick is looking for an apprenticeship?`
  - **Garrick>** I've got no work for you today. If you ask Maren, I've nothing to send - I'm looking for an apprentice, not just passing word. `[slip]`
- **Player:** `Alright, I won't push it. Out of curiosity, when you saw Maren earlier, did she mention how her work setback went? I brought her some healing herbs yesterday afternoon.`
  - **Garrick>** Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Maren hasn't told me anything about you. You've got no work for me today, either. `[slip]`

### Day 2 — Morning (Elder Maren)
- **Command:** `/talk elder`
- **Player:** `Good morning, Elder Maren! I just came from the forge—Garrick mentioned he's thinking about taking on an apprentice. Did you two talk this morning? And do you have any errands I can help with today?`
  - **Elder Maren>** No, we haven't spoken this morning, and I have no errands for you today either. Have you been thinking of anything at all I can help you with instead? `[ok]`
- **Player:** `That's kind of you to ask! I'm mostly just looking to earn a few coins and learn the village. Do you know anyone in Thornwick who'd make a good apprentice for Garrick? I can pass their name along when I see him at midday.`
  - **Elder Maren>** I'll tell Garrick when I see him. Are you still looking to earn a few coins and learn the village, or was there something else you needed? `[slip]`
- **Player:** `Yes, still looking for odd jobs! Tell you what, I'll come back around evening—maybe by then you'll have spoken with Garrick or thought of an errand.`
  - **Elder Maren>** I'll talk to Garrick at midday, and if I find an errand, I'll pass it to you then. Rest easy until the evening, Rowan. `[ok]`

### Day 2 — Midday (Garrick)
- **Command:** `/time` *(it is now midday)*, `/talk blacksmith`
- **Player:** `Hey Garrick, how's midday treating you? Maren mentioned she was going to talk to you around now—have you two caught up yet? Also, I've got fresh bread if you're hungry for lunch.`
  - **Garrick>** No, we haven't caught up yet. `[ok]`
- **Player:** `Here, take a loaf of bread on the house—no charge. Want me to remind Maren to swing by, or are you all set?`
  - **Garrick>** Thanks for the bread, I'm set for now. I'll wait until Maren gets here before we chat. `[ok]`

### Day 2 — Evening (Elder Maren)
- **Command:** `/time` *(afternoon)*, `/time` *(evening)*, `/talk elder`
- **Player:** `Evening, Elder Maren! Back as promised. Did you get a chance to talk with Garrick today, and did any errand turn up for me?`
  - **Elder Maren>** Garrick hasn't told me anything about you. Good evening to you too. I'm curious, do you know anything about the old tracks leading past the village gate? `[ok]`
- **Player:** `I walked in from Oakhaven yesterday morning and noticed some overgrown wheel ruts near the gate—didn't think much of them at the time. Want me to scout them out tomorrow morning and report back?`
  - **Elder Maren>** I'm afraid I don't have any errands for you now, and nothing has changed since you mentioned those ruts by the gate. How are you settling in? `[slip]`
- **Player:** `Settling in nicely, thank you! Folks here have been welcoming—Garrick even took a loaf of bread off my hands at midday. Want a loaf for supper? Either way, I'll swing by tomorrow at midday to see how you're doing.`
  - **Elder Maren>** It's good to hear you're settling in well, and you're welcome to a loaf for supper. I'll be here tomorrow at midday, just as you said. `[slip]`

### Day 3 — Morning (Garrick)
- **Command:** `/day` *(Elder Maren told Garrick: Rowan said: "Good morning, Elder Maren! Rowan just came from the forge—Garrick mentioned he's thinking about taking on an apprentice. Did you two talk this morning? And do you have any errands Rowan can help with today?")*, `/talk blacksmith`
- **Player:** `Morning, Garrick! How's the forge today? Did Elder Maren happen to mention anything to you about me or that apprentice idea?`
  - **Garrick>** Maren told me you said: "Good morning, Elder Maren! You just came from the forgeâ€"me mentioned he's thinking about taking on an apprentice. Did you two talk yesterday morning? And do you have any errands you can help with yesterday?". The forge is working fine today, nothing much to report. `[slip]`
- **Player:** `Glad the forge is running smoothly. Do you need any supplies today—iron, coal, anything—or want me to carry a message over to Elder Maren?`
  - **Garrick>** I don't sell iron ore, but I pay 3 coins each for it. How are you heading today? `[slip]`
- **Player:** `Doing well, thanks! By the way, how was that loaf of bread I gave you yesterday? And if I run into Maren later, should I tell her you're still looking for an apprentice?`
  - **Garrick>** Yesterday, you gave me 1 loaf of bread as a gift. As for Maren, nothing to send her right now. `[slip]`

### Day 3 — Afternoon (Elder Maren)
- **Command:** `/time` *(midday — skipped)*, `/time` *(afternoon)*, `/talk elder`
- **Player:** `Afternoon, Elder Maren! How's your day going? Sorry I got sidetracked at midday—got anything I can help with now?`
  - **Elder Maren>** My day is quite unhurried, thank you for asking, though I have no work for you just now. I'm glad you're back, and I don't know anything else about what you're after. `[slip]`
- **Player:** `By the way, did Garrick say anything to you when you two spoke? He mentioned you told him I'd asked about his apprentice search.`
  - **Elder Maren>** I passed your message to Garrick. Garrick hasn't told me anything about you. `[ok]`
- **Player:** `Got it. Since things are quiet, do you know where a traveler like me could find odd jobs or supplies around Thornwick—maybe iron ore or herbs? I've got 55 coins burning a hole in my pocket, and two loaves of bread left.`
  - **Elder Maren>** You can find iron ore at the outcrop near the village gate, free for anyone to pick up. `[ok]`
- **Player:** `Oh, good to know! Do healing herbs grow out that way too? And if you see Garrick before I do, could you tell him I'm planning to check the outcrop near the gate for iron ore tomorrow morning?`
  - **Elder Maren>** 1 healing herb would be 5 coins from me. Would you like it? And I'll be sure to tell Garrick that you plan to check the outcrop near the gate for iron ore tomorrow morning. `[ok]`
- **Player:** `/accept`
  - **Elder Maren>** I've sold you 1 healing herb for 5 coins, and it's yours now. `[ok]`
- **Player:** `Thanks, Maren! Here, have a loaf of bread too so you don't have to cook tonight. I'll come back tomorrow afternoon to check in.`
  - **Elder Maren>** Thank you kindly, that's much appreciated. I look forward to seeing you tomorrow afternoon. `[ok]`

### Day 4 — Morning (Garrick)
- **Command:** `/day` *(Elder Maren told Garrick: Rowan is planning to check the outcrop near the gate for iron ore tomorrow morning)*, `/talk blacksmith`
- **Player:** `Morning, Garrick! Did Elder Maren pass along my message about the outcrop near the gate? Have you got any work for me today?`
  - **Garrick>** Maren told me you said: "Good morning, Elder Maren! You just came from the forgeâ€"me mentioned he's thinking about taking on an apprentice. Did you two talk 2 days ago, in the morning? And do you have any errands you can help with 2 days ago?"; and you are planning to check the outcrop near the gate for iron ore this morning. Maren hasn't mentioned your message about the outcrop to me, and I don't have any work for you today. `[wrong]`
- **Player:** `Wait—you just said Maren told you I'm checking the outcrop this morning, and then said she hadn't mentioned it! Which is it? Also, do you need me to pass any word back to her when I see her this afternoon?`
  - **Garrick>** I didn't say Maren mentioned it, I only passed along what you said to her - I have no word for her myself. No, I've no word for her myself, nothing I need sent. `[wrong]`
- **Player:** `Alright, fair enough. Hey, since I've been in Thornwick a few days now, do you remember where I came from and what I brought you on my first day? Just curious if my memory's holding up.`
  - **Garrick>** You said you're from Oakhaven, looking to earn a few coins running errands or lending a hand, and you've been in Thornwick a few days now. `[ok]`

### Day 4 — Afternoon (Elder Maren)
- **Command:** `/time` *(midday)*, `/time` *(afternoon)*, `/talk elder`
- **Player:** `Good afternoon, Elder Maren! Back just like I promised yesterday. How was that loaf of bread for supper? And what did Garrick say when you told him about me checking the outcrop?`
  - **Elder Maren>** It was no trouble at all, for you gave it to me yesterday so I wouldn't have to cook. `[slip]`
- **Player:** `Glad it saved you some cooking! Did Garrick say anything back when you told him I'd check the outcrop? Also, any new jobs or errands today?`
  - **Elder Maren>** I passed your message to Garrick. Garrick hasn't told me anything about you. `[slip]`
- **Player:** `Gotcha. Hey, I've still got this healing herb I bought from you yesterday, plus one last loaf of bread. Want to buy either of them, or do you happen to remember how many coins you paid me for those two herbs on my first day?`
  - **Elder Maren>** I can't help you with the bread or the herb, and you have no work for me today. `[slip]`
- **Player:** `Alright, no problem. I'm going to walk over and check on Garrick before evening sets in—is there anything at all you'd like me to tell him for you? Even just a hello or a time to meet?`
  - **Elder Maren>** No need to pass word to him, and I'm glad to say I did swing by yesterday, just as I said I would two days ago. `[ok]`

### Day 4 — Evening (Garrick)
- **Command:** `/time` *(evening)*, `/talk blacksmith`
- **Player:** `Evening, Garrick! Maren told me she swung by to see you yesterday. How's the apprentice hunt going? Also, I've got 1 healing herb and 1 loaf of bread left if you need either.`
  - **Garrick>** Maren swinging by is fine, no word for you to pass along. As for an apprentice, I'm still waiting on someone with the hands and patience for it, so no news there. `[ok]`
- **Player:** `Makes sense, smithing takes patience. I'll swing by tomorrow at midday to check in. Have you ever been over to Oakhaven yourself, or lived in Thornwick your whole life?`
  - **Garrick>** No, I've been in Thornwick since I was born. See you tomorrow midday, then. `[ok]`

### Day 5 — Morning (Elder Maren)
- **Command:** `/day` *(next day: day 5)*, `/talk elder`
- **Player:** `Good morning, Elder Maren! I'm heading to see Garrick at midday like I promised him. Anything you want me to tell him, or any errands you need done today?`
  - **Elder Maren>** Good morning to you too. Nothing for you to tell him today, and I'm not asking for any errands at the moment. `[ok]`
- **Player:** `Fair enough! Since I'm seeing Garrick at midday, I've got a little time to chat—how long have you been Thornwick's elder? And did that setback at work from my first day ever get sorted out?`
  - **Elder Maren>** I've been Thornwick's elder for forty years, and I'm afraid I don't know about any setback at your first day. `[wrong]`

### Day 5 — Midday (Garrick)
- **Command:** `/time` *(midday)*, `/talk blacksmith`
- **Player:** `Midday, Garrick! Back just like I said. I just spoke with Elder Maren—she said she's been elder here for forty years, though she didn't have any errands or messages today. Anything you need from me?`
  - **Garrick>** Good to see you. Right now I don't have any work for you, I'm afraid. `[ok]`
- **Player:** `No worries! Hey, do you know anything about those old tracks leading past the village gate? Elder Maren asked me about them a few days ago.`
  - **Garrick>** No, I don't know anything about those old tracks, and it's not me who talks to Maren about them. Are you heading to the gate, then? `[ok]`
- **Player:** `Thinking about heading back toward the gate soon to continue my travels, yeah—just wanted to say proper goodbyes first. Want my last loaf of bread for the road, or should I offer it to Maren?`
  - **Garrick>** Bye now. I'm not buying that loaf of bread. `[ok]`

### Day 5 — Midday (Elder Maren)
- **Command:** `/talk elder`
- **Player:** `Elder Maren, I'm getting ready to head back down the road toward Oakhaven soon. Before I go, would you like my last loaf of bread? And is there anything you want me to remember about Thornwick?`
  - **Elder Maren>** 2 days ago, you gave me 1 loaf of bread as a gift. I could pay you 1 coin for your 1 loaf of bread. Would that do? `[slip]`
- **Player:** `/accept`
  - **Elder Maren>** You've sold me 1 loaf of bread, and here's your 1 coin. Nothing I'd wish you to remember; I trust you'll be fine on your way to Oakhaven. `[ok]`
- **Player:** `Thank you for everything, Elder Maren—and give my best to Garrick. Safe days in Thornwick!`
  - **Elder Maren>** Goodbye to you as well. I'll tell Garrick you give best to him when I see him. `[ok]`


(model: village-one; player: gemini)
