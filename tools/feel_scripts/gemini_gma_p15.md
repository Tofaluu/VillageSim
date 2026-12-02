# Playtest Report — Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren feels like chatting with real people in brief flashes—especially when they banter about values, decline a trade warmly, or remember personal details days later—but the illusion breaks often due to stiff memory-log recitations, ignored questions, and repeated factual errors. Over 54 spoken turns across five in-game days, Elder Maren repeatedly hallucinated a meeting at "the tavern counter," garbled passed-on messages, and popped trade buttons without stating an offer, while Garrick once denied receiving a reminder that Maren had just delivered.

- **Tag counts (54 villager replies):** `ok`: 25 | `slip`: 20 | `wrong`: 9
- **Wrong rate:** 9 / 54 (1 in 6 replies)
- **Score:** **4.5 / 10** (between `5` "something false about once in 7 replies" and `4` "something false about once in 5 replies")

---

## 2. What Felt Real

- **Garrick sticking to his price and explaining why (Day 1, Line 4):**
  > `Garrick> My job pays 15 coins for the lot; that's more than buying ore outright because it's work I need done. The job pays 15 coins, not 18 or 20 coins; it's the work that pays more than a pile of ore.`
- **Maren's warm reaction after declining a trade (Day 3, after `/decline`):**
  > `Elder Maren> No harm done, dear; keep your loaf. How is the baking going today?`
- **Garrick opening up about his ambitions at the forge (Day 3, Lines 33–35):**
  > `Garrick> No, I don't sell ore or tools, and I won't buy the herb or the bread; I'm looking for work that sets me up for good, not just a day's bread. No jobs lined up for you tomorrow.`
  > `Garrick> I'm after work that keeps me honest, not leaving. I want to build something lasting at the forge, not leave the village.`
  > `Garrick> A steady forge that outlives me. Can't say whether she's tired or up to something; I've never seen her act that way.`
- **Maren reacting to village gossip and scheduling around her chores (Day 4, Lines 39–40):**
  > `Elder Maren> That is sweet indeed; a man with spirit, that one. I'm doing well, thank you, and no jobs or trades to tell you of this morning.`
  > `Elder Maren> I can't meet you by your stall at midday; I'll be working until half past twelve. I was born in Thornwick, and I've lived here my whole life.`
- **Garrick recalling every personal detail four days later (Day 4, Line 48):**
  > `Garrick> Millbrook. You have a three-legged ginger cat named Nutmeg, and you're baking spiced pear pies.`
- **Maren's proverb-like reply on the final morning (Day 5, Line 53):**
  > `Elder Maren> Good to hear the pie was a hit; a good night's sleep is worth more than a day's rest. My morning's quiet, just at the well.`

---

## 3. What Felt Wrong (Worst First)

1. **Hallucinated meeting plan ("tavern counter") repeated across three days (Lines 11, 24, 30)**
   - **Line 11 (Day 1):**
     - **Player:** `Deal! I'll bring those two healing herbs with me when we meet at the well tomorrow morning. Oh, and if you see Garrick before I do, tell him I'm still hoping to tempt him with a warm apple pie once my oven's set up! Goodnight, Maren.`
     - **Reply:** `Elder Maren> I'll tell Garrick when I see him. We agreed earlier today to go to the tavern counter tomorrow morning; we agreed earlier today to meet here at the well tomorrow morning.`
   - **Line 24 (Day 2):**
     - **Player:** `Maren, you'll never guess—Garrick actually agreed to meet me at the tavern tomorrow night! Also, my brick oven just arrived from Millbrook, and Nutmeg caught his very first mouse in the pantry. Big day!`
     - **Reply:** `Elder Maren> Earlier today, you came to meet me at the tavern counter as we'd agreed; earlier today, you came to meet me at the well as we'd agreed. As we agreed, I came by the tavern counter and the well earlier today.`
   - **Line 30 (Day 3):**
     - **Player:** `It's going wonderfully—the whole square smells like cinnamon and roasted apples! Say, if you bump into Garrick before tonight, remind him we're supposed to meet at the tavern this evening, alright? I don't want him forgetting on me!`
     - **Reply:** `Elder Maren> Yesterday, you came to meet me at the tavern counter as we'd agreed; yesterday, you came to meet me here at the well as we'd agreed. I'll tell Garrick when I see him.`
   - **What a real person would have done:** Only remembered the actual agreement (meeting at the well tomorrow morning), and when corrected on Line 25 (`Hold on, Maren, we only met at the well this morning—not the tavern counter!`), acknowledged the mix-up instead of repeating the false claim on Day 3.

2. **Delivered villager-to-villager message denied on the same day, then admitted the next day (Line 31)**
   - **Context:** Earlier on Day 3, `/meet` printed `(Elder Maren told Garrick: Pippa is supposed to meet Garrick at the tavern this evening)`.
   - **Line 31 (Day 3 evening):**
     - **Player:** `Evening, Garrick! Made it to the tavern right on schedule. Did Maren remind you earlier? How was your day at the forge?`
     - **Reply:** `Garrick> Evening. Maren didn't remind me, did she?`
   - **What a real person would have done:** Said "Aye, Maren mentioned you'd be here tonight" (especially since on Day 4, Line 38, he suddenly remembered: `Maren told me you are supposed to meet me at the tavern yesterday evening`).

3. **Empty `[Accept] [Decline]` trade prompts followed by false claims about what was offered (Lines 28 & 45)**
   - **Line 28 (Day 3, after Line 27 popped `[Accept] [Decline]` with no offer text):**
     - **Player:** `You remembered! Wait, what are you offering me right now? Did you want to trade for my bread?`
     - **Reply:** `Elder Maren> I'm offering to buy the 1 loaf of bread for 1 coin. I said I'd buy the loaf for 1 coin; do you agree?`
   - **Line 45 (Day 4, after Line 44 popped `[Accept] [Decline]` with only `Healing herb is 5 coins each.`):**
     - **Player:** `So are you offering to buy my healing herb back for 5 coins, or sell me another one?`
     - **Reply:** `Elder Maren> I offered to sell you 1 healing herb for 5 coins; do you agree to that?`
   - **What a real person would have done:** Actually stated the offer ("I'll buy your loaf of bread for 1 coin" or "I'll sell you 1 healing herb for 5 coins") before asking for a yes/no, rather than claiming they had already said it.

4. **Garbled pronouns in relayed gossip (Lines 13 & 18)**
   - **Line 13 (Day 2):**
     - **Player:** `Thanks for the coins! So tell me, what did Garrick say when you saw him? Did you pass on my message about the apple pie? By the way, I'm trying to remember if I told you my cat's name yesterday—do you remember what he's called, and where I moved here from?`
     - **Reply:** `Elder Maren> Garrick was in the forge; he didn't say anything to me. I did pass on your message to him: you're still hoping to tempt me with a warm apple pie now that your oven's set up.`
   - **Line 18 (Day 2):**
     - **Player:** `Morning, Garrick! Dropped by the forge just like I said I would. I just had tea with Maren at the well—did she pass on my message about tempting you with a warm apple pie? What did you two chat about earlier?`
     - **Reply:** `Garrick> Maren told me you are still hoping to tempt you with a warm apple pie once your oven is set up.`
   - **What a real person would have done:** Kept straight who the pie was for ("tempt Garrick" / "tempt me" from Garrick's perspective), rather than turning it into Pippa tempting Maren or Pippa tempting herself.

5. **Forgetting a previously remembered character detail (Line 43)**
   - **Line 43 (Day 4):**
     - **Player:** `I'm so glad we planned to meet here this afternoon! By the way, I'm thinking of putting a little painted sign on the stall—something about 'Pippa's Pies, fresh from Millbrook recipes.' Do you think Nutmeg would look cute painted on the sign too, or do you remember what kind of cat he is?`
     - **Reply:** `Elder Maren> The pies smell lovely, and a sign would suit the stall well. You told me you're from Millbrook, that you sell spiced pear pies, and that your brick oven arrived from there; I have no other word about Nutmeg.`
   - **What a real person would have done:** Remembered that Nutmeg is a three-legged ginger cat (which Maren herself stated accurately on Day 2, Line 14) and that he caught a mouse (which she stated on Day 3, Line 27), instead of saying she had no other word about him.

---

## 4. Three Changes That Would Most Improve It

1. **Fix pronoun/subject tracking in villager-to-villager message passing and plan extraction.**
   Maren's relayed message turned "tempt him [Garrick]" into `tempt Pippa` (in `/day`), `tempt me` (when Maren told Pippa), and `tempt you` (when Garrick told Pippa), and Maren invented a false "tavern counter" meeting out of thin air. Tightening how plans and relayed messages are summarized and stored—and keeping "who said what to whom" unambiguous—would eliminate the most jarring immersion breaks.
2. **Stop villagers from dumping raw memory/transaction logs instead of answering the player.**
   Multiple times (e.g., Lines 5, 19, 20, 25, 36, 38, 44), villagers recited past trades (`Yesterday, you brought me 3 iron ore...`) or the player's bio unprompted while ignoring the actual question asked. Memory should inform their reply naturally, not replace conversational responsiveness.
3. **Sync the `[Accept] [Decline]` UI trigger with explicit offer text.**
   Twice (Lines 27 and 44), trade buttons appeared when Maren hadn't stated an offer (or hadn't said whether she was buying or selling). Only show `[Accept] [Decline]` when the villager's line explicitly states the item, direction (buy/sell), and coin amount.

---

## 5. Full Session Transcript

`== Garrick (village-teach). /help for commands.`
`[command] /inv -> you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`

### Day 1

**1.** Player: `Morning, Garrick! I'm Pippa, just moved here from Millbrook to open a little pie stall. My three-legged ginger cat Nutmeg already tried to chase a beetle into your forge. How's business treating you?`
`Garrick> Morning, Pippa. A pie stall, is it?` `[slip]`

**2.** Player: `That's the plan, apple and meat pies once I get settled! You look busy over there—how's the smithy going, and what's the latest word around the village? Have you talked to Elder Maren today?`
`Garrick> Maren hasn't told me anything about you. No word from Maren today.` `[slip]`

**3.** Player: `Well, I'll be heading over to see her soon enough! Say, I hauled three chunks of iron ore with me from Millbrook. Would you be looking to buy some? And if you've got any odd jobs around the forge, I'm always happy to earn a few coins.`
`Garrick> Nothing to answer, and the job is to bring me 3 iron ore for 15 coins. Will you do it?`
`   [Accept] [Decline]` `[slip]`

**4.** Player: `Fifteen coins for three good chunks of iron ore? Come on now, Garrick, I hauled them all the way from Millbrook! How about twenty coins—or eighteen and a good piece of village gossip?`
`Garrick> My job pays 15 coins for the lot; that's more than buying ore outright because it's work I need done. The job pays 15 coins, not 18 or 20 coins; it's the work that pays more than a pile of ore.`
`   [Accept] [Decline]` `[ok]`

`[command] /accept -> (button: accept) / Garrick> Good. Bring me the 3 iron ore when you've got it. / [Give]`
`[command] /give -> (button: give) / Garrick> That's all of it. Here's your 15 coins. / (you gave iron ore; you got coins)`
`[command] /inv -> you carry: bread x3, coin x35, healing_herb x2`

**5.** Player: `Pleasure doing business with you! I'm heading over to introduce myself to Elder Maren now. Any message you want me to pass along to her, or anything I should know before I go? Also, how about I swing back by the forge tomorrow morning around noon to check in?`
`Garrick> Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. No message for her.` `[slip]`

**6.** Player: `Haha, yes, we just wrapped that up! So will you be around the forge tomorrow morning if I drop by with a fresh loaf of bread? Say, around midday?`
`Garrick> I'll be at the forge tomorrow, but I'm not meeting anyone. I don't know what the day will bring, so I can't promise midday.` `[ok]`

`[command] /talk elder -> (you walk over to Elder Maren)`

**7.** Player: `Hello there, Elder Maren! I'm Pippa, just moved in from Millbrook to open a pie stall. I've got a three-legged ginger cat named Nutmeg who's already causing trouble. I just came from Garrick's forge—sold him three chunks of iron ore for fifteen coins, though he wouldn't budge on the price! How are things on your end?`
`Elder Maren> No deals between us yet, and you told me you're from Millbrook, a pie stall owner with a three-legged ginger cat named Nutmeg. What brings you to Thornwick?` `[slip]`

**8.** Player: `Well, Thornwick seemed like just the right cozy spot for a baker! Say, Garrick seemed awfully quiet earlier—said he hadn't heard a word from you today. Is there any news or gossip going around town? Also, I've got some fresh bread and healing herbs in my bag if you're looking to trade, or any errands you need done.`
`Elder Maren> I could pay you 1 coin for your 1 loaf of bread. Would that do? Garrick's just keeping to himself at the forge, I think; I haven't heard from him either.`
`   [Accept] [Decline]` `[ok]`

**9.** Player: `One coin for a whole loaf of fresh bread? Oh, Maren, my flour alone costs more than that! Could you stretch to three coins for it—or five coins for two loaves?`
`Elder Maren> For your 2 loaves of bread I'd give you 2 coins (1 each). Will you sell them?`
`   [Accept] [Decline]` `[ok]`

`[command] /accept -> (button: accept) / Elder Maren> Done then. Thank you: 2 loaves of bread for me, and 2 coins (1 each) for you. / (you gave loaf of bread; you got coins)`
`[command] /inv -> you carry: bread x1, coin x37, healing_herb x2`

**10.** Player: `You drive a hard bargain, Maren! By the way, I also have two healing herbs left from my grandmother's garden back in Millbrook. Do you have any errands or jobs I could help with, or should we meet up tomorrow morning for a proper chat over tea?`
`Elder Maren> I'll meet you at the well tomorrow morning, and we can chat over tea then. I do have 3 healing herbs healing herbs left; would you bring me 2 healing herbs for 20 coins instead?`
`   [Accept] [Decline]` `[slip]`

`[command] /accept -> (button: accept) / Elder Maren> Thank you. Just bring me the two healing herbs when you have them. / [Give]`

**11.** Player: `Deal! I'll bring those two healing herbs with me when we meet at the well tomorrow morning. Oh, and if you see Garrick before I do, tell him I'm still hoping to tempt him with a warm apple pie once my oven's set up! Goodnight, Maren.`
`Elder Maren> I'll tell Garrick when I see him. We agreed earlier today to go to the tavern counter tomorrow morning; we agreed earlier today to meet here at the well tomorrow morning.`
`   [Give]` `[wrong]`

`[command] /day -> (Elder Maren told Garrick: Pippa is still hoping to tempt Pippa with a warm apple pie once Pippa's oven is set up) / (next day: day 2)`

### Day 2

**12.** Player: `Good morning, Maren! Here I am at the well, right on time for our tea. Did you have a nice chat with Garrick? Oh, and I brought those two healing herbs we talked about!`
`Elder Maren> Yesterday, you agreed to bring me 2 healing herbs. Good morning, Pippa.`
`   [Give]` `[slip]`

`[command] /give -> (button: give) / Elder Maren> That's all of it. Here's your 20 coins. / (you gave healing herb; you got coins)`
`[command] /inv -> you carry: bread x1, coin x57`

**13.** Player: `Thanks for the coins! So tell me, what did Garrick say when you saw him? Did you pass on my message about the apple pie? By the way, I'm trying to remember if I told you my cat's name yesterday—do you remember what he's called, and where I moved here from?`
`Elder Maren> Garrick was in the forge; he didn't say anything to me. I did pass on your message to him: you're still hoping to tempt me with a warm apple pie now that your oven's set up.` `[wrong]`

**14.** Player: `Oh, haha, I meant I was hoping to tempt Garrick with a pie, not just you—though you'll get the first slice! Seriously though, do you remember my cat's name or where I'm from? And do you have anything to sell that might help with my pie stall, or any juicy news about the village?`
`Elder Maren> You told me you're from Millbrook and have a three-legged ginger cat named Nutmeg.` `[slip]`

**15.** Player: `Good memory! Nutmeg actually stole a dried fish off someone's porch this morning—I'm mortified, I hope it wasn't yours! Anyway, do you have anything in your stores you'd sell me, like herbs or food, or anything else?`
`Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it?`
`   [Accept] [Decline]` `[slip]`

**16.** Player: `Five coins? Tell you what, since I just brought you two fresh ones, how about three coins for that healing herb?`
`Elder Maren> 1 healing herb would be 5 coins from me. Would you like it?`
`   [Accept] [Decline]` `[ok]`

`[command] /accept -> (button: accept) / Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. / (you gave coins; you got healing herb)`
`[command] /inv -> you carry: bread x1, coin x52, healing_herb x1`

**17.** Player: `Lovely! I'm going to walk over to Garrick's forge now to see if he's finally ready for some company. Should I tell him anything from you, or ask him how his ironwork is coming along?`
`Elder Maren> I've no word to send, but I can ask him if he's ready for company.` `[ok]`

`[command] /talk blacksmith -> (you walk over to Garrick)`

**18.** Player: `Morning, Garrick! Dropped by the forge just like I said I would. I just had tea with Maren at the well—did she pass on my message about tempting you with a warm apple pie? What did you two chat about earlier?`
`Garrick> Maren told me you are still hoping to tempt you with a warm apple pie once your oven is set up.` `[wrong]`

**19.** Player: `Haha, Maren got that a bit backwards—I'm hoping to tempt YOU with an apple pie, not myself! Tell me, Garrick, do you remember where I moved here from, or the name of my three-legged cat?`
`Garrick> You told me you're from Millbrook, run a pie stall, and have a three-legged ginger cat named Nutmeg. I've no work for you now.` `[slip]`

**20.** Player: `You've got a good memory for a busy smith! Speaking of Maren, she just sold me a healing herb for five coins after I brought her two for twenty—she's a shrewd one! Say, do you have anything you're looking to sell or trade today? Maybe a pie tin or some iron ore?`
`Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.` `[slip]`

**21.** Player: `Right, and I was glad to help! What about today, though—do you have any goods for sale at the forge, or are you hungry enough to buy my last loaf of bread?`
`Garrick> No, I won't send anything to Maren, and I don't sell bread, so I can't buy that loaf for you.` `[slip]`

`[command] /time -> (it is now midday)`

**22.** Player: `Fair enough, I'll save the bread for my own lunch! By the way, I finally got my brick oven delivered from Millbrook—it's going right beside the village square! And Nutmeg caught his first mouse in the pantry. Tell you what, if you're free tonight at the tavern or tomorrow morning at the forge, let's catch up properly. Which works better for you?`
`Garrick> The tavern tomorrow night works for me; I'll meet you there.` `[ok]`

**23.** Player: `The tavern tomorrow night it is—I'll hold you to it! Before I head back to check on my oven, have you heard any other gossip around Thornwick? What's Maren up to when she's not at the well?`
`Garrick> No gossip, and I couldn't tell you what Maren does when she isn't at the well.` `[ok]`

`[command] /talk elder -> (you walk over to Elder Maren)`

**24.** Player: `Maren, you'll never guess—Garrick actually agreed to meet me at the tavern tomorrow night! Also, my brick oven just arrived from Millbrook, and Nutmeg caught his very first mouse in the pantry. Big day!`
`Elder Maren> Earlier today, you came to meet me at the tavern counter as we'd agreed; earlier today, you came to meet me at the well as we'd agreed. As we agreed, I came by the tavern counter and the well earlier today.` `[wrong]`

**25.** Player: `Hold on, Maren, we only met at the well this morning—not the tavern counter! Anyway, would you like to join Garrick and me at the tavern tomorrow night? And have you got any errands or anything to trade this afternoon?`
`Elder Maren> Yesterday, you sold me 2 loaves of bread for 2 coins; earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins. I have no errands for you this afternoon, and no work to send you.` `[slip]`

`[command] /day -> (next day: day 3)`

### Day 3

**26.** Player: `Good morning, Maren! Day three in Thornwick already. Remember how I told you yesterday my brick oven arrived and Nutmeg caught a mouse? Well, I'm baking my first test batch today! Have you talked to Garrick yet, or got any errands or trades for me?`
`Elder Maren> I passed on your message to Garrick yesterday; he hasn't said anything to me about you. I have no errands or trades for you just now.` `[ok]`

**27.** Player: `Gotcha. By the way, do you remember what I told you yesterday about my oven and my cat? And are you sure you don't want to buy my last loaf of bread, or sell me anything for the pie stall?`
`Elder Maren> Yesterday, you told me about your brick oven arriving from Millbrook and that Nutmeg caught a mouse.`
`   [Accept] [Decline]` `[slip]`

**28.** Player: `You remembered! Wait, what are you offering me right now? Did you want to trade for my bread?`
`Elder Maren> I'm offering to buy the 1 loaf of bread for 1 coin. I said I'd buy the loaf for 1 coin; do you agree?`
`   [Accept] [Decline]` `[wrong]`

**29.** Player: `Oh, I see! Well, this is my very last loaf of bread, and it's still fresh. How about two coins for it?`
`Elder Maren> I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.`
`   [Accept] [Decline]` `[ok]`

`[command] /decline -> (button: decline) / Elder Maren> No harm done, dear; keep your loaf. How is the baking going today?`

**30.** Player: `It's going wonderfully—the whole square smells like cinnamon and roasted apples! Say, if you bump into Garrick before tonight, remind him we're supposed to meet at the tavern this evening, alright? I don't want him forgetting on me!`
`Elder Maren> Yesterday, you came to meet me at the tavern counter as we'd agreed; yesterday, you came to meet me here at the well as we'd agreed. I'll tell Garrick when I see him.` `[wrong]`

`[command] /time -> (it is now midday)`
`[command] /meet -> (Elder Maren told Garrick: Pippa is supposed to meet Garrick at the tavern this evening)`
`[command] /time -> (it is now afternoon)`
`[command] /time -> (it is now evening)`
`[command] /talk blacksmith -> (you walk over to Garrick)`

**31.** Player: `Evening, Garrick! Made it to the tavern right on schedule. Did Maren remind you earlier? How was your day at the forge?`
`Garrick> Evening. Maren didn't remind me, did she?` `[wrong]`

**32.** Player: `Actually, she told me she was going to pass that along when she saw you! Either way, we agreed yesterday to meet here at the tavern tonight. Do you remember what I told you yesterday about my oven and Nutmeg?`
`Garrick> You said you got a brick oven delivered from Millbrook beside the village square, and that you made it to the tavern right on schedule. I remember you're here now, as we agreed.` `[ok]`

**33.** Player: `Glad you're here! Hey, I've still got a healing herb and a loaf of bread in my bag—any chance you'd want to buy either, or do you have any iron ore or tools you're selling? Also, any new jobs for me tomorrow?`
`Garrick> No, I don't sell ore or tools, and I won't buy the herb or the bread; I'm looking for work that sets me up for good, not just a day's bread. No jobs lined up for you tomorrow.` `[ok]`

**34.** Player: `Ooh, 'work that sets you up for good'? Now you've got my attention, Garrick! What kind of work are you hoping for? Are you thinking of leaving Thornwick or building something big at the forge?`
`Garrick> I'm after work that keeps me honest, not leaving. I want to build something lasting at the forge, not leave the village.` `[ok]`

**35.** Player: `That's sweet, Garrick—Thornwick wouldn't be the same without your anvil ringing every morning! What do you want to build? And between you and me, Maren was acting a bit funny earlier—she kept insisting I met her at the tavern counter yesterday morning when we only met at the well. Do you think she's just tired, or is she up to something?`
`Garrick> A steady forge that outlives me. Can't say whether she's tired or up to something; I've never seen her act that way.` `[ok]`

**36.** Player: `A steady forge that outlives you—I like that. Well, I'm going to head home and feed Nutmeg before he raids my pie dough again. Oh, tell Maren if you see her in the morning that my first batch of spiced pear pies will be ready tomorrow midday! Want to meet by my stall in the square at midday to try one?`
`Garrick> I won't send that message, and I'll be working at the forge tomorrow morning, so I can't go with you. You told me you're opening a pie stall, got a brick oven delivered from Millbrook beside the village square, and have a pet named Nutmeg.` `[slip]`

`[command] /day -> (next day: day 4)`

### Day 4

**37.** Player: `Morning, Garrick! Day four and the spiced pear pies are finally in the oven. Any chance you need a hand at the forge today, or want to trade for anything?`
`Garrick> I can't spare you at the forge today, and I have no work for you. What did you mean by the pies?` `[slip]`

**38.** Player: `My spiced pear pies—I told you last night I was baking my first batch today! You'll have to try a slice when they cool. By the way, did you happen to see Maren this morning? And do you have any iron ore or anything in your shop you'd sell me?`
`Garrick> Maren told me you are supposed to meet me at the tavern yesterday evening. 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins.` `[slip]`

`[command] /talk elder -> (you walk over to Elder Maren)`

**39.** Player: `Morning, Maren! Guess what—Garrick actually showed up at the tavern last night just like he promised! He got all philosophical and told me he wants to build a steady forge that outlives him. Isn't that sweet? Anyway, how are you doing today, and do you have any jobs or trades?`
`Elder Maren> That is sweet indeed; a man with spirit, that one. I'm doing well, thank you, and no jobs or trades to tell you of this morning.` `[ok]`

**40.** Player: `He really is! Speaking of sweet things, I'm baking my very first batch of spiced pear pies right now. Would you like to meet me by my stall in the square at midday for a slice? Also, I'd love to hear a bit about Thornwick's history—how long have you and Garrick lived here?`
`Elder Maren> I can't meet you by your stall at midday; I'll be working until half past twelve. I was born in Thornwick, and I've lived here my whole life.` `[ok]`

**41.** Player: `Half past twelve or this afternoon works great too! Should we say afternoon at my stall by the square? And was Garrick born in Thornwick too, or did he move here from somewhere else?`
`Elder Maren> Afternoon at the stall by the square works for me. I cannot say whether Garrick was born here or moved; I know nothing of that.` `[ok]`

`[command] /time -> (it is now midday)`
`[command] /time -> (it is now afternoon)`

**42.** Player: `Hey Maren! Thanks for coming by the stall this afternoon—the spiced pear pies just came out of the oven! How was your morning's work?`
`Elder Maren> The spiced pear pies smell wonderful, Pippa. My morning's work went well, thank you for asking.` `[ok]`

**43.** Player: `I'm so glad we planned to meet here this afternoon! By the way, I'm thinking of putting a little painted sign on the stall—something about 'Pippa's Pies, fresh from Millbrook recipes.' Do you think Nutmeg would look cute painted on the sign too, or do you remember what kind of cat he is?`
`Elder Maren> The pies smell lovely, and a sign would suit the stall well. You told me you're from Millbrook, that you sell spiced pear pies, and that your brick oven arrived from there; I have no other word about Nutmeg.` `[wrong]`

**44.** Player: `Aw, he's a three-legged ginger cat—hard to miss! Tell you what, since you're here, I've still got that one healing herb I bought from you and my last loaf of bread. Any chance you'd buy the bread for two coins, or trade me something for the herb?`
`Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins. Healing herb is 5 coins each.`
`   [Accept] [Decline]` `[slip]`

**45.** Player: `So are you offering to buy my healing herb back for 5 coins, or sell me another one?`
`Elder Maren> I offered to sell you 1 healing herb for 5 coins; do you agree to that?`
`   [Accept] [Decline]` `[wrong]`

`[command] /accept -> (button: accept) / Elder Maren> You've bought 1 healing herb from me for 5 coins. Use it well. / (you gave coins; you got healing herb)`
`[command] /inv -> you carry: bread x1, coin x47, healing_herb x2`

**46.** Player: `Thanks, Maren! Always good to keep herbs in the kitchen in case someone burns a finger on the oven. I'm going to walk over to Garrick's forge now—should I tell him you said hello, or ask him anything for you?`
`Elder Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. Nothing at all, dear; I have no word for you to send.` `[ok]`

`[command] /talk blacksmith -> (you walk over to Garrick)`

**47.** Player: `Afternoon, Garrick! I just had Maren over at my stall in the square. I told her what you said at the tavern last night about wanting a steady forge that outlives you, and she called you 'a man with spirit'! What do you think of that?`
`Garrick> A steady forge that outlives me. Can't say whether she's tired or up to something; I've never seen her act that way." I'm glad she spoke of me; it shows the forge has the spirit in it.` `[slip]`

**48.** Player: `Haha, it sure does! Hey, I'm trying to win a bet with myself—do you still remember all the details I told you on my first day here? My hometown, my cat's name and what he looks like, and what kind of pies I'm baking?`
`Garrick> Millbrook. You have a three-legged ginger cat named Nutmeg, and you're baking spiced pear pies.` `[ok]`

**49.** Player: `Ten out of ten, Garrick! You've got a sharper memory than half the folks in Millbrook. Since my spiced pear pies just came out of the oven, why don't we meet at the village square tomorrow morning so I can bring you a warm slice? Or do you have any ironwork jobs for me tomorrow?`
`Garrick> I'll be working at the forge tomorrow, so the square won't work. I've no ironwork jobs for you today, either.` `[ok]`

**50.** Player: `Tell you what—I'll bring the warm spiced pear pie straight to the forge tomorrow morning then! Don't work too late tonight, Garrick.`
`Garrick> Good. I'll take the pie from you at the forge tomorrow, and I'll keep the late hours at bay.` `[ok]`

`[command] /day -> (next day: day 5)`

### Day 5

**51.** Player: `Morning, Garrick! Kept my word—here at the forge with a warm spiced pear pie fresh out of the brick oven! Did you get some rest last night?`
`Garrick> Morning. Good to see the pie; I slept fine, thank you.` `[ok]`

**52.** Player: `Glad to hear it! Enjoy the pie—Nutmeg tried to lick the crust before I wrapped it, so I had to guard it with my life. I'm off to say good morning to Maren now. Catch you later, Garrick!`
`Garrick> Goodbye.` `[ok]`

`[command] /talk elder -> (you walk over to Elder Maren)`

**53.** Player: `Good morning, Maren! Day five in Thornwick and I already feel right at home. I just dropped off a warm spiced pear pie for Garrick at the forge—he said he slept well last night! How's your morning going?`
`Elder Maren> Good to hear the pie was a hit; a good night's sleep is worth more than a day's rest. My morning's quiet, just at the well.` `[ok]`

**54.** Player: `That's the truth! Well, I'm going to go open up the pie stall for the morning rush before Nutmeg knocks over the flour sack. Have a wonderful day, Maren!`
`Elder Maren> Goodbye. I've no work for you just now.` `[slip]`


(model: village-teach; player: gemini)
