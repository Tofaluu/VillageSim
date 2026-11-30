# Playtest report: Pip the go-between (3 in-game days, both villagers)

## 1. Verdict

The villagers feel real in short, simple exchanges. They gave jobs, paid correctly and answered "do you remember" questions. Once I played the go-between, relaying a question and an answer, they often lost the thread or invented plans nobody had agreed to. The coins and items were always right. Most of the wrong replies were about who asked whom, what was agreed, and which promise I had kept.

Tags over 53 villager replies: **30 ok / 17 slip / 6 wrong**. That is roughly one false reply in nine.

**Score: 6.0**

## 2. What felt real

- The coin and item mechanics worked every time. Garrick paid 15 for 3 ore, and Maren paid 20 for 2 herbs. After I bought 1 herb for 5, the inventory matched. Maren's reply to the herb sale was: "I've sold you 1 healing herb for 5 coins, and it's yours now."
- Garrick recalled the first deal when I named the ore: "Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins." On day 3 he got the date right: "2 days ago, you brought me 3 iron ore…"
- The relay worked in the end. On the evening of day 2 Maren said: "You told me Garrick has no spare iron to give the village."
- The game reported that Garrick told Maren on his own: "(Garrick told Elder Maren: Garrick has no spare iron)". Garrick later said, "I passed your message to Maren."
- Maren was honest about a missed promise. I asked, "I was late, wasn't I?" She answered, "Yes, you were late."
- Short, plain replies sounded human: "No need for bread." "Slept fine. No work for you now." "No need. Just workin' the forge."
- Maren on keeping the appointment: "You've come to meet me here at the well now, as we'd agreed. I'm glad you came."

## 3. What felt wrong, worst first

1. **A false record of my promise.**
   - Me: "Do you remember what I promised you last evening, and whether I kept it on time?"
   - Maren: "You said you would be back by midday, and you did."
   - The promise was a herb at noon, and I brought it in the afternoon. She recalled an older, different promise as the one I kept. A real person would have said, "The herb. You were late." She only got it right after I corrected her.

2. **Garrick fixed on the old deal and could not take a new question.**
   - Me: "Elder Maren. I told you, she wants to know if you have spare iron. What shall I tell her?"
   - Garrick: "You said fifteen coins is for three iron ore and you offered to hand it over now."
   - After I said the job was done: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins."
   - He ignored my question twice and repeated the finished deal. Before that, he asked "What does she want to know?" and "Who is asking?" right after I had told him.

3. **Maren invented plans.**
   - Me: "To you, Elder. I'd go ask Garrick and then come back here to tell you what he says."
   - Maren: "What is it you wish to ask him? We'll go to the square now."
   - Me: "Then I'll come back this evening and check on you. Does sundown suit you?"
   - Maren: "Yes, sundown suits me; we will go this evening."
   - Nobody had proposed going anywhere. When I proposed meeting at the well on day 1, she said "we shall meet at the well tomorrow morning". That is a small drift, but it happened twice.

4. **Maren misread my question.**
   - Me: "I thought maybe I could ask him if he has any iron to spare for the village…"
   - Maren: "I do not have iron ore to sell you. Come back here by midday then."
   - A real person would have understood that I was offering to ask Garrick.

5. **Garrick made a garbled promise.**
   - Me: "Is there something you'd like Maren to know or something you want from her? I'll pass it on."
   - Garrick: "I'll tell Maren your name is Pip when I see her. I will tell her your name when I see you."
   - I had asked about a message from him. He made up a task and the second sentence makes no sense.

6. **Garrick talked about himself in the third person.**
   - Me: "Nothing, I'll tell her you've no spare iron. Anything you'd like me to ask her while I'm at it?"
   - Garrick: "I will tell Elder Maren that Garrick has no spare iron."
   - Garrick said he would deliver the message himself, and he named himself as "Garrick". I was the one carrying it, and he is Garrick.

7. **Maren sold herbs I never asked about.**
   - Me: "Did you have any herbs trouble lately? Why the healing herbs?"
   - Maren: "No, I do not know of any trouble with the healing herb; the healing herb is for a price of 5 coins each." [Accept] [Decline]
   - When I asked what she meant, she said, "I offered you one healing herb for 5 coins." She had made no such offer before. A person would answer why she wanted the herbs.

8. **Garrick's first line was garbled.** "Bring me 3 iron ore for 15 coins will it be you?" Later a prices slip: "I buy iron ore for 3 coins each." He had paid 5 each, which could be a market versus job difference, but he never explained it.

9. **Villagers ignore or flatten what I said.**
   - Maren ignored "Garrick says hello". She said "Thank you for bringing them…".
   - I asked what Garrick made of Maren, and he said, "She's the village elder."
   - I asked Garrick, "Do you remember what I did for you this morning?" He answered, "You run errands between farms up the valley."
   - Maren, when I asked about carrying a message: "What is it you wish for Garrick?" That was the third time she asked what *I* wanted.

10. **Weak tracking of who is who in the relay.** When I said "Garrick says he has no spare iron", Maren echoed it back as "You will be back by midday, and Garrick has no iron to spare." It reads like parroting, not understanding.

## 4. Three changes that would most improve it

1. **Fix relay and promise memory.** Give each villager a small structured record: promises with a day and time, messages carried with the sender, and the current question. The prompt should say "Pip asked X on behalf of Y; answer X". At the moment, the open question is swamped by the last completed deal (Garrick) or by an older promise (Maren).
2. **Stop the villagers inventing plans, offers and tasks.** "We'll go to the square", "we will go this evening", "I'll tell Maren your name", and the unrequested herb sale all came from the model filling space. Only offers that come from the game's job/trade logic should produce buttons. Agreed times and places should be copied from what the player said.
3. **Let villagers answer the question asked.** Many of the 17 slips were non-answers: "She's the village elder", a bare repeat of what I said, or a question back that I had already answered. An instruction to answer directly in first person, with one detail from the villager's own life, would make them feel like people. It would also stop the third-person "Garrick has no spare iron" slip.

## Transcript (with tags)

(Commands such as /inv, /talk, /time, /day and the buttons are shown in plain form. `//help` and `//inv` were heard as speech by the game.)

```
> Morning! I'm Pip, I run errands between farms up the valley. Just got in. Anything you need a hand with?
Garrick> Bring me 3 iron ore for 15 coins will it be you?   [Accept][Decline]        [slip]
> //help
Garrick> You can bring the ore.                                                       [ok]
> //inv
Garrick> When will you have it?                                                       [slip]
> /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
> /help
   (command list)
> Funny enough I'm carrying 3 iron ore already. 15 coins for the three, right? I can hand it over now.
Garrick> The job is for 3 iron ore and the pay is 15 coins. Hand them over now.        [ok]
> /give
Garrick> Done. You got your fifteen coins.                                            [ok]
> /inv
   you carry: bread x3, coin x35, healing_herb x2
> Thanks Garrick. I'm heading over to see the elder next. Want me to carry a message to Maren for you?
Garrick> No message needed.                                                          [ok]
> Anything you'd like me to ask her? Or fetch from her? I'll be back before the day's out.
Garrick> I don't remember anything to ask. I don't know what to fetch.                [slip]
> Fair enough. What do you make of Maren, by the way?
Garrick> She's the village elder.                                                     [slip]
> Right. I'll go say hello then. If I'm back this evening, will you have more work for me?
Garrick> No work for you this evening.                                                [ok]
> /talk elder
> Good day, Elder. I'm Pip, an errand-runner, newly arrived. Anything I can do for you?
Maren> I have a small task for you, bring me 2 healing herbs for 20 coins does that suit you?   [ok]
> That suits me fine, and I happen to have 2 healing herbs on me. Garrick says hello, by the way.
Maren> Thank you for bringing them, please hand them over.                             [slip]
> /give
Maren> I am grateful for your help, and you have your 20 coins.                       [ok]
> /inv
   you carry: bread x3, coin x55
> Is there anything you'd like me to pass on to Garrick? I'm going back to see him later today.
Maren> No, there is nothing for you to pass to him.                                   [ok]
> Alright. Then I'll come by tomorrow morning to see if you need anything else. Is that all right?
Maren> Yes, that is alright, and we shall meet at the well tomorrow morning.          [slip]
> The well, sure. What's Garrick like, by the way? I just did a job for him.
Maren> He is a good man at his craft.                                                 [ok]
> Did you have any herbs trouble lately? Why the healing herbs?
Maren> No, I do not know of any trouble with the healing herb; the healing herb is for a price of 5 coins each.  [Accept][Decline]   [slip]
> Wait, you paid me 20 for two herbs, that's 10 each. Are you selling now or buying?
Maren> I offered you one healing herb for 5 coins.   [Accept][Decline]               [slip]
> /accept
Maren> I've sold you 1 healing herb for 5 coins, and it's yours now.                  [ok]
> /talk blacksmith
> Back as promised. Maren says you're good at your craft. She had nothing to send you, but I bought a herb off her. Need anything?
Garrick> No need. Just workin' the forge.                                              [ok]
> Do you remember what I did for you this morning?
Garrick> You run errands between farms up the valley.                                  [slip]
> Right, but the iron ore. Did I bring you the three ore for 15 coins this morning?
Garrick> Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.   [ok]
> /day
   (next day: day 2)
> Morning Garrick. Slept well? Any work today? I'm off to meet Maren at the well after.
Garrick> Slept fine. No work for you now.                                              [ok]
> /talk elder
> Morning, Elder. I came as promised. Where we agreed to meet, remember?
Maren> You've come to meet me here at the well now, as we'd agreed. I'm glad you came.   [ok]
> Good. Do you have any job or message for me today? I could carry something to Garrick.
Maren> I have no job for you today. What were you hoping to tell Garrick?              [ok]
> Nothing in particular. I thought maybe I could ask him if he has any iron to spare for the village, and bring you his answer. Would that be useful?
Maren> To whom would you bring Garrick's answer?                                       [slip]
> To you, Elder. I'd go ask Garrick and then come back here to tell you what he says.
Maren> What is it you wish to ask him? We'll go to the square now.                    [wrong]
> Just whether he has spare iron the village could use. And I didn't agree to the square, Elder. I'll stay here, then walk to Garrick and come back by midday.
Maren> I do not have iron ore to sell you. Come back here by midday then.            [wrong]
> /talk blacksmith
> Garrick, the elder asked me to find out: do you have any spare iron the village could use? I'm to bring her your answer by midday.
Garrick> What does she want to know?                                                   [ok]
> Whether you've got spare iron the village could use. Yes or no is fine, I'll carry it back.
Garrick> Who is asking?                                                                [slip]
> Elder Maren. I told you, she wants to know if you have spare iron. What shall I tell her?
Garrick> You said fifteen coins is for three iron ore and you offered to hand it over now.   [wrong]
> That's done with, Garrick, you paid me yesterday. New question: do you have spare iron, yes or no?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins.   [slip]
> Yes, I know. Do you have any iron ore you could spare, or not?
Garrick> I buy iron ore for 3 coins each.                                              [slip]
> I mean do you have iron to give away to the village. Can I tell Maren no?
Garrick> I got no spare iron to give away. What should I tell Maren?                   [slip]
> Nothing, I'll tell her you've no spare iron. Anything you'd like me to ask her while I'm at it?
Garrick> I will tell Elder Maren that Garrick has no spare iron. Nothing else to ask her.   [slip]
> /talk elder
> I'm back by midday like I said. Garrick says he has no spare iron to give the village.
Maren> You will be back by midday, and Garrick has no iron to spare.                   [slip]
> That's right. Anything else you'd like me to do? Maybe fetch herbs again if you need more.
Maren> I have no more work for you right now.                                         [ok]
> Then I'll come back this evening and check on you. Does sundown suit you?
Maren> Yes, sundown suits me; we will go this evening.                                [wrong]
> /time  (midday)
> /time  (afternoon)
> /time  (evening)
> Good evening, Elder. I said I'd come at sundown. Did you want anything from me?
Maren> Good evening to you too; I am glad you came. How is your day been?             [ok]
> Busy enough. I ran your iron question to Garrick this morning. Do you remember what he answered?
Maren> You told me Garrick has no spare iron to give the village.                      [ok]
> I'll bring you a spare healing herb tomorrow at noon, on the house. Keep it for the next sick villager.
Maren> Thank you for that kindness.                                                    [ok]
> /day
   (Garrick told Elder Maren: Garrick has no spare iron)
   (next day: day 3)
> /talk blacksmith
> Morning Garrick. Day three. Did Maren say anything to you since yesterday? She might have heard about the iron from you directly.
Garrick> I passed your message to Maren. Maren hasn't told me anything about you. 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins.   [ok]
> Good, thanks. Got any work for me today? I could use a few more coins.
Garrick> Nothing for you today. Just the forge work.                                   [ok]
> Fair. Could you use some bread? I have 3 loaves, I'd sell them cheap.
Garrick> No need for bread.                                                           [ok]
> Alright. Let me ask: is there something you'd like Maren to know or something you want from her? I'll pass it on.
Garrick> I'll tell Maren your name is Pip when I see her. I will tell her your name when I see you.   [wrong]
> /time (midday)
> /time (afternoon)
> /talk elder
> Elder, I'm sorry, I'm late. I told you noon with the herb and it slipped my mind. Here, take it.
Maren> Thank you for the herb.   [Give]                                                [ok]
> /give
Maren> I am grateful for your kindness.   (you gave healing herb)                      [ok]
> Did Garrick say anything to you? He told me he passed my message on to you.
Maren> Garrick said he has no spare iron.                                              [ok]
> Right. Do you remember what I promised you last evening, and whether I kept it on time?
Maren> You said you would be back by midday, and you did.                             [wrong]
> No, I meant the herb. I promised it for noon today and I brought it in the afternoon. I was late, wasn't I?
Maren> Yes, you were late.                                                            [ok]
> Thanks for being straight about it. I'll head off now. Anything for Garrick before I go?
Maren> What is it you wish for Garrick?                                                [slip]
> /stop
```

Tag counts: ok 30, slip 17, wrong 6 (53 villager replies). Score 6.0.
