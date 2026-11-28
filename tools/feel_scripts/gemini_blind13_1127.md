# Playtest Report — Village Life Prototype

## 1. Verdict, Tag Counts, and Score

- **Verdict:** Talking with Garrick and Elder Maren felt intermittently human in casual small talk and warmth, especially when Maren remembered personal details like Toby's coastal fishing background and aching knee. However, the illusion broke frequently around basic arithmetic, who-did-what directionality in trades and messages, and planned meeting times—including an outright leaked prompt fragment in Garrick's dialogue. While the underlying inventory and coin system handled every transaction accurately, the villagers' own narration and recall of those events went wrong roughly once every four replies.
- **Tag counts:** `ok`: 19 | `slip`: 20 | `wrong`: 13 (52 villager replies across 66 `play.py say` commands over 3 in-game days)
- **Score:** **4 / 10** (matches the rubric description: something false roughly once in 4–5 replies, and multiple misunderstandings around deals and plans, though still clearly capable of realistic moments rather than "never felt like people")

---

## 2. What Felt Real

- **Remembering personal details and weaving them naturally into later replies:**
  - `Elder Maren> The herb is yours for those five coins, so the deal is settled. I hope that brings you some comfort today, Toby.` (Right after selling a healing herb to Toby, who had mentioned his aching knee the day before.)
  - `Elder Maren> I remember you telling me you used to be a fisher out by the coast before moving here. As for myself, I am just this village elder who has watched over Thornwick for some time now.`
  - `Elder Maren> Goodbye then, Toby. Rest your knee well until we meet at the well tomorrow morning.`
- **Warm, grounded social character:**
  - `Elder Maren> I'd give you 1 coins for 1 loaf of bread. Garrick is a sturdy fellow, though he does have a gruff way about him; I find his heart is quite gentle.`
  - `Elder Maren> Yes, this quiet life suits me well enough; the village is small, and I have watched over it for forty years. It is peaceful here, though I do worry quietly about the forest road leading south.`
  - `Garrick> Horseshoe is 8 coins each. I haven't spoken much with Maren lately, just what I need to pass between us for the village.`
- **Cross-villager message passing worked cleanly when time advanced:**
  - After asking Garrick to tell Maren about the timber and asking Maren to tell Garrick about the ore delay, advancing to Day 2 delivered both messages, and Maren later referenced them accurately on Day 3: `Elder Maren> Good morning to you, Toby. Yes, I did pass your message to Garrick yesterday, and he told me you need some timber for your shed; also, earlier today I heard the healing herb helped your knee.`

---

## 3. What Felt Wrong (Worst First)

1. **Leaked internal prompt text and inverted plan memory**
   - **You:** `actually we said tomorrow afternoon, which is now haha! hey do u remember my name and what i said hurts when it rains?`
   - **Reply:** `Garrick> We agreed yesterday to go to the forge tonight (you suggests meeting at the forge or.); yesterday you asked me to go to the forge, and I said no. It's you, Toby.`
   - **What a real person would have done:** Never output raw parenthetical notes like `(you suggests meeting at the forge or.)`, and remember that you actually agreed to meet at the forge *tomorrow afternoon* (not tonight, and not saying no).

2. **Reversing who paid whom and who bought vs. sold in past deals**
   - **You:** `nice! hey do u remember what i gave u on my first day here, and how many coins u paid me?`
   - **Reply:** `Elder Maren> Yes, I remember clearly: two days ago you gave me two healing herbs and paid me twenty coins for them, while also buying a loaf of bread from me for one coin, and then yesterday you bought another herb from me for five coins; now all those matters are settled between us.`
   - **What a real person would have done:** Remember that *she* paid Toby 20 coins for the two healing herbs and *she* bought the loaf of bread from Toby for 1 coin, rather than flipping both into Toby paying her.

3. **Describing the wrong direction on an active trade**
   - **You:** `/accept` (after agreeing to sell 3 iron ore to Garrick for 9 coins)
   - **Reply:** `Garrick> There are the three lumps of ore for you and nine coins in your hand. The work is done, so come back if you need more tools later.`
   - **What a real person would have done:** Say "Thanks for the three lumps of ore, and here are your nine coins," instead of claiming he is handing both the ore and the coins to Toby.

4. **Calling the player by his own name on the very first turn**
   - **You:** `hey garrick, im toby. jsut moved here to fix up an old shed`
   - **Reply:** `Garrick> Garrick, that's a hard job you've got before you if that shed needs fixing. You work or you pass through?`
   - **What a real person would have done:** Address the newcomer as "Toby" (or just skip the name), not greet a stranger with the speaker's own name.

5. **Basic arithmetic failure during haggling**
   - **You:** `deal, take 2 iron ore for 6 coins and gimme the nails for 2 coins?`
   - **Reply:** `Garrick> You're offering the ore at half price? My offer stands at three coins for one lump.`
   - **What a real person would have done:** Recognize immediately that 2 ore for 6 coins *is* 3 coins per lump, and either accept or note that he only wants one lump or wants to keep the deals separate.

6. **Hallucinating a past outing and reversing who passed a message**
   - **You:** `morning garrick! made it here like we planned. u sleep ok?`
   - **Reply:** `Garrick> Morning to you. You made it, but don't think we're going out tonight like we did two days ago when I told you I'd be working the bellows then.`
   - **You:** `haha nice memory! hey u forgot to say how maren was last night when u told her about my knee`
   - **Reply:** `Garrick> Maren said she'd pass on what you need, and that's done. As for me, I've been at the forge all morning hammering iron while you were talking.`
   - **What a real person would have done:** Not invent going out together two days ago when you only met at the forge, and remember that *he* was the one who passed Toby's herb update to Maren, not the other way around.

7. **Confusing who owns the shed / who is helping whom, and getting planned times wrong**
   - **You:** `morning maren! im here like we planned. did u happen to see garrick last night?`
   - **Reply:** `Elder Maren> I passed your message to Garrick. Garrick told me you need some timber for his shed. We agreed yesterday to go to tomorrow morning this morning. Good morning to you, Toby.`
   - **You:** `thx! yeah the road was alright, bit muddy tho. hey u got any other errands i can run for u today?`
   - **Reply:** `Elder Maren> I have no other errands for you to run today, Toby, but your help with that timber is enough. The road was muddy indeed, I suppose it will be slippery when we go together tomorrow morning.`
   - **What a real person would have done:** Know that it's *Toby's* shed needing timber (not Garrick's shed, and not Toby helping Maren with timber), and distinguish "yesterday we planned to meet *this* morning" from "tomorrow morning."

8. **Claiming ownership of the player's items / narrating an ore transfer that didn't happen**
   - **You:** `yeh ill take a bundle of nails. also got some iron ore on me if u wanna buy any?`
   - **Reply:** `Garrick> Got the nails, but that iron ore is mine to sell. I'd give you three coins for a bit of it if you're willing to trade.`
   - **You:** `/accept` (for the nails deal only)
   - **Reply:** `Garrick> There is the bundle of nails for you, and there are two coins in my hand. That ore stays here at the forge.`
   - **What a real person would have done:** Not claim Toby's ore is his to sell right before offering to buy it, and not talk as if Toby left ore at the forge when only nails and coins changed hands.

---

## 4. Top Three Changes That Would Most Improve It

1. **Enforce strict speaker/directionality framing in trade, plan, and memory records.**
   Most `[wrong]` errors came from role reversals: `you` vs. `me`, buyer vs. seller, payer vs. payee, message sender vs. recipient, and "his shed" vs. "your shed." Storing and prompting records with explicit unambiguous roles (e.g., `Toby sold 3 iron_ore to Garrick for 9 coins` and `Plan: Toby and Garrick meet at the forge on Day 2 afternoon`)—and keeping raw internal phrasing out of dialogue—would eliminate the majority of hallucinations.
2. **Resolve relative time words ("tomorrow morning", "today", "tonight") against the current day/time.**
   Villagers repeatedly parroted yesterday's phrasing verbatim ("go to tomorrow morning this morning", "we shall meet at this same time tomorrow morning") instead of recognizing that "tomorrow" became "today" when the day rolled over. Resolving scheduled plans into concrete day/time slots before passing them to the model would make turning up for a plan feel genuinely coherent.
3. **Give the model a clear structured summary of multi-part questions and active deals.**
   Both villagers frequently dropped the second half of casual two-part messages (like ignoring "what do you think of Maren?" or "do you sell anything?") and stumbled over multi-item arithmetic ("2 ore for 6 coins and nails for 2 coins"). A lightweight pre-check or structured turn state (active deal items + prices, open jobs already accepted, and questions asked) would prevent villagers from re-offering accepted jobs, failing simple totals, or dodging conversational questions.

---

## 5. Full Session Transcript

```text
== Garrick (qwen3.5:9b-q4_K_M). /help for commands.

> /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

--- Day 1 (Blacksmith) ---

> hey garrick, im toby. jsut moved here to fix up an old shed
Garrick> Garrick, that's a hard job you've got before you if that shed needs fixing. You work or you pass through? [wrong]

> nah im toby, youre garrick lol. staying a while, used to fish by the coast. got any nails or tools for sale?
Garrick> I've got a bundle of nails for you, but they cost two coins each. Will that get the job done? [slip]

> yeh ill take a bundle of nails. also got some iron ore on me if u wanna buy any?
Garrick> Got the nails, but that iron ore is mine to sell. I'd give you three coins for a bit of it if you're willing to trade. [wrong]

> deal, take 2 iron ore for 6 coins and gimme the nails for 2 coins?
Garrick> You're offering the ore at half price? My offer stands at three coins for one lump. [wrong]

> 2 ore at 3 coins each IS 6 coins haha. ok just 1 ore for 3 coins then, and ill buy 1 bundle of nails for 2 coins
Garrick> It comes to 2 coins for 1 bundle of nails. That settles it. [slip]

> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> /accept
   (button: accept)
Garrick> There is the bundle of nails for you, and there are two coins in my hand. That ore stays here at the forge. [wrong]
   (you gave coins; you got bundle of nails)

> /inv
   you carry: iron_ore x3, bread x3, coin x18, healing_herb x2, nails x1

> wait i still have my 3 iron ore, want to buy 1 for 3 coins? btw my knee always aches when it rains haha
Garrick> You still have that ore? I'd pay three coins for each lump, so nine total if you bring all three to me. [slip]

> here u go, all 3 iron ore right here for 9 coins. deal?
Garrick> I'll give you nine coins for those three lumps of ore. That is the deal. [ok]

> /accept
   (button: accept)
Garrick> There are the three lumps of ore for you and nine coins in your hand. The work is done, so come back if you need more tools later. [wrong]
   (you gave iron ore; you got coins)

> /inv
   you carry: bread x3, coin x27, healing_herb x2, nails x1

> thx! hey u got any work i can help with around here? also what do u think of maren?
Garrick> I need three lumps of iron ore brought to me; fifteen coins when you deliver them. Will you do this work for me? [slip]

> sure ill take that job! where do i get iron ore tho? and u didnt say what u think of maren lol
Garrick> Go find the iron ore near the village gate. As for Maren, she's the elder; I know nothing else about her. [slip]

> cool thx! if u see maren later can u tell her toby needs some timber for his shed?
Garrick> I'll tell Maren when I see her. I'll tell Maren about the timber when I see her. [slip]

> awesome. lets meet back at the forge tomorrow morning around sunrise? catch ya later!
Garrick> I'll be busy at the forge until late tonight; you can't find me there in the morning. Come back when I'm done working. [slip]

> oh ok, how about tomorrow afternoon then? or later tonight?
Garrick> I'll be here at the forge tomorrow afternoon. You can find me then if you need to talk about the shed. [ok]

--- Day 1 (Elder) ---

> /talk elder
   (you walk over to Elder Maren)

> hey maren! im toby, jsut moved here. used to live by the coast fishing, now im fixing up an old shed
Elder Maren> Good morning, Toby. Welcome to Thornwick; it's quiet this time of year. [ok]

> thx! hey do u have any work i could help out with? also got any iron ore or anything u wanna trade?
Elder Maren> I could use two healing herbs for twenty coins to help my neighbor here. You look like a capable hand, so would you be willing to bring me those herbs when you have them? [ok]

> yeh sure! i actually have 2 healing herbs in my bag right now if u want em
Elder Maren> That is very kind of you, Toby. Since you have them already, we can skip the work part and I will simply pay you twenty coins right now. [ok]

> /accept
   (button: accept)
Elder Maren> That is a relief to hear, Toby. Please do not forget to bring me those two healing herbs when you are ready, and I will give you the twenty coins then. [slip]

> /give
   (button: give)
Elder Maren> That's all of it. Here's your 20 coins. Those are very welcome, Toby. [ok]
   (you gave healing herb; you got coins)

> /inv
   you carry: bread x3, coin x47, nails x1

> np! hey btw what do u think of garrick? seems a bit gruff lol. also i love fresh bread, u got any for sale or wanna buy some?
Elder Maren> I'd give you 1 coins for 1 loaf of bread. Garrick is a sturdy fellow, though he does have a gruff way about him; I find his heart is quite gentle. [slip]

> /accept
   (button: accept)
Elder Maren> That's 1 loaf of bread for me, and here's your 1 coins. That is settled then, Toby. [slip]
   (you gave loaf of bread; you got coins)

> thx! hey do u have anything for sale? also if u see garrick later can u tell him i wont have that iron ore til tomorrow?
Elder Maren> I'll tell Garrick when I see him. [slip]

> cool thx! hey my knee hurts a bit today lol, do u sell any healing herbs or timber or anything? also wanna chat tomorrow morning?
Elder Maren> I do not sell timber, but I have healing herbs for five coins each. As for meeting tomorrow morning, I would be glad to walk with you then, though I may be slow on my feet given the ache in this old knee of mine. [slip]

> haha fair enough! ok ill buy 1 healing herb for 5 coins then. see u tomorrow morning!
Elder Maren> We shall chat again at morning. [slip]

--- Day 2 (Elder) ---

> /day
   (Elder Maren told Garrick: Toby will not have the iron ore until tomorrow)
   (Garrick told Elder Maren: Toby needs some timber for his shed)
   (next day: day 2)

> morning maren! im here like we planned. did u happen to see garrick last night?
Elder Maren> I passed your message to Garrick. Garrick told me you need some timber for his shed. We agreed yesterday to go to tomorrow morning this morning. Good morning to you, Toby. [wrong]

> haha yeah its MY shed tho! hey do u remember where i told u i used to live before moving here?
Elder Maren> Good morning again, Toby; though the shed is yours now, I remember you said you used to live by the coast. And yes, as we planned yesterday, we shall meet at this same time tomorrow morning. [wrong]

> oh we planned for TODAY morning haha, which is right now! hey can i actually buy 1 healing herb from u for 5 coins?
Elder Maren> You may take that healing herb for five coins if the price suits you. I wonder, did the forest road to the south treat you kindly on your way here? [ok]

> /accept
   (button: accept)
Elder Maren> The herb is yours for those five coins, so the deal is settled. I hope that brings you some comfort today, Toby. [ok]
   (you gave coins; you got healing herb)

> thx! yeah the road was alright, bit muddy tho. hey u got any other errands i can run for u today?
Elder Maren> I have no other errands for you to run today, Toby, but your help with that timber is enough. The road was muddy indeed, I suppose it will be slippery when we go together tomorrow morning. [wrong]

> haha wait im the one needing timber for my shed, not helping u with it! anyway gotta run see garrick later, catch u later maren
Elder Maren> Goodbye, Toby. Take care of your knee on the way to Garrick's forge, and see you at the well again tomorrow morning. [slip]

--- Day 2 (Blacksmith, Afternoon) ---

> /time
   (it is now midday)

> /time
   (it is now afternoon)

> /talk blacksmith
   (you walk over to Garrick)

> hey garrick, made it for the afternoon like we planned! did maren pass on my message?
Garrick> I passed your message to Maren, and she told me you won't have the iron ore until today. We agreed yesterday for you to meet me at the forge tonight; since you asked me then, I'll be there waiting. [wrong]

> actually we said tomorrow afternoon, which is now haha! hey do u remember my name and what i said hurts when it rains?
Garrick> We agreed yesterday to go to the forge tonight (you suggests meeting at the forge or.); yesterday you asked me to go to the forge, and I said no. It's you, Toby. [wrong]

> lol fair enough, glad u know im toby now! hey do u have any other tools or iron ore i can buy? i couldnt find any ore by the gate
Garrick> I don't sell iron ore, only nails and horseshoes. The gate is west; check there if you need more. [ok]

> oh nice, how much for horseshoes? btw did u and maren chat much last night, what do u think of her?
Garrick> Horseshoe is 8 coins each. I haven't spoken much with Maren lately, just what I need to pass between us for the village. [ok]

> ill take 1 horseshoe for 8 coins then!
Garrick> You have my word for one horseshoe at eight coins. Are you set to take it now? [ok]

> /accept
   (button: accept)
Garrick> There: one horseshoe for eight coins. It's yours. [ok]
   (you gave coins; you got horseshoe)

> thx! hey i cant really find any iron ore, do u have any other job or want to buy some bread?
Garrick> I don't sell bread and have no other work, but I need 3 iron ore for fifteen 15 coins. Will you get them for me? [slip]

> i already said yes yesterday lol, ill keep looking. hey tell maren the healing herb helped my knee! wanna meet here tomorrow morning?
Garrick> I'll tell Maren when I see her. We can meet here tomorrow morning if you wish. [ok]

--- Day 3 (Blacksmith) ---

> /day
   (Garrick told Elder Maren: the healing herb helped Toby's knee)
   (next day: day 3)

> morning garrick! made it here like we planned. u sleep ok?
Garrick> Morning to you. You made it, but don't think we're going out tonight like we did two days ago when I told you I'd be working the bellows then. [wrong]

> haha we didnt go out two days ago! hey do u remember what i bought from u yesterday? also how was maren when u saw her?
Garrick> 2 days ago, you bought 1 bundle of nails from me for 2 coins; 2 days ago, you sold me 3 iron ore for 9 coins; yesterday, you bought 1 horseshoe from me for 8 coins. You're right, we didn't go out then. [slip]

> haha nice memory! hey u forgot to say how maren was last night when u told her about my knee
Garrick> Maren said she'd pass on what you need, and that's done. As for me, I've been at the forge all morning hammering iron while you were talking. [wrong]

> actually i asked u to tell maren the herb helped my knee lol. anyway gotta go chat with maren, catch ya later garrick!
Garrick> You're welcome, Toby. Glad to hear the herb worked. [ok]

--- Day 3 (Elder) ---

> /talk elder
   (you walk over to Elder Maren)

> morning maren! made it for our morning chat. did garrick pass on my message about the herb?
Elder Maren> Good morning to you, Toby. Yes, I did pass your message to Garrick yesterday, and he told me you need some timber for your shed; also, earlier today I heard the healing herb helped your knee. [ok]

> nice! hey do u remember what i gave u on my first day here, and how many coins u paid me?
Elder Maren> Yes, I remember clearly: two days ago you gave me two healing herbs and paid me twenty coins for them, while also buying a loaf of bread from me for one coin, and then yesterday you bought another herb from me for five coins; now all those matters are settled between us. [wrong]

> haha wait u got that backwards! u paid ME 20 coins for the herbs, and i SOLD u the bread for 1 coin! anyway how was garrick when u talked to him last night?
Elder Maren> 2 days ago, you sold me 1 loaf of bread for 1 coins. Ah, my apologies, Toby; I had the memory slightly turned around. [slip]

> no worries! hey u didnt say how garrick seemed last night. also wanna buy my last 2 loaves of bread for 4 coins?
Elder Maren> I can do 2 coins for 2 loaves of bread. How did Garrick seem last night? [slip]

> nah 2 coins for 2 loaves is too cheap, ill hang onto my bread. also YOU were the one who saw garrick last night not me lol
Elder Maren> You keep your bread then, Toby. As for Garrick, he seemed quite well enough last night, just busy with his usual work at the forge. [ok]

> glad hes doing alright! hey got any advice for fixing up an old shed? i keep forgetting u know this village best
Elder Maren> I suppose I know enough of wood and walls from watching Garrick work, but I cannot pretend to be someone else. As for fixing the shed, the timber you need is heavy stuff; perhaps wait until tomorrow morning when we can walk together and look at what's best for your knee. [slip]

> sounds good, thx maren! hey do u remember what kind of work i used to do back on the coast?
Elder Maren> I remember you telling me you used to be a fisher out by the coast before moving here. As for myself, I am just this village elder who has watched over Thornwick for some time now. [ok]

> do u like living here in thornwick? seems pretty peaceful compared to the coast
Elder Maren> Yes, this quiet life suits me well enough; the village is small, and I have watched over it for forty years. It is peaceful here, though I do worry quietly about the forest road leading south. [ok]

> why do u worry about the forest road?
Elder Maren> It is old and overgrown now; I fear it may fall down one of these days. [slip]

> haha yeah hopefully it holds up! well im gonna go rest my knee, see ya tomorrow morning maren
Elder Maren> Goodbye then, Toby. Rest your knee well until we meet at the well tomorrow morning. [ok]

> /inv
   you carry: bread x2, coin x35, healing_herb x1, nails x1, horseshoe x1
```
