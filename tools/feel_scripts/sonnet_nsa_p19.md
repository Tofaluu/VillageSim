# Playtest report: "Tobin", a helpful go-between (3 in-game days)

## 1. Verdict

The deals and items were handled well: ore, herbs, the horseshoe and coins all moved correctly, and prices mostly stayed consistent. The conversation around them often felt like a program, though. Villagers echoed my words back, answered a different question from the one I asked, mixed up who needed what, and forgot or invented details about me and about plans. They also never started a message or request of their own to carry.

Tags over 59 villager replies: **ok 28 / slip 27 / wrong 4**. Wrong replies were about 1 in 15.

**Score: 6.5**

## 2. What felt real

- The job offer and payoff: `Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?` then `Garrick> Thanks. That's all done for the 15 coins.` The bag matched (`coin x35`, ore gone).
- Maren's herb job paid out cleanly: `Elder Maren> That's all of it. Here's your 20 coins. I am grateful for this; you have done well.`
- Buy and sell pricing felt like a real shop. Garrick said `I buy iron ore for 3 coins; ... horseshoe for 4 coins`, then `I'll sell you 1 horseshoe for 8 coins. Will you take it?` Maren bought a herb back at 2 coins after selling it at 5. The 2x markup stayed the same across the dagger (20), so the economy had a consistent logic.
- Maren took the gift without trying to pay for it: `I will take the horseshoe, thank you. I do not wish to buy it.` Then: `That is kind of you. I feel grateful for your thoughtfulness.`
- Memory across days was right when asked directly. Maren said: `Yesterday, you bought 1 healing herb from me for 5 coins and you gave me 1 horseshoe as a gift. I found it a kind thing.` Garrick said: `You're a cart driver. You brought me three iron ore two days ago.` Both day counts were correct.
- Short, plain refusals sounded like people: `No, I shall manage it myself.` and `Fine.` after I declined the dagger.
- The overnight "villagers meet" step passed my question on: `Maren knew your name already; she told me you ask if there is a message or a question for me.`

## 3. What felt wrong, worst first

1. **Forgot my own detail.**
   - Me: "Do you remember what I did for you on my first day?" and later "That's right. Where was I from, again?"
   - Garrick: `I don't know where you were from.`
   - On my first line I told him I was from Harrowfield. A real person would say "Harrowfield, you said, down the east road."

2. **Misread a plain statement into the opposite.**
   - Me: "I'll ask him if he has any spare charcoal for your hearth, and I'll report back."
   - Maren: `I do not want him to have any spare charcoal for my hearth.`
   - Then: `You do not need to ask him about charcoal.`
   - A real person would say "Oh, no need, I have enough." The first reply is nonsense and the second repeats it.

3. **Garbled who needs what in the relay.**
   - Me: "Did Maren come by? What did she tell you?"
   - Garrick: `Maren knew your name already; she told me you ask if there is a message or a question for me. She said you did not need anything from the smithy.`
   - It was Maren who needed nothing from the smithy. I had asked about both of them, and the reply put the statement on me.

4. **Invented a plan.**
   - Me: "Thanks, Maren. It's been a good three days. I'll see you tomorrow, and I'll keep carrying word between you two."
   - Maren: `Goodbye. Yes, I will meet you at the well tomorrow morning.`
   - No well and no meeting time had been mentioned. A real person would say "See you tomorrow."

5. **Role confusion and no initiative as the go-between.**
   - Me: "Ask her what she needs."
   - Garrick: `What should I carry? I don't know what I need from her.`
   - Maren: `What do you wish me to ask him?` (I had asked what she wanted me to ask him.)
   - Garrick: `I don't remember.` when I asked if he wanted to ask Maren anything.
   - Neither villager ever came up with a message, question or favour for the other. Every errand I tried to carry came back with `nothing`.

6. **Echoing or looping.**
   - Garrick: `Maren loved the horseshoe, you said.`
   - Maren, three times: `I passed your message to Garrick, but he hasn't told me anything about you.` I had not asked about my message.
   - Garrick: `I'll tell Maren your name is Tobin when I see her. I will tell her your name when I see her next.`
   - Maren: `You are on day three, you asked.`

7. **Stale or odd context.**
   - Garrick said `You said you were heading over to see Elder Maren next` after I had already been and come back.
   - Maren said `Whether the forest road to the south treated you kindly?` when I never mentioned a forest road.
   - Garrick said `We'll go to the forge this evening.` when he was already at the forge.
   - Maren answered "Same time tomorrow?" with `Farewell to you.`

8. **Price drift not explained.**
   - Garrick paid 5 coins each for ore (15 for 3), then said `I buy iron ore for 3 coins each.`
   - When I asked why, he repeated the earlier deal: `Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.`
   - A real person would say "That was a rush job, the normal price is 3."

9. **Two small mechanics issues.**
   - `//help` was heard as speech (the game's own `/help` works fine).
   - `/meet` printed the same relayed message twice: `(Elder Maren told Garrick: Tobin asks if there is a message or a question for Garrick)` twice. Nothing moved wrongly, but it looked like a duplicate.

## 4. Three changes that would most improve it

1. **Give each villager something to say to the other.** Seed a small need or opinion per villager, and let them hold a pending question for the other. As it stands, a go-between has nothing to carry, and every relay ends in "nothing". That is the largest gap for this kind of player.
2. **Keep a short fact sheet about the player and the recent talk in every prompt.** It should include name, origin, what they said they'd do, and what the other villager was told. Check that a relayed statement is attributed to the right person ("she needs nothing" vs "you need nothing"). This would fix the forgotten Harrowfield, the stale "heading to see Maren", the garbled relay and the invented well meeting.
3. **Stop the mechanical echo and non-answers.** Filter replies that restate the player's last line ("Maren loved the horseshoe, you said") or repeat a stock line ("hasn't told me anything about you"). Make sure a direct question gets a direct answer, and a goodbye or "see you tomorrow" gets a goodbye. The charcoal misreading and the role flips ("What do you wish me to ask him?") suggest the model sometimes loses who is speaking. A stronger speaker-role marker in the prompt, or a check on the reply, would help.

---

## Transcript (with tags)

(I left a few of my own utility commands like /inv out of the dialogue where they only showed my bag. The bag always matched what had been traded.)

**Day 1, smithy**

Me: Morning! I'm Tobin, I just got to the village a few days ago. I used to be a cart driver down in Harrowfield, so I'm used to running errands. Anything I can help you with?
Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? [Accept][Decline] **[ok]**

Me: //help (heard as speech)
Garrick: Get it done. **[slip]**

Me: /help (game command list shown)

Me: /accept
Garrick: Bring the 3 iron ore. [Give] **[ok]**

Me: /inv: bread x3, coin x20, healing_herb x2, iron_ore x3

Me: Oh, I actually have the ore on me already. Picked it up on the road. Here you go.
Garrick: Shake on it then? [Give] **[slip]**

Me: /give
Garrick: Thanks. That's all done for the 15 coins. (you gave iron ore; you got coins) **[ok]**

Me: /inv: bread x3, coin x35, healing_herb x2

Me: Glad to help. Is there anything you'd want me to pass along to Maren, the elder? I'm heading over to see her next.
Garrick: I'll tell Maren your name is Tobin when I see her. I will tell her your name when I see her next. **[slip]**

Me: Ha, thanks, but I meant a message for her. Anything you want me to carry? Or want from her?
Garrick: What should I carry? I don't know what I need from her. **[slip]**

Me: Fair enough. I'll go see her and ask if she needs anything, then come back and tell you. I'll be back before evening.
Garrick: Ask her what she needs. **[ok]**

Me: /talk elder

Me: Good day, Elder Maren. I'm Tobin, new in the village. I just helped Garrick with some iron ore. Is there anything you need? I'm happy to run errands.
Maren: Tobin, I need you to bring me 2 healing herbs for 20 coins, would you do that? [Accept][Decline] **[ok]**

Me: /accept
Maren: Thank you. Bring me the 2 healing herbs when you have them. [Give] **[ok]**

Me: I've got two on me right now. Here.
Maren: This work asks for the 2 healing herbs and the payment for the lot is 20 coins. [Give] **[slip]**

Me: /give
Maren: That's all of it. Here's your 20 coins. I am grateful for this; you have done well. **[ok]**

Me: /inv: bread x3, coin x55

Me: Glad to. By the way, Garrick says hello and asked what you might need from the smithy side. Is there anything you want me to tell him, or ask of him?
Maren: Tell him I need nothing from the smithy. Whether the forest road to the south treated you kindly? **[slip]**

Me: Haha, I came from Harrowfield actually, by the east road. Anyway, I'll pass that on to Garrick. Is there anything else? I could bring something for the village, or a message.
Maren: No, there is nothing else I need at this time. **[ok]**

Me: Alright. I'll go tell Garrick, then come back tomorrow morning to check in with you. Does that suit you?
Maren: That suits me just fine. **[ok]**

Me: /talk blacksmith

Me: I'm back. I asked Maren what she needs. She said nothing from the smithy. She did have me fetch healing herbs for her though.
Garrick: Herbs near the elder's cottage or by the village gate. **[slip]**

Me: Good to know. Do you need anything else from me today? Maybe more ore or something to take to Maren?
Garrick: No ore on you. I don't know what Maren needs besides herbs. **[slip]**

Me: Like I said, she told me she needs nothing else. Tell you what, I'll go on to sleep and come by first thing tomorrow to see if you've got any work.
Garrick: You can find me at the forge tomorrow morning. You said you were heading over to see Elder Maren next. **[slip]**

Me: /day
(Garrick went to tell Elder Maren Tobin's name, but Elder Maren already knew it) (next day: day 2)

**Day 2**

Me: Morning, Garrick. Back as promised. Anything for me today? Did Maren say anything to you?
Garrick: Maren hasn't told me anything about you. Morning. **[ok]**

Me: Fair. Need anything? I've got 55 coins and a free day. I could fetch ore, coal, whatever.
Garrick: You have no ore. I have no work for you now. **[slip]**

Me: Would you like me to get you more iron ore for the forge? I could name a price.
Garrick: I buy iron ore for 3 coins each. **[slip]** (earlier job paid 5 each)

Me: 3 each? Yesterday you paid me 15 for three, that's 5 each. Why the drop?
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. **[slip]**

Me: Right, that's the job rate then. Fine. I'll go check on Maren and see if she needs anything, then come back around midday.
Garrick: See Maren then. I'll be here. **[ok]**

Me: /talk elder

Me: Good morning, Maren. Told you I'd come by. How are you today? Did Garrick tell you anything?
Maren: Garrick hasn't told me anything about you. Good morning to you too, how are you? I am well today. **[slip]**

Me: I'm well, thanks. Garrick said he's got no work today and buys ore at 3 coins each. Do you need anything today? Herbs again perhaps? I could go find some.
Maren: You helped Garrick with some iron ore. A healing herb is five coins, will you take it? I do not need anything today. [Accept][Decline] **[ok]**

Me: Sell me one? Sure, I'll take one. Maybe I can carry it to Garrick if he wants it.
Maren: Shake on it, then? [Accept][Decline] **[ok]**

Me: /accept
Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. **[ok]**

Me: /inv: bread x3, coin x50, healing_herb x1

Me: Thanks. Is there a message you'd like me to carry to Garrick? Or a question for him? I'll go and be back with his answer after midday.
Maren: I'll tell Garrick when I see him. I don't know anything else for him. I have no question for him. **[slip]**

Me: Then let me ask something of my own: could Garrick make a new hinge for your cottage door? I noticed it creaks. I'll ask him for you if you say yes.
Maren: No, I shall manage it myself. **[ok]**

Me: Fair enough. I'll be on my way. Same time tomorrow?
Maren: Farewell to you. **[slip]**

Me: /talk blacksmith

Me: Back, like I said. Maren needs nothing from you and has no questions. She offered me a herb at 5 coins. Do you want a healing herb? I'll sell it to you.
Garrick: No, I don't want the herb. **[ok]**

Me: No problem. Is there anything you'd like to ask Maren? I'll check in with her again tomorrow and bring you her answer.
Garrick: I don't remember. **[slip]**

Me: What do you think of Maren, anyway? Anything you'd like her to know?
Garrick: She runs the village. I don't know what else she needs to know. **[ok]**

Me: /time (it is now midday)

Me: It's midday, as promised I'm still here. Need a hand with anything now? I could haul charcoal or ore from somewhere.
Garrick: No work for you right now. **[ok]**

Me: /meet
(Elder Maren told Garrick: Tobin asks if there is a message or a question for Garrick) (printed twice)

Me: Did Maren come by? What did she tell you?
Garrick: Maren knew your name already; she told me you ask if there is a message or a question for me. She said you did not need anything from the smithy. **[wrong]**

Me: Right. So what's your answer for her? I'll carry it back.
Garrick: No needs from me besides what you already know. **[slip]**

Me: What do you have for sale? I might buy something to gift Maren.
Garrick: I buy iron ore for 3 coins; charcoal for 2 coins; horseshoe for 4 coins; iron dagger for 10 coins. **[ok]**

Me: I'll take a horseshoe for 4 coins, then.
Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [Accept][Decline] **[ok]**

Me: /accept
Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. **[ok]**

Me: /inv: bread x3, coin x42, healing_herb x1, horseshoe x1

Me: I'll take it to Maren as a gift from you both. Tell her it's from the smithy? Or should I say it's from me?
Garrick: Tell her it's from the smithy. No, it's from you. **[slip]**

Me: /talk elder

Me: I'm back, Maren. I've got a small gift for you, a horseshoe, from me. Garrick sold it to me for 8 coins. Want it?
Maren: I will take the horseshoe, thank you. I do not wish to buy it. [Give] **[slip]**

Me: /give
Maren: That is kind of you. I feel grateful for your thoughtfulness. (you gave horseshoe) **[ok]**

Me: /inv: bread x3, coin x42, healing_herb x1

Me: Garrick says hello, by the way. What did he tell you earlier, when you two met?
Maren: I passed your message to Garrick. Garrick hasn't told me anything about you. He did not tell me anything about you when we met. **[slip]**

Me: /day (next day: day 3)

**Day 3**

Me: Good morning, Maren. Day three. Anything on your mind? Did you hear anything from Garrick overnight?
Maren: You are on day three, you asked. No, I did not hear anything from him overnight. **[slip]**

Me: Ha, yes. Do you need anything done today? I've got a herb left if you want it back, and some bread.
Maren: For your 1 healing herb I'd give you 2 coins. Will you sell it? [Accept][Decline] **[ok]**

Me: /decline
Maren: Understood. **[ok]**

Me: Too low, I'll keep it. Yesterday I gave you that horseshoe, remember? Did you like it?
Maren: Yesterday, you bought 1 healing herb from me for 5 coins and you gave me 1 horseshoe as a gift. I found it a kind thing. **[ok]**

Me: Glad you did. I'll head to Garrick and see what he needs, and I'll come back to you this afternoon with news. Anything you want me to ask him?
Maren: What do you wish me to ask him? **[slip]**

Me: I meant what do YOU want me to ask him. Never mind. I'll ask him if he has any spare charcoal for your hearth, and I'll report back.
Maren: I do not want him to have any spare charcoal for my hearth. **[wrong]**

Me: Alright, no charcoal then. Back soon.
Maren: You do not need to ask him about charcoal. **[slip]**

Me: /talk blacksmith

Me: Morning again, Garrick. Maren loved the horseshoe. She says thanks. Any work for me today?
Garrick: Maren loved the horseshoe, you said. No work for you today. **[slip]**

Me: Do you remember what I did for you on my first day?
Garrick: You're a cart driver. You brought me three iron ore two days ago. **[ok]**

Me: That's right. Where was I from, again?
Garrick: I don't know where you were from. **[wrong]** (I told him: Harrowfield)

Me: I told you my first morning: Harrowfield. Anyway, I promised Maren I'd bring back word. Anything I should tell her, or ask her?
Garrick: You promised Maren to bring back word. Ask her what. **[slip]**

Me: I'll ask. One more thing: can I buy a dagger from you? 10 coins you said.
Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? [Accept][Decline] **[ok]**

Me: /decline
Garrick: Fine. **[ok]**

Me: Too much for me. I'll go back to Maren, report, and come see you again this evening.
Garrick: We'll go to the forge this evening. **[slip]**

Me: /talk elder

Me: I'm back, as promised. Garrick has no work, and the horseshoe made him ask after you. Anything for him?
Maren: No, there is nothing for him just now. I passed your message to Garrick, but he hasn't told me anything about you. **[slip]**

Me: Thanks, Maren. It's been a good three days. I'll see you tomorrow, and I'll keep carrying word between you two.
Maren: Goodbye. Yes, I will meet you at the well tomorrow morning. **[wrong]**

Me: stop (game over)

**Tag count: ok 28 / slip 27 / wrong 4, out of 59 villager replies. Score 6.5.**
