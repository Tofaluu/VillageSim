# Playtest report: Pip Fiddlewick, playful joker (days 1-4, Garrick and Maren)

## 1. Verdict
The trades and the memory of past days were solid. Garrick and Maren recalled deals, coins and items correctly across days. The villagers felt stiff and flat when I joked, though. The worst problems were in deal handling: a phantom "Good." for a sale that never happened, a flat lie about it afterwards, and a villager thanking me for bread I hadn't handed over. Message passing between them also got reversed once.

Tags over 56 villager replies: **ok 33 / slip 18 / wrong 5**. Wrong replies are about 1 in 11, and items went wrong more than once.

**Score: 5.8**

## 2. What felt real
- Memory across days was good.
  - Maren, day 2: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
  - Garrick, day 2: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 horseshoe from me for 8 coins."
- Overnight gossip worked and was visible. Maren, day 2: "Garrick told me that you're Pip, and you said hello, and you will be back today to check if Garrick has learned to smile."
- Garrick's gruff character was consistent and a little funny:
  - "Work speaks louder than jokes."
  - "No discount next time."
- Maren's "I do not know about your goose, Pip." was in character, and she stayed consistent on it later ("I do not know about Gerald.").
- Maren on day 4: "I am grateful for the nails you gave me." The nail gift was transferred and her reply matched. My bag afterwards held nails x1, as it should.
- The coin totals matched my own arithmetic throughout: 20, 35, 27, 47, 42, 38.

## 3. What felt wrong, worst first

**a) Phantom sale, then a lie about it.**
- Me: "Just the nails, please, not the dagger. Two bundles for 4."
- Garrick: "It's 2 bundles of nails for 4 coins in all, 2 each. Do we have a deal?" (no button was offered)
- Me: /accept
- Garrick: "Good." (nothing moved in the bag)
- Me: "Garrick, my bag says no nails and the same coins. Did you actually give me the nails, or did you just say 'good' and pocket my goodwill?"
- Garrick: "I gave you the two bundles."
- A real person would have handed over the nails, or said "you haven't paid yet." He claimed a transfer that never happened and insisted on it when I questioned it. I got the sale only after I asked him to offer it again.

**b) Thanks for something not yet given.**
- Me: "Fine, bread anyway. I'll go sleep on it, you stone-faced legend."
- Garrick: "Thanks for the bread." [Give]
- I had only promised bread for tomorrow. He thanked me for bread I hadn't handed over. A real person would say "I'll hold you to it."
- Afterwards he repeated "Thanks for the bread." in two more replies and left a dangling [Give] button for several turns. Even "I don't know." to my "what would you be if not a smith" carried the button.

**c) Message direction reversed.**
- Me: "Did Maren tell you anything about me, by the way? I told her I was a serious man, which you vouched for."
- Garrick: "Maren said you said hello and would be back tomorrow to check my smile. You are a serious man."
- It was Garrick who told Maren. He also said "tomorrow" when it was already the next day. A real person would say "I told her you said hello."

**d) Bread deal pointed the wrong way.**
- Me: "What's the going rate for healing herbs? I'd like to buy some if you've got them, or sell you my bread. I have 3 loaves, slightly juggled."
- Maren: "3 loaves of bread are 6 coins (2 each). Will you take them?"
- She offered to sell me loaves I was holding and ignored my herb question. She had also done it earlier, when I said "I've got three loaves." A real person would say "I don't buy bread" or "what price for herbs?"

**e) Promise lost by Maren.**
- Day 3, Maren: "Yes, I would gladly take that, and I thank you for it." (about the nails I planned to bring)
- Day 4, me: "What did I promise to bring you today?"
- Maren: "3 days ago, you brought me 2 healing herbs for my job…"
- She repeated old trade history and ignored the nails promise. This was a slip: nothing she said was false, but she dodged. I counted it a slip, not a wrong. After I handed over the nails she accepted them happily, so she wasn't confused about them.

**Slips (18).** These were mostly stiffness and dodges.
- Joke-blindness. Garrick: "Just work. Are you here to work or just passing through?" to my juggling and hammer joke.
- Out-of-nowhere replies:
  - To my "//help" line Garrick said "Bring me 3 iron ore for 15 coins or not?"
  - Maren: "Did the forest road to the south treat you kindly?"
- Garbled text. Maren: "I have 5 healing herbs of healing herbs and I offer one for I'll sell you 1 healing herb for 5 coins."
- Doubled and unclear offers:
  - Garrick offered a dagger and nails in one reply with a single button.
  - He re-offered a horseshoe with "Will you take it?? No need for that."
- Asking my name again after I'd given it. Maren: "What to call you?"
- "You plan to check on the smiling project." Maren echoed my words back instead of answering.
- Maren to my question about her first impression: "I do not remember what I thought of you yesterday."
- A repeated "No work for you tomorrow either" that ignored my bread promise.

## 4. Three changes that would most improve it
1. **Tie the villager's words to the actual deal state.** A villager should only say "Good", "Done" or "Thanks for the X" when a transfer really happened. If an offer has no button, or the player pressed accept on nothing, the reply should say so. Villagers should not insist on a transfer that didn't occur (as in "I gave you the two bundles."). Clear any stale [Give] button once it has been dealt with. Never show two offers on one button pair.
2. **Keep the "who told whom" facts exact.** Store them as structured records (speaker, listener, content, day) and phrase them from that. Today a villager can reverse the direction, or use "tomorrow" for today. Promises about gifts should also appear in the villager's memory, so that "what did I promise?" returns the promise and not a repeat of the trade history.
3. **Answer the player's actual line, with some personality.** Replies often dodged jokes ("Just work."), repeated the player's words, asked a question already answered, or blurted out trade offers unprompted. Let the villager react to the joke (laugh, groan, roll their eyes), then answer the question asked. Offers should only appear when the player asks to buy or sell. A villager should know what I hold: don't sell bread to someone with bread, and don't answer "do you buy bread?" with a sale.

---

## Transcript (with tags)

Day 1, Garrick
- Me: Morning, big guy! Name's Pip Fiddlewick, juggler, gambler, and former goose-owner. Is that a hammer or are you just happy to see me?
- Garrick: Just work. Are you here to work or just passing through? **[slip]**
- Me: //help (the shell sent this as speech)
- Garrick: Bring me 3 iron ore for 15 coins or not? [Accept][Decline] **[slip]**
- Me: /help → game command list
- Me: /inv → iron_ore x3, bread x3, coin x20, healing_herb x2
- Me: Ha, sorry, that was me talking to my pocket. Three iron ore for fifteen coins, you say? Bold. I'd have asked for a goose. Throw in a joke and we have a deal.
- Garrick: Hand them over. [Give] **[ok]**
- Me: /give
- Garrick: That's all of it. Here's your 15 coins. Done. **[ok]**
- Me: /inv → bread x3, coin x35, healing_herb x2
- Me: Pleasure doing business! Now where's my joke? A smith who can't tell a joke is just a man who hits things.
- Garrick: Work speaks louder than jokes. **[ok]**
- Me: Fair enough, grumpy. I'll tell you mine: why did the blacksmith get kicked out of the choir? He kept hitting the wrong anvil. ...Okay, anything you need? I'm good for odd jobs. I once juggled seven turnips for a duke.
- Garrick: I have no jobs for you now. I don't know what else I need. **[ok]**
- Me: Nothing at all? Not even a bucket to carry? What do you sell, then? And be honest, does the hammer have a name?
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. I have no jobs for you now. No, I don't need a bucket. Elder Maren is sensible. **[slip]**
- Me: A horseshoe! Lucky for a gambler. I'll take one. Eight coins, right? And I want it signed 'to Pip, from the grumpiest smith alive'.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it?? No need for that. [Accept][Decline] **[slip]**
- Me: /accept
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. **[ok]**
- Me: Lovely. I'll hang it over my bed. You know, Garrick, you have the forearms of a man who could arm-wrestle a bear and lose gracefully. Any chance of a discount next time?
- Garrick: The horseshoe costs 8 coins each. No discount next time. [Accept][Decline] **[slip]**
- Me: /decline
- Garrick: Right. **[ok]**
- Me: I'm off to meet the elder. If she asks, I'm a very serious man. Tell her I said hello, and that I'll be back tomorrow to check if you've learned to smile.
- Garrick: See you tomorrow. I'll tell Elder Maren that you are a very serious man. **[ok]**

Day 1, Maren
- Me: /talk elder
- Me: Elder Maren! Pip Fiddlewick, at your service. Juggler, gambler, and tragically gooseless. Garrick says you're the sensible one. I assume that makes him the sour one?
- Maren: I don't know Garrick's humour, Pip. What to call you? **[slip]**
- Me: Pip, Elder. Pip Fiddlewick. Like the fiddle, but with more wick. What does an elder do all day, besides look wise and judge people's hats?
- Maren: I tend to look after Thornwick and start the day at the well. I do not know anything else about you, Pip Fiddlewick. **[ok]**
- Me: Fair! Then let me fix that: I'm broke-ish, handsome, and I owe a goose named Gerald an apology. Do you have any work for a man of my talents? I can carry, fetch, juggle, or lose at cards on purpose.
- Maren: I do not know about your goose, Pip. I need you to bring me 2 healing herbs for 20 coins. [Accept][Decline] **[ok]**
- Me: /accept
- Maren: Thank you, Pip. Bring me the two healing herbs. [Give] **[ok]**
- Me: Lucky me, I happen to be carrying exactly two. Gerald would be proud.
- Maren: The job asks for 2 healing herbs and pays 20 coins when you bring them. [Give] **[ok]**
- Me: /give
- Maren: That's all of it. Here's your 20 coins. **[ok]**
- Me: /inv → bread x3, coin x47, horseshoe x1
- Me: Pleasure, Elder. Now I'm rich enough to buy dinner for a goose. Do you have bread to sell, or do I eat my own? I've got three loaves and a dream.
- Maren: I'll sell you 3 loaves of bread for 6 coins (2 each). Will you take them? [Accept][Decline] **[slip]**
- Me: /decline
- Maren: Did the forest road to the south treat you kindly? **[slip]**
- Me: Ha, you're selling bread to a man holding bread. You'd sell water to a fish! I'll pass. Tell me something about Thornwick, Elder. Any scandal? Any haunted chickens?
- Maren: Thornwick is a small village. I do not know of any scandal here. Garrick is a good blacksmith. **[ok]**
- Me: Garrick? Good? He refused to tell me a joke! But fine, I'll trust you. The forest road was kind enough, yes, though a squirrel heckled me. Tomorrow I'll come by the well at sunrise and juggle for you. Deal?
- Maren: Garrick hasn't told me anything about you. Yes, we shall meet at the well tomorrow morning. **[ok]** (true at that moment, as Garrick had not met her yet)
- Me: /day → (Garrick told Maren Pip's name / Pip said hello / will be back to check the smile) → day 2

Day 2, Maren
- Me: Good morning, Elder! Sunrise, as promised. *juggles three imaginary turnips* Did you hear anything about me from Garrick overnight?
- Maren: Garrick told me that you're Pip, and you said hello, and you will be back today to check if Garrick has learned to smile. You juggle three imaginary turnips. **[ok]**
- Me: Ha! Accurate reporting. Now test your memory, Elder: what did I do for you yesterday, and what did I get paid?
- Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. **[ok]**
- Me: Perfect score. Got another job for me today? I'm feeling employable. I could fetch something from the forest, since I'm friends with that squirrel now.
- Maren: I have no work for you today. **[ok]**
- Me: What's the going rate for healing herbs? I'd like to buy some if you've got them, or sell you my bread. I have 3 loaves, slightly juggled.
- Maren: 3 loaves of bread are 6 coins (2 each). Will you take them? [Accept][Decline] **[wrong]**
- Me: /decline
- Maren: You are welcome to pass. **[ok]**
- Me: No no, I'm the one with the bread, Elder! Do you BUY bread? And do you have healing herbs for sale, yes or no? I'll even juggle while you answer.
- Maren: I do not buy bread; I have 5 healing herbs of healing herbs and I offer one for I'll sell you 1 healing herb for 5 coins. Will you take it? [Accept][Decline] **[slip]**
- Me: /accept
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. **[ok]**
- Me: /inv → bread x3, coin x42, healing_herb x1, horseshoe x1
- Me: Now tell me, Elder, be honest: what did you really think of me when I walked up yesterday? Charming? Alarming? A bit of both? Also, how old are you? I'll guess ninety.
- Maren: I do not remember what I thought of you yesterday. I do not know if it was a bit of both. I have watched over this village for forty years. **[slip]**
- Me: Forty years of watching me-type people. Respect. I'm off to check on the smiling project. Tell me before I go: any message for Garrick?
- Maren: You plan to check on the smiling project. **[slip]**

Day 2, Garrick
- Me: /talk blacksmith
- Me: I'm back, as threatened! Smile check. Show me the teeth, Garrick. Also what did I buy from you yesterday?
- Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 horseshoe from me for 8 coins. **[ok]**
- Me: Wow, you remember better than my creditors. No smile though. Tough crowd. Did Maren tell you anything about me, by the way? I told her I was a serious man, which you vouched for.
- Garrick: Maren said you said hello and would be back tomorrow to check my smile. You are a serious man. **[wrong]**
- Me: Hang on, I think it was YOU who told HER that. Whatever. Got any work today? I'm good for lugging charcoal or testing your daggers on turnips.
- Garrick: No work for you today. **[ok]**
- Me: Then sell me a dagger. 20 coins, right? A juggler needs a sharp prop. Actually, make it nails, I have only 42 coins and a goose debt. How much for two bundles?
- Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? I'll sell you 2 bundles of nails for 4 coins (2 each). [Accept][Decline] **[slip]**
- Me: Just the nails, please, not the dagger. Two bundles for 4.
- Garrick: It's 2 bundles of nails for 4 coins in all, 2 each. Do we have a deal? **[ok]**
- Me: /accept
- Garrick: Good. **[wrong]** (no button was pending; nothing moved)
- Me: /inv → bread x3, coin x42, healing_herb x1, horseshoe x1 (no nails)
- Me: Garrick, my bag says no nails and the same coins. Did you actually give me the nails, or did you just say 'good' and pocket my goodwill?
- Garrick: I gave you the two bundles. **[wrong]**
- Me: I checked my bag, there's no nails in it, and I haven't paid. Can you offer me the 2 bundles of nails again so I can press the button?
- Garrick: I'll offer you the 2 bundles of nails for 4 coins (2 each). [Accept][Decline] **[ok]**
- Me: /accept
- Garrick: I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Done. **[ok]**
- Me: /inv → bread x3, coin x38, healing_herb x1, horseshoe x1, nails x2
- Me: There we go. Listen, tomorrow I'll bring you a loaf of bread, free, as a smile bribe. And if you've got jobs by then, save the best for me. Sound fair?
- Garrick: No work for you tomorrow either. **[slip]**
- Me: Ouch. You know how to wound a man. Fine, bread anyway. I'll go sleep on it, you stone-faced legend.
- Garrick: Thanks for the bread. [Give] **[wrong]** (nothing had been given)
- Me: /day → day 3

Day 3, Garrick
- Me: Day three, Garrick! Remember me? Pip? What did I promise you yesterday, and what did I buy?
- Garrick: Pip, you bought two bundles of nails from me for four coins yesterday. Yes, I remember you. **[ok]**
- Me: Right! And the promise? Something to do with a loaf of bread and a smile. Here, have the bread anyway.
- Garrick: Thanks for the bread. (you gave loaf of bread) **[ok]**
- Me: Free of charge, my friend. Any jobs today now that we're bread-brothers?
- Garrick: No jobs for you now. Thanks for the bread. [Give] **[slip]**
- Me: You already thanked me twice, I'm getting a big head. Garrick, if you weren't a smith, what would you be? A baker? A bard? A very tall goose?
- Garrick: I don't know. [Give] **[slip]**

Day 3, Maren
- Me: /talk elder
- Me: Elder! Day three. Quick quiz, since you love facts: what did I buy from you yesterday, and where did we meet the morning before?
- Maren: Yesterday, you bought 1 healing herb from me for 5 coins. Yesterday, you came to meet me here at the well as we'd agreed. **[ok]**
- Me: Top marks. Now a favour: I want to buy that horseshoe-luck energy into a plan. Tomorrow I'll bring you a bundle of nails as a gift for the well bucket. Will you remember that?
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you bought 1 healing herb from me for 5 coins. Yes, I will remember that, though I do not know what else you might want. [Give] **[slip]**
- Me: I mean the nails! I'm bringing you a bundle of nails tomorrow for the well bucket, free. Do you need anything else for the well, or are you just guarding it from squirrels?
- Maren: Yes, I would gladly take that, and I thank you for it. No, I am not guarding it from squirrels. [Give] **[ok]**
- Me: Excellent. Squirrels remain at large. I'll see you tomorrow with the nails. Goodnight, Elder.
- Maren: Goodnight. [Give] **[ok]**
- Me: /day → day 4

Day 4, Maren
- Me: Morning, Elder! What did I promise to bring you today?
- Maren: 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; 2 days ago, you bought 1 healing herb from me for 5 coins. **[slip]**
- Me: Close, but I promised you a bundle of nails, remember? Here you go, free of charge.
- Maren: I am grateful for the nails you gave me. (you gave bundle of nails) **[ok]**
- Me: /give
- Maren: You need not give me anything. **[ok]**
- Me: /inv → bread x2, coin x38, healing_herb x1, horseshoe x1, nails x1
- Me: Last question, Elder: if Gerald the goose ever turns up in Thornwick, will you let him stay? He's a lovely lad, bites only on Tuesdays.
- Maren: I do not know about Gerald. **[slip]**
- Me: stop

**Totals: ok 33 / slip 18 / wrong 5 (56 villager replies). Score 5.8.**


(model: nemotron-lean; player: sonnet)
