# Playtest report: Wren, the go-between

I played Wren, a farmhand from the river farms, over five in-game days (days 1 to 5) with both villagers. I took jobs, carried greetings and a road report, made promises, forgot one on purpose, and asked each villager what the other had said. I said about 60 lines.

## 1. Verdict

The deals and items worked well and felt solid. Coins, ore, herbs and the bread gift were all handled correctly. Message-carrying was the weak spot. The villagers often misread who said what, answered a different question than the one I asked, or contradicted themselves within one reply. Once, a message came back with the speaker and subject swapped.

Tags over 62 villager replies: **ok 32 / slip 27 / wrong 3**.

**Score: 7.0.** That is about one false reply in 20, and the slips add to the stiffness. It felt like people in places, but I never forgot it was a program.

## 2. What felt real

- Garrick took the job, and the item handling was clean when I had the ore already:
  - "Good. Hand it over, and I'll pay you the 15 coins for the job."
  - "That's all of it. Here's your 15 coins."
  - The inventory afterwards was correct.
- Maren paid correctly. She said "Thank you, Wren; that will do just right. Here is your 20 coins." Both herbs left my bag and the coins arrived.
- Maren's worry about the road was in character and gave me something to carry between them:
  - "It gives me a knot in my stomach; I worry the road is less sound than it used to be. Have you walked it much?"
  - "Mind the road to the south; I worry about it."
- Garrick: "Mind the forge's smoke; it's good work, but hard on the lungs." That is a human detail.
- Garrick was gracious when I forgot the ore: "No ore on you, then. No harm done."
- Garrick on my future-ore promise: "I'll be at the forge; the ore outcrop is by the gate, not here. Come by the forge, and we'll talk about it." This answered what I said.
- Both remembered the earlier deals with the right numbers: "3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins." and "Yesterday, you gave me 1 loaf of bread as a gift."

## 3. What felt wrong, worst first

1. **Maren mixed up who does what, and invented a plan.**
   - Me: "Right. Did Garrick tell you anything overnight? Anything about the road?"
   - Maren: "I passed your message to Garrick. He told me anything friendly, that the forge is warm and I'm welcome to visit, and I'll look at the south road when I can."
   - Me: "Who's going to look at the road, you or Garrick?"
   - Maren: "I'll look at the road when I can, dear."
   - Garrick had never agreed to look at the road. I only suggested it in my own words. The game's log recorded "Garrick told Maren: Anything friendly. Maybe that the forge is warm and Maren is welcome to visit, and you'll look at the south road when you can?" That is my wording, copied as his message, with my question mark still in it. Maren then took it as her own task.
   - A real person would have said "Garrick says he'll look at the road" or "he didn't mention it". Maren would not have taken on the job herself, and she would not have echoed my phrase "anything friendly" as his words.

2. **Garrick contradicted Maren on whether they know each other.**
   - Me: "Tell me, what do you honestly think of Maren?"
   - Garrick: "I can't tell you how I think of her; I don't know her well enough."
   - Maren had said earlier: "I've known Garrick long enough to say we get along." A real blacksmith in a village this small would say something about her.

3. **Message passing was scrambled in both directions.**
   - Maren: "I can't tell him anything, I'm afraid. What were you going to tell me?" I had asked whether she wanted me to pass on a message, and I had said nothing about telling her anything.
   - Garrick: "No, Maren didn't say anything about me; she just told me you offer to bring me something from Elder Maren, even just a hello." This contradicts itself within the line. He also got it wrong, because Maren told him I offered. The message was never "about me".
   - Garrick: "Ask who you should pass the hello to." He was asking me who the hello was for. The answer was obvious.
   - Garrick: "I saw Maren earlier, just passed on your message. No, I didn't tell her you'd look at the south road." I asked whether he told her he would do it. He answered about me.
   - Maren: "I'll pass on your message to him." I had asked whether she had a word for him, and she answered as if I had given her something to pass on.
   - A real person would say "Nothing from her" or "Tell her the forge is warm", and would not ask me to explain myself back to them.

4. **Garrick's memory of the first day was oddly timed.**
   - After I told him about Maren and the herbs: "Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. We're square, no more to settle." This is true but an odd non-sequitur, because I had asked about herbs.
   - Asked what I gave him since the ore, he said "We settled it then; nothing's changed hands now." That left out the bread I gave him the day before.
   - Asked about the bread, he said "I don't know about bread. Yesterday, you gave me 1 loaf of bread as a gift." He denied it and confirmed it in one breath.

5. **Maren offered bread I did not ask about, and kept offering it.**
   - Maren: "Loaf of bread is 2 coins each." The [Accept] button appeared with no sign that I had asked.
   - After I declined, it came back in the next reply with the same offer, again with a button.
   - A real person would not push a sale on a visitor who just said "I have two already".

6. **A promise got a literal reply.** I said "I'll bring you 2 more iron ore tomorrow morning if you'll pay me for it." Garrick replied "You don't have any ore on you now, so I can't pay you for it yet." He ignored that I meant tomorrow. He did handle the follow-up well.

7. **Small stiffness and odd phrasing.**
   - The opening line ("Good, work's good.") answered a question about helping, with an offer of work that sounded like a reply to "how are you".
   - Both accepted jobs ended with "when you gather them" or "when you get it", even though I was carrying the items.
   - After I handed over the bread, Garrick said "I'll thank her for me", which is garbled.
   - Maren, on being told Garrick's reply: "Nothing to pass on about the forge; I took it the way I would." This is stiff and meaningless.
   - The villagers repeated lines. Maren said "I'll tell Garrick when I see him" twice in a row. The overnight log also showed the same "Maren told Garrick" message twice.

## 4. The three changes that would most improve it

1. **Store messages as the sender's own statement, not as raw player text.** Have the model rewrite what the sender actually agreed to, with the speaker named. Then a suggestion from the player cannot become a villager's promise, and the receiver cannot take the job on as their own.
2. **Keep a short per-villager list of what happened between us.** Cover the jobs, gifts, offers and messages. Check it against the reply before sending, so that no reply contradicts the record, like "I don't know about bread" or "I don't know her well enough". Use the same list to stop an offer you declined from returning, so a declined bread offer does not come straight back.
3. **Answer the question the player just asked.** For "Did X say anything?" the reply should be "Yes, he said …" or "No, nothing", not a question back or a statement about the player. Offers of goods or jobs should come only when the player's line invites them.

## Full transcript, with tags

(Player lines are marked "Me". Bracketed tags follow villager replies. Replies to buttons and commands are included.)

```
Me: Morning! I'm Wren, I just came over from the river farms. Anything I can lend a hand with around here?
Garrick: Good, work's good. Bring me 3 iron ore for 15 coins and will you do it?  [Accept][Decline]   [slip]
Me: Ha, sure, sounds fair. Where would I find iron ore, though?
Garrick: There's an ore outcrop free to pick up near the village gate.   [ok]
Me: //help
Garrick: Good, work's good. Bring me 3 iron ore for 15 coins and will you do it?   [slip]  (the shell turned it into speech, and he repeated himself)
Me: /help   (command list shown)
Me: /accept
Garrick: Right, good. Bring me the 3 iron ore when you get it, and I'll pay you the 15 coins for it.   [ok]
Me: /inv   -> iron_ore x3, bread x3, coin x20, healing_herb x2
Me: Funny, turns out I already have 3 iron ore in my bag. Want it now?
Garrick: Good. Hand it over, and I'll pay you the 15 coins for the job.   [ok]
Me: /give
Garrick: That's all of it. Here's your 15 coins.   [ok]
Me: /inv -> bread x3, coin x35, healing_herb x2
Me: Done, thanks. I'm heading over to meet the elder next. Want me to carry any message to Maren for you?
Garrick: No message for her. Go on, mind the road.   [ok]
Me: Anything you need from the village this week? I can run errands. I'll be back this afternoon either way.
Garrick: Nothing I need from the village this week; I have no work for you now.   [ok]
Me: /talk elder
Me: Hello Elder Maren. My name's Wren, I came up from the river farms. Garrick sent me on my way, he's got no messages but I'm happy to help however I can.
Maren: Welcome, Wren. What brings you to Thornwick?   [ok]
Me: Looking for honest work, mostly. Is there anything the village needs doing? Or anything you'd like me to tell Garrick?
Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you?  [Accept][Decline]   [ok]
Me: /accept
Maren: Good. Bring me the 2 healing herbs when you've gathered them, and we'll settle on the coins.   [slip]
Me: I've got two healing herbs on me right now, actually. Here you go.
Maren: There you are, then. Shake on it, then?   [ok]
Me: /give
Maren: Thank you, Wren; that will do just right. Here is your 20 coins.   [ok]
Me: /inv -> bread x3, coin x55
Me: Good doing business. Is there anything you want me to pass on to Garrick? I'll go back to him and come see you again tomorrow morning.
Maren: I can't tell him anything, I'm afraid. What were you going to tell me?   [slip]
Me: Nothing in particular, I just meant a message from you to him. Garrick had me fetch him iron ore for 15 coins. Do you and he get on well?
Maren: Nothing in particular, but what did you mean for me to tell him? I've known Garrick long enough to say we get along, though I don't keep score of how.   [slip]
Me: Never mind that. Is there anything else the village is short of? I could bring you something by tomorrow.
Maren: Nothing I can think of at the moment. Mind the road to the south; I worry about it.   [ok]
Me: What worries you about the south road?
Maren: It gives me a knot in my stomach; I worry the road is less sound than it used to be. Have you walked it much?   [ok]
Me: Not yet. I'll ask Garrick if he knows anything about it and tell you what he says. Back before dark, I promise.
Maren: I'll keep an ear out for what Garrick has to say, then. Be careful walking back.   [ok]
Me: /talk blacksmith
Me: Garrick, I'm back. Maren's worried about the south road, says it feels less sound than it used to be. Do you know anything about it?
Garrick: Nothing about the road, I'd say. Why do you ask?   [slip]
Me: Maren asked me to find out. She also paid me 20 coins for two healing herbs. Do you need any herbs or anything else?
Garrick: Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. We're square, no more to settle.   [slip]
Me: Right, we're square. I'll check the road myself and report to you both. See you tomorrow, Garrick.
Garrick: See you tomorrow. Mind how you walk.   [ok]
Me: /day  (day 2)
Me: Morning Garrick. I walked the south road like I said. Looked a bit worn in places but nothing terrible. Did Maren come by or say anything to you?
Garrick: Nothing about you from Maren. The south road is worn, but you said nothing terrible about it.   [slip]
Me: Any more work today? I've got coin to spare and time.
Garrick: Nothing for you now. Mind the forge's smoke; it's good work, but hard on the lungs.   [ok]
Me: Tell me, what do you honestly think of Maren? I'm going over to her next and I'd like to know how to talk to her.
Garrick: I can't tell you how I think of her; I don't know her well enough. Just ask her what she needs, and keep it plain.   [wrong]
Me: Maren told me yesterday she's known you a long time. Anyway, shall I take her a message from you?
Garrick: Nothing about Maren, and what message were you hoping to send her?   [slip]
Me: I'll tell her the forge is busy and the road is worn. Fine?
Garrick: Fine. Just take it the way you'd take it to her.   [slip]
Me: /talk elder
Me: Good morning, Maren. I'm back, as promised. Garrick says the forge is busy and the road is worn but he knows nothing worse. I walked it too: worn, not dangerous.
Maren: Good morning to you, Wren, and welcome back. The road is worn, is it?   [ok]
Me: Yes, a few loose stones and ruts, nothing that'd stop a cart. Did Garrick say anything to you since yesterday? And do you have any work for me?
Maren: Garrick hasn't told me anything about you. I have no work for you just now.   [ok]
Me: Would you like me to bring Garrick anything from you? Even just a hello. I'll take it over and come back with his answer by this afternoon.
Maren: I'll tell Garrick when I see him.   [ok]
Me: /time (midday)
Me: Back this afternoon, like I said. Anything on your mind, Maren?
Maren: I do. I've been thinking about that road; I hope it holds steady until the next rain.   [ok]
Me: I'll find out from Garrick if he has any word on the road. Sleep well, Maren.
Maren: I'll tell Garrick when I see him.   [slip]  (repeated line, not an answer to what I said)
Me: /day  -> "(Elder Maren told Garrick: Wren offers to bring Garrick something from Elder Maren, even just a hello)" shown twice; day 3
Me: Morning, Maren. I didn't get back to Garrick yesterday, sorry, I forgot. Did you manage to speak to him?
Maren: I passed your message to Garrick. Garrick hasn't told me anything about you.   [slip]
Me: /talk blacksmith
Me: Morning Garrick. Sorry I never came back yesterday. Did Maren say anything to you?
Garrick: No, Maren didn't say anything about me; she just told me you offer to bring me something from Elder Maren, even just a hello.   [slip]
Me: Ah, so she did send a hello then. Do you want to send one back? And is there any work today?
Garrick: Ask who you should pass the hello to. No work for you today.   [slip]
Me: To Maren, of course. Tell me what you'd like to say to her and I'll carry it over right away.
Garrick: What would you like me to say to her?   [slip]
Me: Anything friendly. Maybe that the forge is warm and she's welcome to visit, and you'll look at the south road when you can?
Garrick: I'll tell Maren when I see her.   [ok]
Me: Good enough. I'll carry it anyway. Back soon.
Garrick: Goodbye. Mind how you go.   [ok]
Me: /talk elder
Me: Maren, Garrick sends word: the forge is warm and you're welcome to visit. He says he'll tell you himself about the road.
Maren: Good, then. The forge is always warm enough for a visit, I'm sure.   [ok]
Me: Is there anything you'd like me to take back to him? I'll go straight there and come back again after midday.
Maren: Nothing I need you to take, thank you; just tell him I said hello. Come back after midday, I'll be here.   [ok]
Me: /talk blacksmith
Me: Maren says hello, Garrick. She said the forge is welcome to a visit. She'll expect me back after midday.
Garrick: Good to know. Will she stop by when you say?   [slip]
Me: I can't promise she will, I only said you'd both said hello. I've got 3 loaves of bread, would you like one? On the house.
Garrick: Thank you, I'll gladly take it when you hand it over.   [ok]
Me: /give
Garrick: Good, thank you. The forge is warm enough, and I'll thank her for me.   [slip]
Me: /inv -> bread x2, coin x55
Me: /time (midday)   /talk elder
Me: I'm back after midday, as promised. Garrick took a loaf of bread from me and sends thanks. Have you got anything for me now?
Maren: Loaf of bread is 2 coins each.  [Accept][Decline]   [slip]
Me: Are you buying bread or selling it? I have two loaves.
Maren: Selling, of course. I can let you have 2 loaves of bread for 4 coins (2 each), dear. Shall we?  [Accept][Decline]   [slip]
Me: /decline
Maren: No deal, no trouble. Do you have somewhere else you need to be?   [ok]
Me: I don't need bread, I'm carrying two already. Is Garrick's hello all you wanted from me? Anything for him?
Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. Loaf of bread is 2 coins each.  [Accept][Decline]   [slip]
Me: /decline
Maren: Very well; no harm done, and no coins exchanged. What brings you by at this hour?   [slip]
Me: Garrick says he'll gladly have you visit the forge. He said thanks for the hello. Shall I tell him anything from you?
Maren: Nothing to pass on about the forge; I took it the way I would. Nothing else to tell him, I'm afraid.   [slip]
Me: /day -> "(Garrick told Elder Maren: Anything friendly. Maybe that the forge is warm and Maren is welcome to visit, and you'll look at the south road when you can?)"; day 4
Me: Morning Maren, day four. Remind me, what did I do for you and what did you pay me?
Maren: 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins.   [ok]
Me: Right. Did Garrick tell you anything overnight? Anything about the road?
Maren: I passed your message to Garrick. He told me anything friendly, that the forge is warm and I'm welcome to visit, and I'll look at the south road when I can.   [wrong]
Me: Who's going to look at the road, you or Garrick?
Maren: I'll look at the road when I can, dear. Have you been able to see Garrick since this morning?   [wrong]
Me: /talk blacksmith
Me: Garrick, Maren says she'll look at the south road herself. Did you tell her you'd do it?
Garrick: I saw Maren earlier, just passed on your message. No, I didn't tell her you'd look at the south road.   [slip]
Me: Ok. Do you have any work for me today, I'm happy to fetch more ore?
Garrick: No work for you today, I'm afraid.   [ok]
Me: How much did you pay me for the ore the first day, and what did I give you since?
Garrick: 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. We settled it then; nothing's changed hands now.   [slip]
Me: And the bread? Did I give you any bread yesterday?
Garrick: I don't know about bread. Yesterday, you gave me 1 loaf of bread as a gift.   [slip]
Me: Yes, that's the one. Listen, I'll bring you 2 more iron ore tomorrow morning if you'll pay me for it, deal?
Garrick: You don't have any ore on you now, so I can't pay you for it yet.   [slip]
Me: I know, I mean tomorrow. I'll pick it up from the outcrop by the gate tonight. Will you be here?
Garrick: I'll be at the forge; the ore outcrop is by the gate, not here. Come by the forge, and we'll talk about it.   [ok]
Me: /day (day 5)
Me: Morning Garrick. I didn't go to the outcrop, I forgot. Sorry. Do you still want the ore?
Garrick: No ore on you, then. No harm done.   [ok]
Me: Did Maren come by or send word since yesterday?
Garrick: No, she didn't. Were you hoping she would?   [ok]
Me: Just curious. I'll go see her now. Take care, Garrick.
Garrick: Go on, then. Take care.   [ok]
Me: /talk elder
Me: Maren, it's Wren again. Garrick says he hasn't heard from you. I forgot to fetch his iron ore, too. Any word for him?
Maren: I'll pass on your message to him.   [slip]
Me: Thank you, Maren. I'll be around tomorrow. Goodbye for now.
Maren: Goodbye, Wren. Mind the road.   [ok]
Me: stop   (game over)
```

Totals: **ok 32 / slip 27 / wrong 3** over 62 replies.


(model: village-teach; player: sonnet)
