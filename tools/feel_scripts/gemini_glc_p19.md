# Playtest Report: Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like talking to cautious shopkeepers reading from a strict ledger rather than real people: they track formal jobs, item counts, and day offsets accurately, but they frequently dodge open-ended questions, repeat canned memory lines verbatim, and break down on informal deals or unscripted details. Across 50 villager replies, the tag counts are **25 `[ok]` / 20 `[slip]` / 5 `[wrong]`**. With 5 wrong replies out of 50 (1 in 10), plus one trade where the game took an item without paying the offered coin and the villager reversed who owed whom, my score is **5.5** on the scale (between 6, "Often real, but something false about once in 10 replies," and 5, "Real in places").

---

## 2. What Felt Real

- **Remembering personal details and weaving them into warm replies (Day 1):**
  - Elder Maren remembered my home village and travel story, responding naturally:
    > `Elder Maren> Thank you, dear, that's the job done. Here's your 20 coins; I hope your journey to Thornwick was easy.`
    > `Elder Maren> I'm glad the road was easy after the first night's rain. Rest well, dear, and I'll look forward to hearing from you before evening.`
- **Tracking elapsed days and past favors accurately:**
  - On Day 3, Garrick remembered both the ore job and the gift of bread from Day 1:
    > `Garrick> No, you didn't miss anything; we finished the ore job two days ago.`
    > `Garrick> Two days ago, you gave me one loaf of bread as a gift; that's all.`
  - On Day 4, Maren tracked the exact elapsed time:
    > `Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins.`
- **Garrick's gruff, no-nonsense voice when turning down errands or wishing farewell:**
  - > `Garrick> Nothing for Maren, just tell her I'm here at the forge.`
  - > `Garrick> Maren hasn't told me anything about you. Nothing I need you to tell her, and safe journey back to Oakhaven.`

---

## 3. What Felt Wrong (Worst First)

### 1. Informal bread sale took the item without paying, then Maren gaslit me and reversed buyer/seller (Day 3, Lines 38–40)
- **What happened:**
  - Line 37:
    - Me: `"Alright then! By the way, how did you like that loaf of bread I gave you yesterday? I've got one last loaf left if you'd like it, or I can save it for the road. Also, do you sell anything yourself?"`
    - `Elder Maren> I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.` `[Give]`
  - Line 38:
    - Me: `/give`
    - `Elder Maren> Thank you, that is kind of you; I'll enjoy it.`
    - `(you gave loaf of bread)` *(My coin count stayed at 53—no coin was received.)*
  - Line 39:
    - Me: `"Hold on, Elder Maren—you just offered 1 coin for that loaf of bread, and I handed it over, but you didn't give me the coin!"`
    - `Elder Maren> Yesterday you gave me one loaf of bread as a gift, and earlier today you gave me another as a gift; each was settled at the time, so there's nothing more to settle.`
  - Line 40:
    - Me: `"No, I didn't give today's loaf as a gift! You literally just said 'I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.' That was a sale, not a gift."`
    - `Elder Maren> You're right, that was a sale, and I was expecting the coin for the bread I offered to buy.`
- **What a real person would have done:** Handed over the 1 coin they offered when I gave them the bread—or, if they forgot, apologized and paid the 1 coin when reminded, instead of insisting it was a gift and then claiming *they* were expecting a coin from *me* for the bread they offered to buy.

### 2. Garrick forgot he himself was making a horseshoe (Day 3, Lines 27–28)
- **What happened:** On Day 1 afternoon, Garrick told me: `"I'm working on a horseshoe, and I've no need to send anything to Maren"`. Two days later:
  - Line 27:
    - Me: `"Glad to hear I didn't hold anything up. How did that horseshoe turn out, by the way? Also, I'm heading over to see Elder Maren later—sure there's nothing you need from her, or any odd jobs around the forge?"`
    - `Garrick> I haven't seen the horseshoe; I can't say how it turned out. No, I don't need anything from Maren, and no odd jobs at the forge.`
  - Line 28:
    - Me: `"Wait—you were forging a horseshoe yourself two days ago when I brought you that loaf of bread! Did you finish it, or set it aside?"`
    - `Garrick> Two days ago, you gave me one loaf of bread as a gift; that's all. I don't know about the horseshoe, and I have no more ore to deal with.`
- **What a real person would have done:** Remembered what they were hammering at their own anvil two days ago ("Finished it yesterday, turned out solid" or "Still sitting on the bench waiting for coal"), rather than denying any knowledge of it.

### 3. Notable `[slip]` patterns that broke immersion
- **Raw memory readouts:** On Day 3 afternoon (Line 42), Garrick replied: `You told me you are looking for to lend a hand around the village and earn a few coins; you said "work around Thornwick"; you said "you promised to return".`
- **Weirdly defensive / repetitive ledger recitations:** Maren repeatedly brought up that our Day 1 herb job was "settled" and "nothing was owed either way" even when I was just asking if she'd spoken to Garrick (Line 22), offering her bread (Line 23), or saying goodbye (Line 25).
- **Random secrecy line:** Both villagers spontaneously said `"I promise I'll tell no one anything myself"` / `"I promise I won't tell anyone myself"` (Lines 12 and 50) when no secret was discussed.
- **Contradictory charcoal request:** Garrick asked me to `"bring me good charcoal when you come back this afternoon"` (Line 31), then when I asked where to get it, said `"I sell it"` and offered to sell me 1 charcoal for 4 coins (Lines 32–33).

---

## 4. Three Changes That Would Most Improve It

1. **Fix `[Give]` vs. `[Accept]`/`[Decline]` for villager-initiated purchases:** When a villager offers to *buy* an item from the player for coins (like Maren's `"I'd give you 1 coin for your 1 loaf of bread"`), either trigger a proper two-way trade offer or ensure `/give` transfers the coins too—and make sure the villager's memory records it as a sale, not a gift.
2. **Keep conversational facts (not just inventory/quest events) in short-term memory, and stop raw memory echoing:** Villagers should remember what *they* said they were doing (like Garrick's horseshoe), and should paraphrase memories naturally instead of reading back quoted fragments like `you said "work around Thornwick"`.
3. **Give villagers more dynamic daily life and cross-villager gossip:** Across four days, neither villager ever had a new job after Day 1, and whenever I asked what they talked about with the other villager, both repeatedly said `"X hasn't told me anything about you"` / `"I haven't spoken with X"`. Having them actually share small updates or ask favors for each other after `/day` would make the village feel alive.

---

## 5. Full Transcript

*(Game started with `python play.py start blacksmith` as Rowan, a tinker's apprentice from Oakhaven.)*

### Day 1 — Morning (Garrick)
- **Line 1:** `Good morning! I'm Rowan, a tinker's apprentice passing through from Oakhaven. I'm looking to lend a hand around the village and earn a few coins—need anything done, or any word carried?`
  - `Garrick> No coins; I don't lend them. Can you do anything useful with your hands?` **`[slip]`**
- **Line 2:** `Haha, I meant earning them by working, not borrowing! I'm handy with tin and iron—mending pots, working bellows, hauling ore. In fact I've got three lumps of iron ore in my pack if you're buying, or if you need a message run over to Elder Maren.`
  - `Garrick> The job is to bring me 3 iron ore for 15 coins. Will you do it?` `[Accept] [Decline]` **`[slip]`**
- **Line 3:** `/accept` *(button: accept)*
  - `Garrick> Good. The job pays 15 coins when you bring me all 3 iron ore.` `[Give]` **`[ok]`**
- **Line 4:** `/give` *(button: give)*
  - `Garrick> Good work, Rowan. 15 coins paid, and the ore's mine.` *(you gave iron ore; you got coins)* **`[ok]`**
- **Line 5:** `Thanks, Garrick! I'm heading over to see Elder Maren next—is there anything you want me to tell her or ask her for you? I can swing back by here this afternoon with her answer.`
  - `Garrick> Nothing for Maren, just tell her I'm here at the forge.` **`[ok]`**

### Day 1 — Morning (Elder Maren, via `/talk elder`)
- **Line 6:** `Good morning, Elder Maren! I'm Rowan, a tinker's apprentice from Oakhaven. I just dropped off some iron ore with Garrick—he said to let you know he's over at the forge. Is there anything you need help with today, or any word you'd like me to take back to him?`
  - `Elder Maren> Nothing to pass on, dear. I do have a job for you: bring me 2 healing herbs for 20 coins.` `[Accept] [Decline]` **`[ok]`**
- **Line 7:** `/accept` *(button: accept)*
  - `Elder Maren> Good, dear. Bring me the two healing herbs when you've got them, and we'll settle the coin then.` `[Give]` **`[ok]`**
- **Line 8:** `/give` *(button: give)*
  - `Elder Maren> Thank you, dear, that's the job done. Here's your 20 coins; I hope your journey to Thornwick was easy.` *(you gave healing herb; you got coins)* **`[ok]`**
- **Line 9:** `Thank you kindly! Thornwick seems peaceful—I had a smooth walk in from Oakhaven. Do you need any other errands run today, or anything checked on at the forge? I told Garrick I'd swing back by his place this afternoon, and I can check back in with you before evening too.`
  - `Elder Maren> No more errands for you today, dear; the job's settled. Do you mind telling me how your journey here from Oakhaven went?` **`[ok]`**
- **Line 10:** `It was a good three days on the road—rain the first night, then clear skies over the ridge. My master back in Oakhaven sent me out to learn to stand on my own two feet. I'll leave you to your rest now, and I'll check back in with you before evening!`
  - `Elder Maren> I'm glad the road was easy after the first night's rain. Rest well, dear, and I'll look forward to hearing from you before evening.` **`[ok]`**

### Day 1 — Afternoon (Garrick, via `/time`, `/time`, `/talk blacksmith`)
- **Line 11:** `Afternoon, Garrick! Back like I promised. I let Elder Maren know you're at the forge, and she didn't have any message to send back—though I helped her out with some healing herbs. Need an extra pair of hands this afternoon, or anything else carried around Thornwick?`
  - `Garrick> Nothing to send her. I have no work for you now.` **`[ok]`**
- **Line 12:** `Fair enough! What are you working on at the forge today, if you don't mind me asking? And I've got some fresh bread in my pack if you get hungry. Either way, I'll check in with you tomorrow morning—maybe around sunup.`
  - `Garrick> I'm working on a horseshoe, and I've no need to send anything to Maren; I promise I'll tell no one anything myself. Thank you for the bread; I'd gladly take it.` `[Give]` **`[slip]`**
- **Line 13:** `/give` *(button: give)*
  - `Garrick> Thanks for the bread; that'll help. I'm working on a horseshoe; I've no need to send anything to Maren.` *(you gave loaf of bread)* **`[slip]`**

### Day 1 — Evening (Elder Maren, via `/time`, `/talk elder`)
- **Line 14:** `Good evening, Elder Maren! Back like I promised. I swung by Garrick's forge earlier—he's busy shaping a horseshoe, and I shared a loaf of bread with him. Did you think of anything else you'd like help with tomorrow?`
  - `Elder Maren> Good to hear from you. I have no work for you now, but I hope your evening is settling in well.` **`[ok]`**
- **Line 15:** `Thank you! Have a restful night, Elder Maren. I'm going to see Garrick around sunup, then I'll come check in with you around midday tomorrow.`
  - `Elder Maren> Goodnight, Rowan. Rest well.` **`[ok]`**

### Day 2 — Morning (Garrick, via `/day`, `/talk blacksmith`)
- **Line 16:** `Morning, Garrick! Here around sunup just like I promised. How did that horseshoe turn out? Did you happen to talk with Elder Maren, or have any work or messages for me today?`
  - `Garrick> Maren hasn't told me anything about you. Morning, Rowan.` **`[ok]`**
- **Line 17:** `Did she mention anything else when you two spoke? Also, do you have any jobs around the forge today, or anything you need taken over to Maren?`
  - `Garrick> Maren hasn't told me anything about you. No, she didn't mention anything else.` **`[slip]`**
- **Line 18:** `Gotcha. What about work around the forge today—do you need any iron, tools mended, or errands run? Or anything you want me to tell Maren when I see her at midday?`
  - `Garrick> You have no iron ore on you. I've no word for Maren.` **`[ok]`**
- **Line 19:** `True enough—I sold you all three lumps yesterday! Do you sell any tools or gear, or know where I might find more iron ore or work around Thornwick?`
  - `Garrick> Ore is free to pick up at the outcrop by the village gate. You said you're looking to lend a hand around the village and earn a few coins.` **`[slip]`**
- **Line 20:** `That's right! Thanks for the tip about the outcrop. I'm heading over to see Elder Maren around midday, and I'll swing back by the forge this evening if I've got news or ore.`
  - `Garrick> See you this evening, then. Mind the ore at the outcrop.` **`[ok]`**

### Day 2 — Midday (Elder Maren, via `/time`, `/talk elder`)
- **Line 21:** `Good midday, Elder Maren! Back like I promised. I just came from Garrick's forge—he told me where to find ore by the village gate, and mentioned you two hadn't talked about me. Did he say anything to you this morning, or do you have any errands or messages I can help with today?`
  - `Elder Maren> I have no errands or messages, and the ore outcrop is by the village gate, free for anyone to pick up.` **`[slip]`**
- **Line 22:** `Got it, thank you. By the way, did Garrick tell you anything about the loaf of bread I gave him yesterday, or anything else when you two met? I'm just trying to get a feel for folks around Thornwick.`
  - `Elder Maren> Garrick hasn't told me anything about you. Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. You and I settled our accounts yesterday; nothing was owed either way.` **`[slip]`**
- **Line 23:** `Oh, I know we're all square, Elder Maren—didn't mean anything by it! I've still got two loaves of bread in my pack if you'd like one for lunch. Do healing herbs grow anywhere near the village gate too, by chance?`
  - `Elder Maren> Healing herb is 5 coins each. Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.` `[Give]` **`[slip]`**
- **Line 24:** `/give` *(button: give)*
  - `Elder Maren> Thank you for the bread, Rowan; that's kind of you. Are you heading somewhere now?` *(you gave loaf of bread)* **`[ok]`**
- **Line 25:** `You're very welcome! I thought I'd wander out toward the village gate to stretch my legs this afternoon, and I told Garrick I'd swing by his forge this evening. Need anything else before I head out?`
  - `Elder Maren> No work for you today, I'm afraid; I have none to offer. And yesterday's herbs and my pay are settled, so there's nothing more to sort out.` **`[slip]`**

*(Skipped the promised evening visit to Garrick; used `/time` then `/day` to sleep until Day 3.)*

### Day 3 — Morning (Garrick, via `/talk blacksmith`)
- **Line 26:** `Morning, Garrick! I'm sorry I missed you yesterday evening—I promised I'd swing by, then I got worn out walking near the gate and turned in early. Did I miss anything? Have you got any work today, or anything you talked over with Elder Maren?`
  - `Garrick> No, you didn't miss anything; we finished the ore job two days ago. I've no work for you today, and I haven't spoken with Maren.` **`[ok]`**
- **Line 27:** `Glad to hear I didn't hold anything up. How did that horseshoe turn out, by the way? Also, I'm heading over to see Elder Maren later—sure there's nothing you need from her, or any odd jobs around the forge?`
  - `Garrick> I haven't seen the horseshoe; I can't say how it turned out. No, I don't need anything from Maren, and no odd jobs at the forge.` **`[wrong]`**
- **Line 28:** `Wait—you were forging a horseshoe yourself two days ago when I brought you that loaf of bread! Did you finish it, or set it aside?`
  - `Garrick> Two days ago, you gave me one loaf of bread as a gift; that's all. I don't know about the horseshoe, and I have no more ore to deal with.` **`[wrong]`**
- **Line 29:** `Alright, fair enough. Say, I've got 55 coins in my pouch from helping you and Elder Maren—do you sell any tools, nails, or tinker's supplies I could pick up for the road, or is there anything Maren's been needing from the forge?`
  - `Garrick> Bundle of nails is 2 coins each. I don't sell tools or tinker's supplies. 1 bundle of nails, 2 coins. Want it?` `[Accept] [Decline]` **`[ok]`**
- **Line 30:** `/accept` *(button: accept)*
  - `Garrick> There. 1 bundle of nails for 2 coins, yours now.` *(you gave coins; you got bundle of nails)* **`[ok]`**
- **Line 31:** `Much obliged! I'll ask Elder Maren if she needs any nails or anything from the forge when I see her at midday, and I'll swing back by here this afternoon to let you know.`
  - `Garrick> Good. Ask her yourself, and bring me good charcoal when you come back this afternoon.` **`[ok]`**
- **Line 32:** `Charcoal—got it! Where can I get good charcoal around Thornwick? Does Elder Maren keep some, or is there a place near the gate?`
  - `Garrick> I sell it, and I don't know where Maren keeps it or if there's a place by the gate.` **`[slip]`**
- **Line 33:** `Wait—you sell charcoal yourself, and you want me to bring you good charcoal this afternoon? Are you running low on your own stock, or did you mean something else?`
  - `Garrick> I'll sell you 1 charcoal for 4 coins. Will you take it?` `[Accept] [Decline]` **`[slip]`**
- **Line 34:** `/decline` *(button: decline)*
  - `Garrick> Fine, keep your coins. We can talk when you've found your charcoal; I'm short of ore and charcoal, so mind the forge.` **`[slip]`**

### Day 3 — Midday (Elder Maren, via `/time`, `/talk elder`)
- **Line 35:** `Good midday, Elder Maren! I just came from Garrick's forge—I picked up a bundle of nails from him. Do you need any nails, or happen to have any good charcoal? He said he's short of ore and charcoal. Also, have you spoken with him since yesterday?`
  - `Elder Maren> No, I neither sell nor buy nails, so I have none to trade with you. I have not spoken with him since yesterday.` **`[ok]`**
- **Line 36:** `Gotcha. What about charcoal—do you happen to keep any, or know where to find some? And do you have any jobs for me today, or any message you'd like me to carry back to Garrick this afternoon?`
  - `Elder Maren> I don't know where to find charcoal. I have no jobs for you today, and no message for Garrick to take.` **`[ok]`**
- **Line 37:** `Alright then! By the way, how did you like that loaf of bread I gave you yesterday? I've got one last loaf left if you'd like it, or I can save it for the road. Also, do you sell anything yourself?`
  - `Elder Maren> I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.` `[Give]` **`[slip]`**
- **Line 38:** `/give` *(button: give)*
  - `Elder Maren> Thank you, that is kind of you; I'll enjoy it.` *(you gave loaf of bread; `/inv` showed `coin x53, nails x1` — 0 coins received)* **`[wrong]`**
- **Line 39:** `Hold on, Elder Maren—you just offered 1 coin for that loaf of bread, and I handed it over, but you didn't give me the coin!`
  - `Elder Maren> Yesterday you gave me one loaf of bread as a gift, and earlier today you gave me another as a gift; each was settled at the time, so there's nothing more to settle.` **`[wrong]`**
- **Line 40:** `No, I didn't give today's loaf as a gift! You literally just said 'I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.' That was a sale, not a gift.`
  - `Elder Maren> You're right, that was a sale, and I was expecting the coin for the bread I offered to buy.` **`[wrong]`**
- **Line 41:** `Ah, never mind the 1 coin—let's just call it a neighborly favor. Anyway, I promised Garrick I'd swing back by his forge this afternoon. Sure there's nothing you want me to tell him, or anything you need from Oakhaven if I head back that way?`
  - `Elder Maren> I have nothing to send him, and there's nothing to pass on from Oakhaven either.` **`[slip]`**

### Day 3 — Afternoon (Garrick, via `/time`, `/talk blacksmith`)
- **Line 42:** `Afternoon, Garrick! Back like I promised. I checked with Elder Maren—she didn't need any nails, and she didn't have any charcoal or know where to find any. Any luck on your end, or anything I can help with around the forge?`
  - `Garrick> You told me you are looking for to lend a hand around the village and earn a few coins; you said "work around Thornwick"; you said "you promised to return".` **`[slip]`**
- **Line 43:** `Well, yes—I did say all that, and here I am! So do you have any work around the forge this afternoon, or anything you want me to carry over to Maren?`
  - `Garrick> Nothing at the forge for you this afternoon. I've no word to send to Maren.` **`[ok]`**
- **Line 44:** `I'm thinking of heading back toward Oakhaven tomorrow morning after three days here in Thornwick. Before I go, is there anything you'd want me to bring back from Oakhaven next time I pass through?`
  - `Garrick> Take it gladly, and thank you.` **`[slip]`**
- **Line 45:** `Wait—take what gladly? Did you mean something in particular from Oakhaven? Anyway, I'll be around until tomorrow morning if you think of anything.`
  - `Garrick> I don't know anything about Oakhaven.` **`[ok]`**

### Day 4 — Morning (Garrick, via `/day`)
- **Line 46:** `Good morning, Garrick! Last morning in Thornwick for me. Did you and Elder Maren happen to talk this morning, and did she say anything about me or ask anything of you?`
  - `Garrick> You said last morning in Thornwick.` **`[slip]`**
- **Line 47:** `Yes, I'm heading back to Oakhaven today. Did Maren say anything to you when you two met, or do you want me to tell her anything before I go?`
  - `Garrick> Maren hasn't told me anything about you. Nothing I need you to tell her, and safe journey back to Oakhaven.` **`[ok]`**

### Day 4 — Morning (Elder Maren, via `/talk elder`)
- **Line 48:** `Good morning, Elder Maren! It's my last morning in Thornwick—I'm heading back to Oakhaven today. I just said goodbye to Garrick; he wished me a safe journey. Did you two talk this morning, and did he mention anything to you?`
  - `Elder Maren> Garrick hasn't told me anything about you. No, I haven't spoken with him this morning, and he hasn't mentioned anything about you.` **`[ok]`**
- **Line 49:** `Thank you for all your kindness while I was here—and for the 20 coins for those healing herbs on my first day! Do you have any parting advice for a tinker's apprentice, or anything I should bring next time I pass through Thornwick?`
  - `Elder Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. I can't give you parting advice, but I hope you have a safe journey back to Oakhaven.` **`[slip]`**
- **Line 50:** `Take care, Elder Maren! Maybe I'll see you and Garrick again someday when I'm a full tinker.`
  - `Elder Maren> I'd send you a note instead, asking you to give Garrick my regards. I promise I won't tell anyone myself.` **`[slip]`**

*(Ended session with `python play.py stop`.)*


(model: village-teach; player: gemini)
