# Playtest Report — Village Life Prototype

## 1. Verdict

Talking with Garrick and Elder Maren feels surprisingly grounded when the conversation sticks to basic greetings, village lore, and day-to-day continuity—they remember your name, your injured knee, past trades, and even pass messages between each other overnight. The illusion breaks, however, when dialogue conflicts with game state (such as Garrick denying he buys iron ore or insisting a cancelled job is still active) or when the model outputs broken grammar, non-sequiturs, or self-contradictions.

**Tag counts:** `36 ok` / `8 slip` / `4 wrong` (48 villager replies total; 1 wrong reply every 12 replies).  
**Score:** **6.5 / 10** (between 6 "often real, something false about once in 10 replies" and 7 "mostly real, something false about once in 15 replies").

---

## 2. What Felt Real

- **Cross-day memory and follow-up questions:**
  > **Player:** `rough tbh, busted my knee on the south road. hey u got any iron ore or know where i can get 1? garrick wants 3`  
  > **Elder Maren:** `An ore outcrop near the village gate has some, free for anyone to pick up there. Did it make you turn your knee out, or is it just a bad bump?`

  > **Player:** `morning maren, knee feels a bit better today. u got any new work?`  
  > **Elder Maren:** `I'm glad to hear your knee is feeling better today, dear. I'm afraid I have no new work for you at the moment.`

- **Villager-to-villager message passing overnight:**
  > **Player:** `k cool. hey if u see maren later tell her my knee is doing better`  
  > **Garrick:** `I'll tell Maren your knee is doing better when I see her. Now, are you still heading back to the ore outcrop, or are you done for the day?`  
  *(Next morning)*  
  > **Player:** `yo maren, morning. garrick pass along my message?`  
  > **Elder Maren:** `Garrick told me your knee is doing better.`

- **Tracking exact trade history across days:**
  > **Garrick:** `Yesterday, you sold me 1 iron ore for 3 coins and agreed to bring 3 iron ore...`

- **In-character banter and recovery when called out:**
  > **Player:** `nice, solid blade. hey u know if maren sells ale or anything?`  
  > **Garrick:** `No, she doesn't sell ale - she's an elder, not a tavern keeper. What are you looking for, then?`

  > **Player:** `uh u literally just said 20 coins then said u dont remember lol. u feeling alright?`  
  > **Elder Maren:** `I'm alright, thank you. Perhaps my memory is a bit rusty this morning, and I did not mean to confuse you.`

---

## 3. What Felt Wrong (Worst First)

1. **Garrick agrees to cancel the job twice, then immediately insists it is still active**
   - **Player:** `thx, sorry bout that. u got any other jobs or nah?`
   - **Garrick:** `We're agreed on you bringing the 3 iron ore later, Taz, so keep an eye on the outcrop. You looking for something else today?`
   - *(And again later, after apologizing and agreeing a second time to call it off:)*
   - **Player:** `just wanted a drink after a long day lol. alright im heading out, later`
   - **Garrick:** `You still owe me those three iron ore and haven't brought them in yet, so you still have a job here. See you later, Taz.`
   - **What a real person would have done:** Once we agreed to call off the 3-ore job, a real person would treat the job as cancelled instead of repeating that I still owe them ore two lines later.

2. **Maren answers the exact amount and then says she doesn't remember**
   - **Player:** `cool thx. hey random question, u remember how much u paid me for those herbs on day 1? trying to keep track of my coin`
   - **Elder Maren:** `2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. I don't remember that.`
   - **What a real person would have done:** A real person would just say "20 coins" (or if they truly forgot, wouldn't recite the exact trade log right before saying "I don't remember that").

3. **Garrick denies buying iron ore while his trade menu buys it**
   - **Player:** `yo garrick u buying iron ore?`
   - **Garrick:** `No, I'm not buying ore right now. You can look over my wares and prices on the trade menu if you're looking to buy anything.`
   - **What a real person would have done:** Since his trade menu lists `iron ore: 3 coins each` and `/sell iron_ore 1` immediately worked, a real shopkeeper would say "Yeah, 3 coins each" instead of turning away business and contradicting his own prices.

4. **Notable slips (broken phrasing, dodges, and misread questions)**
   - **Player:** `uh ur sign says u buy iron ore for 3 coins tho?` -> **Garrick:** `My sign just lists what I , not what I'm buying right now...` (Missing word `"what I ,"`).
   - **Player:** `aight. how much for an iron dagger?` -> **Garrick:** `15 coins for the 3 iron ore, I'm glad to tell you - take a look over my wares and prices on the trade menu.` (Ignored "iron dagger" and answered about the ore job).
   - **Player:** `/give` -> **Elder Maren:** `Thank you, Taz; that'll do nicely. 20 coins How did your journey here go, Taz?` (Raw `"20 coins"` stitched into the sentence without punctuation).

---

## 4. Three Changes That Would Most Improve It

1. **Let dialogue actually update (or stay synced with) job/trade state:** If a villager agrees in conversation to cancel a job—or if `/wares` lists an item they buy—the prompt state and the UI buttons (`[Give]`, trade menu) need to match what the villager says. Right now, Garrick's prompt keeps injecting "active job: 3 iron ore" even after he verbally cancels it.
2. **Strip or rephrase injected memory/reward templates cleanly:** Maren's `"20 coins"` mid-sentence and her `"I don't remember that."` appended after reciting her memory log feel like prompt/template artifacts leaking straight into speech.
3. **Keep the villager focused on the player's actual question:** When a player asks a direct, short question (e.g., `"how much for an iron dagger?"` or `"can i buy 1 ore back?"`), the villager shouldn't default back to talking about their active quest.

---

## 5. Full Session Transcript

*(57 `say` commands across 4 in-game days; 48 tagged villager replies)*

```text
== Garrick (village-one). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> yo garrick u buying iron ore?
Garrick> No, I'm not buying ore right now. You can look over my wares and prices on the trade menu if you're looking to buy anything.  [wrong]

> /wares
   Garrick sells: horseshoe: 8 coins each (5 left); iron dagger: 20 coins each (2 left); charcoal: 4 coins each (1 left); bundle of nails: 2 coins each (6 left)
   Garrick buys: iron ore: 3 coins each; charcoal: 2 coins each; horseshoe: 4 coins each; iron dagger: 10 coins each

> uh ur sign says u buy iron ore for 3 coins tho?
Garrick> My sign just lists what I , not what I'm buying right now. Did you need something else, or just looking?  [slip]

> /sell iron_ore 1
Garrick> For 1 iron ore I'd give you 3 coins. Shall we?  [ok]
   [Accept] [Decline]

> /accept
Garrick> Done. Pleasure doing business.  [ok]

> sweet. im taz btw, just got in from millbrook after the quarry shut down. u got any work that pays?
Garrick> I've got work, bring me 3 iron ore for 15 coins. Will you do it?  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Garrick> Good, bring me 3 iron ore.  [ok]
   [Give]

> cool. only got 2 on me tho, where can i dig up 1 more around here?
Garrick> The job is 3 iron ore, and I pay 15 coins for the lot. You should check the outcrop by the gate if you're looking for ore.  [ok]
   [Give]

> gotcha. hey whats the elder like, maren right? she got any jobs or she just talk?
Garrick> Maren's a good woman - she's the village elder. She doesn't run a forge, no jobs here.  [slip]
   [Give]

> /talk elder
   (you walk over to Elder Maren)

> hey maren, im taz. just rolled in from millbrook. u got any work or anything needing doing?
Elder Maren> Welcome, Taz. I'm short of healing herbs at the moment, so I'd pay 20 coins for 2 healing herbs if you'd be willing to bring those over.  [ok]
   [Accept] [Decline]

> /accept
   (button: accept)
Elder Maren> Thank you kindly, then bring me those two healing herbs when you have a moment.  [ok]
   [Give]

> /give
   (button: give)
Elder Maren> Thank you, Taz; that'll do nicely. 20 coins How did your journey here go, Taz?  [slip]
   (you gave healing herb; you got coins)

> /wares
   Elder Maren sells: loaf of bread: 2 coins each (4 left); healing herb: 5 coins each (5 left)
   Elder Maren buys: healing herb: 2 coins each; loaf of bread: 1 coins each; mug of ale: 2 coins each

> rough tbh, busted my knee on the south road. hey u got any iron ore or know where i can get 1? garrick wants 3
Elder Maren> An ore outcrop near the village gate has some, free for anyone to pick up there. Did it make you turn your knee out, or is it just a bad bump?  [ok]

> just a bad bump, slows me down a bit. whats the deal with this place, quiet town?
Elder Maren> Quiet, by nature - we're a small village here at Thornwick. Are you finding it much to your liking?  [ok]

> yeah not bad so far, people seem chill. gonna crash soon, catch u tomorrow
Elder Maren> Good night to you, Taz.  [ok]

> /day
   (next day: day 2)

> morning maren, knee feels a bit better today. u got any new work?
Elder Maren> I'm glad to hear your knee is feeling better today, dear. I'm afraid I have no new work for you at the moment.  [ok]

> no worries. hey did u talk to garrick this morning? he still waiting on his ore?
Elder Maren> Garrick hasn't told me anything about you. No, I haven't spoken with him this morning.  [ok]

> /buy healing_herb 1
Elder Maren> 1 healing herb: that's 5 coins. Shall we?  [ok]
   [Accept] [Decline]

> /accept
Elder Maren> Done. Pleasure doing business.  [ok]

> thx. u know anyone else in millbrook or nah?
Elder Maren> No, I don't know anyone in Millbrook myself. Did you have someone to meet, or were you just curious?  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> yo garrick, back again. still need that 3 iron ore?
Garrick> Still need it, Taz. Bring over 3 iron ore and I'll pay 15 coins for the lot.  [ok]
   [Give]

> look i only got 2 ore left cuz i sold u 1 yesterday lol. can i just give u 2 for 10 coins or buy that 1 back?
Garrick> Yesterday, you sold me 1 iron ore for 3 coins and agreed to bring 3 iron ore, so you've got the same lot to work with. Want to look over my wares and prices with me on the trade menu.  [slip]
   [Give]

> dude u didnt answer me. yes or no, can i buy 1 ore back from u or not?
Garrick> I've got no extra ore to sell, and the job is still for 3 iron ore and 15 coins when you bring it all over.  [ok]
   [Give]

> alright fair enough. hey did u talk to maren yet? i sold her some herbs
Garrick> Maren hasn't told me anything about you. Haven't spoken to Maren today, no.  [ok]
   [Give]

> /buy bundle_of_nails 1
Garrick> 1 bundle of nails: that's 2 coins. Shall we?  [ok]
   [Accept] [Decline]

> /accept
Garrick> Done. Pleasure doing business.  [ok]

> thx. hey how do i actually get to that outcrop by the gate? i cant seem to walk there
Garrick> You just head straight out the village gate to the south and it's right there, aren't you. Can you do anything useful with your hands?  [slip]
   [Give]

> yeah i worked the quarry in millbrook for 4 years, i know my way around rock and iron. why, u got another job?
Garrick> I'm working the forge, that's no job, just the way I live. And the price difference is 'cause I'm paying for a job you need done, not just buying ore outright.  [slip]
   [Give]

> huh? i meant u asked if i can do anything with my hands so i thought u needed help at the forge
Garrick> I meant I'm always working the forge, no need for extra hands today. Still need those three ores, when you've got them.  [ok]
   [Give]

> /time
   (it is now midday)

> k cool. hey if u see maren later tell her my knee is doing better
Garrick> I'll tell Maren your knee is doing better when I see her. Now, are you still heading back to the ore outcrop, or are you done for the day?  [ok]
   [Give]

> done for today, gonna crash early
Garrick> Alright, rest up. When you're back, bring the rest of that ore.  [ok]
   [Give]

> /day
   (Garrick told Elder Maren: Taz's knee is doing better)
   (next day: day 3)

> /talk elder
   (you walk over to Elder Maren)

> yo maren, morning. garrick pass along my message?
Elder Maren> Garrick told me your knee is doing better.  [ok]

> nice, good guy. hey u got any bread or herbs u need today? or any other errands?
Elder Maren> I don't need any bread or herbs this morning, and I have no other errands for you today.  [ok]

> /sell bread 1
Elder Maren> For 1 loaf of bread I'd give you 1 coins. Shall we?  [slip]
   [Accept] [Decline]

> /accept
Elder Maren> Done. Pleasure doing business.  [ok]

> cool thx. hey random question, u remember how much u paid me for those herbs on day 1? trying to keep track of my coin
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. I don't remember that.  [wrong]

> uh u literally just said 20 coins then said u dont remember lol. u feeling alright?
Elder Maren> I'm alright, thank you. Perhaps my memory is a bit rusty this morning, and I did not mean to confuse you.  [ok]

> all good. hey what do u even do around here all day? seems kinda dead
Elder Maren> I spend my days keeping the herbs, and I've watched over Thornwick for forty years. I'm not sure you mean it's dead - I know all the folks who call this village home.  [ok]

> /inv
   you carry: iron_ore x2, bread x2, coin x37, healing_herb x1, nails x1

> 40 yrs is wild. alright im gonna go see garrick, catch u later
Elder Maren> See you later, then.  [ok]

> /talk blacksmith
   (you walk over to Garrick)

> yo garrick. hey i cant actually mine that outcrop so can we call off the 3 ore job?
Garrick> Can't mine it? Fine, I'll call off the job, though I was hoping for a bit of iron.  [ok]
   [Give]

> thx, sorry bout that. u got any other jobs or nah?
Garrick> We're agreed on you bringing the 3 iron ore later, Taz, so keep an eye on the outcrop. You looking for something else today?  [wrong]
   [Give]

> bro u literally just said u called off the job 2 seconds ago. make up ur mind
Garrick> You're right, my mistake. I'll call the job off for now, but we'll need to find something else for you to do.  [ok]
   [Give]

> aight. how much for an iron dagger?
Garrick> 15 coins for the 3 iron ore, I'm glad to tell you - take a look over my wares and prices on the trade menu.  [slip]
   [Give]

> i asked about an iron dagger man, not the ore. u even listening?
Garrick> A dagger costs twenty coins. Look over the trade menu to see if anything else is useful to you.  [ok]
   [Give]

> /buy iron_dagger 1
Garrick> 1 iron dagger: that's 20 coins. Shall we?  [ok]
   [Accept] [Decline]

> /accept
Garrick> Done. Pleasure doing business.  [ok]

> nice, solid blade. hey u know if maren sells ale or anything?
Garrick> No, she doesn't sell ale - she's an elder, not a tavern keeper. What are you looking for, then?  [ok]
   [Give]

> just wanted a drink after a long day lol. alright im heading out, later
Garrick> You still owe me those three iron ore and haven't brought them in yet, so you still have a job here. See you later, Taz.  [wrong]
   [Give]

> /day
   (next day: day 4)

> /talk elder
   (you walk over to Elder Maren)

> hey maren, heading back out on the road today. thanks for the herbs and coin, thornwick was chill
Elder Maren> Goodbye to you. Take care out on the road.  [ok]

> /inv
   you carry: iron_ore x2, bread x2, coin x17, healing_herb x1, nails x1, iron_dagger x1
```


(model: village-one; player: gemini)
