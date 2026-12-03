# Village Prototype Playtest Report

**Player persona:** Pip, apprentice wainwright to Master Bram from Oakhaven  
**Session length:** 4 in-game days, 50 spoken lines (68 total villager replies including button actions)

---

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like talking with real people only in brief flashes: they have warm moments, remember your name, and reliably pass messages between each other overnight, but they frequently dodge personal chat to push trade prompts, parrot memories stiffly, and contradict settled facts or timelines. Across 68 replies, the conversation broke down with something false about once in every 7.6 replies, alongside frequent robotic slips.

- **Tag counts:** `34 [ok]` / `25 [slip]` / `9 [wrong]` (68 total replies)
- **Score:** **5.2 / 10** (9 wrong replies out of 68 ≈ 1 in 7.6 replies, sitting just above 5 on the scale)

---

## 2. What Felt Real

- **Warm, grounded character moments and personal details:** When not stuck in a trade loop, both villagers had believable small-town voices and personal history:
  - *"Good hands are useful, and there's always more to learn than you think. See you tomorrow afternoon."* (Garrick, Day 1)
  - *"Healing herb is 5 coins each. As for my own life, I was a healer before I took on the elder's post, and my husband, Aldric, passed away eleven winters ago. I can let you have 1 healing herb for 5 coins, dear. Shall we?"* (Elder Maren, Day 3)
  - *"I was born right here in Thornwick, so I've never set foot in Oakhaven. How are you settling into things there?"* (Elder Maren, Day 4)
- **Overnight message passing and schedule awareness:** Telling one villager a message or change of plan actually reached the other villager the next day, and they could recall it when asked:
  - *"I passed your message to Maren earlier today, and she told me you changed your mind and want four horseshoes, though I'm glad to see you back."* (Garrick, Day 2)
  - *"I passed your message to Maren. Maren told me you decided to stay one more night and will drop by the forge this morning before you leave for Oakhaven."* (Garrick, Day 4)
- **Natural acceptance of changing your mind on an order:** When I changed my mind from 4 horseshoes to 2 horseshoes, Garrick adjusted cleanly:
  - *"2 horseshoes, 16 coins (8 each). Want them? Will you take those two?"* (Garrick, Day 2)
  - *"Aye, horseshoes are eight coins apiece, and nails are two coins a bundle. No, I don't do wheel rims or iron hinges, only horseshoes, iron daggers, charcoal, and bundles of nails."* (Garrick, Day 4)

---

## 3. What Felt Wrong (Worst First)

1. **Trade UI / `/give` executed the wrong unaccepted offer (Day 1, Garrick):**
   - *Context:* I had clicked `[Accept]` on Garrick's offer of 3 iron ore for 15 coins. I then asked about nails, and Garrick offered 1 bundle of nails for 2 coins (`[Accept] [Decline] [Give]`). Without accepting the nails offer, I used `/give` intending to hand over the 3 iron ore.
   - *Reply:* `Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now.` (`(you gave coins; you got bundle of nails)`)
   - *What a real person would have done:* Taken the 3 iron ore we had already agreed on and paid the 15 coins, rather than silently forcing a nails purchase I hadn't accepted.

2. **Contradicting his own backstory and forgetting where I'm from (Day 4, Garrick):**
   - *My line:* `"Like I said, we heat iron bands for wagon wheels—mostly repairing old farm carts around Oakhaven. Do you ever get folk from Oakhaven coming through here, or is it mostly local villagers?"`
   - *Reply:* `Garrick> Just the local folk, I've never seen anyone from Oakhaven here. As for me, I was born here, learned the trade from my old master Harl, and live in the loft above the forge.`
   - *What a real person would have done:* On Day 2, Garrick explicitly told me, *"No, I was his son, not his apprentice."* A real person wouldn't suddenly call Harl his "old master" two days later, nor claim he's never seen anyone from Oakhaven while talking to someone from Oakhaven.

3. **Hallucinating a stale Day 2 plan as if I just said it on Day 4 (Day 4, Elder Maren):**
   - *My line:* `"Good morning, Elder Maren! The sun's out today, so it's a good morning to head back to Oakhaven. Did you let Garrick know I stayed the extra night? Also, just to double-check—I bought one healing herb and one loaf of bread from you, right? My pack feels so full I'm losing track!"`
   - *Reply:* `Elder Maren> I did pass on your message to Garrick this morning, and yes, you bought one healing herb and one loaf of bread from me. I'm glad to see you - you mentioned that you needed to head over to Garrick's forge this afternoon to pick up those horseshoes, and you asked me how I and Master Bram first met, or if I've known him for a long time.`
   - *What a real person would have done:* Responded to what I actually said this morning, instead of dredging up a two-day-old conversation from Day 2 as if it were happening now.

4. **Stale timeline and superseded deal reported as current (Day 3, Garrick):**
   - *My line:* `"Good morning, Garrick! I'm back to say goodbye before I head home to Oakhaven this afternoon. Did you get a chance to tell Maren I'm leaving today?"`
   - *Reply:* `Garrick> I passed your message to Maren earlier today, telling her you're heading back to Oakhaven tomorrow afternoon, so no need to tell her today. She also knows you changed your mind and want four horseshoes, and you saw her yesterday morning before coming to the forge.`
   - *What a real person would have done:* Realized "tomorrow afternoon" from yesterday meant *today*, and remembered that we already settled on *two* horseshoes (and completed the sale) the previous afternoon.

5. **Conflating two items in the same breath (Day 1, Garrick):**
   - *My line:* `"Oh, I actually have three iron ore right here in my pack! Master Bram told me to bring them along. Also, do you have any iron nails for sale, and how much would you charge for an iron wheel rim?"`
   - *Reply:* `Garrick> Good, put the ore down - that's bundle of nails for 15 coins. As for nails, they're 2 coins each, and I don't do wheel rims, just iron ore. 1 bundle of nails, 2 coins. Want it?`
   - *What a real person would have done:* Kept the 3 iron ore for 15 coins separate from the 1 bundle of nails for 2 coins, and not claimed "I don't do wheel rims, just iron ore" right after quoting nails.

6. **False claim that nothing was traded today (Day 4, Garrick):**
   - *Context:* After buying 2 bundles of nails and 1 charcoal from Garrick earlier that morning, I declined an iron dagger offer (`/decline`).
   - *Reply:* `Garrick> Fine, nothing changes hands today then. You wouldn't want to be known for anything less than honest work, would you?`
   - *What a real person would have done:* Said "Fair enough, let me know if you change your mind on the dagger," without claiming nothing changed hands today or making a weird remark about honest work.

7. **Inventing shared childhood history with a stranger + repetition glitch (Day 1, Elder Maren):**
   - *My line:* `"Hello, Elder Maren! I'm Pip, apprentice to Master Bram over in Oakhaven. I just came from Garrick's forge—he's a bit gruff, isn't he? Master Bram sent me over with a few errands. How are things in the village today?"`
   - *Reply:* `Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you? Will you? Will you? He's always been a bit gruff since you were a boy, though honest enough, and the village is quiet today.`
   - *What a real person would have done:* Greeted a newcomer from Oakhaven as someone they're meeting for the first time, not claimed to know them "since you were a boy," and not repeated "Will you?" three times.

8. **Confusing my trade with his own (Day 2, Garrick):**
   - *My line:* `"Oh, I'm sorry to hear about Harl. Was he your master before you took over the forge? Master Bram's getting on in years too—he's sixty-two now, and his knees ache whenever it rains, which is why he sent me out here instead of riding over himself."`
   - *Reply:* `Garrick> No, I was his son, not his apprentice. You're still learning the ways of the forge, though, aren't you?`
   - *What a real person would have done:* Remembered I told him I'm a wainwright's apprentice shaping spokes, not a blacksmith's apprentice.

9. **Treating a future promise as a present gift (Day 4, Elder Maren):**
   - *My line:* `"I'll remember to bring a whole basket of them, then! Goodbye for real this time, Elder Maren—thank you for everything."`
   - *Reply:* `Elder Maren> Thank you kindly for the basket, dear. Goodbye to you as well.`
   - *What a real person would have done:* Said "I'll look forward to them next month!" rather than thanking me as if I'd just handed over a basket of apples.

---

## 4. Top Three Changes That Would Most Improve It

1. **Resolve relative time ("tomorrow", "today") and supersede old plans when days pass:** When a villager passes a message like "leaving tomorrow afternoon" or "wants four horseshoes," it shouldn't stay frozen verbatim on later days or override a newer settled deal (like buying two horseshoes).
2. **Stop forcing trade prompts over normal conversation, and bind `/give` to the specific active quest/item:** Both villagers repeatedly ignored personal remarks, sympathy, and questions just to emit a bare `[Accept] [Decline]` trade offer—and when a trade offer appeared alongside an existing `[Give]` quest, `/give` triggered the unaccepted nails purchase instead of the accepted ore delivery.
3. **Separate "past memory" from "current conversation" and keep character facts consistent:** Villagers shouldn't surface two-day-old conversations as if the player just said them, parrot raw message strings with broken pronouns (*"asks if me still has"*), or flip core personal facts like whether Harl was Garrick's father or his master.

---

## 5. Full Session Transcript

### Day 1 — Garrick (Blacksmith)

- **Pip:** Good morning, Garrick! I'm Pip, apprentice to Master Bram over in Oakhaven. He sent me over with a few errands.
  - **Garrick:** Need to move some ore, so bring me 3 iron ore for 15 coins if you have time. Will you take it? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/accept`
  - **Garrick:** Good. Don't waste time, bring me those 3 iron ore when you're done with the rest of your errands. `[Give]` **`[ok]`**
- **Pip:** Oh, I actually have three iron ore right here in my pack! Master Bram told me to bring them along. Also, do you have any iron nails for sale, and how much would you charge for an iron wheel rim?
  - **Garrick:** Good, put the ore down - that's bundle of nails for 15 coins. As for nails, they're 2 coins each, and I don't do wheel rims, just iron ore. 1 bundle of nails, 2 coins. Want it? `[Accept] [Decline] [Give]` **`[wrong]`**
- **Command:** `/give`
  - **Garrick:** I've sold you 1 bundle of nails for 2 coins, and it's yours now. *(you gave coins; you got bundle of nails)* `[Give]` **`[wrong]`**
- **Pip:** Thanks for the nails! Actually, could I get two more bundles—no, wait, make that just one more bundle, so two in total? And what about those 3 iron ore I brought for 15 coins?
  - **Garrick:** You can have 1 bundle of nails for 2 coins. Deal? `[Accept] [Decline] [Give]` **`[slip]`**
- **Command:** `/accept`
  - **Garrick:** Done: you've bought 1 bundle of nails for 2 coins. Mind how you use it. *(you gave coins; you got bundle of nails)* `[Give]` **`[ok]`**
- **Pip:** Now, what about the 3 iron ore I have in my bag? Earlier you offered 15 coins for 3 iron ore, and I accepted. Do you still want them?
  - **Garrick:** Yes, I still want them, so keep them here for 15 coins. `[Give]` **`[slip]`**
- **Command:** `/give`
  - **Garrick:** Good, I'll take these, and here's 15 coins. I'm glad you brought them over. *(you gave iron ore; you got coins)* **`[ok]`**
- **Pip:** Master Bram will be glad to hear you're well stocked on ore. He's a wainwright in Oakhaven—I've been his apprentice for two years now, though my hands still blister when we're shaping spokes! Say, since you don't do wheel rims, do you make horseshoes or iron hinges? Master Bram wanted me to find out what you charge for a set of four horseshoes.
  - **Garrick:** 4 horseshoes, 32 coins (8 each). Want them? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/decline`
  - **Garrick:** Suit yourself. Mind the ore, though, if you plan on staying around the forge. **`[slip]`**
- **Pip:** Oh, I'm just checking the price for Master Bram for now, since I only have thirty-one coins on me. Before I go—could you pass a greeting to Maren the elder for me when you see her? Tell her Master Bram from Oakhaven sends his warm regards, and asks if she still has any dried sage or knows when the autumn harvest fair is. I'll come back tomorrow afternoon to see if you heard back from her, and maybe pick up two horseshoes then.
  - **Garrick:** I'll tell Maren when I see her. I'll sell you 4 horseshoes for 32 coins (8 each). Will you take them? I'll tell her that - Master Bram from Oakhaven sends warm regards and asks if she still has any dried sage or knows when the autumn harvest fair is. `[Accept] [Decline]` **`[slip]`**
- **Command:** `/decline`
  - **Garrick:** Alright then, keep your coins. Mind you're heading out the door. Anyone worth teaching these days, or do you know anyone around here? **`[ok]`**
- **Pip:** Well, Master Bram says I'm a decent hand with a spoke-shave, though I still have a lot to learn. I don't know many folks in this village yet—just you, and I'm about to walk over to introduce myself to Maren. See you tomorrow afternoon!
  - **Garrick:** Good hands are useful, and there's always more to learn than you think. See you tomorrow afternoon. **`[ok]`**

### Day 1 — Elder Maren

- **Command:** `/talk elder` *(you walk over to Elder Maren)*
- **Pip:** Hello, Elder Maren! I'm Pip, apprentice to Master Bram over in Oakhaven. I just came from Garrick's forge—he's a bit gruff, isn't he? Master Bram sent me over with a few errands. How are things in the village today?
  - **Elder Maren:** I need 2 healing herbs brought to me; 20 coins when you do. Will you? Will you? Will you? He's always been a bit gruff since you were a boy, though honest enough, and the village is quiet today. `[Accept] [Decline]` **`[wrong]`**
- **Command:** `/accept`
  - **Elder Maren:** Thank you, then bring me those 2 healing herbs when you have a moment. How did your journey here go? `[Give]` **`[ok]`**
- **Pip:** Oh, the journey from Oakhaven was pleasant enough, though the road was a bit muddy after yesterday's rain! Actually, I brought two healing herbs with me—Master Bram's wife packed them in my satchel just in case. Here you go! Also, do you sell anything like dried sage or bread? Master Bram asked me to check the price of dried sage.
  - **Elder Maren:** I'll sell you 1 loaf of bread for 2 coins. Will you take it? `[Accept] [Decline] [Give]` **`[slip]`**
- **Command:** `/decline`
  - **Elder Maren:** Very well, I'll keep the bread for now. Are you heading somewhere else today, or just passing through? `[Give]` **`[ok]`**
- **Command:** `/give`
  - **Elder Maren:** Thank you, Pip - that's all of it. Here's your 20 coins. Do you think the new folk here will settle in well? *(you gave healing herb; you got coins)* **`[ok]`**
- **Pip:** I'm sure they will—folk in small villages are usually welcoming once the harvest rush slows down. Oh, actually, could I buy two loaves of bread after all? Wait, no, I already have three loaves in my pack—let's make it just one loaf of bread so it's fresh for my walk back. Also, I'm staying at the inn tonight and will come back to see you tomorrow morning. Could you pass a message to Garrick if you see him before I do? Tell him I decided I DO want four horseshoes after all, if he can have them ready by tomorrow afternoon!
  - **Elder Maren:** I can't speak for the new folk, and I'll be happy to walk with you back to the well now. I'll sell you 1 loaf of bread for 2 coins. Will you take it? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/accept`
  - **Elder Maren:** You've bought 1 loaf of bread from me for 2 coins. Use it well. *(you gave coins; you got loaf of bread)* **`[ok]`**
- **Pip:** Thank you! Before I head to the inn, did you catch what I asked about Garrick? Could you tell him I changed my mind and DO want those four horseshoes after all, and I'll come see you tomorrow morning before going to his forge?
  - **Elder Maren:** I'll tell Garrick when I see him. Garrick hasn't told me anything about you. I'll walk with you to the tavern. **`[slip]`**

### Day 2 — Elder Maren (Morning)

- **Command:** `/day` *(Elder Maren told Garrick: Pip changed mind and does want four horseshoes, and Pip will see Elder Maren tomorrow morning before going to the forge; Garrick told Elder Maren: Master Bram from Oakhaven sends warm regards and asks if Elder Maren still has any dried sage or knows when the autumn harvest fair is; next day: day 2)*
- **Pip:** Good morning, Elder Maren! Here I am, just like I promised last night. Did you happen to talk with Garrick? I'm curious if he passed along a greeting from Master Bram.
  - **Elder Maren:** I passed your message to Garrick, and he told me Master Bram from Oakhaven sends warm regards and asks if you still have any dried sage or know when the autumn harvest fair is. **`[slip]`**
- **Pip:** Haha, yes, he was asking *you* that, actually! So—do you still have any dried sage, and do you know when the autumn harvest fair is? Master Bram wanted me to bring back word.
  - **Elder Maren:** I'm afraid I don't have any dried sage to give you, nor do I know the date of the autumn harvest fair. Are you heading out to the forest road today? **`[ok]`**
- **Pip:** That's alright, I'll let Master Bram know! No, I'm staying in the village today—I need to head over to Garrick's forge this afternoon to pick up those horseshoes, assuming he got your message. By the way, how did you and Master Bram first meet, or have you known him long?
  - **Elder Maren:** I haven't known Master Bram at all, and we've made no plans for today, so we'll just walk to the well together now. **`[slip]`**

### Day 2 — Garrick (Afternoon)

- **Command:** `/time` *(it is now midday)* -> `/time` *(it is now afternoon)* -> `/talk blacksmith` *(you walk over to Garrick)*
- **Pip:** Good afternoon, Garrick! I'm back just like I said I would be. Did Elder Maren pass along my message about the four horseshoes?
  - **Garrick:** I passed your message to Maren earlier today, and she told me you changed your mind and want four horseshoes, though I'm glad to see you back. **`[ok]`**
- **Pip:** Actually, I'm sorry to be a bother, but I think I mixed up what Master Bram wrote on my list! Let me check... he only needs two horseshoes, not four—the other two are for a mule he already shod last week. Would you sell me just two horseshoes for 16 coins instead?
  - **Garrick:** 2 horseshoes, 16 coins (8 each). Want them? Will you take those two? `[Accept] [Decline]` **`[ok]`**
- **Command:** `/accept`
  - **Garrick:** There. 2 horseshoes for 16 coins (8 each), yours now. You're settled then. *(you gave coins; you got horseshoe)* **`[ok]`**
- **Pip:** Much obliged, Garrick! My pack is getting heavy already. Have you been the blacksmith in this village long? Master Bram always says a good smith is the backbone of any town—without ironwork, our wagon wheels wouldn't last a mile on the cobbles.
  - **Garrick:** No, I'm not the blacksmith here - I'm the smith - and I've been at the forge since Harl died three years back. **`[slip]`**
- **Pip:** Oh, I'm sorry to hear about Harl. Was he your master before you took over the forge? Master Bram's getting on in years too—he's sixty-two now, and his knees ache whenever it rains, which is why he sent me out here instead of riding over himself.
  - **Garrick:** No, I was his son, not his apprentice. You're still learning the ways of the forge, though, aren't you? **`[wrong]`**
- **Pip:** Not the forge—I'm learning wainwrighting, making carts and wheels with wood! Though we do fit iron rims and nails, so I know a little about ironwork. Say, do you have any iron ingots or anything else Master Bram might use, or what else do you usually keep in stock?
  - **Garrick:** 1 bundle of nails, 2 coins. Want it? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/decline`
  - **Garrick:** All right, no problem. If you need anything else, just ask. How's your day treating you so far? **`[ok]`**
- **Pip:** Pretty well! I've got the nails and the two horseshoes, and I brought Elder Maren her healing herbs earlier. Oh—could you let Elder Maren know that I'm going to head back to Oakhaven tomorrow afternoon, so I'll stop by to say goodbye to her tomorrow morning? And I'll swing by here tomorrow morning too, just to pay for—actually, wait, I already paid for the horseshoes, didn't I? Never mind, I'll still stop by tomorrow morning to say goodbye before I head home!
  - **Garrick:** I'll tell Maren you're heading back to Oakhaven tomorrow afternoon, and I'll say it when I next see you. You already paid for the two horseshoes earlier today. **`[slip]`**

### Day 3 — Garrick (Morning)

- **Command:** `/day` *(Garrick told Elder Maren: Pip is going to head back to Oakhaven tomorrow afternoon; next day: day 3)*
- **Pip:** Good morning, Garrick! I'm back to say goodbye before I head home to Oakhaven this afternoon. Did you get a chance to tell Maren I'm leaving today?
  - **Garrick:** I passed your message to Maren earlier today, telling her you're heading back to Oakhaven tomorrow afternoon, so no need to tell her today. She also knows you changed your mind and want four horseshoes, and you saw her yesterday morning before coming to the forge. **`[wrong]`**
- **Pip:** Wait—hold on! I told you *yesterday* that I was leaving tomorrow, so I'm actually heading back to Oakhaven *today*! And remember, I changed my mind again yesterday afternoon and only bought *two* horseshoes from you, not four. You're getting me all mixed up!
  - **Garrick:** Yesterday, you bought 2 horseshoes from me for 16 coins. **`[slip]`**
- **Pip:** Right, glad we're clear on the two horseshoes! Say, before I go over to Maren's, Master Bram also scribbled 'iron hinges' at the bottom of my list—how much would a pair of iron hinges run? And if you ever need more iron ore, I can tell Master Bram to send some with the next cart from Oakhaven.
  - **Garrick:** 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. **`[slip]`**
- **Pip:** Yes, I remember! What about iron hinges, though—do you make them, and how much do they cost?
  - **Garrick:** I don't make iron hinges, and I can't get them for you. Need any nails or horseshoe work before you go? **`[ok]`**
- **Pip:** No, I think two bundles of nails and two horseshoes will do nicely. Let me walk over to Elder Maren's now and see if she got word that I'm leaving today. Actually—if it starts raining this afternoon, I might stay until tomorrow morning after all! I'll let you know.
  - **Garrick:** You can have 2 bundles of nails for 4 coins (2 each). Deal? If it rains this afternoon, let me know if you're staying until tomorrow morning. `[Accept] [Decline]` **`[slip]`**
- **Command:** `/decline`
  - **Garrick:** Fine, nothing changes hands then. Heading out, are you? **`[ok]`**
- **Pip:** Yes, heading over to Maren's now. See you later, Garrick!
  - **Garrick:** See you later, Pip. **`[ok]`**

### Day 3 — Elder Maren (Morning & Midday)

- **Command:** `/talk elder` *(you walk over to Elder Maren)*
- **Pip:** Good morning, Elder Maren! Did Garrick tell you I'm heading back to Oakhaven today? Oh, and I should check—did you end up needing anything else from town, or any more healing herbs?
  - **Elder Maren:** I passed your message to Garrick. Garrick told me Master Bram from Oakhaven sends warm regards and asks if me still has any dried sage or knows when the autumn harvest fair is; and you are going to head back to Oakhaven this afternoon. **`[slip]`**
- **Pip:** Wait, you already told me about the dried sage yesterday! Don't worry, I wrote down that you don't have any. By the way, do you have any herbal tea or salves, or is it just bread you bake here? And how long have you been the elder of this village?
  - **Elder Maren:** Healing herb is 5 coins each. As for my own life, I was a healer before I took on the elder's post, and my husband, Aldric, passed away eleven winters ago. I can let you have 1 healing herb for 5 coins, dear. Shall we? `[Accept] [Decline]` **`[ok]`**
- **Command:** `/decline`
  - **Elder Maren:** Fair enough, dear. Are you heading straight back to Oakhaven, or just passing through on your way? **`[ok]`**
- **Pip:** I'm so sorry about Aldric—eleven winters is a long time to carry a quiet house. Wait, didn't you pay me twenty coins for two healing herbs on my first day here, and now you're selling them for five coins each? That's a generous bargain! Actually, let me buy two healing herbs to take back to Master Bram for his aching knees—wait, no, let's just make it one healing herb so I save some coin for the road.
  - **Elder Maren:** 1 healing herb would be 5 coins from me. Would you like it? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/accept`
  - **Elder Maren:** Done, I've sold you 1 healing herb for 5 coins, and it's yours now. Take care on your way to Master Bram. *(you gave coins; you got healing herb)* **`[ok]`**
- **Pip:** Thank you! Master Bram will be grateful for this. Say, I'm a little worried about the sky—it looks like rain might roll in this afternoon. If it rains, I might wait until tomorrow morning to walk back to Oakhaven so the nails and horseshoes don't rust in my pack. Is the innkeeper alright if I stay another night, or is there much going on in the village this evening?
  - **Elder Maren:** The innkeeper will see to your stay another night, and nothing much is going on in the village this evening, just a quiet close to the day. Safe travels when you do head out. **`[ok]`**
- **Command:** `/time` *(it is now midday)*
- **Pip:** Actually, could you tell Garrick that I decided to stay one more night after all, and I'll drop by his forge tomorrow morning before I leave for Oakhaven? Also, do you have any advice for a young apprentice? Sometimes Master Bram works me from dawn till dusk and I wonder if I'll ever have my own shop.
  - **Elder Maren:** I'll tell Garrick when I see him. As for advice, I have none to give you on that, I'm afraid. **`[slip]`**
- **Pip:** Alright, thank you anyway, Elder Maren! Have a restful afternoon—I'll see you tomorrow morning before I set off.
  - **Elder Maren:** See you tomorrow morning then, Pip. **`[ok]`**

### Day 4 — Elder Maren (Morning)

- **Command:** `/day` *(Elder Maren told Garrick: Pip decided to stay one more night and will drop by the forge tomorrow morning before Pip leaves for Oakhaven; next day: day 4)*
- **Pip:** Good morning, Elder Maren! The sun's out today, so it's a good morning to head back to Oakhaven. Did you let Garrick know I stayed the extra night? Also, just to double-check—I bought one healing herb and one loaf of bread from you, right? My pack feels so full I'm losing track!
  - **Elder Maren:** I did pass on your message to Garrick this morning, and yes, you bought one healing herb and one loaf of bread from me. I'm glad to see you - you mentioned that you needed to head over to Garrick's forge this afternoon to pick up those horseshoes, and you asked me how I and Master Bram first met, or if I've known him for a long time. **`[wrong]`**
- **Pip:** Oh, that was two days ago! I already picked up the horseshoes from Garrick. Anyway, thank you for passing along my message to him. Is there any word or greeting you'd like me to take back to Master Bram in Oakhaven?
  - **Elder Maren:** No word for Master Bram today, though I do remember you're an apprentice to him, that you're from Oakhaven, and that you're heading back there today. **`[slip]`**
- **Pip:** I'm glad to hear it! Thank you for all your help these past few days, Elder Maren. Take care of yourself, and I'll stop by Garrick's forge now before I hit the road.
  - **Elder Maren:** Take care now, and do look after yourself, Pip. I'll see you back here sometime soon. **`[ok]`**

### Day 4 — Garrick (Morning)

- **Command:** `/talk blacksmith` *(you walk over to Garrick)*
- **Pip:** Morning, Garrick! I ended up staying an extra night at the inn because the sky looked like rain yesterday. Did Elder Maren tell you I'm heading back to Oakhaven today?
  - **Garrick:** I passed your message to Maren. Maren told me you decided to stay one more night and will drop by the forge this morning before you leave for Oakhaven. **`[ok]`**
- **Pip:** Glad you got the message! Actually, before I go—I was thinking about those nails I bought on my first day. I only got two bundles, and Master Bram's always running short when we're repairing hay-wagons. Could I buy one more bundle of nails? No, wait—make that two more bundles, so I've got four bundles in total?
  - **Garrick:** You can buy 2 bundles of nails for 4 coins (2 each), so yes, you can get two more bundles for four coins total. `[Accept] [Decline]` **`[ok]`**
- **Command:** `/accept`
  - **Garrick:** Done: you've bought 2 bundles of nails for 4 coins (2 each). Mind how you use it. *(you gave coins; you got bundle of nails)* **`[ok]`**
- **Pip:** Awesome, that's four bundles of nails, two horseshoes, and the healing herb and bread from Maren. Let me make sure I've got all my prices right to report back to Master Bram—your horseshoes are eight coins apiece, nails are two coins a bundle, and you don't do wheel rims or iron hinges, right?
  - **Garrick:** Aye, horseshoes are eight coins apiece, and nails are two coins a bundle. No, I don't do wheel rims or iron hinges, only horseshoes, iron daggers, charcoal, and bundles of nails. **`[ok]`**
- **Pip:** Oh, you sell charcoal too? Master Bram uses charcoal in his small hearth for heating iron bands! How much do you charge for charcoal?
  - **Garrick:** Aye, I sell charcoal for 4 coins each; what are you heating in that hearth? You can have 1 charcoal for 4 coins. Deal? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/accept`
  - **Garrick:** Done: you've bought 1 charcoal for 4 coins. Mind how you use it. *(you gave coins; you got charcoal)* **`[ok]`**
- **Pip:** Like I said, we heat iron bands for wagon wheels—mostly repairing old farm carts around Oakhaven. Do you ever get folk from Oakhaven coming through here, or is it mostly local villagers?
  - **Garrick:** Just the local folk, I've never seen anyone from Oakhaven here. As for me, I was born here, learned the trade from my old master Harl, and live in the loft above the forge. **`[wrong]`**
- **Pip:** Wait a minute—didn't you tell me two days ago that Harl was your father, not your master? And I'm from Oakhaven myself, so you've seen at least one of us!
  - **Garrick:** I shouldn't have mixed up my words earlier, sorry about that. You're from Oakhaven, then - I didn't realize I'd met someone from there today. **`[slip]`**
- **Pip:** Haha, no worries—my master Bram mixes up names all the time too. Say, if Master Bram sends me back next month, will you have any iron daggers or anything else ready, or should I send word ahead?
  - **Garrick:** Iron daggers are twenty coins apiece - I have two left. I remember you saying that Master Bram thinks you're a decent hand with a spoke-shave, though you still have a lot to learn. 1 iron dagger, 20 coins. Want it? `[Accept] [Decline]` **`[slip]`**
- **Command:** `/decline`
  - **Garrick:** Fine, nothing changes hands today then. You wouldn't want to be known for anything less than honest work, would you? **`[wrong]`**
- **Pip:** Hey, we already traded plenty today—I bought two bundles of nails and a piece of charcoal from you! Anyway, I'm going to head back to Oakhaven now. Take care of the forge, Garrick!
  - **Garrick:** Take care, Pip. **`[ok]`**

### Day 4 — Elder Maren (Final Goodbye)

- **Command:** `/talk elder` *(you walk over to Elder Maren)*
- **Pip:** Sorry to bother you again, Elder Maren! I just finished up at Garrick's forge—bought two more bundles of nails and some charcoal. Before I set off, is the road back to Oakhaven dry enough for a cart, in case Master Bram sends a wagon next week?
  - **Elder Maren:** No work for you today, I'm afraid, dear. I hope the road is dry enough for you all the same. **`[slip]`**
- **Pip:** Oh, I wasn't looking for work—I've got plenty waiting for me back in Master Bram's shop! Speaking of which, I have four loaves of bread in my pack and I'm worried they'll go stale before I finish them. Would you want to buy two loaves back, or do you have plenty?
  - **Elder Maren:** I don't need any bread myself, but I'm glad you have plenty to keep you until Master Bram's shop. Safe travels back to Oakhaven, dear. **`[ok]`**
- **Pip:** Thank you, Elder Maren! Do you ever visit Oakhaven yourself, or have you lived in this village your whole life?
  - **Elder Maren:** I was born right here in Thornwick, so I've never set foot in Oakhaven. How are you settling into things there? **`[ok]`**
- **Pip:** Thornwick is a lovely quiet place! As for Oakhaven, it's busy enough—lots of carts coming and going from the market square, so Master Bram keeps me on my feet. Still, I like the smell of fresh oak shavings in the morning. Well, I'd better get walking before noon!
  - **Elder Maren:** It's a quiet spot, certainly, if that's what you prefer. I'm glad you're heading off to a busier place today, and take care on your road back to Oakhaven. **`[ok]`**
- **Pip:** One last thing—if Master Bram sends me back next month, I'll bring some fresh apples from our orchard in Oakhaven. Do you like apples, or is there anything else from town you'd miss?
  - **Elder Maren:** I do like apples, dear, and I'm glad you'll bring some from your orchard. My own life was spent right here in Thornwick, where I was the healer before the village chose me as elder, though I've always been fond of quiet company. **`[ok]`**
- **Pip:** I'll remember to bring a whole basket of them, then! Goodbye for real this time, Elder Maren—thank you for everything.
  - **Elder Maren:** Thank you kindly for the basket, dear. Goodbye to you as well. **`[wrong]`**
- **Pip:** Haha, I haven't brought the basket yet—that's for next month! Bye now, Elder Maren!
  - **Elder Maren:** Goodbye for now, dear. **`[ok]`**


(model: village-one; player: gemini)
