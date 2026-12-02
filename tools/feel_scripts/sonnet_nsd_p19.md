# Playtest report: the go-between (Wren Tallow)

I played Wren Tallow, a newcomer who offers help, takes jobs, carries messages between Garrick and Maren, and promises to come back at set times. I played 3 in-game days with about 63 lines, and I deliberately skipped one promised evening visit.

## 1. Verdict

Trading, remembering past jobs and mostly staying in character felt convincing. Passing messages between the two villagers did not hold up. The game moved garbled placeholder messages, and both villagers confused who was doing the telling, the promising and the going. They also stated things as having happened that hadn't.

Tags (54 villager replies or game events): **ok 28 / slip 15 / wrong 11**. That is roughly one false thing in every five replies, and the message passing went wrong several times.

**Score: 4.0**

## 2. What felt real

- Jobs, coins and items were handled correctly every time. `Garrick> Done. That's your fifteen coins.` and `Elder Maren> That's all of it, thank you. Here are your 20 coins.` both matched my inventory afterwards (coin x35, then herbs and ore gone).
- Both villagers recalled earlier deals accurately. `Garrick> Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.` And Maren: `Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins.`
- Garrick sounded like a blacksmith: `No I don't need nothin'.`, `No work for you today. You don't have any ore.`, and the quick `Fine.` when I declined the horseshoe.
- Maren's `Tell him I said good morning.` was a natural, simple message to carry, and Garrick received it: `Morning. Glad you came.`
- Shop offers were sensible: `Horseshoe is 8 coins each. I'll sell you 1 horseshoe for 8 coins.`
- Garrick's `You can find me at the forge this afternoon.` and `See you by evening.` felt like a person acknowledging an appointment.

## 3. What felt wrong, worst first

1. **Garbled messages moved by the game.** The game's system line after `/day` read `(Garrick told Elder Maren: what is on Garrick's mind about Maren or the village)`. That was a leftover from my clumsy line "What's on your mind about Maren or the village?", not something Garrick said. After the next night it printed `(Elder Maren told Garrick: whether the forge could make something for the village)` three times. A real go-between's message would be sent once, with the content someone actually meant.
   - Me: `Sorry — I said I'd be back yesterday evening and I didn't make it. Did Maren say anything to you?`
   - Garrick: `I passed your message to Maren. She told me whether the forge could make something for the village, and whether it could make something for the village, and whether it could make something for the village.`
   - A real person would have said "Nothing much" or "No, nothing", and wouldn't claim he passed my message, since I never gave him one.
2. **Contradiction about a message.**
   - Me: `Did Garrick say anything to you yesterday evening?`
   - Maren: `Garrick told me what is on his mind about you or the village.`
   - Me: `Oh? What exactly did he say is on his mind?`
   - Maren: `I do not remember him saying anything to me.`
   - A real person would either say what he said or say he said nothing.
3. **Maren leaked the same placeholder text a day later.**
   - Me: `Did you ask Garrick anything about the forge making something for the village?`
   - Maren: `I passed your message to Garrick about whether the forge could make something for the village; yesterday he gave me a message about what is on his mind about you or the village.`
   - I had never given her such a message.
4. **Role confusion about who is promising.**
   - Me: `I'll ask Garrick if he needs anything from you. Then I'll come back tomorrow morning and tell you his answer.`
   - Maren: `Then I'll come back tomorrow morning and tell you his answer.`
   - She parroted my promise back as her own. A real person would say "Good, I'll wait to hear."
   - Garrick and Maren both repeatedly asked `What is it you want me to tell her?` when I was offering to carry a message for them.
5. **Invented plans and meetings.**
   - Me: `do you have any herbs or other errands for me this afternoon?`
   - Maren: `We will go to the village gate this afternoon.`
   - Me: `We will? I didn't agree to go anywhere with you. What's at the gate?`
   - Maren: `You came to meet me as we had spoken. I am glad you came.`
   - Nothing had been agreed. A real person would say "No errands today" or admit she had misspoken.
6. **Wrong facts about me.**
   - Me: `What's my name, do you remember? And where did I say I was from?`
   - Garrick: `Your name is Wren. You said you are from the village.`
   - I had said I'd just arrived. I corrected him and he replied `You are from just arrived.` A real person would say "You didn't say."
7. **False report of what he said.**
   - Me: `Want me to tell her good morning back, and ask if she needs another herb delivery?`
   - Garrick: `No, I told her she just said hello.`
   - He had never spoken to her, so this was false.
8. **Slips.**
   - Maren, asked about Garrick: `I'll sell you 1 healing herb for 5 coins. Will you take it?? I do not know if he needs anything from me.` The offer came out of nowhere and had a stray `??`.
   - Garrick answered `//inv` as speech with `It's near the village gate.`
   - Maren, when I said Garrick told me "no": `Did you have a good journey back?`
   - Maren, twice, would only say `I'll tell Garrick whether the forge could make something for the village when I see him.`, even when I asked about a hinge.
   - Maren: `I told him you were due back this morning`, which didn't match the message actually relayed.

## 4. Three changes that would most improve it

1. **Fix message passing.** Store the actual content of a message, not a template slot. Send it once. Have the receiving villager see only what was really said, and have each of them say honestly when no message arrived. This one problem caused about half of my "wrong" tags.
2. **Keep track of who is promising and who is going.** Both villagers should recognise "I'll come back / I'll ask him" as the player's promise. They should not repeat it as their own, and should not claim to have gone and told the other person. Add a hard rule that a villager can report only things that are in the game's own log of events.
3. **Do not state unlogged things as fact.** That covers a plan (`We will go to the village gate`), a history (`you said you are from the village`) or a meeting (`as we had spoken`). When the model has nothing, "I don't know" or "you didn't say" should be a normal, acceptable answer. Also keep the "whether the forge could make something" fallback from looping, and don't let a villager ask a player who is offering to carry a message what they themselves want to say.

---

## Full transcript with tags

(Player lines marked `>>`. Tags in brackets. System lines in parentheses.)

```
>> Morning! I'm Wren Tallow, just arrived in the village. I'm looking for odd jobs to do. Anything I can help with?
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?   [ok]
>> /accept
Garrick> Good. Bring the 3 iron ore.   [ok]
>> Sure thing. Where would I find iron ore around here?
Garrick> Near the village gate.   [ok]
>> //inv   (shell turned it into speech)
Garrick> It's near the village gate.   [slip]
>> /inv
(you carry: iron_ore x3, bread x3, coin x20, healing_herb x2)
>> Oh, I actually already have 3 iron ore on me. Here you go.
Garrick> Settled then.   [slip]
>> /give
Garrick> Done. That's your fifteen coins.   [ok]
>> /inv
(you carry: bread x3, coin x35, healing_herb x2)
>> Thanks Garrick. Is there anything you'd like me to pass on to Maren, the elder? I'm heading over to meet her.
Garrick> What is it you want me to tell her?   [slip]
>> No no, I'm offering to carry a message for you. Is there something you want to tell Maren? A question, maybe?
Garrick> What do you want me to tell her?   [slip]
>> Hm. How about this: tell her yourself through me. What's on your mind about Maren or the village?
Garrick> I'll tell Maren when I see her.   [slip]
>> Fair enough. I'll go see Maren now and be back here this afternoon to tell you what she says. Deal?
Garrick> You can find me at the forge this afternoon.   [ok]
>> /talk elder
>> Good day, Elder Maren. I'm Wren Tallow, new in the village. I just did a small job for Garrick. Is there anything I can do for you?
Elder Maren> I need 2 healing herbs brought to me; 20 coins when you do. Will you?   [ok]
>> /accept
Elder Maren> Thank you, bring me the 2 healing herbs.   [ok]
>> /give
Elder Maren> That's all of it, thank you. Here are your 20 coins.   [ok]
>> Garrick the blacksmith says hello, by the way. He said he'd tell you something when he sees you. Do you have any message or question for him?
Elder Maren> Garrick hasn't told me anything about you. No message for him, but what did you mean to tell him?   [slip]
>> Nothing yet. Does the village need anything, though? ...I could fetch things for both of you.
Elder Maren> The village has what it needs for now, and I have no work for you at this time.   [ok]
>> Understood. How are things between you and Garrick? Does he ever need anything from you?
Elder Maren> I'll sell you 1 healing herb for 5 coins. Will you take it?? I do not know if he needs anything from me.   [slip]
>> /accept
Elder Maren> I've sold you 1 healing herb for 5 coins, and it's yours now. That settles it, thank you.   [ok]
>> Here's an idea: I'll ask Garrick whether he needs anything from you, and come back by tomorrow morning to tell you. Is that alright?
Elder Maren> What is it you wish to tell him?   [slip]
>> I'll ask Garrick if he needs anything from you. Then I'll come back tomorrow morning and tell you his answer.
Elder Maren> Then I'll come back tomorrow morning and tell you his answer.   [wrong]
>> Er, no — I'M the one coming back tomorrow morning to tell YOU. You can just stay here. Okay?
Elder Maren> That is right, you will tell me tomorrow morning.   [ok]
>> /talk blacksmith
>> I'm back, Garrick, as promised. I talked to Maren. She asked whether you need anything from her. Do you?
Garrick> No I don't need nothin'.   [ok]
>> Alright. Do you remember what job I did for you this morning, and what you paid me?
Garrick> Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins.   [ok]
>> Right. Got any more work? I could fetch more ore or something else.
Garrick> No work right now.   [ok]
>> I'll sleep now and come see you again tomorrow after I've spoken to Maren. Sound good?
Garrick> Yes, come by the forge tomorrow morning.   [ok]
>> /day
(Garrick told Elder Maren: what is on Garrick's mind about Maren or the village)   [wrong: game moved a garbled message nobody sent]
(next day: day 2)
>> /talk elder
>> Good morning, Maren. As promised, I'm back. I asked Garrick if he needs anything from you. He said no.
Elder Maren> Good morning to you also. Did you have a good journey back?   [slip]
>> Fine, thanks. Did Garrick say anything to you yesterday evening? I heard he might have passed something on.
Elder Maren> Garrick told me what is on his mind about you or the village.   [wrong]
>> Oh? What exactly did he say is on his mind?
Elder Maren> I do not remember him saying anything to me.   [wrong]
>> Hm, you just said he told you something. Anyway. Do you remember the job I did for you, and what you paid?
Elder Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins.   [ok]
>> Great memory. Is there anything you'd like me to tell Garrick? ...I'll take it to him now.
Elder Maren> Tell him I said good morning.   [ok]
>> Will do. And is there a question you'd like me to ask him? Maybe whether the forge could make something for the village?
Elder Maren> No question is on my mind for him. I'll tell Garrick whether the forge could make something for the village when I see him.   [slip]
>> /talk blacksmith
>> Morning Garrick! Maren says good morning to you. She also gave me nothing else to pass on.
Garrick> Morning. Glad you came.   [ok]
>> Did Maren's greeting surprise you? Do you want to send one back?
Garrick> No, she just said hello. Not sure what else she meant.   [slip]
>> She didn't mean anything else. Want me to tell her good morning back, and ask if she needs another herb delivery?
Garrick> No, I told her she just said hello.   [wrong]
>> Do you have any work today? I have 3 bread and some coin; I could buy ore from someone if you need it.
Garrick> No work for you today. You don't have any ore.   [ok]
>> /time
(it is now midday)
>> Garrick, I'll go ask Maren what the village needs from a smith, and I'll be back here by evening with her answer. Remember that.
Garrick> See you by evening.   [ok]
>> /talk elder
>> Maren, I delivered your good morning to Garrick. He said glad I came. Does the village need anything made by the smith — tools, nails, anything?
Elder Maren> I'll tell Garrick whether the forge could make something for the village when I see him. I will tell Garrick about what the forge can make when I see him next.   [slip]
>> Let me make it concrete. Say the village needs a new door hinge. Shall I ask Garrick if he can forge one, and what it would cost?
Elder Maren> I'll tell Garrick whether the forge could make something for the village when I see him. I do not know if the village needs a new door hinge.   [slip]
>> That's fine, no hinge then. I'll just ask: do you have any herbs or other errands for me this afternoon?
Elder Maren> We will go to the village gate this afternoon.   [wrong]
>> We will? I didn't agree to go anywhere with you. What's at the gate?
Elder Maren> You came to meet me as we had spoken. I am glad you came.   [wrong]
>> /time
(it is now afternoon)
>> /time
(it is now evening)
>> /day      (I deliberately did not go back to Garrick; forgot my evening promise)
(Elder Maren told Garrick: whether the forge could make something for the village)  x3   [wrong: game moved the same message three times]
(next day: day 3)
>> /talk blacksmith
>> Garrick, sorry — I said I'd be back yesterday evening and I didn't make it. Did Maren say anything to you?
Garrick> I passed your message to Maren. She told me whether the forge could make something for the village, and whether it could make something for the village, and whether it could make something for the village.   [wrong]
>> Sorry, that's garbled. So what did she actually ask — does the village want something forged?
Garrick> No, she didn't ask for anything forged for the village.   [ok]
>> Okay. What's my name, do you remember? And where did I say I was from?
Garrick> Your name is Wren. You said you are from the village.   [wrong]
>> Not quite, I said I'd just arrived. Anyway, any work for me today?
Garrick> No work for you today. You are from just arrived.   [slip]
>> Could I buy something from you? A knife, maybe, or a horseshoe?
Garrick> Horseshoe is 8 coins each. I'll sell you 1 horseshoe for 8 coins. Will you take it?   [ok]
>> /decline
Garrick> Fine.   [ok]
>> Not today. Can I ask you something to take to Maren — what would you like me to say to her?
Garrick> Nothing on my mind about her or the village.   [ok]
>> Alright. I'll check on Maren and come back at midday to tell you if she's got anything. Be here?
Garrick> I'll be working then.   [ok]
>> /talk elder
>> Morning Maren. I'm sorry I didn't come by yesterday evening. Garrick says you passed him a message. What was it?
Elder Maren> No need for sorry. I told him you were due back this morning.   [slip]
>> Did you ask Garrick anything about the forge making something for the village?
Elder Maren> I passed your message to Garrick about whether the forge could make something for the village; yesterday he gave me a message about what is on his mind about you or the village.   [wrong]
>> Never mind that. Do you remember how many herbs I sold you and what I bought from you?
Elder Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins and you bought 1 healing herb from me for 5 coins.   [ok]
>> Thanks. Any message for Garrick today? Otherwise I'll tell him you have nothing.
Elder Maren> I will tell Garrick I have nothing to say when I see him.   [ok]
>> Good. Goodbye for now, Maren. I'll look in again tomorrow.
Elder Maren> Goodbye for now.   [ok]
>> (stop)  -> (game over)
```

**Totals: ok 28, slip 15, wrong 11 (54 replies and game events). Score 4.0.**


(model: nemotron-lean; player: sonnet)
