# Playtest report: village game (player "Jax", fast casual typer)

## 1. Verdict

Mostly like talking to people, for a while: short lines, in-character answers, and they remember me across days. What breaks the illusion is money and goods. Garrick said "here's your coins" and "here you go" before anything moved. He also forgot most of my purchases and flatly denied the rest. Score: **5.5 / 10**.

Tags (54 villager replies): **ok 39 / slip 10 / wrong 5**. Wrong replies come to about 1 in 11, and the deals and items went wrong more than once.

## 2. What felt real

- Garrick's opening: "Morning. Who might you be, then?" and "Can you do anything useful with your hands?" are the right gruff tone for a blacksmith.
- The prices and stock stayed consistent. Garrick said "I've only 6 bundles of nails left", sold me 1, and two days later said "Got five bundles of nails right here."
- Garrick's "I don't sell bread, and I don't buy herbs. I've got horseshoes, iron daggers, charcoal, and bundles of nails." answered my question and gave me what he does have.
- Maren recalled my details across days: "All I know is what you told me yourself: your name is Jax, you come from the coast, you are looking for work, and here you are again."
- Garrick on day 2: "You fetched 3 iron ore for me." This was right.
- Both villagers turned down more work without making things up: "No ore jobs today. I've got my hands full with the forge right now." and "My basket is full enough for now, though I thank you for asking."
- Maren on haggling: "My price stands, Jax, as it is the same for anyone." That is how a person would say it.
- The message passing worked: Maren said "I'll tell Garrick you said hi", and the game printed "(Elder Maren told Garrick: Jax said hi)".
- Whenever a button was pressed, the inventory changed correctly. The ore-for-coins trade, the herbs-for-20-coins trade, the nails, the charcoal and the dagger all matched `/inv`.

## 3. What felt wrong, worst first

1. **Garrick forgot my purchases, then called me a liar.**
   - Me: "what have i bought from u so far"
   - Garrick: "Just that iron dagger for 20 coins."
   - Me: "no i got nails and charcoal too"
   - Garrick: "Not from me, you didn't. Just the dagger."
   - I had bought 1 and then 3 nails and 1 charcoal from him, and my bag showed it. A real person would say "right, nails and a lump of charcoal too, my mistake". At the least they wouldn't contradict what I was holding. (2 wrong)

2. **"Here you go" with nothing handed over.**
   - Me: "ok deal"
   - Garrick: "Here you go. Good iron, those."
   - `/inv` still showed nails x1 and the coins untouched. When I said so, he answered "Easy, I haven't handed them over yet."
   - Earlier, Garrick said "Three bundles it is. Two coins each." and no Accept button appeared. The deal then stalled. He said "Just hand the coins over", but `/give` got "Easy there, I haven't asked you for anything."
   - I had to ask again ("can u sell me 3 nails for 6 coins pls") to get the buttons. A real smith would simply take the coins. (1 wrong, 3 slips)

3. **He claimed payment before the trade.**
   - Me: "oh i already have 3 ore on me lol. here"
   - Garrick: "Good work, Jax. Here's 15 coins for 3 iron ore."
   - Nothing had moved yet. The real exchange came only after `/give`. (wrong)

4. **He misheard my words as a quantity.**
   - Me: "hmm 20 steep. nails how much"
   - Garrick: "I've only 6 bundles of nails left, not 20; that's 12 coins (2 each) for them - will you take that?"
   - "20 steep" was about the dagger price. I never asked for 20 nails, and I only asked a price. A person would say "2 coins a bundle". (wrong)

5. **Smaller slips:**
   - Maren: "Will you? Will you? Will you do it?" (stutter loop.)
   - Maren: "Good morning, Jax." Her whole answer to "hey maren. got any herbs jobs again?". It dodged the question, and I had to ask again.
   - Garrick: "Morning. Maren told me you said hi earlier today, that's all." It was the day before.
   - Garrick: "Aye, I'll sell you 1 iron dagger for 20 coins. Will you take it? You taking it?" (doubled question.)
   - Garrick: "I've only got the last of it left, not enough for that. I've only 1 charcoal left, not 2..." (repeats himself; stiff.)
   - Maren: "You might try asking at the tavern to the north". I never saw a tavern, and she is the only other villager.
   - Garrick: "Suit yourself. You here to work, or just passing through?" It was an odd non-sequitur after my mistyped command. That is my typo, and I only tagged it as a slip.

## 4. Three changes that would most improve it

1. **Make the speech follow the game state.** A villager should only say "here you go" or "here's your coins" after the Give or Accept actually happens. If one says it first, the button must follow. The nails stall happened because he agreed and made a promise in words with no offer behind it.
2. **Feed the real trade history into every reply.** Garrick lost track of the nails and charcoal even though the game had recorded them. List recent trades (what, how many, what price, which day) in the prompt, and don't let the villager say "just the dagger" when the record shows more.
3. **Parse the player's casual lines better, and cut the stutter.** Fast, typo-prone lines like "20 steep" and "gimme 2" were taken as quantities or answered with stiff correction text. Fix the prompt so a price question gets a price answer. Strip repeated or doubled question tails ("Will you? Will you?", "Will you take it? You taking it?").

---

## Transcript (tags in brackets)

Day 1, Garrick
- me: yo
- Garrick: Morning. Who might you be, then? **[ok]**
- me: //help  (my command typo, heard as speech)
- Garrick: Suit yourself. You here to work, or just passing through? **[slip]**
- me: /help  (game menu: /talk, /bye, /day, /meet, /time, /give, /accept, /decline, /inv, /mem, /prompt, /quit)
- me: im jax, just got here from the coast. broke lol
- Garrick: Jax, is it? Can you do anything useful with your hands? **[ok]**
- me: i can haul stuff, fix things a bit. got any work
- Garrick: My forge is running low. Bring me 3 iron ore for 15 coins - will you do it? [Accept][Decline] **[ok]**
- me: where do i even find iron ore
- Garrick: There's an ore outcrop near the village gate, south of the well. It's free for anyone to pick up. [Accept][Decline] **[ok]**
- me: /accept
- Garrick: Good. Thanks, Jax - just get 3 iron ore back to my forge. [Give] **[ok]**
- me: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
- me: oh i already have 3 ore on me lol. here
- Garrick: Good work, Jax. Here's 15 coins for 3 iron ore. [Give] **[wrong]** (nothing had moved; `/inv` unchanged)
- me: /inv  -> unchanged
- me: /give
- Garrick: Much obliged, Jax. Here's your 15 coins - this'll keep the forge hot. (you gave iron ore; you got coins) **[ok]**
- me: /inv -> bread x3, coin x35, healing_herb x2
- me: nice thx. whats the deal with this village
- Garrick: Thornwick's a small, quiet place. Elder Maren looks after things, and the rest of us just keep our heads down and work. **[ok]**
- me: anything else u need? i can do another run
- Garrick: Nothing else for now. I've got enough ore to keep the forge going, so no more work today. **[ok]**
- me: got any bread or stuff for sale? or u buy herbs
- Garrick: I don't sell bread, and I don't buy herbs. I've got horseshoes, iron daggers, charcoal, and bundles of nails if you need any of that. **[ok]**
- me: how much for a dagger
- Garrick: An iron dagger is 20 coins each. [Accept][Decline] **[ok]**
- me: hmm 20 steep. nails how much
- Garrick: I've only 6 bundles of nails left, not 20; that's 12 coins (2 each) for them - will you take that? [Accept][Decline] **[wrong]**
- me: no i meant the dagger was 20 coins, thats steep. i just asked nail price, 1 bundle?
- Garrick: Ah, right. I'll sell you 1 bundle of nails for 2 coins. Will you take it?? [Accept][Decline] **[ok]**
- me: /accept
- Garrick: Done. I've sold you 1 bundle of nails for 2 coins, and it's yours now. (you gave coins; you got bundle of nails) **[ok]**
- me: /talk elder  (walk to Maren)
- me: hi im jax, new here. garrick said ur the elder
- Maren: Good morning, Jax, and welcome to Thornwick. Garrick speaks true - where have you come from? **[ok]**
- me: the coast. just wandering. any work round here
- Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you? Will you? Will you do it? [Accept][Decline] **[slip]**
- me: /accept
- Maren: Thank you kindly, Jax. Just bring me 2 healing herbs when you have them. [Give] **[ok]**
- me: got em right here
- Maren: Well, that was quick work. Hand them over when you are ready, and I will count out your twenty coins. [Give] **[ok]**
- me: /give
- Maren: Thank you kindly, Jax, these will do nicely. Here is your 20 coins, well earned. (you gave healing herb; you got coins) **[ok]**
- me: /inv -> bread x3, coin x53, nails x1
- me: thx. whats up with the village, anything going on
- Maren: Not much stirs in Thornwick most days, though I do keep a quiet eye on the forest road to the south. If you are looking for more to do, Garrick is usually at the forge to the east. **[ok]**
- me: is there a place to sleep tonight? i got coin now
- Maren: I don't have a place for you to sleep, Jax, nor can I arrange one for you. You might try asking at the tavern to the north, though I can't speak for what they have. **[slip]** (no tavern was ever shown)
- me: /day -> day 2

Day 2, Maren then Garrick
- me: morning maren, its me again
- Maren: Good morning to you, Jax. You are up early today - how are you faring? **[ok]**
- me: good. any more jobs? paid ok yesterday
- Maren: I am glad to hear it, and glad the coin was to your liking. I have no other jobs for you today, I am afraid. **[ok]**
- me: k. did garrick say anything about me? he knows me too
- Maren: All I know is what you told me yourself: your name is Jax, you come from the coast, you are looking for work, and here you are again. **[ok]**
- me: /talk blacksmith
- me: hey garrick, back again
- Garrick: Morning, Jax. You looking for work, or just passing by? **[ok]**
- me: work. got another ore job?
- Garrick: No ore jobs today. I've got my hands full with the forge right now. **[ok]**
- me: ok. what do u have in stock rn
- Garrick: I've got horseshoes, iron daggers, charcoal, and bundles of nails. **[ok]**
- me: how much is charcoal
- Garrick: Charcoal is 4 coins each. I'm nearly out, so take it or leave it. [Accept][Decline] **[ok]**
- me: gimme 2
- Garrick: I've only got the last of it left, not enough for that. I've only 1 charcoal left, not 2; that's 4 coins for it - you want it? [Accept][Decline] **[slip]**
- me: /accept
- Garrick: Good, I've sold you 1 charcoal for 4 coins, and it's yours now. Now let me get back to this iron. (you gave coins; you got charcoal) **[ok]**
- me: do u remember what i did for u yesterday
- Garrick: Aye, you did a job for me yesterday. **[ok]**
- me: yeah what was it tho
- Garrick: You fetched 3 iron ore for me. **[ok]**
- me: /day -> day 3

Day 3, Garrick then Maren
- me: yo garrick, got any work today
- Garrick: Morning, Jax. Got nothing for you today, just hammering out some nails myself. **[ok]**
- me: damn. ok how many nails u got now
- Garrick: Got five bundles of nails right here. **[ok]**
- me: ill take 3
- Garrick: Three bundles it is. Two coins each. (no buttons appeared) **[slip]**
- me: ok deal
- Garrick: Here you go. Good iron, those. **[wrong]** (nothing handed over; `/inv` showed coin x49, nails x1, charcoal x1)
- me: /inv
- me: wait i only see 1 nails in my bag, u said here you go
- Garrick: Easy, I haven't handed them over yet. Three bundles, right here. **[slip]**
- me: ok so how do i pay. 6 coins right
- Garrick: Just hand the coins over. Bundles of nails are two coins each. **[slip]**
- me: /give
- Garrick: Easy there, I haven't asked you for anything. Keep hold of that. **[ok]**
- me: can u sell me 3 nails for 6 coins pls
- Garrick: I'll sell you 3 bundles of nails for 6 coins (2 each). Will you take them? [Accept][Decline] **[ok]**
- me: /accept
- Garrick: Done. I've sold you 3 bundles of nails for 6 coins (2 each), and it's yours now. (you gave coins; you got bundle of nails) **[ok]**
- me: /inv -> bread x3, coin x43, nails x4, charcoal x1
- me: /talk elder
- me: hey maren. got any herbs jobs again?
- Maren: Good morning, Jax. **[slip]**
- me: jobs? anything
- Maren: I have no work for you today, Jax. My basket is full enough for now, though I thank you for asking. **[ok]**
- me: do u wanna buy bread? i got 3
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? - does that suit you? [Accept][Decline] **[ok]**
- me: 1 each lol cheap. 2 each?
- Maren: My price stands, Jax, as it is the same for anyone. For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? - does that suit you? [Accept][Decline] **[ok]**
- me: fine ill keep em. tell garrick i said hi
- Maren: I'll tell Garrick you said hi when I see him. As you wish, then. **[ok]**
- me: /day -> (Elder Maren told Garrick: Jax said hi), day 4

Day 4, Maren then Garrick
- me: morning maren. any jobs today?
- Maren: Good morning, Jax. My shelves are full enough for now, so I've no work to offer you today. **[ok]**
- me: /talk blacksmith
- me: sup garrick. did maren tell u anything
- Garrick: Morning. Maren told me you said hi earlier today, that's all. **[slip]** (it was the day before)
- me: lol ok. work today?
- Garrick: No work for you today. Got plenty of my own iron to hammer here. **[ok]**
- me: k. i wanna buy that dagger after all. 20 right
- Garrick: Aye, I'll sell you 1 iron dagger for 20 coins. Will you take it? You taking it? [Accept][Decline] **[slip]**
- me: /accept
- Garrick: Done. I've sold you 1 iron dagger for 20 coins, and it's yours now. (you gave coins; you got iron dagger) **[ok]**
- me: /inv -> bread x3, coin x23, nails x4, charcoal x1, iron_dagger x1
- me: what have i bought from u so far
- Garrick: Just that iron dagger for 20 coins. **[wrong]**
- me: no i got nails and charcoal too
- Garrick: Not from me, you didn't. Just the dagger. **[wrong]**
- me: /stop -> (game over)

Final count: 54 villager replies, **ok 39 / slip 10 / wrong 5**. Score **5.5 / 10**.


(model: gemini-4-hydrogen; player: sonnet)
