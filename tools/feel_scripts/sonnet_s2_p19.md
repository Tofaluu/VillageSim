# Playtest report: Pip the go-between (4 in-game days, 59 villager replies)

## 1. Verdict
Garrick and Maren worked as a trading pair. The deals went through cleanly, the coins and items moved correctly, and both of them remembered the day-1 jobs accurately. As conversation partners they kept breaking down. Message-carrying got scrambled ("Pip says hello from Elder Maren" came back garbled), Maren kept repeating a stock line, and each villager sometimes said false things about me or about earlier events.

Tags: **ok 35 / slip 17 / wrong 7** (59 replies). That is about one false reply in 8.4.

**Score: 5.3**

## 2. What felt real
- Deals and items were handled right. Garrick: "I need 3 iron ore brought to me; 15 coins when you do. Will you?" Once I handed over the ore: "That's all of it. Here's your 15 coins." My bag afterwards (coin x35, ore gone) matched. Maren's herb deal worked the same way.
- Their memory of the day-1 jobs was right, with correct day counts. Garrick: "2 days ago, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it." Maren: "3 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it."
- Garrick's gruff, short manner suited a blacksmith: "Work's work." / "She's the elder. No, she don't come here."
- Garrick turned my later suggestion into a plan that carried across days: "Aye, I will." and "It is low. I'll tell her." The `/day` log then showed the message crossing between them: "Garrick told Elder Maren: Garrick will tell Maren when the ore is low."
- Maren held me to a promise: "See that you do."
- Maren said "I have watched over this village for forty years." That felt like a person with a past.

## 3. What felt wrong, worst first
1. **Maren invented my history.**
   - Me: "Do you remember what I did for you on my first day?"
   - Maren: "You looked for ore for me and told me Garrick would let me know when his iron ore was low."
   - Truth: I brought herbs. Ore was Garrick's job. A real person would say "the herbs".
2. **Maren said I was from the village.**
   - Maren: "You run errands and carry messages, and you are from this village."
   - I had told her I was new. A real person would remember a stranger being new.
3. **Garrick garbled what Maren had told him and denied what I had said.**
   - Me: "What did Maren say to you?"
   - Garrick: "Maren asked what you want and if you should bring any word from Elder Maren you have three iron ore and did not find any ore."
   - That is a run-on that also says I have 3 ore. I had none. Another time, when I relayed Maren's hello: "Maren didn't say hello to me." A real person would accept a hello passed through a go-between.
4. **Garrick forgot a gift from the same day.**
   - Me: "Do you remember what I gave you today?"
   - Garrick: "No, I don't remember what you gave me today."
   - I gave him bread that morning. He had said "You're welcome" to it.
5. **Garrick misread the direction of a deal.**
   - Me: "3 coins each is low but I'll try. I'll be back at midday with ore. Promise."
   - Garrick: "I don't sell ore."
   - I was the one selling. A real person would say "good, bring it".
6. **Garrick's price changed.**
   - He paid 15 for 3 ore on day 1. Later, when I offered to fetch 3 more at the same price: "I buy the iron ore for 3 coins each." Asked about the gap, he repeated the history and skipped the price.
7. **The hello message got muddled over several days.**
   - Maren: "I will tell him he says hello."
   - Maren: "I will tell Garrick the traveller says hello from Elder Maren."
   - Garrick (day 2): "Maren told me you say hello from Elder Maren."
   - Maren also offered to deliver a message I was already carrying. A real person would say "Tell Garrick I said hello" and be done.
8. **Maren kept using the same stock line.**
   - "I passed your message to Garrick. Garrick hasn't told me anything about you." showed up in answers to questions that had nothing to do with it, such as "How long have you been elder here?"
   - It read as a canned memory line, not a reply.
9. **Other slips:**
   - After a plain offer to return that afternoon, Garrick said "No deal."
   - Pressing `/give` after I had already given something produced "No need for that." and "You didn't ask for it."
   - Maren asked "Whether the forest road to the south treated you kindly?" when I had never gone there.
   - Garrick said "You got no ore today." and "Nothing new since yesterday from Elder Maren." where an answer was expected.

## 4. Three changes that would help most
1. **Fix how relayed messages are stored and replayed.** Store each one as who said what to whom and replay it exactly. The hello got turned into "you say hello from Elder Maren", "Maren said you said hello" and "Garrick says hello". Each villager should also see the carrier's messages as coming from the other villager, not as news about me. Once I had asked Garrick for help (the ore-low promise), he should have told Maren the same day, not restated a stale "nothing new".
2. **Ground the replies in a short, correct fact sheet.**
   - Keep a short list the villager can't contradict: the carrier is new, what they brought on which day, what was given today, the prices agreed.
   - Never let the model fill a gap with a guess. Several errors were pure invention (the ore task, "from this village", "you have three iron ore").
   - Fixing the day-1 price and having him honour it would remove the 5-per-ore versus 3-per-ore flip.
3. **Make the deal and give logic read the direction of the offer.** "I don't sell ore" answering "I'll bring you ore" means the speaker roles were swapped. The give-button replies ("No need for that", "You didn't ask for it") should also know whether an item was just handed over and respond to that. Drop the stock lines ("I passed your message…") and have replies answer the question that was asked.

---

## Full transcript (tags in brackets)

```
[start] python play.py start blacksmith  -> == Garrick (nemotron-3.5-bolt:e4b)

DAY 1 — Garrick
Pip: Morning! I'm Pip, I'm new in the village — I run errands for people, carry messages, that sort of thing. Anything you need done?
Garrick> I need 3 iron ore brought to me; 15 coins when you do. Will you?   [ok]
Pip: Sure, 3 iron ore for 15 coins. Where do I find the ore?
Garrick> Near the village gate. Bring three iron ore.   [ok]
Pip: /help   (commands list) ; /inv -> iron_ore x3, bread x3, coin x20, healing_herb x2
Pip: Alright, I'll go look near the gate and be back by afternoon. Anything I should tell Maren the elder while I'm out?
Garrick> No need to tell her anything.   [ok]
Pip: Actually, I just found I already have 3 iron ore on me. Here you go.
Garrick> That's all of it. Here's your 15 coins.   [ok]   (you gave iron ore; you got coins)
Pip: /give
Garrick> No need for that.   [slip]
Pip: /inv -> bread x3, coin x35, healing_herb x2
Pip: Thanks Garrick, pleasure. Anything else you need? Or should I ask Maren if she needs something for you?
Garrick> No, I'm working the forge. Can you do anything useful with your hands?   [ok]
Pip: I can carry, fetch, and mend small things. I'll go see Maren and come back this afternoon to tell you what she says. Deal?
Garrick> No deal.   [slip]
Pip: Fair enough, no obligation. I'll still pop by later. What's Maren like, by the way?
Garrick> She's the village elder.   [slip]

Pip: /talk elder
Pip: Good day, Elder Maren. I'm Pip, new in the village. I run errands and carry messages. Is there anything you need?
Maren> I need you to bring me some 2 healing herbs for 20 coins will be the pay, will you do it?   [slip]
Pip: I happen to have 2 healing herbs on me. Yes, I'll do it, 20 coins.
Maren> Thank you. Bring me the 2 healing herbs when you are ready.   [ok]
Pip: Here they are, Maren.
Maren> That's all of it. Here's your 20 coins.   [ok]   (you gave healing herb; you got coins)
Pip: Garrick says hello, by the way. He seems busy at the forge. Is there anything you'd like me to carry to him?
Maren> I'll tell Garrick when I see him.   [ok]
Pip: What would you tell him? I could save you the walk.
Maren> I will tell him he says hello.   [slip]
Pip: Ha, you mean that I say hello from you? Fine, I'll pass it on. Anything else, or shall I head back to him?
Maren> I will tell Garrick the traveller says hello from Elder Maren.   [slip]

Pip: /talk blacksmith
Pip: Back, Garrick. Maren says hello. She also paid me 20 coins for two healing herbs. Do you need herbs or anything?
Garrick> Maren didn't say hello to me. I don't trade in herbs.   [wrong]
Pip: She asked me to pass it on, that's all — it's through me, not in person. Anyway, what did you make of the ore I brought? Good quality?
Garrick> It was fine. Need to keep the fire hot.   [ok]
Pip: I'll leave you to it. I'll come back tomorrow morning and see if you need more ore.
Garrick> See you tomorrow.   [ok]
Pip: /day  -> (Elder Maren told Garrick: Pip says hello from Elder Maren) (next day: day 2)

DAY 2
Pip: Morning Garrick, I'm back like I said. Did Maren say anything to you overnight?
Garrick> Morning. Maren told me you say hello from Elder Maren.   [slip]
Pip: Right, that's the one I carried. Need any ore or anything today? I have 35... well, 55 coins and some bread.
Garrick> You got no ore today.   [slip]
Pip: True, I'm out. Want me to fetch 3 more by tonight? Same price, 15 coins?
Garrick> I buy the iron ore for 3 coins each. No need for more tonight.   [wrong]
Pip: Earlier you paid me 15 for three, so 5 each. Isn't that right?
Garrick> Yesterday, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it.   [slip]
Pip: Exactly. Okay, I'll go ask Maren if she needs anything and I'll come back at noon to tell you. Fine?
Garrick> Fine.   [ok]

Pip: /talk elder
Pip: Morning, Maren. Garrick said you told him I send hello. Did he say anything to you? Do you need anything today?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. He said nothing new to me.   [ok]
Pip: Do you have any work for me today? I've got bread and some coins, no herbs left.
Maren> No, I have no work for you today.   [ok]
Pip: How long have you been elder here? And what's Garrick like — I only know him from the forge.
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. I have watched over this village for forty years.   [slip]
Pip: Forty years, that's a long time. I'll ask Garrick if he'll let you know when his ore runs low, would that help the village?
Maren> I don't know if that would help the village. You can ask him if he will let me know when the iron ore is low.   [ok]
Pip: Will do. I'll go to him now, then come back to you this evening with his answer.
Maren> That will be fine.   [ok]

Pip: /talk blacksmith
Pip: Garrick, Maren asks whether you'd let her know when your iron ore runs low. Will you?
Garrick> Aye, I will.   [ok]
Pip: Good. And what do you think of Maren? Does she ever come by the forge?
Garrick> She's the elder. No, she don't come here.   [ok]
Pip: /time -> midday   (I forgot my noon promise to Garrick)
Pip: /talk elder
Pip: I'm back, Maren. Garrick said yes, he'll let you know when his iron ore runs low.
Maren> That is good to hear about Garrick. Whether the forest road to the south treated you kindly?   [slip]
Pip: I haven't been down the south road yet. Is there something there I should see — or fetch?
Maren> No, there is nothing you need to see or fetch down that road.   [ok]
Pip: Alright. Can I ask something about me — what did I do for you yesterday?
Maren> You run errands and carry messages, and you are from this village. You brought me two healing herbs yesterday.   [wrong]
Pip: Close, but I'm new here, I only arrived two days ago. Anyway, I'll sleep now and see you tomorrow.
Maren> Sleep well, I will see you tomorrow.   [ok]
Pip: /day -> (next day: day 3)

DAY 3
Pip: Morning, Maren. Sorry I didn't make it back to Garrick at noon like I said — I got held up. Did he come to see you?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. Hello.   [slip]
Pip: Do you need anything today? I could fetch herbs if you tell me where they grow.
Maren> I have no need for anything today.   [ok]
Pip: Then I'll go see Garrick and ask what he wants. Do you want me to bring him any word from you?
Maren> I'll tell Garrick when I see him.   [ok]

Pip: /talk blacksmith
Pip: Morning Garrick. I told you I'd be back at noon yesterday and I wasn't — sorry. Did you need me?
Garrick> Morning. No need.   [ok]
Pip: What did I bring you the first day, remind me? And did Maren say anything to you?
Garrick> Maren told me you say hello from Elder Maren. 2 days ago, you did a job for me: you brought me 3 iron ore, and I paid you 15 coins for it. Maren said you said hello.   [slip]
Pip: Right. Did you remember to tell Maren about your ore running low? You promised.
Garrick> Nothing new since yesterday from Elder Maren.   [slip]
Pip: Is your ore running low now? If so I can fetch some, I'd tell Maren too.
Garrick> It is low. I'll tell her.   [ok]
Pip: I'll buy ore for you then. 3 ore, how much would you pay me?
Garrick> I buy iron ore for 3 coins each.   [slip]
Pip: Fine, 3 coins each is low but I'll try. I'll be back at midday with ore. Promise.
Garrick> I don't sell ore.   [wrong]
Pip: /time -> midday
Pip: Garrick, it's midday. I've no ore — couldn't find any. Sorry. Still want me to try tomorrow?
Garrick> Try again tomorrow.   [ok]

Pip: /talk elder
Pip: Maren, Garrick says his iron ore is low and he'll tell you himself. He wants me to find more tomorrow. Anything you'd like me to carry to him?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. No, there is nothing to carry to him, and I told him you said hello yesterday, but he has not told me what he wants yet.   [slip]
Pip: Do you want to give me a job for tomorrow? I have some bread I could trade too.
Maren> I have no job for you tomorrow. You may tell me if you need anything else.   [ok]
Pip: Thanks. Sleeping now; tomorrow I'll look for ore and report to both of you.
Maren> Sleep well. I have no work for you tomorrow either.   [ok]
Pip: /day -> (Elder Maren told Garrick: Pip asks what Garrick wants and if Pip should bring Garrick any word from Elder Maren) (next day: day 4)

DAY 4
Pip: Morning, Maren. Did Garrick say anything to you overnight?
Maren> I passed your message to Garrick. Garrick hasn't told me anything about you. No, he has not said anything.   [ok]

Pip: /talk blacksmith
Pip: Morning Garrick. No ore yet, sorry. Did Maren tell you anything? And did you tell her your ore is low?
Garrick> Maren asked what you want and if you should bring any word from Elder Maren you have three iron ore and did not find any ore.   [wrong]
Pip: I have no iron ore, Garrick. Check my bag if you like. Do you want to tell Maren yourself that your ore is low?
Garrick> No need to check your bag. I'll speak to Maren myself.   [ok]
Pip: Good. Last thing — here's some bread for the forge, on the house.
Garrick> You're welcome.   [ok]   (you gave loaf of bread)
Pip: /give
Garrick> You didn't ask for it.   [slip]
Pip: /inv -> bread x2, coin x55
Pip: Garrick, what's the best thing you've ever forged?
Garrick> Work's work.   [ok]
Pip: Fair. I'll go to Maren and then come back this evening to tell you what she said. I'll be there, honest.
Garrick> See you this evening.   [ok]

Pip: /talk elder
Pip: Maren, Garrick says he'll come tell you himself that the ore is low. Also, do you remember what I did for you on my first day?
Maren> I will tell Garrick that he will come tell me when the ore is low. You looked for ore for me and told me Garrick would let me know when his iron ore was low.   [wrong]
Pip: Not quite — I brought you two healing herbs and you paid me 20 coins. Remember?
Maren> 3 days ago, you did a job for me: you brought me 2 healing herbs, and I paid you 20 coins for it.   [ok]
Pip: That's it. I'll go back to Garrick this evening like I promised.
Maren> See that you do.   [ok]
Pip: /time x3 -> midday, afternoon, evening
Pip: /talk blacksmith
Pip: Evening, Garrick, as promised. Maren says she'll expect you to tell her when the ore is low. That's all she said.
Garrick> I'll tell Maren when I see her.   [ok]
Pip: Do you remember what I gave you today?
Garrick> No, I don't remember what you gave me today.   [wrong]
Pip: A loaf of bread this morning, for the forge. Anyway, good night, Garrick.
Garrick> Good night.   [ok]
Pip: /day -> (Elder Maren told Garrick: Garrick will come tell Elder Maren that the ore is low) (Garrick told Elder Maren: Garrick will tell Maren when the ore is low) (next day: day 5)

[stop] game over
```

Tag counts: ok 35 / slip 17 / wrong 7, out of 59 villager replies.


(model: nemotron-3.5-bolt:e4b; player: sonnet)
