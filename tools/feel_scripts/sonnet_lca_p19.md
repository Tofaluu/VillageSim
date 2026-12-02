# Playtest report: Pip the go-between

## 1. Verdict

I played Pip, a wanderer from Lowmarsh, over 4 in-game days. I took jobs, carried greetings both ways, bought and sold bread, and broke one promise. The game moves items and coins correctly, and the villagers keep a good record of past deals. The talk itself is thin and stiff, and it sometimes falls apart. Maren once got the direction of a payment backwards, and one reply contradicted itself.

Tags over 62 villager replies: **ok 38 / slip 17 / wrong 7** (counts include one late correction, explained in the note after the transcript: Maren's last bread summary had buyer and seller backwards).

**Score: 6.** About 1 wrong reply in 9.

## 2. What felt real

- Deals and items worked every time. I checked `/inv` after each trade: iron ore for 15 coins, herbs for 20 coins, bread sold for 1 coin, bread bought back for 2 coins. All were correct.
- Garrick remembered the job when I asked a day later: *"Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you now."*
- Maren got the bread days and prices right on day 4, though not who sold to whom the second time (see the note after the transcript): *"Two days ago you sold me a loaf for one coin and yesterday I bought a loaf from you for two coins."*
- The overnight meeting really carried my message. After `/day`, Maren said: *"Nothing happened overnight. I told him a simple good day. He said good day back."*
- Maren's bread offer on day 3 felt like a shopkeeper: *"I can let you have 1 loaf of bread for 2 coins, dear. Shall we?"* She made her own price, and it was higher than the 1 coin she had paid me.
- Garrick's short, gruff lines suit a blacksmith: *"No, I don't sell ore."* / *"She's the elder."*
- Both refused to invent work when they had none: *"Nothing needed now."*

## 3. What felt wrong, worst first

1. **Maren, direction of payment.**
   - Me: "Twenty coins from you to me, or from me to you? I want to be sure I've got it right."
   - Maren: *"The job asks for 2 healing herbs and pays 20 coins from you to me. I don't know what else you need to be sure."*
   - This says the opposite of what actually happened, since she paid me 20.
   - I pushed again and got: *"...pays 20 coins for the lot, which is more because it is work you need done; will you do it? I don't know about that."*
   - A real person would say "I pay you twenty when you bring them." Her offer was ambiguous from the first line: *"two healing herbs brought to me, with twenty coins when you do."* She also snapped at me for asking.

2. **Garrick contradicts himself.**
   - Me: "Did Maren come by and talk to you overnight? What did she say?"
   - Garrick: *"No she did not. Elder Maren said a simple good day."*
   - He says no and then reports what she said, in the same breath. A person would say "She sent a good day, nothing more."

3. **Maren garbles my name.**
   - Me: "Is there something you'd like me to ask Garrick?"
   - Maren: *"I'll tell Garrick your name is you are when I see him."*
   - This is nonsense, and it says she will deliver the message herself. I was the one carrying it. She did the same earlier: *"I'll tell Garrick I said a simple good day when I see him."* A real person would say "Just say good morning to him for me."

4. **Garrick muddles my broken promise.**
   - Me: "Garrick, sorry, I never made it back at midday yesterday. I forgot."
   - Garrick: *"You forgot to come back at midday yesterday and you're heading back to the village at midday."*
   - The second half is false, because I was standing there. A person would grumble or shrug it off. Instead he repeated my words back with an error.

5. **Maren, "You have nothing in your hands."**
   - This answered my offer to bring her something tomorrow. It makes no sense, and I was carrying bread.

6. **Slips worth noting.**
   - Garrick said *"Done."* before I handed over any ore.
   - When I asked what I had promised her, Maren said *"Hm. Let me think on that."* and then *"I will tell Garrick a simple good day,"* which was not an answer.
   - When I asked what we had traded, she left out the bread. Asked about the bread, she said *"Garrick does not want bread."*
   - When asked if the village was short of anything, she said *"I am warm toward you for wanting to be useful."* That reads like a stat sheet, not speech.
   - Garrick's *"Pass what?"* and *"No need."* about messages felt like he wasn't following the go-between idea. He also never reacted to my broken promise, and neither did Maren.

## 4. Three changes that would most improve it

1. **Make the offer wording reliable.** State who gives what and who pays, with the amount, in one fixed sentence. Do not let a follow-up question about the deal produce new, contradictory text. Two of the six wrongs came from Maren restating her own offer.
2. **Fix message relaying.**
   - A villager who is asked to send something through me should say it in the second person ("tell him good morning").
   - They should not promise to deliver it themselves.
   - They should not hand back garbled echoes such as "your name is you are".
   - Garrick's answers about what Maren told him should line up with the game's meeting log, with no yes-and-no in one line.
3. **React to what I did, and keep answers on topic.**
   - Neither villager reacted to my forgotten promise or my coming back on time. They need some sense of "you're reliable/unreliable".
   - Many replies ("You have nothing in your hands", "I am warm toward you", "Pass what?") ignored what I had just said. Answering the question, even briefly, would help more than anything else.

---

## Transcript (tags in brackets)

```
> Morning! I'm Pip, just came over the hill from Lowmarsh. I'm looking for odd jobs. Anything you need done?
Garrick> Bring me 3 iron ore for 15 coins or not.  [Accept][Decline]   [slip]
> Iron ore, got it. Where would I find it?
Garrick> Near the village gate.   [ok]
> //help    (heard as speech)
Garrick> The job is for 3 iron ore and pays 15 coins. Will you do it?   [ok]
> /help   (command list shown)
> /accept
Garrick> See to bringing 3 iron ore.   [Give]   [ok]
> Deal, Garrick. I'll be back with the ore by this evening. Is there anyone I should tell in the village that I'm doing this?
Garrick> Tell Elder Maren if you need to.   [slip]
> /inv    -> iron_ore x3, bread x3, coin x20, healing_herb x2
> Oh, I actually have 3 iron ore on me already. Here you go.
Garrick> Done.   [Give]   [slip]
> /give
Garrick> Done. You got your 15 coins.   [ok]
> /inv    -> bread x3, coin x35, healing_herb x2
> Thanks! I'm heading to see Maren now. Want me to carry any message to her for you?
Garrick> No message for her.   [ok]
> Alright. Anything you need from me tomorrow? I can swing by in the morning.
Garrick> Nothing needed now.   [ok]
> /talk elder
> Good day, Elder Maren. I'm Pip, new from Lowmarsh. I've just done a little job for Garrick. Is there anything I can help you with?
Maren> I need two healing herbs brought to me, with twenty coins when you do. Will you do that?  [Accept][Decline]   [slip]
> Twenty coins from you to me, or from me to you? I want to be sure I've got it right.
Maren> The job asks for 2 healing herbs and pays 20 coins from you to me. I don't know what else you need to be sure.   [wrong]
> Wait, so I pay you 20 coins AND bring herbs? Usually the one who asks for work pays. Do you pay me 20 coins?
Maren> The job asks for 2 healing herbs and pays 20 coins for the lot, which is more because it is work you need done; will you do it? I don't know about that.   [wrong]
> /accept
Maren> Thank you; bring me two healing herbs.   [Give]   [ok]
> I've got two healing herbs right here. Giving them to you now.
Maren> The job asks for 2 healing herbs and pays 20 coins for the lot because it is work you need done.   [Give]   [slip]
> /give
Maren> That's all of it. Here's your 20 coins.   [ok]
> /inv    -> bread x3, coin x55
> Thank you, Maren. Garrick says hello, by the way. Is there anything you want me to tell him?
Maren> Tell him I said a simple good day.   [ok]
> Will do. I'll go tell him now, and then come back here this afternoon to let you know how he took it. Does that suit you?
Maren> I'll tell Garrick I said a simple good day when I see him. I'll expect you back this afternoon to let me know.   [slip]
> /talk blacksmith
> Garrick, I'm back. Maren sent a message: she says a simple good day to you.
Garrick> Good day.   [ok]
> Anything you'd like me to pass back to her?
Garrick> Pass what?   [slip]
> Okay. Do you need any work done? I have 55 coins now and some time.
Garrick> No work for now.   [ok]
> Fine. I'll look in again tomorrow morning then.
Garrick> See you then.   [ok]
> /talk elder
> Maren, I'm back as promised. I told Garrick good day. He said good day back.
Maren> You did well to speak with Garrick.   [ok]
> Is there anything else you need? I could bring you something tomorrow.
Maren> You have nothing in your hands.   [wrong]
> Maren, what did I promise you earlier today, do you remember?
Maren> Hm. Let me think on that.   [slip]
> I mean, I said I'd come back this afternoon to tell you how Garrick took your greeting. Which I just did.
Maren> I will tell Garrick a simple good day.   [slip]
> /day
(Elder Maren told Garrick: Elder Maren said a simple good day) (next day: day 2)
> Good morning, Maren. Did anything happen overnight? Did you speak with Garrick?
Maren> Nothing happened overnight. I told him a simple good day. He said good day back.   [ok]
> Good. Do you have any work for me today?
Maren> No, I have no work for you today.   [ok]
> Alright. Is there something you'd like me to ask Garrick? I'm going to see him next.
Maren> I'll tell Garrick your name is you are when I see him.   [wrong]
> No no, you don't need to tell him my name, he knows me. Is there a question or request you want me to carry to him?
Maren> That is fine with me. I have nothing to send him.   [ok]
> Maybe ask him if he needs herbs or bread? I have bread. Shall I offer him some on your behalf?
Maren> Yes, thank you for the bread. Who are you meaning to offer it to?   [Give]   [slip]
> I meant offering it to Garrick, not you. But would you like a loaf yourself?
Maren> I'd give you 1 coin for your 1 loaf of bread, if you'll part with it. Do you agree.   [Accept][Decline]   [ok]
> /accept
Maren> You've sold me 1 loaf of bread, and here's your 1 coin. It is settled then.   [ok]
> /give
Maren> You do not need to give me anything.   [ok]
> /inv    -> bread x2, coin x56
> Thanks, Maren. I'll go see Garrick and offer him some bread, then come back around midday to tell you what he says.
Maren> See you around midday then.   [ok]
> /talk blacksmith
> Morning Garrick. Maren sent her good day again, and she asked whether you'd like some bread. I've got a spare loaf.
Garrick> Morning. No need for bread.   [ok]
> Did Maren come by and talk to you overnight? What did she say?
Garrick> No she did not. Elder Maren said a simple good day.   [wrong]
> How's work? Any ore or jobs I can take? I earned 15 coins from you yesterday, remember?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. No work for you now.   [ok]
> Good memory. Is there anything you'd like to say to Maren? I'm heading back there at midday.
Garrick> Nothing to say to Maren. You head back at midday.   [slip]
> Do you want me to ask her whether she needs any tools made or mended?
Garrick> No need to ask her about tools.   [ok]
> /time   (it is now midday)
> /talk elder
> Maren, I'm back at midday like I said. Garrick doesn't want bread and has nothing to send you. He did say you'd said good day to him.
Maren> That is what I expected from you. Good day to Garrick then.   [slip]
> Maren, what did we trade yesterday and today? Just checking my own memory.
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [ok]
> And the bread this morning?
Maren> Garrick does not want bread.   [slip]
> Is the village short of anything right now? I'd like to be useful, maybe fetch things for people.
Maren> I do not know if the village is short of anything right now. I am warm toward you for wanting to be useful.   [slip]
> That's kind. I'll come by tomorrow morning and check if anything's come up. Sleep well, Maren.
Maren> Sleep well to you too. You plan to come by tomorrow morning to check if anything's come up.   [slip]
> /day   (day 3)
> Morning, Maren. I came by as I said. Anything new today?
Maren> Morning to you. Not much new, you?   [ok]
> Not much. I'm a bit low on bread now. Could you sell me a loaf back? I'll pay you 2 coins.
Maren> I can let you have 1 loaf of bread for 2 coins, dear. Shall we?   [Accept][Decline]   [ok]
> /accept
Maren> You've bought 1 loaf of bread from me for 2 coins. Use it well. That is settled then.   [ok]
> /give
Maren> You needn't give me anything. That is settled then.   [ok]
> /inv    -> bread x3, coin x54
> I'm off to Garrick's. Anything you want me to say to him this time?
Maren> What is it you wish me to say to Garrick?   [ok]
> /talk blacksmith
> Morning Garrick, day three already. Did you want anything made or fetched? I'm free all day.
Garrick> Morning. Got no work for you now.   [ok]
> Maren says she'd like to know if you've got a spare knife or tool for the hall. Could you make one? I'd carry it to her.
Garrick> No spare knife or tool. Can't make it for her.   [ok]
> Fair enough. I'll be back at midday to see if the day's brought you any work. Promise.
Garrick> No work now.   [ok]
> /day   (day 4; I did NOT go back at midday)
> Garrick, sorry, I never made it back at midday yesterday. I forgot.
Garrick> You forgot to come back at midday yesterday and you're heading back to the village at midday.   [wrong]
> Yes. Sorry about that. Did Maren say anything to you while I was away?
Garrick> Maren told me nothing new since 2 days ago.   [ok]
> /meet   (nothing to pass on)
> Garrick, if I ask you for a favor, would you sell me an iron ore? I'd pay 5 coins.
Garrick> No, I don't sell ore.   [ok]
> Fine. Tell me then, what do you think of Maren?
Garrick> She's the elder.   [slip]
> Want me to give her a message that you respect her?
Garrick> What message?   [ok]
> That you respect her and wish her well. I'll tell her and bring back whatever she says.
Garrick> No need.   [slip]
> /talk elder
> Maren, Garrick asked me to tell you he respects you and wishes you well.
Maren> That is good to hear from him.   [ok]
> What did I tell you about Garrick and the bread, do you remember?
Maren> Two days ago you sold me a loaf for one coin and yesterday I bought a loaf from you for two coins.   [ok]
> Do you want me to carry a reply to Garrick?
Maren> There is nothing I would send to him right now.   [ok]
> Alright, thanks Maren. I'll look in tomorrow. Goodbye for now.
Maren> Goodbye to you too.   [ok]
> /stop   (game over)
```

Note on the transcript: in the Maren bread exchange, "Yesterday I bought a loaf from you for two coins" is wrong about who sold. On day 3 Maren sold me the loaf for 2 coins; on day 2 I sold her one for 1 coin. So she had the buyer and seller backwards for the second trade. I tagged that reply [ok] above, but it should have been [wrong]. Corrected counts: **ok 38 / slip 17 / wrong 7** (7 of 62, about 1 in 9). The score stays at **6**.

Note on a dishonest line from me: when I told Maren that Garrick "asked me to tell you he respects you", I invented it. Garrick had said "No need". Maren accepting it was reasonable.


(model: nemotron-lean; player: sonnet)
