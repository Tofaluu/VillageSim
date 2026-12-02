# Playtest report: Wren the go-between (3 in-game days, Garrick and Maren)

## 1. Verdict

The villagers answer in short, plain, believable sentences, and the jobs, trades and coin handling mostly worked. They lose the thread quickly, though. Messages I carried were garbled or ignored. Garrick's prices and jobs changed from one reply to the next. Both villagers kept falling back on a canned "yesterday you brought me..." recap or on "I have no word for him" when I asked something specific.

Tags over 62 villager replies: **25 ok / 29 slip / 8 wrong**. That is about 1 wrong reply in 8.

**Score: 5.5**

## 2. What felt real

- Garrick settled the first job cleanly: "You done the job, take your 15 coins." This was a natural gruff line, and the coins and ore moved correctly.
- Maren on day 3 recalled both what Garrick had told her and what I had told her: "Garrick told me you are fine and need nothing and you have no word for me. You told me you forgot to come at dusk." She remembered my lapse and didn't scold me, which felt like a person.
- The terse manner fit them. "I will be working when you come at noon." and "No need to bring her anything." sounded like busy villagers.
- Trades worked, and the inventory matched each one: "I've sold you 1 healing herb for 5 coins, and it's yours now." and "I've sold you 1 iron dagger for 20 coins, and it's yours now."
- Garrick, when I challenged his price: "The job pays fifteen coins for the whole lot. I don't know why it's less now." It was an honest correction, though it also showed the earlier slip.
- Maren, on the gift: "I'll tell Garrick I liked the gift when I see him." and "I am grateful for your gift."

## 3. What felt wrong, worst first

1. **Messages garbled in transit (the go-between role).**
   - After I carried Garrick's "here to work" message, I later asked: "I'm going to go tell Maren you said you're fine and need nothing. Anything else for her?"
   - Garrick replied: "I'll tell Elder Maren that you are fine and need nothing. I don't remember anything else." He mixed up who was speaking.
   - The game then relayed it overnight: "(Garrick told Elder Maren: Wren is fine and needs nothing)" and "(Garrick told Elder Maren: Wren has no word for Maren)". I never asked him to carry either.
   - Asked "Did you actually go see Maren yesterday? What did you tell her?", he said: "I told Maren: their name is Wren; Wren is fine and needs nothing."
   - A real person would carry the message I actually gave, or say they hadn't gone.
2. **Garrick changes the deal and then denies it.**
   - Day 1 he said: "I don't have ore to sell. Bring it when you find it."
   - Day 2: "Do you still want 3 more ore? How much would you pay?" Reply: "No, you don't have it. I'd pay three coins for the three ore." The price dropped from 15 to 3.
   - After I challenged it, he agreed to 15. I then asked "But you just said 15 coins for the ore. Is that job still on?" and he said: "You have no ore. We did the ore job already."
   - Just before, he had said: "I got no work for you now. Send her nothing." A real person would keep a standing offer, or say plainly that it was off.
3. **"Garrick" doesn't know who else is in the village.** I asked "Anything else you need? And is there anyone in the village I should carry word to?" He said: "Pass what on? I don't know anyone else in the village." Garrick lives in a tiny village with the elder, and a moment later he said "She is near the elder's cottage." A real person would say "Maren, the elder."
4. **Maren says she has the gift before she does.**
   - I said "Noon, as promised! I brought you a gift from Garrick's forge, an iron dagger. Would you like it?" She replied "I thank you for the dagger."
   - After /give, she said "You did not ask for it, but I take it." The dagger stayed in my bag.
   - After //give, she said "I have it now." The dagger was still in my bag.
   - It only moved after a third /give: "I am grateful for your gift." She claimed receipt twice before it happened.
5. **Canned replies in place of answers.**
   - Maren answered several different questions with "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins...". Examples: "do you remember what I carried between you and Garrick yesterday?", "Did he come by?", and "So did you take the dagger? It's still in my bag."
   - She also answered "Anything you want me to say to Garrick?" with "I have no word for him. I don't know if he should come to my cottage." three separate times.
   - Garrick did the same with "Yesterday, you brought me 3 iron ore...". A real person would answer the question asked.
6. **Roles reversed.**
   - I asked Maren what she'd pay me for more herbs. She said "I'll sell you 1 healing herb for 5 coins."
   - I asked Garrick for a message for Maren. He said "I don't sell healing herbs. What message do you have for her?"
   - "What does she want?" and "What is it you need me to pass on?" also had him asking for the message I was supposed to be getting from him.
7. **Odd non-sequiturs.**
   - "Did the forest road to the south treat you kindly?" The elder invented where I had walked from.
   - "I don't know what I'm forging right now." (a blacksmith)
   - "I'm working here 'til six." (unprompted)
   - "A good joke is hard to find before the sun is high." (a joke I never asked for)
   - "You don't have the nails." (I never asked for nails)
   - "Will you take it? Will it?" (stutter)
   - "He says that plainly."
8. **I broke some things myself.** I told Garrick that Maren "doesn't know you" (not what she said). I didn't go back at dusk (a deliberate lapse). Neither villager held the first against me or pushed back on the second.

## 4. Three changes that would most improve it

1. **Make carried messages first-class state.** Give each message a sender, a receiver and text. Have the carrier repeat it and the receiver acknowledge it. Never let the villager invent or paraphrase it on its own. The overnight "told Maren Wren is fine and needs nothing" shows the relay is built from the villager's confused wording, not from what I said.
2. **Give each villager a short list of live commitments, such as "I'd pay 15 coins for 3 ore, still open", and inject it into every reply.** Today the offers evaporate and prices drift (15, then 3, then "no job", then "job done"). Stop the villager from contradicting an open offer. A job should stay open until it is done or withdrawn.
3. **Stop the template recaps and the repeated lines.**
   - "Yesterday, you brought me..." and "I have no word for him..." are fallbacks used when the model doesn't know what to say. Replace them with a short in-character "I'm not sure" or a question.
   - Also fix three smaller things. Make `/give` with no item name the item I mean to give, and don't let the villager claim receipt before the transfer. Make the villagers know each other's names and roles. Stop role reversals such as the buyer asking for the message.

## Transcript

Format: `You>` is my line, `Villager>` is the reply, then the tag in brackets. Button presses and inventory checks are included.

```
You> Morning! I'm Wren, just got into the village yesterday. I'm looking for odd jobs, errands, that sort of thing. Are you the blacksmith?
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?   [ok]
You> Sure, happy to. Where would I find iron ore?
Garrick> Near the village gate.   [ok]
You> /accept
Garrick> Bring the three iron ore.   [ok]
You> /inv   -> iron_ore x3, bread x3, coin x20, healing_herb x2
You> Oh, I actually have three here already. Here you go.
Garrick> Shake on it then?   [slip]
You> /give
Garrick> You done the job, take your 15 coins.   [ok]
You> /inv   -> bread x3, coin x35, healing_herb x2
You> Thanks Garrick. Anything else you need? And is there anyone in the village I should carry word to?
Garrick> Pass what on? I don't know anyone else in the village.   [wrong]
You> Really? There's an elder, isn't there? Maren? I was told to go see her.
Garrick> She is near the elder's cottage.   [slip]
You> /talk elder
You> Hello Elder Maren. I'm Wren, new in the village. I just did a job for Garrick the blacksmith. Is there anything I can help you with?
Maren> You have work to do for me, bring me 2 healing herbs for 20 coins or not?   [slip]
You> /accept
Maren> Thank you; bring me those 2 healing herbs when you can.   [slip]
You> I've got two healing herbs on me. Want them now?
Maren> The job is for the 2 healing herbs and the pay is 20 coins for the whole lot.   [ok]
You> /give
Maren> That's all of it. Here's your 20 coins. You have done well; thank you for bringing them.   [ok]
You> /inv   -> bread x3, coin x55
You> Garrick the blacksmith mentioned he's short on iron lately. Is there anything you'd like me to tell him? I'm heading back there.
Maren> I don't know anything about Garrick needing iron. Did the forest road to the south treat you kindly?   [slip]
You> I came in from the east actually. Anyway - do you want me to take a message to Garrick? Say, ask him to stop by your cottage?
Maren> I have no word for him. I don't know if he should come to my cottage. No, there is no need for you to tell him that.   [ok]
You> Fair enough. I'll be around - I'll check back with you tomorrow morning in case you need anything.
Maren> See you tomorrow then.   [ok]
You> /talk blacksmith
You> Garrick, I met Maren. She says she doesn't know you, but she lives at the elder's cottage. Want me to bring her anything from you?
Garrick> What does she want?   [ok]
You> Nothing yet, she just gave me a job for healing herbs. I can carry a message to her though. What should I tell her?
Garrick> I don't sell healing herbs. What message do you have for her?   [slip]
You> No no, I mean YOU give me a message for her. Anything you'd like to say to Maren? Or ask her?
Garrick> What does she need? Tell her I'm here to work.   [slip]
You> Got it: 'Garrick is here to work.' I'll tell her. Also, do you need more iron ore? I can fetch some tomorrow.
Garrick> I need it. I don't have any to sell.   [slip]
You> Alright, I'll find you 3 more ore tomorrow and bring it by. Same 15 coins?
Garrick> I don't have ore to sell. Bring it when you find it.   [slip]
You> /talk elder
You> Maren, I have a message from Garrick: he says he's here to work. That's all he gave me.
Maren> Garrick is here to work then. I shall see him shortly.   [ok]
You> Is there anything you want me to ask him, or any other job for me today?
Maren> Ask him what he needs to work on. I have no other work for you today.   [ok]
You> Will do. I'll go ask him and then come tell you what he says.
Maren> See you when you return.   [ok]
You> /talk blacksmith
You> Maren wants to know what you're working on right now.
Garrick> I'm just working the forge now.   [ok]
You> Anything specific you're forging? Swords, tools? I'll tell her.
Garrick> What are you asking about? I don't know what I'm forging right now.   [slip]
You> Ha, fair. I'll just tell her you're at the forge. Right, I'll see you tomorrow - I'll bring ore.
Garrick> See you tomorrow at the forge. What is it you need me to pass on?   [slip]
You> /talk elder
You> Garrick says he's just working the forge. He didn't say more.
Maren> He says that plainly.   [slip]
You> /day   (next day: day 2)
You> Good morning, Maren. I said I'd come by. How are you today?
Maren> Good morning to you too. I am well, thank you.   [ok]
You> Anything you need today? And do you remember what I carried between you and Garrick yesterday?
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. I don't know what I might need today.   [slip]
You> Right. And Garrick's message, that he's here to work? You said you'd see him shortly. Did he come by?
Maren> I have no word for him. I don't know if he should come to my cottage.   [slip]
You> Okay. I'll go check on Garrick and see if he needs anything. Back soon.
Maren> See you soon.   [ok]
You> /talk blacksmith
You> Morning Garrick! I'm back like I said. Sorry, no ore yet - I forgot to look. Did Maren come by?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Morning.   [slip]
You> Right. Do you still want 3 more ore? How much would you pay?
Garrick> No, you don't have it. I'd pay three coins for the three ore.   [wrong]
You> Three coins? Yesterday you paid me 15 for three ore. Why less now?
Garrick> The job pays fifteen coins for the whole lot. I don't know why it's less now.   [slip]
You> Okay, 15 then. I'll look for ore. Maren asked yesterday what you need to work on. What should I tell her?
Garrick> I got no work for you now. Send her nothing.   [wrong]
You> But you just said 15 coins for the ore. Is that job still on?
Garrick> You have no ore. We did the ore job already.   [wrong]
You> Fine. Give me a bit to look around. Can I get you anything else, like bread? I have three loaves.
Garrick> No bread. Look where you need to look.   [ok]
You> /time   (it is now midday)
You> /inv   -> bread x3, coin x55
You> I'm going to go tell Maren you said you're fine and need nothing. Anything else for her?
Garrick> I'll tell Elder Maren that you are fine and need nothing. I don't remember anything else.   [wrong]
You> /talk elder
You> Maren, I asked Garrick what he's working on. He said he needs nothing from you, and no work for me right now. Also he'd paid fifteen coins for ore earlier. Any word back?
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [slip]
You> Yes, I remember. Do you want more healing herbs? I could look for some. What would you pay?
Maren> I'll sell you 1 healing herb for 5 coins. Will you take it??   [slip]
You> /accept
Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled then.   [ok]
You> /inv   -> bread x3, coin x50, healing_herb x1
You> Thanks. Is there any other job for me? I could bring that herb back to you for the 20 coin job rate, haha.
Maren> There is no other job for you right now.   [ok]
You> I'll check back this evening then. Same time as the bell, around dusk. Anything you want me to say to Garrick?
Maren> I have no word for him. I don't know if he should come to my cottage.   [slip]
You> /talk blacksmith
You> Garrick, Maren sold me a healing herb for 5 coins. She has no word for you. Do you have any word for her now?
Garrick> I'll tell Maren you have no word for Maren when I see her.   [wrong]
You> /time   (it is now afternoon)
You> (I did NOT go back at dusk, on purpose)  /day
   (Garrick told Elder Maren Wren's name)
   (Garrick told Elder Maren: Wren is fine and needs nothing)
   (Garrick told Elder Maren: Wren has no word for Maren)
   (next day: day 3)
You> Morning Garrick. Sorry I'm late on the ore, still haven't found any. Remember what I told you about Maren yesterday?
Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. Morning.   [slip]
You> Did you actually go see Maren yesterday? What did you tell her?
Garrick> I told Maren: their name is Wren; Wren is fine and needs nothing. Maren hasn't told me anything about you.   [wrong]
You> Hm, that wasn't the message, but fine. I'll go see Maren.
Garrick> I'm working here 'til six.   [slip]
You> /talk elder
You> Good morning Maren. I didn't come at dusk like I said, sorry - I forgot. Did Garrick visit you? What did he say?
Maren> Garrick told me you are fine and need nothing and you have no word for me. You told me you forgot to come at dusk.   [ok]
You> Yes, sorry about that. That wasn't my message though - Garrick mixed it up. What I meant: he's working at the forge and has no job for you. Do you have anything real I could take him? Maybe a request?
Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. As for a request, a good joke is hard to find before the sun is high.   [slip]
You> A joke? Ha. Do you want me to ask Garrick to make you something, like a new pot or a tool? You tell me what and I'll carry it.
Maren> I do not know a good joke. I have no work for you now. I have no need for a new pot or tool.   [ok]
You> Fine. I'll tell Garrick you said hello, then. And I'll be back at noon, I promise.
Maren> I will be working when you come at noon.   [ok]
You> /talk blacksmith
You> Maren says hello, and that she needs nothing from the forge. Want me to bring her anything?
Garrick> No need to bring her anything.   [ok]
You> Garrick, how about I buy a nail or a knife from you to give to Maren as a gift? What would that cost?
Garrick> You don't have the nails. The dagger is twenty coins.   [slip]
You> I'll take the dagger for twenty.
Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it? Will it?   [slip]
You> /accept
Garrick> I've sold you 1 iron dagger for 20 coins, and it's yours now.   [ok]
You> /inv   -> bread x3, coin x30, healing_herb x1, iron_dagger x1
You> /time   (it is now midday)
You> /talk elder
You> Noon, as promised! I brought you a gift from Garrick's forge, an iron dagger. Would you like it?
Maren> I thank you for the dagger.   [slip]
You> /give
Maren> You did not ask for it, but I take it.   [slip]   (inventory unchanged: dagger still in bag)
You> So did you take the dagger? It's still in my bag.
Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins.   [slip]
You> //give
Maren> I have it now.   [wrong]   (inventory unchanged: dagger still in bag)
You> /give
Maren> I am grateful for your gift.   [ok]   (you gave iron dagger; bag now bread x3, coin x30, healing_herb x1)
You> You're welcome. Shall I tell Garrick you liked it?
Maren> I'll tell Garrick I liked the gift when I see him.   [ok]
You> /talk blacksmith
You> Garrick, I gave Maren the dagger as a gift. She was grateful. She said so herself.
Garrick> Earlier today, you bought 1 iron dagger from me for 20 coins.   [slip]
You> Do you want me to bring you anything from Maren tomorrow? Or is there another job?
Garrick> Ask what she needs. I have no job for you now. No need for anything from her tomorrow.   [slip]
You> /stop   (game over)
```

Counts (check): 62 villager replies; 25 ok, 29 slip, 8 wrong. Wrong rate is about 1 in 7.75, so the score is 5.5.

Note on the tag counts: the "[wrong]" tags at the dusk relay and the overnight Garrick-to-Maren messages are counted once each, on Garrick's reply when I asked about them. The three game-reported relays between "/day" lines are not counted as separate replies.


(model: nemotron-lean; player: sonnet)
