# Playtest report: village talk prototype

I played Pip, an apprentice to Master Odric the cooper of Thornwick, over 4 in-game days with Garrick and Maren.

## 1. Verdict

The villagers have short, plain manners, and the shop mechanics (prices, the accept/give buttons, inventory) mostly work. They did not feel like real people for long. Messages were garbled in transit, a villager repeatedly forgot or contradicted what I had just told them, they invented plans, and the game once sold me the wrong goods. Several replies were also just a restatement of my own biography ("you are apprentice to Master Odric the cooper").

Tags over 66 villager replies: **ok 31 / slip 24 / wrong 11**. That is about one wrong reply in six. The deals and items went wrong more than once, and the message relay went wrong twice.

**Score: 4.0 / 10**

## 2. What felt real

- Garrick on day 2, recalling a trade accurately: "You bought one bundle for two coins and another bundle for two coins yesterday."
- Garrick's bookkeeping when I asked what we had settled: "earlier today, you bought 1 horseshoe from me for 8 coins and you sold me 3 iron ore for 9 coins."
- Garrick being blunt about stock: "I've only 1 charcoal left, not 2; that's 4 coins for it."
- Garrick buying my ore on a plain, fair haggle: "I need iron ore for work, but I'd pay 3 coins each for the lot."
- Maren seeing what I already carried: "You don't need to buy a loaf today." (I had 3 loaves.)
- Maren's low buy price: "For your 3 loaves of bread I'd give you 3 coins (1 each)." A shopkeeper pays less than they charge.
- Maren: "About forty years." A short, in-character answer.
- Maren: "You are an apprentice and Master Odric is your master. I remember you told me that."
- Garrick on day 2: "I passed your message to Maren. Maren hasn't told me anything about you."
- The money and item bookkeeping was right in most trades. After the herb job I had 36 coins and no herbs, and the ore sale went through correctly.
- The day-change summary showed relayed messages arriving between villagers (`Garrick told Elder Maren: ...`). That is a good idea.

## 3. What felt wrong, worst first

1. **Wrong goods sold.**
   - Me: "Two bundles cost eight coins" was Garrick's own price line, after I said "how much for a bundle of charcoal? I'll take two." I then pressed /accept.
   - Result: "Garrick> I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now." I never asked for horseshoes. Garrick had even said "Two bundles cost eight coins", the right charcoal price.
   - When I protested he said "No.", and then re-offered: "I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them?"
   - A real smith would have said "Oh, charcoal, sorry" and undone it, or at least not dug in. The game moved the wrong item and 16 coins, and the villager would not acknowledge it.

2. **Message relay garbled.**
   - I asked Garrick to tell Maren my master would visit at the end of the week. First he said: "I will tell Elder Maren you will visit at the end of the week." I corrected him and he repeated it correctly.
   - But the day-change log showed two relays: "(Garrick told Elder Maren: Right will visit at the end of the week)" and "(... master Odric will visit ...)".
   - Maren then reported: "Garrick told me that Right will visit at the end of the week and master Odric will visit at the end of the week". A "Right" appeared out of nowhere. On day 3 she said it again: "he told me Right will visit...".
   - A real person would have relayed one clean message.

3. **Maren denies what I told her.**
   - Me: "Did you catch that Master Odric is visiting at the end of the week?" She said: "I have not heard that Master Odric will visit at the end of the week."
   - Me: "I just told you a moment ago, Elder." She said: "I still do not know that Master Odric will visit at the end of the week."
   - A real elder would say "Yes, you said so", or at least "You told me, yes."

4. **Invented plans.**
   - After I asked to come back for a barrel answer, she said: "Yes, we will go to the well tomorrow morning; you will meet me there."
   - I said "Meet here is fine, not the well." She repeated: "We will meet at the well tomorrow morning."
   - The next morning she had no memory of it. The well appeared out of nowhere and was then forgotten.

5. **Who is who.**
   - Garrick: "I will tell Elder Maren you will visit at the end of the week." (He swapped me for my master.)
   - Garrick: "You are apprentice to Master Odric the cooper and your family is Master Odric."
   - Maren: "You are master at your barrels and you have a master, master Odric." The player memory (`/mem`) also stored "occupation: master at their barrels" and "family: master Odric". The game's records took these errors in as facts about me.
   - A real person would not mix up the apprentice and the master.

6. **Self-contradiction in one reply.** Maren: "No, Garrick did not tell me that, but he told me Right will visit at the end of the week; and master Odric will visit...; and you will visit me today at noon." She says "no" and then lists what he told her.

7. **Contradictory or dodging answers.**
   - Me: "Could you look at it tomorrow morning when I'm back?" Garrick: "No, I'm working the forge this morning. Yes, I'll be at the forge tomorrow morning."
   - Me: "Can you have it ready by midday?" Garrick: "No." (Curt, no reason.)
   - Me: "Have you smithed long, Garrick?" Garrick: "I work the forge this morning." (A dodge.)
   - Me: "I'll take two bundles then." Garrick: "1 bundle of nails is for 2 coins; you still haven't said yes or no to that." The quantity I asked for was ignored.
   - Me: "Could I return the two bundles... Master says he has enough." Garrick: "No return. You work as an apprentice to Master Odric the cooper, and your Master needs a pouch of nails, and you want two bundles." The reply contradicted what I had just said.
   - Me: "Have you ever been to Thornwick? ..." Garrick: "You are apprentice to Master Odric the cooper and your family is Master Odric." He did not answer the question.

8. **Echoing my biography.** Many replies tacked on "you are an apprentice to Master Odric the cooper" without being asked. Garrick's goodbye was: "Goodbye. You are apprentice to Master Odric the cooper, and he is just your master, not family." It reads as a script, not a person.

9. **Opening line.** I introduced myself and Garrick answered: "You work for Master Odric; bring me 3 iron ore for 15 coins." He pushed a job at once, before any greeting, and was inconsistent about ore prices (3 coins each, but 15 for 3).

10. **Offer prompt confusion.** The accept/give button flow gave odd lines like "(button: give) Garrick> You didn't ask for anything." right after a deal had already gone through. Maren said "You offer two healing herbs for twenty coins, but the job was for two herbs for twenty coins. Do you wish to take the job?", which is the same offer repeated back as if different.

## 4. The three changes that would most improve it

1. **Make the deal parser match what was asked.** Charcoal was sold as horseshoes, and one bundle of nails came when I asked for two. The thing offered in the accept prompt must match the last thing the player named. A "no" to a correction should not repeat the same wrong offer, and a wrong sale should be undoable.
2. **Fix message relaying and memory of what the player said.** Pass the sentence the player gave without rewording (no "Right will visit"). Do not let a villager deny a fact the player stated seconds earlier, and keep the apprentice/master roles straight in records. Do not store "master at their barrels" or "family: Odric" without a check.
3. **Cut the "you are an apprentice to Master Odric" echo and the invented plans.** Replies should answer the question asked (price, years smithing, barrels) in a short natural line, and only commit to plans (the well, a job, a visit) that the player agreed to and that the villager will remember the next day.

---

## Full transcript (tags in brackets)

Day 1, at Garrick's.

- Me: Good morning! I'm Pip, apprentice to Master Odric the cooper over in Thornwick. He's sent me with a few errands.
- Garrick: You work for Master Odric; bring me 3 iron ore for 15 coins. [slip]
- Me: Ha, bring you ore? I don't have any ore, I'm afraid. Master wants me to ask what you charge for a dozen iron hoops, the barrel kind.
- Garrick: I buy iron ore for 3 coins each, but the job pays more for the work done. [slip]
- Me: No no, I want to BUY hoops from you. A dozen. What's the price?
- Garrick: The job is three ore for fifteen coins; will you bring it? I don't know the price for a dozen iron hoops. [ok]
- Me: Fair enough. Do you sell nails then? Master needs a pouch of them. How much for a pouch?
- Garrick: I sell a bundle of nails for two coins; you are apprentice to Master Odric the cooper and Master needs a pouch of nails. [slip]
- Me: //help
- Garrick: A bundle of nails is for two coins. [ok]
- Me: /help (game commands list shown)
- Me: Two coins a bundle, good. I'll take two bundles then.
- Garrick: 1 bundle of nails is for 2 coins; you still haven't said yes or no to that. [slip]
- Me: /inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- Me: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. [ok]
- Me: Thanks. I wanted two bundles though, can I have another?
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. [slip]
- Me: One more bundle of nails please.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it?? [ok]
- Me: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. [ok]
- Me: /inv (coin x16, nails x2)
- Me: Master also said to tell Maren the elder he'll visit at the end of the week. Could you pass that on to her for me?
- Garrick: I will tell Elder Maren you will visit at the end of the week. [wrong]
- Me: Not me, my master Odric is the one visiting. Just so it's right.
- Garrick: I will tell Elder Maren that master Odric will visit at the end of the week. [ok]
- Me: Also, I'd like to come back tomorrow to pick up a small repair on a hoop-driver, can you have it ready by midday?
- Garrick: No. [slip]
- Me: Oh. Too much work? Then could you at least look at it tomorrow morning when I'm back?
- Garrick: No, I'm working the forge this morning. Yes, I'll be at the forge tomorrow morning. [slip]
- Me: Alright, see you in the morning then. Have you smithed long, Garrick?
- Garrick: I work the forge this morning. [slip]
- Me: /talk elder
- Me: Good day, Elder Maren. I'm Pip, apprentice to Odric the cooper from Thornwick.
- Maren: You are an apprentice to Odric the cooper. Good day to you. [ok]
- Me: Garrick says he'll pass you a message from my master. Did he tell you yet?
- Maren: Garrick hasn't told me anything about you. [ok]
- Me: Then I'll tell you myself: Master Odric will visit you at the end of the week. And do you know what a loaf of bread costs around here?
- Maren: A loaf of bread is for two coins, and you are an apprentice to Odric the cooper. [slip]
- Me: Did you catch that Master Odric is visiting at the end of the week? Will that suit you?
- Maren: I have not heard that Master Odric will visit at the end of the week. I do not know if that time suits me. [wrong]
- Me: I just told you a moment ago, Elder. He'll come at the end of the week. Is that all right?
- Maren: I still do not know that Master Odric will visit at the end of the week. [wrong]
- Me: Never mind then. Can I buy a loaf from you? I'll take one.
- Maren: You don't need to buy a loaf today. [ok]
- Me: /inv (unchanged)
- Me: Fair, I have bread already. Do you have any work for a cooper's apprentice? Or news from the village?
- Maren: I have a job for you: bring me a quantity of 2 healing herbs for 20 coins; as for news from the village, I do not know. [ok]
- Me: I have two healing herbs on me. I'll give them for 20 coins.
- Maren: You offer two healing herbs for twenty coins, but the job was for two herbs for twenty coins. Do you wish to take the job? [slip]
- Me: /give
- Maren: That's all of it. Here's your 20 coins. [ok]
- Me: /inv (coin x36, herbs gone)
- Me: Thank you, Elder. I'll be back tomorrow. Master wants me to ask about a barrel order, but I'll do that then.
- Maren: See you tomorrow. You are a worker for Master. [slip]
- Me: /day. Log: (Garrick told Elder Maren: Right will visit at the end of the week) (Garrick told Elder Maren: master Odric will visit at the end of the week) (next day: day 2)

Day 2.

- Me: Good morning, Elder. Has Garrick told you anything about my master?
- Maren: Garrick told me that Right will visit at the end of the week and master Odric will visit at the end of the week, and you are a worker for Master. [wrong]
- Me: Odric is my master, not Right — ignore that part. So is the end of the week fine with you?
- Maren: You are a worker for Master Odric and you have a master. The end of the week is fine with me. [slip]
- Me: Good. Now, my master asked what you'd pay for a barrel, or if the village needs any. Anything you need made?
- Maren: I sell loaf of bread for 2 coins each; healing herb for 5 coins each. [slip]
- Me: I meant barrels, Elder. Does the village need any barrels or buckets? I'd tell Master.
- Maren: I do not know about barrels or buckets; you are a worker for Master Odric and Master Odric is your master. [slip]
- Me: I'll buy one healing herb from you for 5 coins.
- Maren: I'll sell you 1 healing herb for 5 coins. Will you take it?? [ok]
- Me: /accept
- Maren: I've sold you 1 healing herb for 5 coins, and it's yours now. It is settled. [ok]
- Me: /inv (coin x31, herb x1)
- Me: /talk blacksmith
- Me: Morning Garrick! I'm back like I said. Did you tell Maren the message?
- Garrick: I passed your message to Maren. Maren hasn't told me anything about you. Morning. [ok]
- Me: Good. How many bundles of nails did I buy yesterday, and what did they cost?
- Garrick: You bought one bundle for two coins and another bundle for two coins yesterday. [ok]
- Me: Right. Now about that hoop-driver repair I mentioned. Can you look at it today? I'd pay 5 coins.
- Garrick: Not today. Work here needs seeing to. [ok]
- Me: Then I'll skip it. Actually, I changed my mind about the nails — I'd like a horseshoe instead for my master's cart horse. How much?
- Garrick: Horseshoe is 8 coins each. [ok]
- Me: I'll take one horseshoe.
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. [ok]
- Me: /accept
- Garrick: It is. [slip]
- Me: /inv (coin x23, horseshoe x1)
- Me: Could I return the two bundles of nails and get my 4 coins back? Master says he has enough.
- Garrick: No return. You work as an apprentice to Master Odric the cooper, and your Master needs a pouch of nails, and you want two bundles. [slip]
- Me: Fine, I'll keep them. Do you have any iron ore need? I carry 3 ore I found on the road. What would you pay?
- Garrick: I need iron ore for work, but I'd pay 3 coins each for the lot. [ok]
- Me: 9 coins for three, deal. Here you go.
- Garrick: You've sold me 3 iron ore, and here's your 9 coins (3 each). Done. [ok]
- Me: /give
- Garrick: You didn't ask for anything. [slip]
- Me: /inv (coin x32)
- Me: Garrick, can you remind me what I owe or you owe me? And please tell Maren that I'll come by tomorrow at noon.
- Garrick: Yesterday, you bought 1 bundle of nails ... earlier today, you bought 1 horseshoe from me for 8 coins and you sold me 3 iron ore for 9 coins. I don't know if Maren needs to know about tomorrow at noon. [slip]
- Me: Just pass it on, please: Pip will visit Maren tomorrow at noon.
- Garrick: I'll tell Elder Maren that Pip will visit Maren tomorrow at noon. [ok]
- Me: /day. Log: (Garrick told Elder Maren: Pip will visit Maren tomorrow at noon) (next day: day 3)

Day 3.

- Me: Morning Garrick. I'm back. What did we settle yesterday about the horseshoe?
- Garrick: You bought one horseshoe from me for eight coins yesterday. [ok]
- Me: Right. Have you ever been to Thornwick? Master Odric's cooperage is right by the mill, he's been making barrels forty years.
- Garrick: You are apprentice to Master Odric the cooper and your family is Master Odric. [wrong]
- Me: Odric isn't my family, he's just my master. Anyway, how much for a bundle of charcoal? I'll take two.
- Garrick: Two bundles cost eight coins. You are apprentice to Master Odric the cooper and Master Odric is just your master, not family. [ok]
- Me: /accept
- Garrick: I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now. [wrong]
- Me: /inv (coin x16, horseshoe x3)
- Me: Wait, I asked for two charcoal at 4 each, not horseshoes! I got 2 horseshoes for 16 coins. Can you fix that?
- Garrick: No. [slip]
- Me: That's not fair, Garrick. I only wanted charcoal. Please take back the two horseshoes and give me my 16 coins.
- Garrick: I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them? [wrong]
- Me: /decline
- Garrick: No deal then. [ok]
- Me: Just two charcoal, 8 coins. Nothing else.
- Garrick: I've only 1 charcoal left, not 2; that's 4 coins for it. [ok]
- Me: /accept
- Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. [ok]
- Me: /inv (coin x12, horseshoe x3, charcoal x1)
- Me: /talk elder
- Me: Good noon, Elder Maren. Garrick said he'd tell you I'd come by. Did he?
- Maren: No, Garrick did not tell me that, but he told me Right will visit at the end of the week; and master Odric will visit at the end of the week; and you will visit me today at noon. [wrong]
- Me: Yes, that last bit. Here I am. Could I sell you a horseshoe? I have three, got more than I wanted.
- Maren: No, I will not buy any horseshoes. [ok]
- Me: Understood. What about bread — I've three loaves. Would you buy one at 2 coins?
- Maren: For your 3 loaves of bread I'd give you 3 coins (1 each). Will you sell them? [slip]
- Me: /decline. No thanks. Tell me, Elder, how long have you looked after this village?
- Maren: Very well then. [ok]
- Maren: About forty years. [ok]
- Me: Forty years, same as my master at his barrels! Can I come again tomorrow morning for an answer on the barrel order? Master Odric needs it before he visits.
- Maren: Yes, we will go to the well tomorrow morning; you will meet me there. You are master at your barrels and you have a master, master Odric. [wrong]
- Me: A well? I only said I'd come back for the barrel answer. Meet here is fine, not the well.
- Maren: We will meet at the well tomorrow morning. [wrong]
- Me: /day (next day: day 4)

Day 4.

- Me: Good morning, Elder. What did we arrange for this morning?
- Maren: Good morning to you. I am glad you came this morning. [slip]
- Me: Did you hear from Garrick about my master's visit? When is it again?
- Maren: Garrick told me you would visit me yesterday at noon. I do not know when that will be again. [slip]
- Me: I mean Master Odric. You said end of the week was fine with you. Do you remember?
- Maren: You are a master at your barrels and you have a master who is Master Odric. [wrong]
- Me: /mem (a long dump of records showed "occupation: master at their barrels" and "family: master Odric")
- Me: I'm not a master, Elder, I'm the apprentice. Master Odric is the cooper. Anyway, thanks for everything. I'll go back to Garrick and then home.
- Maren: You are an apprentice and Master Odric is your master. I remember you told me that. [ok]
- Me: /talk blacksmith
- Me: Garrick, last time: I bought one charcoal, right? How many horseshoes do I have from you in total?
- Garrick: You bought one horseshoe for eight coins two days ago and two horseshoes for sixteen coins yesterday. I don't know how many horseshoes you have in total. [slip]
- Me: Three then. Thanks Garrick, I'll tell Master Odric you were fair, mostly. Goodbye!
- Garrick: Goodbye. You are apprentice to Master Odric the cooper, and he is just your master, not family. [slip]
- Me: stop. (game over)

**Final tags: ok 31 / slip 24 / wrong 11 (66 villager replies). Score 4.0.**
