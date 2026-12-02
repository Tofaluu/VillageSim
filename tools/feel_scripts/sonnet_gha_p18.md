# Playtest report: Thornwick (Garrick and Maren)

I played "Jun", a fast, casual typer from a coastal fishing town. I played 5 in-game days with both villagers.

## 1. Verdict
It felt like talking to two small-town people with their own manner. Garrick is curt and busy. Maren is warm and a bit wry. They kept track of money, items, prices, who did what on which day, and the messages I asked them to carry. I found nothing false in 56 villager replies. The weak spots were stiff wording in a few trade offers, and the villagers saying no a lot.

Tags: **ok 53 / slip 3 / wrong 0** (56 replies).
Score: **9 / 10**.

## 2. What felt real
- Garrick, day 2: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Aye, I remember well enough, and we settled up fair." This was correct, and so was the later "You bought one off me two days ago for 20 coins."
- Messages were carried between the two villagers. The game showed "(Garrick told Elder Maren: Jun thanks Elder Maren for the herb job)". Next day Maren said "Aye, he did. Garrick told me you thank me for the herb job." Garrick also said "Maren hasn't told me anything about you", and that was true.
- Haggling was handled in character: "The price stands, same for anyone. I'll sell you 1 iron dagger for 20 coins." Maren also held her bread price.
- Maren asked "Did the forest road to the south treat you kindly on your way here?" She also picked up my "mostly": "'mostly' always makes an old woman wonder."
- Maren: "Your memory's getting as short as mine, is it?" She answered my "what did i do on day 1" correctly: "You brought me two healing herbs."
- Garrick was short with me, which fit a busy smith: "I've got iron to hammer, so off you go."
- Garrick sent me to the right place for things he didn't handle: "Try the tavern north of the well if you're looking for a bed." He also said what he doesn't trade: "I don't sell bread or healing herbs, and I don't buy them either."
- The inventory and coins matched every deal. I started with 20 coins, +15 from the ore, +20 from the herbs = 55, then 35 after the dagger. After the bread (+3) and the 2 herbs (-10) I had 28.

## 3. What felt wrong (worst first)
Nothing was false. These are the slips, worst first.
1. Me: "do u want some bread? i got 3" / Maren: "For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?, if that suits you?"
   The sentence is garbled, with a stray "?," and a double question. A real person would say it once and cleanly.
2. Me: "1 each is low. 2 each?" / Maren: "I am afraid my price stands, as it is my usual price and the same for anyone. For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? - does that suit you?"
   It repeated the canned offer line, with the same stiff double question, which sounds like a template. A person would just say "no, 1 each, take it or leave it".
3. Me: "would u buy those herbs back lol" (I held 2) / Maren: "You're a funny sort of merchant, Jun. For your 1 healing herb I'd give you 2 coins. Will you sell it?"
   She quoted one herb when I had two. This is not false, but a person would say "2 coins each" or ask how many.

Smaller notes:
- Most "any work?" answers were flat "no work today" (about 10 times across both villagers). That is believable, but it left me with little to do on days 3 to 5. Neither villager offered gossip, a hint, or a "come back tomorrow, I'll need X".
- Garrick says "I don't know what the others need" on day 1. That is fine, but the world felt thin.

## 4. Three changes that would most improve it
1. Clean up the trade lines. The offer text is templated and sometimes merges two phrasings ("Will you sell them?, if that suits you?"). Use one deterministic offer string, or strip the model's added tail. Quote the right quantity ("2 herbs") when the player holds more than one.
2. Give the villagers something to say when they have no work. They could mention what they're doing, name a coming need ("I'll want ore again in a couple of days"), or ask the player something. Right now an impatient player on day 4 or 5 has nothing to do.
3. Let the gossip carry on its own. The message relay worked well when I asked for it. Letting the villagers mention each other or my past deals unprompted (for example Maren: "Garrick says you bought a dagger") would make the village feel connected.

## Transcript (with tags)
```
[start: blacksmith]
Jun: yo garrick, im jun. just got into town
Garrick: Jun. I've got iron to heat, so make it quick - you here to work or just passing through?  [ok]
Jun: work if it pays. what u got
Garrick: My forge is out of ore. Bring me 3 iron ore and I'll pay you 15 coins - will you do it? [Accept][Decline]  [ok]
Jun: /inv -> iron_ore x3, bread x3, coin x20, healing_herb x2
Jun: /accept
Garrick: Good. Thanks. [Give]  [ok]
Jun: lol i already have 3 ore on me
Garrick: Then hand it over. If it's good ore, you'll get your 15 coins. [Give]  [ok]
Jun: /give
Garrick: That's all of it. Here's your 15 coins, thanks. (you gave iron ore; you got coins)  [ok]
Jun: /inv -> bread x3, coin x35, healing_herb x2
Jun: nice. any1 else need stuff? where do i sleep
Garrick: I've got no more work for you, and I don't know what the others need. Try the tavern north of the well if you're looking for a bed.  [ok]
Jun: got any healing herbs or bread to sell? or want to buy mine
Garrick: I don't sell bread or healing herbs, and I don't buy them either. If you need herbs, there are wild ones near the elder's cottage and the village gate.  [ok]
Jun: ok cool. ill go see the elder
Garrick: Her cottage is west of the well. I've got iron to hammer, so off you go.  [ok]
Jun: /talk elder
Jun: hi im jun, new here. garrick said to come say hi
Maren: Good morning, Jun. It is good of Garrick to send you over; where have you come from?  [ok]
Jun: from the coast, fishing town. wanted a change
Maren: A quiet place like Thornwick is certainly a change from the coast, though we have little enough water for fishing. I hope you find what you are looking for here.  [ok]
Jun: any work going? i need coin
Maren: I do have a small task, if you don't mind a bit of walking. I need you to bring me 2 healing herbs, and I will pay 20 coins - will you do it? [Accept][Decline]  [ok]
Jun: /accept
Maren: Thank you kindly, Jun; just gather two healing herbs for me when you can. Did the forest road to the south treat you kindly on your way here? [Give]  [ok]
Jun: /give
Maren: Thank you kindly, Jun, these will do nicely. Here is your 20 coins for the trouble. (you gave healing herb; you got coins)  [ok]
Jun: road was fine. mostly. got 55 coins now lol
Maren: I am glad to hear it was mostly fine, though "mostly" always makes an old woman wonder. Fifty-five coins is a tidy sum to start with here.  [ok]
Jun: /inv -> bread x3, coin x55
Jun: do u want some bread? i got 3
Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them?, if that suits you? [Accept][Decline]  [slip]
Jun: 1 each is low. 2 each?
Maren: I am afraid my price stands, as it is my usual price and the same for anyone. For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? - does that suit you?  [slip]
Jun: nah keep it
Maren: Very well, Jun. You had best keep them for yourself, then; a body needs to eat.  [ok]
Jun: /decline
Maren: As you wish, Jun. Let me know if you need anything else today.  [ok]
Jun: whats the deal with this village? anything going on
Maren: Not a great deal happens here, Jun, which is how most of us like it. Aside from a small setback in my own work this morning, it is just another quiet day in Thornwick.  [ok]
Jun: ok. gonna sleep, see u tmrw
Maren: Rest well, Jun. I will see you tomorrow.  [ok]
Jun: /day -> day 2
Jun: morning maren
Maren: Good morning, Jun. Did you rest well?  [ok]
Jun: yeah. any work today?
Maren: I'm glad to hear it. No, I'm afraid I have no work for you today, Jun.  [ok]
Jun: /talk blacksmith
Jun: hey garrick its jun again
Garrick: Jun. Good to see you, though the forge is giving me trouble this morning.  [ok]
Jun: what trouble? need a hand
Garrick: The fire's not drawing right this morning. I don't have any work for you right now, though.  [ok]
Jun: do u remember what i brought u yesterday
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Aye, I remember well enough, and we settled up fair.  [ok]
Jun: can i buy a sword or smth
Garrick: I don't make swords, and I don't sell them. I've got iron daggers for 20 coins if you need a blade.  [ok]
Jun: dagger for 15?
Garrick: The price stands, same for anyone. I'll sell you 1 iron dagger for 20 coins. Will you take it? [Accept][Decline]  [ok]
Jun: fine
Garrick: Good, it's a solid blade. Shake on it, then? [Accept][Decline]  [ok]
Jun: /accept
Garrick: Done, I've sold you 1 iron dagger for 20 coins, and it's yours now. Treat it well, and it'll serve you. (you gave coins; you got iron dagger)  [ok]
Jun: /inv -> bread x3, coin x35, iron_dagger x1
Jun: can u tell maren i said thx for the herb job
Garrick: Aye, I'll pass that on to Maren when I next see her. Now, I've got to get back to this forge.  [ok]
Jun: /day -> (Garrick told Elder Maren: Jun thanks Elder Maren for the herb job) day 3
Jun: /talk elder
Jun: hey maren
Maren: There you are, Jun. How are you faring this morning?  [ok]
Jun: good. did garrick say anything to u?
Maren: Aye, he did. Garrick told me you thank me for the herb job.  [ok]
Jun: np. any job today?
Maren: Nothing needs doing for me today, I'm afraid. You'll have to find your own trouble to get into.  [ok]
Jun: what did i do for u on day 1 again? forgot
Maren: You brought me two healing herbs. Your memory's getting as short as mine, is it?  [ok]
Jun: lol. i got a dagger from garrick for 20
Maren: A fair price for Garrick's work, I'd say. Just mind you don't go poking holes in anything that doesn't need it.  [ok]
Jun: u need bread yet? 3 for 3 coin lol
Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [Accept][Decline]  [ok]
Jun: /accept
Maren: That's settled then: you've sold me 3 loaves of bread, and here's your 3 coins (1 each). My thanks to you, Jun.  [ok]
Jun: /inv -> coin x38, iron_dagger x1
Jun: where can i find wild herbs? u said gate or smth
Maren: You can pick wild herbs near my cottage to the west, or near the village gate to the south, free for anyone. I also sell healing herbs myself, if you'd rather not go looking.  [ok]
Jun: how much for ur herbs
Maren: I sell healing herb for 5 coins each, if you'd rather not go hunting for them yourself. [Accept][Decline]  [ok]
Jun: gimme 2
Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [Accept][Decline]  [ok]
Jun: /accept
Maren: That's settled then: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. Mind you put them to good use, Jun.  [ok]
Jun: /inv -> coin x28, healing_herb x2, iron_dagger x1
Jun: would u buy those herbs back lol
Maren: You're a funny sort of merchant, Jun. For your 1 healing herb I'd give you 2 coins. Will you sell it? [Accept][Decline]  [slip]
Jun: no lol thats a loss. ill keep em
Maren: A sensible choice, Jun. You keep your herbs, and I'll keep my coins.  [ok]
Jun: /decline
Maren: Fair enough, Jun. They're yours to keep.  [ok]
Jun: /day -> day 4
Jun: morning. any work?
Maren: Good morning to you, Jun. I'm afraid I've no work for you today, though I appreciate you asking.  [ok]
Jun: /talk blacksmith
Jun: yo. got any jobs today
Garrick: Morning, Jun. No jobs for you today - just keeping the forge hot and catching up on my own work.  [ok]
Jun: did maren say anything bout me
Garrick: I passed your message to Maren. Maren hasn't told me anything about you.  [ok]
Jun: do u buy daggers back? sell mine
Garrick: For your 1 iron dagger I'd give you 10 coins. Will you sell it? [Accept][Decline]  [ok]
Jun: lol no. what about my 2 herbs
Garrick: Fair enough, keep your dagger. I don't buy herbs - I've no use for them at the forge.  [ok]
Jun: tell maren i bought herbs off her and ill need work soon
Garrick: Aye, I'll pass that on to Maren next time I see her.  [ok]
Jun: how much is ur dagger again, i forgot what i paid
Garrick: An iron dagger costs 20 coins. You bought one off me two days ago for 20 coins.  [ok]
Jun: how long u been smithing here
Garrick: Long enough to know my trade, though I don't keep count of the years. Best let me get back to this iron.  [ok]
Jun: /day -> (Garrick told Elder Maren: Jun bought herbs off Elder Maren and Jun will need work soon) day 5
Jun: morning garrick, got work now?
Garrick: Morning, Jun. No work for you today.  [ok]
Jun: /talk elder
Jun: hey maren. garrick tell u anything?
Maren: Aye, Garrick passed word along earlier today. He said you bought herbs off me and that you will need work soon.  [ok]
Jun: so got a job for me?
Maren: I have no work for you just now, Jun. Perhaps another day.  [ok]
Jun: k. thx for everything, bye
Maren: Farewell for now, Jun. Keep well.  [ok]
[stop]
```


(model: gemini-4-hydrogen; player: sonnet)
