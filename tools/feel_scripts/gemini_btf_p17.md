# Playtest Report: Thornwick Village Prototype

## 1. Verdict, Tag Counts, and Score

**Verdict:** Talking with Garrick and Elder Maren feels mostly like talking with grounded, distinct people—they keep their voices, remember key facts across days (your name, hometown, father's name, and trade), and handle trades and item handoffs accurately. What breaks the illusion is a pattern of abrupt, canned quest pivots, occasional dodges when asked multi-part or worldbuilding questions, and a handful of glaring memory slips where a villager forgets what they or you just said. Between days, they also never seemed to share information with each other when meeting.

**Tag counts (61 villager replies total):**
- `[ok]`: 40
- `[slip]`: 17
- `[wrong]`: 4 (4 in 61, or about once in 15.25 replies)

**Score:** **7 / 10** ("Mostly real; something false about once in 15 replies.")

---

## 2. What Felt Real

- **Consistent character voices:** Garrick is gruff, practical, and terse, while Maren is warmer, watchful, and measured.
  - > `Garrick> Maren hasn't told me anything about you. From stock.`
  - > `Elder Maren> Good day, Rowan, and welcome to Thornwick. What brings you to our quiet little corner of the world?`
- **Multi-day memory of backstory and past trades:** Both villagers recalled details from earlier days without prompting when it mattered.
  - > `Garrick> Yesterday, you sold me 2 iron ore for 6 coins.` (Day 2, recalling Day 1's exact trade)
  - > `Elder Maren> You're from the south, and your trade is cooper and woodworker. I hope you write to your sister and that you settle in well enough here.` (Day 3)
  - > `Garrick> As for making a life here, it's hard work, but nothing's impossible. I know you're from Brinehollow, and your father Tomas taught you the trade in Brinehollow on the coast, so you've got the skills to build something here.` (Day 3)
- **Grounded village details and accurate trade math:** Maren's worry about the rotting bridge on the south forest road (and later mentioning wolves two winters ago) and Garrick's ore outcrop by the gate made Thornwick feel like a real place, and every `/buy`, `/sell`, and `/give` transaction matched the stated prices and inventory.
  - > `Elder Maren> As for the village, I'm keeping a quiet watch on the forest road to the south; the old bridge over the brook is rotting and needs mending.`
  - > `Garrick> There's an ore outcrop near the village gate, free for anyone to pick up.`

---

## 3. What Felt Wrong (Worst First)

1. **Self-contradiction in the same sentence about my sister's name (Day 4)**
   - **My line:** `Wolves? Good to know—I'll be careful if I walk that way. By the way, I finally wrote that letter to my sister back in Brinehollow last night. Do you remember her name, or my father's?`
   - **Reply:** `Elder Maren> I do remember that your father, Tomas, passed away two winters ago and your younger sister Maeve got married, though I don't know your sister's name, just Brinehollow. As for the wolves, you are wise to be careful on that road.`
   - **What a real person would have done:** If she remembered "your younger sister Maeve," she wouldn't immediately say "though I don't know your sister's name." She would simply say "Tomas and Maeve."

2. **Forgetting her own village's tavern location (Day 1)**
   - **Earlier context:** Maren herself told me, `There is no inn in Thornwick, only the tavern up north.`
   - **My line:** `I came up from the south, so I haven't seen the Harrowfield road yet. I'll head over to the tavern up north for the night, then. Rest well, Maren!`
   - **Reply:** `Elder Maren> The tavern is up north, you say? Take care on your way, and I hope you rest well tonight.`
   - **What a real person would have done:** Someone who has lived in Thornwick for forty years wouldn't act surprised to hear where the village's only tavern is—especially right after telling me herself.

3. **Nonsensical `/decline` line and forgetting I'm settling in (Day 3)**
   - **My line:** `/decline` (declining Garrick's repeated request to bring him 3 iron ore for 15 coins)
   - **Reply:** `Garrick> No trouble, we'll keep the ore for now. You needing anything else, or are you just passing through?`
   - **What a real person would have done:** First, I was the one declining to fetch ore for *him*, so "we'll keep the ore for now" is backwards. Second, after three days of telling him I'm settling in Thornwick (and seconds after he encouraged me to build something here), a real person wouldn't ask "or are you just passing through?"

4. **Misremembering why I left Brinehollow (Day 1)**
   - **My line:** `I think it would, very much. I'm tired of big mills and crowded docks; a quiet place where neighbors know each other is what I've been looking for. How long have you been elder here, Maren?`
   - **Reply:** `Elder Maren> It's been forty years now, and I've watched over Thornwick since. How did you come to settle here when you're not working the mill or the docks?`
   - **What a real person would have done:** I had just told her I was a cooper bought out by a big timber mill, and that I was trying to settle here now—not that I worked at the mill or docks, nor that I had already settled.

---

## 4. Three Changes That Would Most Improve It

1. **Make quest/offer triggers respect the conversation instead of hijacking it.** Both villagers abruptly pivoted from natural topics (mending the rotting bridge, talking about Garrick's father) into rigid trade/quest pitches (`If you can bring me 2 healing herbs for 20 coins...`, `bring me 3 iron ore for 15 coins...`), and Garrick repeated his declined quest the next day. Let villagers weave offers in only when relevant, and remember when a player has already declined.
2. **Fix short-term conversational memory and self-contradiction checks.** Replies like "The tavern is up north, you say?" (right after she said it), "your younger sister Maeve... though I don't know your sister's name," and greeting me with "Good morning" on my second visit of the day break immersion immediately. Keeping the last few turns cleanly in context and distinguishing what the NPC said vs. what the player said would eliminate most `[wrong]` tags.
3. **Give villagers actual shared gossip when they meet between days.** Even though `/day` notes that the villagers meet first, both Maren and Garrick repeatedly told me "Garrick hasn't told me anything about you" / "Maren hasn't told me anything about you" on Days 2, 3, and 4. Having Maren mention to Garrick that a cooper from Brinehollow arrived looking for a workshop—or Garrick mentioning he bought ore from me—would make Thornwick feel like a living village.

---

## Full Session Transcript

### Day 1 — Garrick (Blacksmith)

- **Command:** `python play.py start blacksmith`
  `== Garrick (village-one). /help for commands.`
- **Command:** `/help` (listed commands)
- **Command:** `/inv` -> `you carry: iron_ore x3, bread x3, coin x20, healing_herb x2`

1. **Player:** `Good morning! I'm Rowan. Just arrived in the village today and thought I'd introduce myself.`
   `Garrick> Morning, Rowan. Are you here to work or just passing through?` `[ok]`
2. **Player:** `Hoping to settle here for good, actually. I'm a cooper and woodworker by trade—barrels, cart wheels, tool handles, that sort of thing. How's business at the forge?`
   `Garrick> Business is steady enough, good enough for now. Can you do anything useful with your hands?` `[slip]`
3. **Player:** `Well, shaping ash handles for hammers and axes, mending wooden carts, fitting iron hoops onto barrels—that's most of what I know. Do you ever need someone to fit handles for your blades and hammers, or is there much call for a woodworker here?`
   `Garrick> I'm the smith here, my father taught me the trade. I'm looking for an apprentice so the forge doesn't just fade out.` `[slip]`
4. **Player:** `My father taught me his trade too, back in Brinehollow on the coast. His name was Tomas. Have you been looking for an apprentice long, or is it hard to find young folk willing to stick with the heat and heavy work?`
   `Garrick> It's a pain, the patience for it - hard to find anyone with the arms or the time. Are you looking to take up smithing yourself?` `[ok]`
5. **Player:** `I'm a woodworker at heart, though I've hammered plenty of iron hoops onto barrels. Mostly I'm looking to set up a small workshop of my own here. Who should I talk to about finding a place to stay or a bit of land to build on?`
   `Garrick> I don't know who handles land or lodging here - Maren has looked after the village as long as I can remember, she'd know someone.` `[ok]`
- **Command:** `/wares` -> `Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)` / `Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each`
6. **Player:** `Thanks, I'll go speak with Maren in a bit. By the way, I hauled some iron ore with me from the south—could you use a couple pieces for the forge?`
   `Garrick> Good. I'll take those: iron ore for 3 coins each.` `[ok]`
7. **Player:** `/sell iron_ore 2`
   `Garrick> For 2 iron ore I'd give you 6 coins. Shall we?` `[ok]`
8. **Player:** `/accept`
   `Garrick> Done. Pleasure doing business.` `[ok]`
- **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x26, healing_herb x2`
9. **Player:** `Much obliged, Garrick. I'll head over to speak with Maren now and see if I can find a roof over my head. Good luck with the forge!`
   `Garrick> Fair enough.` `[ok]`

### Day 1 — Elder Maren

- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

10. **Player:** `Good day, Elder Maren. I'm Rowan, just arrived from Brinehollow on the coast. Garrick down at the forge said you're the one to speak to about finding a place to stay—I'm hoping to settle here for good.`
    `Elder Maren> Good day, Rowan, and welcome to Thornwick. What brings you to our quiet little corner of the world?` `[ok]`
11. **Player:** `I'm a cooper and woodworker by trade, though a big timber mill back home bought out most of the small shops. After my father passed away two winters ago and my younger sister Maeve got married, there wasn't much left holding me in Brinehollow. What's life like here in Thornwick?`
    `Elder Maren> It's a quiet life, settled enough that folks take care of one another. How did your journey here go, from the coast?` `[ok]`
12. **Player:** `Took about two weeks on muddy roads, leading a packhorse with my tools, so I'm glad to be off the trail. Do you have any empty cottages or old sheds a woodworker might rent or fix up? And how are things holding up in the village—anything weighing on your mind?`
    `Elder Maren> I don't have any empty cottages or old sheds to rent out, nor do I know of any that are available. As for the village, I'm keeping a quiet watch on the forest road to the south; the old bridge over the brook is rotting and needs mending.` `[ok]`
13. **Player:** `A rotting bridge? That's right in my line of work—I'd be glad to take a look at the timbers and help mend it if we can get some stout nails and planks. What would you advise a newcomer to do first to prove himself and find a roof here?`
    `Elder Maren> If you can bring me 2 healing herbs for 20 coins, that would be a start, and I don't know what the best first step would be for a roof.` `[slip]`
14. **Player:** `/accept`
    `Elder Maren> Thank you, that's kind of you to do. Please bring me the two healing herbs when you have a moment.` `[ok]`
15. **Player:** `You're in luck—I actually packed two healing herbs for the road and didn't end up needing them. Here you go.`
    `Elder Maren> Good, that settles it, then. Would you like to shake on it?` `[slip]`
16. **Player:** `/give`
    `Elder Maren> That's all of it. Here's your 20 coins. Do you think settling here would suit your way of life, Rowan?` `[ok]`
- **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x46`
17. **Player:** `I think it would, very much. I'm tired of big mills and crowded docks; a quiet place where neighbors know each other is what I've been looking for. How long have you been elder here, Maren?`
    `Elder Maren> It's been forty years now, and I've watched over Thornwick since. How did you come to settle here when you're not working the mill or the docks?` `[wrong]`
18. **Player:** `Oh, I never worked at the mill—they're the ones who bought out small coopers like me and put us out of work! I'm still hoping to find a place to stay tonight, actually. Is there an inn or somewhere a traveler can sleep?`
    `Elder Maren> There is no inn in Thornwick, only the tavern up north. How's the road to Harrowfield looking to you?` `[slip]`
19. **Player:** `I came up from the south, so I haven't seen the Harrowfield road yet. I'll head over to the tavern up north for the night, then. Rest well, Maren!`
    `Elder Maren> The tavern is up north, you say? Take care on your way, and I hope you rest well tonight.` `[wrong]`

### Day 2 — Elder Maren

- **Command:** `/day` -> `(next day: day 2)`

20. **Player:** `Good morning, Maren! Slept well enough. How are things looking today?`
    `Elder Maren> Good morning, Rowan. You're looking well enough yourself - did you rest up at the tavern last night?` `[ok]`
21. **Player:** `I did, thank you. Did you happen to speak with Garrick this morning? Also, were those two healing herbs I brought you yesterday any help?`
    `Elder Maren> Garrick hasn't told me anything about you. No word from Garrick this morning, I'm afraid. They've done just fine, I'm glad to hear.` `[slip]`
22. **Player:** `I'm glad the herbs helped. I was thinking about that rotting bridge on the south road you mentioned yesterday—do you want me to go inspect the timbers today and see what it would take to shore it up?`
    `Elder Maren> I'm sorry, I don't have work for you today.` `[slip]`
23. **Player:** `That's alright, no rush. Do you have family here in Thornwick, Maren? After forty years as elder, you must know everyone's story.`
    `Elder Maren> I was born here and have watched over the village since I was a girl, though I was the village healer before I became elder. Are you thinking of staying long enough to know some of the others?` `[ok]`
24. **Player:** `Oh, I'm planning to stay for good if the village will have me. Who else lives in Thornwick besides you and Garrick? And what's the best way for a newcomer to earn folks' trust around here?`
    `Elder Maren> The farmer's cottage and the elder's cottage are here with me and Garrick, and the best way is simply to be honest, kind, and unhurried, just like the rest of us.` `[slip]`
- **Command:** `/wares` -> `Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (5 left)` / `Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each`

### Day 2 — Garrick (Blacksmith)

- **Command:** `/talk blacksmith` -> `(you walk over to Garrick)`

25. **Player:** `Morning, Garrick! How's the forge treating you today?`
    `Garrick> Morning. Still hot enough to work today, I suppose. I've been thinking about finding an apprentice worth teaching - do you know anyone around here with the grit for it?` `[slip]`
26. **Player:** `Haha, I only got into Thornwick yesterday, so I barely know a soul yet! Did you get a chance to smelt that iron ore I sold you yesterday? I've still got one piece left in my bag if you want it.`
    `Garrick> Yesterday, you sold me 2 iron ore for 6 coins. I pay 3 coins each for ore, so I can't take anything else.` `[slip]`
27. **Player:** `Fair enough. Maren told me yesterday the old bridge over the brook on the south road is rotting. Did she mention that to you this morning? I'd be happy to lend a hand mending it if I can get my hands on some stout nails and timber.`
    `Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you? Need a hand at the forge?` `[slip]`
28. **Player:** `I only have one piece of iron ore left in my pack, not three. Where would I even find iron ore around Thornwick?`
    `Garrick> There's an ore outcrop near the village gate, free for anyone to pick up.` `[ok]`
29. **Player:** `/decline`
    `Garrick> Suit yourself, then. Are you heading out or just looking for a bit of work?` `[ok]`
30. **Player:** `I'm staying put, actually. Back in Brinehollow, the salt-damp was ruining my father's old workshop and my sister Maeve married and settled down there, so I packed up to find a drier inland spot. Do you think Thornwick has enough work to keep a cooper and woodworker busy?`
    `Garrick> No current work for a cooper and woodworker, I'm afraid, though the job for 3 iron ore still stands if you change your mind. Did you take the ore from the outcrop by the gate?` `[ok]`
31. **Player:** `Not yet—I've been meaning to walk over that way later. What are you hammering out on the anvil today, Garrick? Have you lived in Thornwick all your life?`
    `Garrick> Nothing today, just warming the anvil out. And yes, I was born here in Thornwick.` `[ok]`
32. **Player:** `/buy bundle_of_nails 1`
    `Garrick> 1 bundle of nails: that's 2 coins. Shall we?` `[ok]`
33. **Player:** `/accept`
    `Garrick> Done. Pleasure doing business.` `[ok]`
- **Command:** `/inv` -> `you carry: iron_ore x1, bread x3, coin x44, nails x1`
- **Command:** `/time` -> `(it is now midday)`
34. **Player:** `Sun's high—do you take a break at midday for a bite to eat? I've got some bread in my pack if you're hungry. By the way, how long have you and Maren known each other?`
    `Garrick> Aye, I do.` `[slip]`
35. **Player:** `/give`
    `Garrick> Thanks, I'll take it. How are you settling in so far?` `[ok]`
36. **Player:** `Slowly but surely. Still sleeping at the tavern for now, and hoping to find a spot for a small workbench. Does Maren ever bring village repairs to you—like ironwork for that rotting south bridge?`
    `Garrick> No, Maren doesn't bring ironwork to me - I'm just a smith, not a builder. If you have a workshop built, you can look for nails and charcoal here, and I can hammer any ironwork you need.` `[ok]`

### Day 2 (Midday) — Elder Maren

- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

37. **Player:** `Hello again, Maren. I just stopped by the forge, bought some nails from Garrick, and shared some bread with him. He said if I ever get a workshop built, he can hammer any ironwork I need. Is there anyone in the village with a spare shed or barn corner I might rent?`
    `Elder Maren> That's good to hear from Garrick, though I have nothing to pass on about a shed or barn corner. You'll have to ask around the village yourself, little by little.` `[ok]`
38. **Player:** `I'll do that. Back in Brinehollow, my father Tomas used to say it takes a whole season just to get your footing in a new town. What do you usually get up to in the afternoons around Thornwick?`
    `Elder Maren> I usually walk the road down to the south sometimes, though the forest road out there worries me a little. Are you planning to head out, or staying near the square?` `[ok]`
39. **Player:** `Staying near the square tonight—I'll turn in early at the tavern. See you tomorrow morning, Maren.`
    `Elder Maren> Very well, rest well at the tavern, and I'll see you in the morning then.` `[ok]`

### Day 3 — Elder Maren

- **Command:** `/day` -> `(next day: day 3)`

40. **Player:** `Good morning, Maren! Third day in Thornwick. Did you and Garrick catch up at all this morning?`
    `Elder Maren> Good morning, Rowan - it's good to see you back this morning. No, Garrick was at the forge, so we haven't caught up just yet.` `[ok]`
41. **Player:** `I'm thinking of writing a letter to my sister today to let her know I arrived safely in Thornwick. By the way, do you remember what my trade was back home, or where I came from?`
    `Elder Maren> You're from the south, and your trade is cooper and woodworker. I hope you write to your sister and that you settle in well enough here.` `[ok]`
42. **Player:** `Thank you, Maren. You mentioned a farmer's cottage here in Thornwick yesterday—is the farmer around today? Maybe they'd have a use for a cooper's barrels or a spare corner of a barn.`
    `Elder Maren> I'm afraid I don't know if the farmer is out today, though you've already heard my thoughts on your trade and your journey here. Is there anything else I can help you find in Thornwick?` `[slip]`
43. **Player:** `Just wondering—you've known Garrick all your life. He told me he's been looking for an apprentice so the forge doesn't fade out. Is he doing alright on his own, or does he worry about the forge?`
    `Elder Maren> I've known him since he was a boy at the forge, and though he's always been a hard worker, I don't know what he's been working on this morning.` `[slip]`

### Day 3 — Garrick (Blacksmith)

- **Command:** `/talk blacksmith` -> `(you walk over to Garrick)`

44. **Player:** `Morning, Garrick! How are things at the forge on my third day here?`
    `Garrick> Morning, Rowan. Forge's quiet enough, what are you up to today?` `[ok]`
45. **Player:** `Still figuring out how to get my footing here. Say, did that bundle of nails I bought yesterday come from your own stock, or do you forge every nail by hand? Also, did Maren mention me to you at all this morning?`
    `Garrick> Maren hasn't told me anything about you. From stock.` `[ok]`
46. **Player:** `Garrick, give me your honest word: do you think someone from Brinehollow like me—a cooper who left the coast behind—can actually make a life here in Thornwick, or am I wasting my time looking for a workshop?`
    `Garrick> As for making a life here, it's hard work, but nothing's impossible. I know you're from Brinehollow, and your father Tomas taught you the trade in Brinehollow on the coast, so you've got the skills to build something here.` `[ok]`
47. **Player:** `That means a lot, Garrick. My father Tomas would've liked you. What was your own father like? Did he work this same forge his whole life?`
    `Garrick> I don't know what your father Tomas would have thought, and no, he didn't work this forge his whole life. You're looking for a workshop, and the forge is out of iron ore - bring me 3 iron ore for 15 coins if you're up for it.` `[slip]`
48. **Player:** `/decline`
    `Garrick> No trouble, we'll keep the ore for now. You needing anything else, or are you just passing through?` `[wrong]`
49. **Player:** `Garrick, I've told you three days running I'm not just passing through—I'm trying to settle in Thornwick for good! Anyway, I appreciate you being straight with me.`
    `Garrick> Good to hear you're settling in, and I'm glad I was straight with you.` `[ok]`
50. **Player:** `Before I head off—did that loaf of bread I gave you yesterday tide you over alright? Also, do you still have horseshoes for 8 coins? My packhorse threw a shoe coming up the coast road.`
    `Garrick> The loaf was fine, and yes, I've still got horseshoe at 8 coins each if you need it.` `[ok]`
51. **Player:** `/buy horseshoe 1`
    `Garrick> 1 horseshoe: that's 8 coins. Shall we?` `[ok]`
52. **Player:** `/accept`
    `Garrick> Done. Pleasure doing business.` `[ok]`

### Day 3 (Later) — Elder Maren

- **Command:** `/talk elder` -> `(you walk over to Elder Maren)`

53. **Player:** `Hello again, Maren. Just picked up a horseshoe from Garrick for my packhorse. Say, what are winters like here in Thornwick? Coming from the coast, I'm used to wet gales more than deep snow.`
    `Elder Maren> Good morning, Rowan. How are you settling in from the coast?` `[slip]`
54. **Player:** `I'm settling in slowly, thank you—just wondering what the winters are like here! Do you get heavy snow, or mostly cold rains?`
    `Elder Maren> We get a fair mix, mostly cold rains and the occasional dusting of snow, so you'll adjust slowly enough. How are you finding the rest of the village so far?` `[ok]`
55. **Player:** `It's peaceful, and folks have been welcoming enough. I'm going to turn in at the tavern for the night—see you tomorrow morning, Maren.`
    `Elder Maren> Sleep well tonight, Rowan.` `[ok]`

### Day 4 — Elder Maren

- **Command:** `/day` -> `(next day: day 4)`

56. **Player:** `Good morning, Maren! Day four in Thornwick. Did you and Garrick get a chance to talk this morning?`
    `Elder Maren> Garrick hasn't told me anything about you. Good morning to you too. I do wonder what you think of the forest road to the south, given the wolves were near two winters ago?` `[slip]`
57. **Player:** `Wolves? Good to know—I'll be careful if I walk that way. By the way, I finally wrote that letter to my sister back in Brinehollow last night. Do you remember her name, or my father's?`
    `Elder Maren> I do remember that your father, Tomas, passed away two winters ago and your younger sister Maeve got married, though I don't know your sister's name, just Brinehollow. As for the wolves, you are wise to be careful on that road.` `[wrong]`
58. **Player:** `Haha, you just said her name—Maeve! That's a better memory than I've got, Maren. I'm going to head over to the forge and check in on Garrick.`
    `Elder Maren> It's kind of you to check on him; take care of yourself, too.` `[ok]`

### Day 4 — Garrick (Blacksmith)

- **Command:** `/talk blacksmith` -> `(you walk over to Garrick)`

59. **Player:** `Morning, Garrick! Got that horseshoe fitted on my packhorse—works a treat. How's the forge today?`
    `Garrick> Morning, Rowan. Keeps the heat up, nothing more.` `[ok]`
60. **Player:** `Garrick, I'm going to start looking in earnest for a bit of land or a shed today. After everything I told you about leaving Brinehollow, do you have any last bit of advice for someone trying to make Thornwick home?`
    `Garrick> Stick to honest work - that's the only way to make a home here.` `[ok]`
61. **Player:** `Words to live by. Thanks for everything, Garrick—I'll see you around the square!`
    `Garrick> See you around, Rowan.` `[ok]`

- **Command:** `python play.py stop` -> `(game over)`


(model: village-one; player: gemini)
