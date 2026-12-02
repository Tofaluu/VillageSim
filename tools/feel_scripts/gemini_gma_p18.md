# Playtest Report: Village Prototype

## 1. Verdict, Tag Counts, and Score

Talking with the villagers feels real in flashes—they remember your name, hometown, and past trades across days, and occasionally land a genuinely human emotional beat—but the illusion breaks frequently due to stiff memory dumps, prompt-echoing, dodged questions, and occasional hallucinations about who offered or said what. When deals and item transfers work, they feel grounded; when they misfire (such as accepting a 15-coin job for 3 ore and having the game execute a 1-ore-for-3-coins sale instead), it immediately feels like a buggy parser rather than a person.

- **Tag counts (62 villager replies total):**
  - `[ok]`: 36
  - `[slip]`: 19
  - `[wrong]`: 7
- **Wrong rate:** 7 / 62 (~1 in 8.9 replies)
- **Score:** **5.5 / 10** (sits between 5 "once in 7 replies" and 6 "once in 10 replies", reflecting ~1 in 9 false replies alongside frequent slips and one misfired deal execution).

---

## 2. What Felt Real

- **Cross-day memory of specific trades and personal details:**
  - Garrick (Day 3): `"2 days ago, you sold me 1 iron ore for 3 coins and you agreed to bring me 3 iron ore; yesterday, you brought me 2 iron ore for my job (1 iron ore still to come). That deal stands, and you still have ore to bring me."`
  - Elder Maren (Day 3): `"Aye, you bought one healing herb from me for five coins yesterday, and we settled it then; I owe you nothing more."`
  - Elder Maren (Day 1): `"Thank you; bring me the 2 healing herbs when you can. How was your journey from Millbrook?"`
- **Natural emotional reactions and in-character tone:**
  - Elder Maren (Day 3, after I snapped at her): `"I felt a little hurt by that, Kev; we haven't made it right. Go and talk to Garrick, I suppose."`
  - Elder Maren (Day 3, after I apologized): `"Of course, dear. We're good; do you need to talk more?"`
  - Garrick (Day 4, terse farewell): `"Right. Go on, then."`
- **Quick recovery when called out on a slip:**
  - Elder Maren (Day 2): `"My mistake; I meant the road runs from the gate, but I cannot confirm if it's paved or if it's a proper road. Anything else I can help you with?"`
- **Overnight message passing between villagers:**
  - Day 3 -> Day 4: `(Elder Maren told Garrick: Kev will not bring that last ore)`

---

## 3. What Felt Wrong (Worst First)

1. **Accepted a 15-coin job, got paid 3 coins for 1 ore (Day 1, Garrick)**
   - **Player:** `/accept` (in response to Garrick's `"The job needs 3 iron ore and I'll pay 15 coins for the lot. Will you do it?"`)
   - **Reply:** `Garrick> Good. 1 iron ore for me, 3 coins for you.` `(you gave iron ore; you got coins)`
   - **What a real person would have done:** Either taken all 3 iron ore and paid the 15 coins they just offered, or said "Looks like you want the job—hand over all 3 and I'll pay the 15."

2. **Hallucinating an offer/gift and contradicting herself in the same sentence (Day 3, Elder Maren)**
   - **Player:** `chill lol i wasnt asking for money back, just checking ur memory. hey u got any work today or any gossip?`
   - **Reply:** `Elder Maren> No work for you today, I'm afraid. And while you say you're giving me something, I see nothing in your hands.`
   - **Player:** `i literally didnt say im giving u anything?? why do u keep hearing stuff i didnt say`
   - **Reply:** `Elder Maren> I meant I saw nothing in your hands when you said you were giving me something; you did not say that. I don't know why you think I'm hearing things you haven't said; I only speak of what I see or what you tell me plain.`
   - **What a real person would have done:** Never claimed I was giving her something in the first place, or owned up to mishearing instead of saying `"when you said you were giving me something; you did not say that."`

3. **Flipping who is buying and who is selling (Day 3, Elder Maren)**
   - **Player:** `cool. hey u wanna buy 2 bread for 2 coins like u offered before?`
   - **Reply:** `Elder Maren> I can let you have 2 loaves of bread for 4 coins (2 each), dear. Shall we?`
   - **What a real person would have done:** Recognized I was trying to *sell* her my bread and either accepted 2 for 2 coins or said "I don't need bread right now."

4. **Misremembering who had the lantern and rope (Day 4, Elder Maren)**
   - **Player:** `morning maren, heading out to millbrook today. thanks for the herb and the coin`
   - **Reply:** `Elder Maren> Good morning, Kev; travel safely to Millbrook. Have you been able to sell that lantern or rope?`
   - **What a real person would have done:** Remembered that I asked *her* if she sold lanterns or rope on Day 2, not that I owned them.

5. **Direct self-contradiction about the road (Day 2, Elder Maren)**
   - **Player:** `wait how do i even go to the outcrop? theres no button for it, is there a road or something?`
   - **Reply:** `Elder Maren> Follow the road up from the village gate; I can't say if there's a road there.`
   - **What a real person would have done:** Either said "Follow the path up from the gate" or "I'm not sure if there's a proper road up there," not both in one breath.

6. **Assuming I already visited a place I hadn't gone to (Day 1, Elder Maren)**
   - **Player:** `/decline`
   - **Reply:** `Elder Maren> Very well; no harm done. Was the ore outcrop easier to reach than the road from Millbrook?`
   - **What a real person would have done:** Known I'd only just arrived in town and hadn't been to the outcrop yet.

---

## 4. Top Three Changes That Would Most Improve It

1. **Bind `[Accept]`/`[Decline]` and `[Give]` UI buttons strictly to the exact terms just spoken:** When a villager offers "15 coins for 3 iron ore" and the player clicks `[Accept]`, the backend should never execute a different trade (like 1 ore for 3 coins), and `[Give]` / `[Accept]` buttons shouldn't linger on screen after a conversation moves on or when the player is just asking a price.
2. **Fix speaker-role attribution in memory and trade parsing:** Both villagers repeatedly confused "player wants to buy X" with "player is selling X" (the lantern/rope mix-up, the bread buy/sell flip) and treated casual questions ("wanna buy any?") as free `[Give]` handoffs. Separating *who owns/offers what* in the prompt/state would eliminate most of the jarring `[wrong]` and `[slip]` moments.
3. **Stop verbatim memory-dumping and parroting:** Instead of reciting `"you sold me 1 iron ore... and you agreed to... with making quick coin for work"` or echoing `"I'll tell Garrick you need to tell Garrick anything for me"`, summarize facts in plain speech and let villagers answer open-ended questions (like what Garrick is forging) instead of looping back to job-terms boilerplate.

---

## Full Session Transcript

### Day 1 — Garrick (Blacksmith)
- **Player:** `yo garrick, im kev. just rode in from millbrook. got any work or need iron ore?`
  - `Garrick> Selling?` `[Accept] [Decline]` **[slip]**
- **Player:** `yeah got 3 iron ore. how much u paying per piece?`
  - `Garrick> The job needs 3 iron ore and I'll pay 15 coins for the lot. Will you do it?` `[Accept] [Decline]` **[ok]**
- **Player:** `/accept` `(button: accept)`
  - `Garrick> Good. 1 iron ore for me, 3 coins for you.` `(you gave iron ore; you got coins)` `[Accept] [Decline]` **[wrong]**
- **Player:** `/inv` -> `you carry: iron_ore x2, bread x3, coin x23, healing_herb x2`
- **Player:** `wait what?? u just said 15 coins for all 3, why'd u only take 1 and give 3`
  - `Garrick> The job pays more because it's work I need done. One bought outright is my usual price.` `[Accept] [Decline]` **[slip]**
- **Player:** `bro i literally clicked accept on the 15 coin job lol. whatever, u still want these last 2 ore or got actual work for me?`
  - `Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?` `[Accept] [Decline]` **[ok]**
- **Player:** `i only got 2 left now cuz u just took 1. where do i even get more ore around here`
  - `Garrick> At the outcrop by the gate, there's an ore outcrop; free to pick up.` `[Accept] [Decline]` **[slip]**
- **Player:** `cool, ill grab some later. btw got any healing herbs u need or nah? im tryna make some quick coin`
  - `Garrick> The job asks for 3 iron ore and pays 15 coins for the lot; will you do it? No, I don't buy herbs, though I won't buy them.` `[Accept] [Decline]` **[slip]**
- **Player:** `/accept` `(button: accept)`
  - `Garrick> Good, then.` `[Give]` **[ok]**

### Day 1 — Elder Maren
- **Player:** `/talk elder` -> `(you walk over to Elder Maren)`
- **Player:** `hey maren, im kev. just got here from millbrook. garrick said u might have work or buy herbs?`
  - `Elder Maren> I have a job for you: bring me 2 healing herbs for 20 coins. Will you do it?` `[Accept] [Decline]` **[ok]**
- **Player:** `/accept` `(button: accept)`
  - `Elder Maren> Thank you; bring me the 2 healing herbs when you can. How was your journey from Millbrook?` `[Give]` **[ok]**
- **Player:** `/give` `(button: give)`
  - `Elder Maren> That's all of it. Here's your 20 coins.` `(you gave healing herb; you got coins)` **[ok]**
- **Player:** `/inv` -> `you carry: iron_ore x2, bread x3, coin x43`
- **Player:** `journey was rough ngl, muddy roads. thx for the 20. u selling anything or know where i can get 1 more iron ore for garrick?`
  - `Elder Maren> You said the journey was rough, muddy roads. There's an ore outcrop by the village gate, free for anyone to pick up.` **[slip]**
- **Player:** `gotcha. hey u got any other jobs or anything u sell? also i got 3 bread if u need food`
  - `Elder Maren> No other work for you, I'm afraid. Thank you for the bread, dear; that will do nicely.` `[Give]` **[slip]**
- **Player:** `wait im not giving it for free lol, how much u pay for bread?`
  - `Elder Maren> A loaf of bread is two coins. What about the ore?` `[Give]` **[ok]**
- **Player:** `nah the ore is for garricks job. ill sell u 2 bread for 4 coins tho if u want`
  - `Elder Maren> I'd give you 2 coins (1 each) for your 2 loaves of bread, if you'll part with them. Do you agree?` `[Accept] [Decline]` **[ok]**
- **Player:** `u literally just said a loaf is 2 coins lmao. 4 coins for 2 or no deal`
  - `Elder Maren> I only sell a loaf for 2 coins, dear.` `[Accept] [Decline]` **[ok]**
- **Player:** `/decline` `(button: decline)`
  - `Elder Maren> Very well; no harm done. Was the ore outcrop easier to reach than the road from Millbrook?` **[wrong]**
- **Player:** `havent gone there yet lol, gonna head over tomorrow. catch u later`
  - `Elder Maren> Goodbye, Kev. Head over safely tomorrow.` **[ok]**

### Day 2 — Elder Maren
- **Player:** `/day` -> `(next day: day 2)`
- **Player:** `morning maren, im back. btw did u talk to garrick last night?`
  - `Elder Maren> Garrick hasn't told me anything about you. Morning, Kev; I haven't spoken to Garrick about you last night.` **[slip]**
- **Player:** `k cool. u got any new work today or anything happening in town?`
  - `Elder Maren> I've no work for you today, I'm afraid. Nothing much happening in town, just the usual morning bustle.` **[ok]**
- **Player:** `alright im headed to garrick. need me to tell him anything for u?`
  - `Elder Maren> I'll tell Garrick you need to tell Garrick anything for me when I see him. Now go; I hope your day goes well.` **[slip]**

### Day 2 — Garrick
- **Player:** `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player:** `yo garrick, morning. remember me?`
  - `Garrick> Morning, Kev. You told me you're from Millbrook and that you "accepted the 15 coin job" because making quick coin is your work.` `[Give]` **[slip]**
- **Player:** `yeah still working on that ore job. heres 2 of em for now, ill grab the last 1 in a bit`
  - `Garrick> Good. Shaking on it, then?` `[Give]` **[ok]**
- **Player:** `/give` `(button: give)`
  - `Garrick> Thanks, Kev, for the ore. 2 iron ore brought you; just 1 iron ore to go.` `(you gave iron ore)` **[slip]**
- **Player:** `/inv` -> `you carry: bread x3, coin x43`
- **Player:** `sweet. hey u sell anything useful or got a spare pickaxe? also can i actually go to the outcrop or is that just talk`
  - `Garrick> I don't have a spare pickaxe to give you. The ore outcrop is free for anyone to pick ore from.` **[ok]**
- **Player:** `k but do u sell anything at all? weapons, tools, food?`
  - `Garrick> I don't make or sell tools for anyone; I only work iron and charcoal. I don't make or sell weapons for anyone, either.` **[ok]**
- **Player:** `/time` -> `(it is now midday)`
- **Player:** `damn midday already. hey what do u even need all that iron ore for anyway?`
  - `Garrick> I need it to finish the ore job we talked about. You still have one more piece to bring; then I pay you the 15 coins.` **[slip]**
- **Player:** `lol yeah i know its for the job, i meant what r u actually making with it. hinges? horseshoes?`
  - `Garrick> The job pays 15 coins for 3 iron ore, nothing more. Now bring me the last piece.` **[slip]**
- **Player:** `ok jeez chill out, u dont gotta be so secret about it. im gonna go talk to maren`
  - `Garrick> Alright. Go talk to her, Kev; I'm just waiting on that last piece of ore.` **[ok]**

### Day 2 — Elder Maren
- **Player:** `/talk elder` -> `(you walk over to Elder Maren)`
- **Player:** `hey maren, garricks being weird and wont even tell me what hes forging lol. u got any idea or any bread u wanna buy?`
  - `Elder Maren> Pass something on? To whom, dear?` **[slip]**
- **Player:** `uh what? i didnt say anything about passing something on. u feeling okay?`
  - `Elder Maren> I meant I was asking if you had something to pass on. I'm fine, thank you for asking.` **[ok]**
- **Player:** `aight good. anyway u got any iron ore for sale? i only need 1 for garrick`
  - `Elder Maren> I don't sell the iron ore, but there's an outcrop near the village gate if you wish to pick some up.` **[ok]**
- **Player:** `wait how do i even go to the outcrop? theres no button for it, is there a road or something?`
  - `Elder Maren> Follow the road up from the village gate; I can't say if there's a road there.` **[wrong]**
- **Player:** `u just told me to follow the road and then said u cant say if theres a road lol`
  - `Elder Maren> My mistake; I meant the road runs from the gate, but I cannot confirm if it's paved or if it's a proper road. Anything else I can help you with?` **[ok]**
- **Player:** `yeah what do u actually sell then?`
  - `Elder Maren> What do you need?` **[slip]**
- **Player:** `idk maybe a lantern or rope or healing herbs? got any of that?`
  - `Elder Maren> I don't have any lanterns or rope to sell, but I do have healing herbs.` **[ok]**
- **Player:** `sick, how much for 1 healing herb?`
  - `Elder Maren> Healing herb is 5 coins each.` `[Accept] [Decline]` **[ok]**
- **Player:** `/accept` `(button: accept)`
  - `Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now.` `(you gave coins; you got healing herb)` **[ok]**
- **Player:** `/inv` -> `you carry: bread x3, coin x38, healing_herb x1`
- **Player:** `nice, thx. hey im gonna crash for the night, catch u tomorrow maren`
  - `Elder Maren> Sleep well, Kev.` **[ok]**

### Day 3 — Elder Maren
- **Player:** `/day` -> `(Elder Maren told Garrick: Kev needs to tell Garrick anything for Elder Maren)` `(next day: day 3)`
- **Player:** `morning maren. u remember what i bought off u yesterday?`
  - `Elder Maren> Aye, you bought one healing herb from me for five coins yesterday, and we settled it then; I owe you nothing more.` **[ok]**
- **Player:** `chill lol i wasnt asking for money back, just checking ur memory. hey u got any work today or any gossip?`
  - `Elder Maren> No work for you today, I'm afraid. And while you say you're giving me something, I see nothing in your hands.` **[wrong]**
- **Player:** `i literally didnt say im giving u anything?? why do u keep hearing stuff i didnt say`
  - `Elder Maren> I meant I saw nothing in your hands when you said you were giving me something; you did not say that. I don't know why you think I'm hearing things you haven't said; I only speak of what I see or what you tell me plain.` **[wrong]**
- **Player:** `ok ur losing it maren, im going to talk to garrick`
  - `Elder Maren> I felt a little hurt by that, Kev; we haven't made it right. Go and talk to Garrick, I suppose.` **[ok]**

### Day 3 — Garrick
- **Player:** `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player:** `yo garrick. maren said she told u something about me?`
  - `Garrick> Maren told me you need to tell her something; I can't say what she said. You're from Millbrook and said you accepted the 15 coin job, with making quick coin for work.` **[slip]**
- **Player:** `bro forget the 3rd ore, cant get to the outcrop anyway. can u just pay me for the 2 ore i already gave u?`
  - `Garrick> 2 days ago, you sold me 1 iron ore for 3 coins and you agreed to bring me 3 iron ore; yesterday, you brought me 2 iron ore for my job (1 iron ore still to come). That deal stands, and you still have ore to bring me.` **[ok]**
- **Player:** `yeah i know the math, im saying i literally cant get the last 1. so am i just out 2 ore for free or will u give me 6 coins for em?`
  - `Garrick> Two days ago you sold me 1 iron ore for 3 coins, and you agreed to bring me 3 iron ore; yesterday, you brought me 2 iron ore for my job, so the deal stands and nothing changes hands now. I'd pay 3 coins each if you brought me ore later.` **[slip]**
- **Player:** `fine whatever. u hungry? i got 3 bread and 1 healing herb, wanna buy any?`
  - `Garrick> No, I don't know whether I'm hungry. Yes, thank you for the bread and herb.` `[Give]` **[slip]**
- **Player:** `dude im not giving it away, u gotta pay. 2 coins per bread?`
  - `Garrick> Bread's not something I'll buy. I've got my own way of getting food.` `[Give]` **[ok]**
- **Player:** `alright fair enough. hey btw maren seemed kinda upset earlier, u got any message u want me to tell her or any other job?`
  - `Garrick> I don't know how Maren is; I can't tell you. You still have my job to do - the last iron ore is needed.` `[Give]` **[ok]**
- **Player:** `k later garrick`
  - `Garrick> Goodbye. And bring me that last ore when you can.` `[Give]` **[ok]**

### Day 3 (Midday) — Elder Maren
- **Player:** `/time` -> `(it is now midday)`
- **Player:** `/talk elder` -> `(you walk over to Elder Maren)`
- **Player:** `hey maren, sorry for snapping at u earlier. we good?`
  - `Elder Maren> Of course, dear. We're good; do you need to talk more?` **[ok]**
- **Player:** `cool. hey u wanna buy 2 bread for 2 coins like u offered before?`
  - `Elder Maren> I can let you have 2 loaves of bread for 4 coins (2 each), dear. Shall we?` `[Accept] [Decline]` **[wrong]**
- **Player:** `nah im trying to SELL u my bread, not buy more lol. u offered 1 coin each on day 1`
  - `Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins.` **[slip]**
- **Player:** `ok cool story, so u buying my bread for 1 coin each or nah?`
  - `Elder Maren> Aye, I'd give you 1 coin for your 1 loaf of bread, if you'll part with it.` `[Accept] [Decline]` **[ok]**
- **Player:** `/accept` `(button: accept)`
  - `Elder Maren> There, you've sold me 1 loaf of bread, and here's your 1 coin.` `(you gave loaf of bread; you got coins)` **[ok]**
- **Player:** `/inv` -> `you carry: bread x2, coin x39, healing_herb x1`
- **Player:** `nice thx. hey whats the deal with this village anyway, why is it just u and garrick out here?`
  - `Elder Maren> A village can be quiet; we've had folk move on over the years. Have you been in Thornwick long enough to tell?` **[ok]**
- **Player:** `nah only been here 3 days, heading back to millbrook soon. btw tell garrick im not bringing that last ore if u see him lol`
  - `Elder Maren> I'll tell Garrick you will not bring that last ore when I see him. Are you heading back to Millbrook tomorrow, as you said?` **[ok]**
- **Player:** `yeah probably, gonna crash one more night tho. see ya in the morning`
  - `Elder Maren> Goodbye, dear. Sleep well.` **[ok]**

### Day 4 — Elder Maren & Garrick
- **Player:** `/day` -> `(Elder Maren told Garrick: Kev will not bring that last ore)` `(next day: day 4)`
- **Player:** `morning maren, heading out to millbrook today. thanks for the herb and the coin`
  - `Elder Maren> Good morning, Kev; travel safely to Millbrook. Have you been able to sell that lantern or rope?` **[wrong]**
- **Player:** `lol i never had a lantern or rope, i asked if U sold em. alright bye maren`
  - `Elder Maren> Bye, Kev. Take care of yourself.` **[ok]**
- **Player:** `/talk blacksmith` -> `(you walk over to Garrick)`
- **Player:** `yo garrick, maren tell u im not bringing that last ore?`
  - `Garrick> Maren did that? I'd sooner hear it from you.` **[slip]**
- **Player:** `yeah well im telling u now lol. heading back to millbrook today. catch u next time`
  - `Garrick> Right. Go on, then.` **[ok]**


(model: village-teach; player: gemini)
