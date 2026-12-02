# Playtest report: village game (player "Jax", fast casual typer, 4 in-game days)

## 1. Verdict
Short lines with Garrick and Maren often felt like real people. The deals, coins and inventory were handled correctly by the game itself. The villagers' own talk was less reliable. Both of them contradicted themselves or said false things about what had happened, and Maren twice turned my offer to bring herbs into an offer to sell me one.

Tags over 56 replies: **ok 36 / slip 15 / wrong 5** (about 1 wrong in 11).
**Score: 5.5**

## 2. What felt real
- Garrick's dry, short style: "no work now", "go find it.", "yo. need somethin' else?"
- Garrick on day 2 recalled the whole trade history when asked: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins."
- Maren: "Garrick runs the forge." and "It is a small village. There is the square close by and the forge east of it." These were short, useful answers.
- The job loop worked: offer, accept, give, coins arrive, with matching messages ("Thanks that settles the 15 coins", "That's all of it. Here's your 20 coins.").
- Garrick's price memory held. He sold charcoal for 4, then offered 2 to buy it back. That is a believable shopkeeper margin.
- Maren on day 3: "I remember you offered to bring more tomorrow."

## 3. What felt wrong, worst first
1. **Garrick lied about my charcoal.**
   - Me: "kk what did u do with the charcoal i didnt sell u"
   - Garrick: "I used it in the forge."
   - I still had it (/inv showed charcoal x1). A real person would say "you still have it, you declined."
   - When I pushed back he did not address it and recited the trade history instead.
   - Later he said "I meant the charcoal is gone. None left." and, in the same breath, offered 2 coins for my charcoal.
2. **Maren flipped my offer.**
   - Me: "ill bring u more herbs tmrw if u want them"
   - Maren: "I'll sell you 1 healing herb for 5 coins. Will you take it??"
   - I said I would bring herbs, not buy them. She did it again the next day, after I asked "do u want herbs or not. u said u remembered me offering": "I'll sell you 1 healing herb for 5 coins."
   - A real person would say "yes please, bring them", or ask what I want for them.
3. **Maren denied remembering a paid job.**
   - Me: "do u remember what i did for u yesterday"
   - Maren: "I do not remember what you did for me yesterday."
   - Then, once I reminded her, she recited it perfectly. A real person would just remember.
   - On day 4 she also said "That matter is already finished for you" and ignored the herb offer she had acknowledged the day before.
4. **Garrick contradicted himself on daggers.**
   - Me: "can i buy a knife or something"
   - Garrick: "i don't make daggers for anyone"
   - Me: "ok weird. what do u sell then"
   - Garrick: "i sell horseshoes iron daggers charcoal and bundles of nails"
   - When I called it out ("u just said u dont make daggers lol") he went straight to a price and never acknowledged it.
5. **Slips.**
   - Haggling was ignored. I said "15?" and got the identical 20-coin offer, repeated word for word.
   - "i said deal" got "That pays more because it is work you need done will you bring me the 3 iron ore for 15 coins". That was a repeat of the offer, not an answer to my "deal".
   - Maren, right after I accepted: "Whether the forest road to the south treated you kindly?" That is a broken sentence.
   - Maren's "starting the day at the well is how I usually begin things" did not explain the "well is the main business" line before it.
   - Garrick's "Right. Work on that anvil." was random.
   - Garrick's "i work here till six" answered "anyone else in town i should meet".
   - Maren said I "showed" her the herbs when I gave them to her.
   - Maren: "If you wish for more herbs, I can bring you some tomorrow." This is an odd promise from someone who just tried to buy back.
   - My first "//help" got "who are you", which is a repeat of his earlier line.

## 4. Three changes that would help most
1. **Ground the villagers' statements about my stuff and our history in the game's records.** Garrick's "I used it in the forge" was false, and Maren's "I do not remember" was false. Decide what happened in code, then let the model only phrase it. Never let it invent an outcome.
2. **Read what the player offers, not just the word "herbs".** An offer to bring things (a delivery) must not become a sale of the same item to the player. If a player says "deal" or names a counter-price, the reply should react to that.
3. **Stop repeating the same offer line word for word and keep the villager consistent within a conversation.** Examples are the dagger contradiction and the broken or random sentences ("Work on that anvil", the forest road line). A retry or consistency check on the villager's own earlier lines would fix much of this.

## Transcript (tags in brackets)
Day 1, Garrick
- me: hey
  - Garrick: hey who are you [ok]
- me: //help
  - Garrick: who are you [slip] (repeated; my command was read as speech)
- me: /help (command list shown)
- me: im jax, just got into town. wanderer, bit broke
  - Garrick: are you here to work or just passing through [ok]
- me: /inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- me: work if it pays. whats the job
  - Garrick: Bring me 3 iron ore for 15 coins will you do it [Accept][Decline] [ok]
- me: i already got 3 ore lol. deal
  - Garrick: That pays more because it is work you need done will you bring me the 3 iron ore for 15 coins [slip]
- me: /accept
  - Garrick: bring the 3 iron ore [Give] [ok]
- me: /give
  - Garrick: Thanks that settles the 15 coins [ok]
- me: nice. got any more work
  - Garrick: no work now [ok]
- me: can i buy a knife or something
  - Garrick: i don't make daggers for anyone [slip]
- me: ok weird. what do u sell then
  - Garrick: i sell horseshoes iron daggers charcoal and bundles of nails [wrong] (contradicts the line before)
- me: u just said u dont make daggers lol. how much for one
  - Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [slip] (no acknowledgement)
- me: 15?
  - Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [slip] (haggle ignored)
- me: /accept
  - Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now. done [ok]
- me: thx. anyone else in town i should meet
  - Garrick: i work here till six [slip]

Day 1, Maren
- me: /talk elder
- me: hi im jax, new here
  - Maren: Hello. You are new to Thornwick then. [ok]
- me: yeah. anything i can do round here for coin
  - Maren: I need two healing herbs brought to me for twenty coins. Will you do it? [ok]
- me: 20 for 2 herbs? ok sure
  - Maren: Thank you. I still await the herbs. [ok]
- me: /accept
  - Maren: Whether the forest road to the south treated you kindly? [slip]
- me: /give
  - Maren: That's all of it. Here's your 20 coins. I am grateful for these. [ok]
- me: np. whats this place like, anything i should know
  - Maren: It is a small village. There is the square close by and the forge east of it. [ok]
- me: cool. who runs the forge
  - Maren: Garrick runs the forge. [ok]
- me: yeah i met him. sold me a dagger. u need anything else
  - Maren: I do not need anything else at this time. [ok]
- me: /day

Day 2, Maren
- me: morning maren, its jax again
  - Maren: Good morning to you too. [ok]
- me: got any work today? i need coin
  - Maren: No work for you today. [ok]
- me: do u remember what i did for u yesterday
  - Maren: I do not remember what you did for me yesterday. [wrong]
- me: u paid me 20 for 2 herbs
  - Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. [ok]
- me: right. so u do remember lol
  - Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. I felt grateful. [slip] (repeat)

Day 2, Garrick
- me: /talk blacksmith
- me: yo garrick, back again
  - Garrick: yo. need somethin' else? [ok]
- me: any work today
  - Garrick: not right now. need iron ore or good charcoal first. [ok]
- me: where do i get ore
  - Garrick: near the village gate. [ok]
- me: do u remember what i bought off u yesterday
  - Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. [ok]
- me: yep thats it. how much for horseshoes
  - Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [ok]
- me: nah too much. what about charcoal
  - Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it?? [ok]
- me: /accept
  - Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. done. [ok]
- me: u said u need charcoal, wanna buy it back lol. 8?
  - Garrick: For your 1 charcoal I'd give you 2 coins. Will you sell it? [ok]
- me: /decline
  - Garrick: right. / go find it. (after "ok fine keep it. ill go find ore") [ok]
- me: /time (midday)
- me: back. any ore work yet
  - Garrick: no ore work yet. [ok]
- me: /day

Day 3, Garrick
- me: morning. got a job for me now?
  - Garrick: No job for you now. [ok]
- me: kk what did u do with the charcoal i didnt sell u
  - Garrick: I used it in the forge. [wrong] (I still had it)
- me: /inv (charcoal x1) then "wait i still have it, u never bought it"
  - Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins; yesterday, you bought 1 charcoal from me for 4 coins. [slip] (right facts, but it did not answer me)
- me: ok whatever. whats ur name again and whats the elders
  - Garrick: Garrick. I don't remember what Elder Maren is doing. [slip]

Day 3, Maren
- me: /talk elder
- me: hey maren. day 3 now, any work?
  - Maren: No work for you this morn. The well is the main business today. [ok]
- me: whats up with the well
  - Maren: I meant that starting the day at the well is how I usually begin things here. [slip]
- me: ok. did garrick tell u i bought a dagger
  - Maren: Garrick hasn't told me anything about you. [ok]
- me: /meet (nothing to pass on); do u know what i have on me? i showed u the herbs
  - Maren: No, I do not know what you have on you. You showed me the herbs two days past. [slip]
- me: ill bring u more herbs tmrw if u want them
  - Maren: I'll sell you 1 healing herb for 5 coins. Will you take it?? [wrong]
- me: /decline; no i said ill BRING u herbs, i dont wanna buy lol
  - Maren: Very well then. / I remember you offered to bring more tomorrow. [ok]
- me: /day

Day 4, Maren
- me: hi maren i got ur herbs (I did not actually have any)
  - Maren: Well now, hello to you too. How is your morning going? [ok]
- me: i said id bring herbs today remember? ur gonna pay me right
  - Maren: 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. That matter is already finished for you. [slip]
- me: do u want herbs or not. u said u remembered me offering
  - Maren: I'll sell you 1 healing herb for 5 coins. Will you take it?? [wrong]
- me: /accept
  - Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. There you are. [ok]
- me: ok now buy it back, 10 coins
  - Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [ok]
- me: lol no. thats a ripoff; /decline
  - Maren: Very well, then. / If you wish for more herbs, I can bring you some tomorrow. [slip]

Day 4, Garrick
- me: /talk blacksmith; garrick. u still need charcoal? i got 1
  - Garrick: For your 1 charcoal I'd give you 2 coins. Will you sell it? [ok]
- me: /decline; what happened with the charcoal u said u used in the forge
  - Garrick: Right. Work on that anvil. / I meant the charcoal is gone. None left. [slip]
- me: ok. anyway bye garrick, see u tmrw
  - Garrick: See you. [ok]

Totals: ok 36 / slip 15 / wrong 5 (56 tagged replies). Score 5.5.


(model: nemotron-lean; player: sonnet)
