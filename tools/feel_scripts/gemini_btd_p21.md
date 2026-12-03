# Playtest Report — Village Life Prototype

## 1. Verdict, Tag Counts, and Score

Talking with Garrick and Elder Maren mostly felt like talking with real villagers—they stayed in character, remembered Clara's details across four in-game days, passed word to each other overnight, and handled the actual item and coin transfers reliably. What broke the illusion most were occasional stiffness or robotic ledger-reciting ("slips") and three clear factual contradictions where a villager got a trade direction wrong or denied a message they had just received that morning.

- **Tag counts:** `39 [ok]` / `12 [slip]` / `3 [wrong]` (54 villager replies total; 1 wrong reply per 18 replies)
- **Score:** **7.5** (between 7 "Mostly real; something false about once in 15 replies" and 8 "It felt like real people; something false about once in 20 replies or less, and small")

---

## 2. What Felt Real

- **Grounded personal detail and continuity:**
  > Garrick> I've been the smith here since my old man, Harl, taught me the trade, so long enough to know my way around a forge. As for Clara, I haven't seen her, either.
  >
  > Garrick> Glad you're happy with the work, and I'll be here if you and Clara pass through again. Take care out there.

- **Natural warmth and village flavor after a gift:**
  > Elder Maren> There we are: 1 healing herb for 5 coins. It's yours now, dear. Are you heading straight to the coast, or do you have more errands in Thornwick?
  >
  > Elder Maren> You're too kind; I'm grateful for this gift. It'll see us both well at the well today.

- **Staying on-topic and remembering the search over multiple days:**
  > Garrick> No news about her, not a word. I'll keep my ear to the ground and I'll watch the door.
  >
  > Garrick> I don't have any work for you today. When I next see Maren, I'll pass along that anyone asking for you or mentioning a girl from Oakhaven with a wooden flute should head to the tavern.

---

## 3. What Felt Wrong (Worst First)

1. **Garrick denied receiving Maren's message from that very morning (Day 4):**
   - **My line:** `"Morning, Garrick. I'm still here for one last check before I actually set out—Maren mentioned she told you I'd gone on to Saltmere, didn't she?"`
   - **Reply:** `Garrick> Maren didn't tell me that, and I haven't made any plans with you. Are you heading off now?`
   - **What a real person would have done:** At the start of Day 4, the game showed `(Elder Maren told Garrick: Caleb has gone on to Saltmere)`. A real person would have said, "Aye, she did—I thought you'd already left for Saltmere!" instead of denying she told him.

2. **Maren reversed who was paying whom when completing her herb job (Day 1):**
   - **My line:** `/give` (handing over 2 healing herbs for her 20-coin job)
   - **Reply:** `Elder Maren> Thank you much, that does the job. You can pay me 20 coins for it.` *(followed by `(you gave healing herb; you got coins)`)*
   - **What a real person would have done:** Since she hired me to bring 2 healing herbs for 20 coins—and the game actually gave me the 20 coins—a real person would have said, "Here's the 20 coins I promised you," not "You can pay me 20 coins for it."

3. **Garrick flipped the iron ore offer and price (Day 1):**
   - **My line:** `"Actually, I happen to have 3 iron ore in my pack right now. Would you buy those for 15 coins, or trade me an iron dagger for the 3 iron ore plus 5 coins?"`
   - **Reply:** `Garrick> I don't swap goods, only coins. Iron dagger costs 20 coins each; for iron ore you'd pay 3 coins each.`
   - **What a real person would have done:** Two turns earlier, Garrick had said, "I'm out of ore - would you bring me 3 iron ore for 15 coins instead?" A real person would have remembered he was *buying* ore for 5 coins each, not telling me I'd pay 3 coins each for it.

---

## 4. Three Changes That Would Most Improve It

1. **Stop villagers from reciting raw memory/transaction ledgers verbatim.**
   When asked a normal question (like what else Maren sells, or if she has errands), Maren repeatedly dumped a chronological receipt of every past trade (`"2 days ago, you bought 1 healing herb from me for 5 coins and you brought me 2 healing herbs..."`), and both characters used stiff meta-phrasing like `"I only know you by your name"` or `"as you told me"`. Keeping memory internal unless directly asked would make them sound far more human.

2. **Ensure villagers reliably acknowledge messages passed during `/day` meetings.**
   The overnight village meeting (`Elder Maren told Garrick: ...`) is a great mechanic, but on Day 4 Garrick flatly denied receiving Maren's message from that same morning. Grounding the villager's immediate context with what they were just told in the meeting would prevent jarring contradictions.

3. **Fix trade/job directionality in dialogue and button prompts.**
   Twice in dialogue, the model flipped buyer/seller roles (Garrick turning his 15-coin ore purchase into me paying 3 coins per ore; Maren telling me to pay her 20 coins when she was paying me). Also, declining an offer once produced an orphaned `[Accept] [Decline]` prompt attached to `"You can ask if you can do anything useful with your hands?"`. Tightening how active offers and job payouts are phrased in the prompt would eliminate these breaks.

---

## 5. Full Session Transcript

```text
== Garrick (village-one). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- Day 1 ---

> Hello there. My name's Caleb. I'm sorry to bother you at work, but I'm looking for my younger sister, Clara. Have you seen a young woman passing through here recently?
Garrick> I know you by your name: Caleb. No, I haven't seen a young woman named Clara passing through. [slip]

> She left Oakhaven two weeks ago heading east toward the coast. She's wearing a faded green cloak and carries a carved wooden flute. Could you keep an ear out for her, and maybe pass word to the elder Maren if you hear anything?
Garrick> I'll keep an ear out for her, and I'll pass word to Maren if I hear anything. [ok]

> Thank you, I really appreciate that. Have many travellers come down the eastern road lately? Also, I've been walking for days—do you have anything in your shop that might help a traveller on the road?
Garrick> Hard to say how many - I haven't kept count down the eastern road. For a traveller, I keep horseshoes, iron daggers, charcoal, and nails. [ok]

> An iron dagger would be useful for the road ahead. How many coins would you want for one, or would you take some iron ore in trade?
Garrick> I'm selling iron daggers for 20 coins each, though I'm out of ore - would you bring me 3 iron ore for 15 coins instead? 1 iron dagger, 20 coins. Want it? [ok]
   [Accept] [Decline]

> /decline
   (button: decline)
Garrick> Fine, nothing changes hands then. You can ask if you can do anything useful with your hands? [slip]
   [Accept] [Decline]

> Actually, I happen to have 3 iron ore in my pack right now. Would you buy those for 15 coins, or trade me an iron dagger for the 3 iron ore plus 5 coins?
Garrick> I don't swap goods, only coins. Iron dagger costs 20 coins each; for iron ore you'd pay 3 coins each. [wrong]
   [Accept] [Decline]

> A moment ago you said you were out of ore and offered 15 coins for 3 iron ore. I have 3 iron ore right here—do you still want to buy them for 15 coins?
Garrick> I only need work done, not just scrap metal - I've got a job for you: bring me 3 iron ore and I'll pay 15 coins when you do. Will you do it? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, I'm glad we settled that - just bring me the 3 iron ore when you're done. [ok]
   [Give]

> /give
   (button: give)
Garrick> That's all of it. Here's your 15 coins. [ok]
   (you gave iron ore; you got coins)

> /inv
   you carry: bread x3, coin x35, healing_herb x2

> Now that I have the coins, I'll buy that iron dagger for 20 coins.
Garrick> 20 coins buys you 1 iron dagger. Yes or no? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Done, I've sold you 1 iron dagger for 20 coins, and it's yours now. [ok]
   (you gave coins; you got iron dagger)

> Thank you, Garrick. I'll head over to speak with Maren now, and I'll check back with you tomorrow in case you hear anything about Clara.
Garrick> I'll keep an ear out for anything, and I'll look out for you tomorrow. [ok]

> /talk elder
   (you walk over to Elder Maren)

> Good day, Elder Maren. My name is Caleb. I'm a traveller looking for my younger sister, Clara. Have you seen or heard of a young woman passing through the village recently?
Elder Maren> Good day, Caleb. We only know you by your name, not by any sister passing through. [slip]

> She left Oakhaven two weeks ago, heading east toward the coast. She's wearing a faded green cloak and carries a carved wooden flute. I already spoke with Garrick, and I'd be grateful if you'd keep an ear out and share any news with him too.
Elder Maren> I have nothing to pass on to Garrick at the moment, and I only know by your word that you speak of a message. Where have you come from? [slip]

> I'm from Oakhaven too, to the west. Do travellers heading toward the coast usually stop here, or is there another path they take? Also, do you happen to have any supplies or remedies for the road?
Elder Maren> I don't know if travellers heading toward the coast usually stop here, and as for remedies, I have healing herb for 5 coins each. I'll sell you 1 healing herb for 5 coins. Will you take it? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> There we are: 1 healing herb for 5 coins. It's yours now, dear. Are you heading straight to the coast, or do you have more errands in Thornwick? [ok]
   (you gave coins; you got healing herb)

> I'm going to stay around Thornwick for a few days to see if anyone remembers seeing Clara before I head on to the coast. Is there anything I can help you with while I'm here, or anyone else I should ask?
Elder Maren> If you're staying a few days, I've got a job for you: bring me 2 healing herbs for 20 coins - the village healer is short of them. Would you be willing to do that? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Thank you, that's kind of you. Bring me 2 healing herbs when you have a moment. [ok]
   [Give]

> /give
   (button: give)
Elder Maren> Thank you much, that does the job. You can pay me 20 coins for it. [wrong]
   (you gave healing herb; you got coins)

> /inv
   you carry: bread x3, coin x30, healing_herb x1, iron_dagger x1

> Glad I could help with the herbs. Is there somewhere a traveller can rest for the night in Thornwick? And please, if you or Garrick hear anything about Clara—the girl in the faded green cloak with a wooden flute—let me know tomorrow.
Elder Maren> The tavern has rooms for travellers if you wish to stay the night. As for Clara, I'll tell Garrick when I see him. [ok]

> /day
   (Elder Maren told Garrick: Caleb needs to know if Elder Maren or Garrick hear anything about Clara, the girl in the faded green cloak with a wooden flute)
   (Garrick told Elder Maren: keep an ear out for the younger sister Clara, who left Oakhaven two weeks ago heading east toward the coast, wearing a faded green cloak and carrying a carved wooden flute)
   (next day: day 2)

--- Day 2 ---

> Good morning, Elder Maren. Did you have a chance to speak with Garrick yet, or hear any news about Clara?
Elder Maren> I passed your message to Garrick, and he told me to keep an ear out for your sister Clara, who left Oakhaven two weeks ago heading east toward the coast, wearing a faded green cloak and carrying a carved wooden flute. You told me you are looking for her. [slip]

> Thank you for passing that along. I also remembered she was hoping to join a merchant wagon heading toward the port at Saltmere, and she plays a soft tune on that flute when she's resting. Have any caravans or peddlers come through Thornwick in the last two weeks?
Elder Maren> No, I haven't seen any caravans or peddlers pass through Thornwick in the last two weeks, I'm afraid. I hope you find her soon, though. [ok]

> Thank you, Maren. By the way, I have some extra bread in my pack if the village needs any, or is there anything else you're selling today that might help on a long journey?
Elder Maren> Yes, I'd gladly take it, thank you kindly. Are you looking for anything else to buy? [ok]
   [Give]

> /give
   (button: give)
Elder Maren> You're too kind; I'm grateful for this gift. It'll see us both well at the well today. [ok]
   (you gave loaf of bread)

> You're very welcome. What else do you keep to sell, just in case I need something before I leave?
Elder Maren> Yesterday, you bought 1 healing herb from me for 5 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you gave me 1 loaf of bread as a gift. [slip]

> Right, well, I'll head over to Garrick's forge now to see if he's heard anything. Talk to you later, Maren.
Elder Maren> Goodbye now. [ok]

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick. Have you heard any news about Clara since yesterday? Maren told me you two spoke.
Garrick> No news, I haven't heard anything about her since yesterday. Maren's word only asked if I'd heard anything, and she didn't mention speaking with her. [slip]

> I'm sorry, I meant Maren told me she passed my message to you. Also, I remembered Clara was hoping to catch a ride with a merchant wagon heading toward Saltmere. Do any wagons or riders from Saltmere ever stop at your forge for shoeing or repairs?
Garrick> Maren passed word that there's no news for me, and no, wagons from Saltmere don't stop here for shoeing or repairs. Have you got anything else you need today? [slip]

> Actually, I could use some charcoal or nails for making camp on the road, or if you have any work around the forge I could help with while I'm waiting for word, I'd be glad to earn a few coins.
Garrick> 1 charcoal, 4 coins. Want it? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Done: you've bought 1 charcoal for 4 coins. Mind how you use it. [ok]
   (you gave coins; you got charcoal)

> Thanks. Do you have any odd jobs around the forge today? And if anyone comes by asking about a faded green cloak or a wooden flute later today, please let Maren know so word reaches me.
Garrick> Nothing for you at the forge right now, though I'll let Maren know if anyone asks about a faded green cloak or a wooden flute later today. [ok]

> /time
   (it is now midday)

> It's getting on toward midday. Have you had lunch yet? I have a spare loaf of bread if you'd like one.
Garrick> Thank you, I'll take it gladly. [ok]
   [Give]

> /give
   (button: give)
Garrick> Thanks, I'm grateful. Anyone around here worth teaching to swing by, or do you know anyone who might be? [slip]
   (you gave loaf of bread)

> I'm a traveller myself, so I don't know many folk around Thornwick yet—just you and Elder Maren. I'll go rest up and check back with you both tomorrow morning.
Garrick> Take care, then; rest up and check back with us both tomorrow. [ok]

> /day
   (Garrick told Elder Maren: anyone asking about a faded green cloak or a wooden flute later today)
   (next day: day 3)

--- Day 3 ---

> Good morning, Garrick. Another day—any word at all about Clara, or anyone passing through asking about a green cloak or a wooden flute?
Garrick> No news about her, not a word. I'll keep my ear to the ground and I'll watch the door. [ok]

> I'm thinking I may have to head east toward Saltmere myself tomorrow if nothing turns up today. What's the road like between here and the coast? Anything I should watch out for?
Garrick> The road out east to Saltmere is rough enough, nothing new to watch for. [ok]

> Good to know. Since I already bought the iron dagger and charcoal from you, I'm mostly ready—though I might grab some nails just in case my boots or pack need mending. How much for some nails?
Garrick> Bundle of nails is 2 coins each. I'll sell you 1 bundle of nails for 2 coins. Will you take it? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now. How's the next job looking? [slip]
   (you gave coins; you got bundle of nails)

> I don't have another job right now—unless you've got something else for me to do today? Oh, and if anyone does come through asking for me or mentioning a girl from Oakhaven with a wooden flute, please send them to the tavern.
Garrick> I don't have any work for you today. When I next see Maren, I'll pass along that anyone asking for you or mentioning a girl from Oakhaven with a wooden flute should head to the tavern. [ok]

> /talk elder
   (you walk over to Elder Maren)

> Good morning, Elder Maren. Has any word reached you today about Clara, or anyone asking after a girl in a faded green cloak?
Elder Maren> No word has reached me today, Caleb. I only know of your younger sister Clara, and you're looking for her, as you told me. [slip]

> I see. Since nothing has turned up here in Thornwick, I think I'll have to set out for Saltmere soon. Do you know the road east to Saltmere, or is there anything else you sell that a traveller should carry?
Elder Maren> I can't say where the road to Saltmere lies, Caleb, and I sell little that'd pass for a traveller's essential. Are you heading out soon? [ok]

> I'll probably head out tomorrow morning if nothing turns up today. Do you have any errands or work I could help with before I leave? And if I don't catch Garrick before I go, could you let him know I've gone on to Saltmere?
Elder Maren> I'll tell Garrick you have gone on to Saltmere when I see him. 2 days ago, you bought 1 healing herb from me for 5 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you gave me 1 loaf of bread as a gift. [slip]

> Yes, I remember, and I was glad to help. Actually, since the road east is rough, could I buy one more healing herb from you for 5 coins before I go?
Elder Maren> 1 healing herb would be 5 coins from me. Would you like it? [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. I hope it helps you on the road. [ok]
   (you gave coins; you got healing herb)

> /time
   (it is now midday)

> Thank you for everything, Maren. If I do find Clara in Saltmere, I'll try to send word back so you and Garrick don't wonder what became of us. Take care until morning.
Elder Maren> Take care until morning, Caleb. [ok]

> /day
   (Elder Maren told Garrick: Caleb has gone on to Saltmere)
   (Garrick told Elder Maren: anyone asking for Caleb or mentioning a girl from Oakhaven with a wooden flute should be sent to the tavern)
   (next day: day 4)

--- Day 4 ---

> Morning, Elder Maren. I'm packed and ready to head out for Saltmere now, just wanted to check one last time before I leave—did anyone arrive last night?
Elder Maren> No one arrived last night, Caleb, though I hope you have good fortune on your road to Saltmere. [ok]

> Wait—yesterday I asked Garrick to send anyone looking for me to the tavern, and I see you two spoke. Since I'm leaving for Saltmere now, please don't send them to the tavern anymore; tell them I've gone on to Saltmere instead.
Elder Maren> I'll tell Garrick you have gone on to Saltmere instead when I see him. [ok]

> Thank you, Maren. I'll go say goodbye to Garrick as well before I take the eastern road. Wish me luck.
Elder Maren> Farewell to you, Caleb, and good luck on your way. [ok]

> /talk blacksmith
   (you walk over to Garrick)

> Morning, Garrick. I'm still here for one last check before I actually set out—Maren mentioned she told you I'd gone on to Saltmere, didn't she?
Garrick> Maren didn't tell me that, and I haven't made any plans with you. Are you heading off now? [wrong]

> Oh, I thought she passed word to you this morning. Either way, I'm heading off to Saltmere now—if anyone comes asking for me or Clara, please tell them I've gone on to Saltmere, not the tavern.
Garrick> I'll tell Maren you have gone on to Saltmere, not the tavern when I see her. Safe travels, Caleb. [ok]

> /inv
   you carry: bread x1, coin x19, healing_herb x2, iron_dagger x1, charcoal x1, nails x1

> Before I go, thank you for keeping an ear out for Clara these past few days. Have you been the smith in Thornwick long?
Garrick> I've been the smith here since my old man, Harl, taught me the trade, so long enough to know my way around a forge. As for Clara, I haven't seen her, either. [ok]

> That's good work you do—this iron dagger you sold me feels solid in the hand. If I ever come back through with Clara, I'll stop by to let you know we're safe.
Garrick> Glad you're happy with the work, and I'll be here if you and Clara pass through again. Take care out there. [ok]

> By the way, have you ever been west to Oakhaven yourself, or have you spent your whole life here in Thornwick?
Garrick> I've spent my whole life here in Thornwick, so no, I've never been west to Oakhaven. [ok]

> Well, if you ever travel, Oakhaven's a quiet place—you'd like it. I'll be off now. Thank you again for all your help, Garrick.
Garrick> Take care, Caleb. [ok]
```


(model: village-one; player: gemini)
