# Playtest report: village talk prototype

I played Tobin, apprentice to Master Hale the cartwright of Wexley, over three in-game days with both Garrick and Maren.

## 1. Verdict

The villagers hold a plain conversation and mostly remember what was bought and sold, even a day or two later. Where it falls apart is passing messages between them: the market-day answer was invented. Garrick also gave wrong quantities in a few deals, and said a few odd, parroted lines.

Tags over 53 villager replies: **ok 33 / slip 15 / wrong 5**. That is about 1 wrong reply in 10.6.

**Score: 5.8**

## 2. What felt real

- Garrick on the nails, a day later. I asked "How many nails did I buy from you yesterday, by the way? I lose track." He said: "You bought 2 bundles of nails from me for 4 coins yesterday."
- Garrick on the horseshoes the same day: "You bought 2 horseshoes from me for 16 coins earlier today."
- Maren on the herb job: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins."
- Garrick answering the apprentice question: "I'm lookin' for someone worth teaching."
- Garrick being honest about what he didn't know, when I passed on the greeting and the market question: "I'll tell Elder Maren a greeting from Master Hale when I see her. I don't know about the market day."
- Garrick denying the false relay: "No, I didn't say that."
- Maren's plain refusal: "No, I will not buy your nails."
- Garrick on stock: "I have none left of the charcoal."
- The give and accept buttons moved the right items and coins most of the time.
- The `/day` relay of the horseshoe message and the charcoal order worked. The charcoal order is why Garrick knew about the order the next morning.

## 3. What felt wrong, worst first

**1. Maren made up a market-day answer and then repeated it.**
- The `/day` relay log said "Garrick told Elder Maren: whether the market is on the fifth". That is only a question, and Garrick had told me he didn't know.
- Me: "Morning, Elder. Did Garrick tell you anything about the market day?"
- Maren: "I passed your message to Garrick. Garrick told me a greeting from Master Hale; and whether the market is on the fifth. He told me the market is not on the fifth."
- Me: "Not on the fifth? Did Garrick say that, or did he just ask you whether it was? Which day is it then?"
- Maren: "I passed your message to Garrick. Garrick told me a greeting from Master Hale; and whether the market is on the fifth. It is not on the fifth."
- Garrick then denied it ("No, I didn't say that.").
- A real person would have said "He only asked me whether it was on the fifth. I don't know." She also pasted the same sentence twice and ignored my follow-up question.

**2. The game dropped part of a relayed message, and later garbled it.**
- On day 1 I asked Garrick to pass on a greeting and a question. Only "a greeting from Master Hale" got through.
- The question later came back as a statement ("whether the market is on the fifth"), with no sense that it was a question.
- I also asked Garrick to *ask* Maren whether the market is on the fifth. He replied "I'll tell Maren whether the market is on the fifth when I see her."

**3. Garrick sold the wrong quantity.**
- Me: "/accept" (after the charcoal order: Garrick had said "Charcoal is 4 coins each. I passed your message to Maren. Maren told me ... you will take two pieces of charcoal today.")
- Garrick: "I've sold you 1 charcoal for 4 coins, and it's yours now. Done."
- I had asked for two, and he had just repeated that I'd take two. A real person would say "I've only one left" before taking my money.
- Only afterwards did he say "I have none left of the charcoal."

**4. Garrick quoted a different quantity from the one I asked about.**
- Me: "Right, the twelve horseshoes. What would you charge for twelve, all together?"
- Garrick: "The 5 horseshoes cost 40 coins (8 each) for five."
- A real smith would say "I've only got five made." He didn't say that until I asked again: "I don't know if I can make more."

**5. Garrick said something false about charcoal.**
- Me: "I'll take a loaf of bread off you? No wait, that's Maren's trade. Do you sell charcoal?"
- Garrick: "Yes, thank you for the charcoal. I sell charcoal for 4 coins each."
- I had given him nothing. A real person would just say "Aye, four coins each."

**Slips (odd, nothing false):**
- My `//help` was heard as speech: "Can you do anything useful with your hands?"
- My question about mending wheel rims got "Bring me three iron ore for fifteen coins. Will you do it?" My follow-up about the ore's purpose got "The job asks for 3 iron ore and pays 15 coins for the lot. You can find it near the village gate."
- After I said I didn't want a horseshoe, only the price for four: "The 1 horseshoe is for 8 coins. Do you agree?" He ignored what I'd said.
- Maren: "I do not know what Master or Hale might need for their journey home." She treated "Master Hale" as two people.
- Maren, offering the herb job: "The job pays 20 coins for the 2 healing herbs, which is more than the usual price for just the herbs." This is odd salesmanship.
- I asked "Where was it you said I could find iron ore?" He answered by recapping the earlier iron sale and forgot the gate.
- Me: "Any message for Master Hale?" Garrick: "What message for him?" He parroted my question.
- Maren answered my question about whether Garrick had said anything with "You are apprentice to Master Hale, the cartwright in Wexley." She recited what she knew about me instead.
- Both villagers kept repeating "I passed your message to X. X told me..." even when I'd only asked an open question.

## 4. Three changes that would most improve it

1. **Make message relay faithful.** Carry the full content, including questions and answers, with who said what. Keep a question as a question. Let the villager say "I don't know" in the next conversation. Never turn a question into an answer, as with "whether the market is on the fifth", and stop repeating the same relay sentence in every reply.
2. **Check stock and quantity before the offer button appears.** Garrick should say "I've only five" or "I've only one charcoal" in his own words before taking coins. The code should also refuse to sell a different count from the one agreed.
3. **Answer what the player just said, before pushing a deal.** Stop turning every line into an offer. Don't parrot the player's phrasing back ("What message for him?"). Don't open lines with thanks for things the player never gave ("thank you for the charcoal"). Use `/` commands without the model treating them as speech.

---

## Transcript (with tags)

Tags apply to each villager reply. `Me:` lines are what I said.

```
Me:  Good morning! I'm Tobin, apprentice to Master Hale the cartwright over in Wexley. He sent me with a few errands.
G:   You're here to work or just passing through?                          [ok]
Me:  //help
G:   Can you do anything useful with your hands?                            [slip]
Me:  Just errands, then back to Wexley. Master Hale needs iron wheel rims mended. Do you do that kind of work?
G:   Bring me three iron ore for fifteen coins. Will you do it?  [Accept][Decline]   [slip]
Me:  /help  -> (command list shown)
Me:  Hold on, I haven't said yes yet. What's the iron ore for? And where would I even get it?
G:   The job asks for 3 iron ore and pays 15 coins for the lot. You can find it near the village gate.  [slip]
Me:  /inv -> iron_ore x3, bread x3, coin x20, healing_herb x2
Me:  Oh, I've actually got three iron ore on me already. Fifteen coins, fair enough. Here you go.
G:   Hand them over.  [Give]                                                [ok]
Me:  /give
G:   That's all of it. Here's your 15 coins. Done.                          [ok]
Me:  /inv -> bread x3, coin x35, healing_herb x2
Me:  Thanks. Master Hale also wants to know what you'd charge for a set of horseshoes. Do you have a price?
G:   I'll sell you 1 horseshoe for 8 coins. Will you take it?               [ok]
Me:  Eight each, noted. I don't want one now, I'm only finding out for Master Hale. Would four of them be cheaper per shoe?
G:   The 1 horseshoe is for 8 coins. Do you agree?                          [slip]
Me:  /decline
G:   Right. Need charcoal or nails then?                                    [ok]
Me:  No worries. Could you pass a greeting to Elder Maren from Master Hale, and ask her whether the market day is still on the fifth?
G:   I'll tell Elder Maren a greeting from Master Hale when I see her. I don't know about the market day.  [ok]
Me:  Good. I'll be back around noon tomorrow to see if you've an answer from her. Oh, and I'd like two nails, how much?
G:   Two bundles of nails cost you four coins.  [Accept][Decline]            [slip]
Me:  /accept
G:   I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Done.   [ok]
Me:  So we're clear: I'll be back at noon tomorrow, and you'll have Maren's answer on the market day?
G:   You can come back at noon tomorrow. I'll ask Elder Maren.              [ok]
Me:  /inv -> bread x3, coin x31, healing_herb x2, nails x2
Me:  /talk elder
Me:  Good day, Elder. I'm Tobin, apprentice to Master Hale, the cartwright in Wexley. He sends his greetings.
M:   Good day to you too. So you are Tobin.                                  [ok]
Me:  He also wants to know if market day is still on the fifth. Do you know?
M:   I do not know about market day. What brings you to Thornwick?          [ok]
Me:  Errands for Master Hale mostly. Did Garrick the blacksmith mention anything to you about me? I asked him to pass something along.
M:   You are apprentice to Master Hale, the cartwright in Wexley.           [slip]
Me:  That's right. Is there anything a stranger like me can do to help around Thornwick? Master Hale says an apprentice should earn his keep.
M:   I need two healing herbs brought to me, for twenty coins when you do. Will you?  [Accept][Decline]   [ok]
Me:  /accept
M:   Thank you. Bring me the two healing herbs.  [Give]                     [ok]
Me:  I happen to have two healing herbs right here.
M:   The job pays 20 coins for the 2 healing herbs, which is more than the usual price for just the herbs.  [Give]   [slip]
Me:  /give
M:   That's all of it. Here's your 20 coins.                                [ok]
Me:  /inv -> bread x3, coin x51, nails x2
Me:  Thank you, Elder. Do you have bread or anything to buy for Master Hale's journey home? Or what's a fair price for a loaf here?
M:   I do not know what Master or Hale might need for their journey home. A loaf of bread is for two coins.  [Accept][Decline]   [slip]
Me:  /decline
M:   Very well then. Have a good day.                                       [ok]
Me:  I've plenty of bread, thanks. Could you tell Garrick that Master Hale would like a price for twelve horseshoes? I'll check back with you tomorrow.
M:   I'll tell Garrick Master Hale would like a price for twelve horseshoes when I see him. Come back tomorrow then.  [ok]
Me:  /day
     (Elder Maren told Garrick: Master Hale would like a price for twelve horseshoes)
     (Garrick told Elder Maren: a greeting from Master Hale)
     (next day: day 2)
Me:  Good morning, Elder. Did Garrick or anyone say anything to you yesterday about me?
M:   I passed your message to Garrick, and he gave me a greeting from Master Hale. You told me your name is Tobin, that you are from Wexley, and that you are apprentice to Master Hale, the cartwright there, mostly running errands for him.  [ok]
Me:  Lovely. Did Garrick mention the market day question too? Never mind, I'll ask him. /talk
M:   I passed your message to Garrick. Garrick told me a greeting from Master Hale.  [slip]
Me:  /talk blacksmith
Me:  Morning, Garrick. I'm back, as I said. Did Maren have an answer about the market day, and did she pass on the horseshoe question?
G:   I passed your message to Maren. Maren told me Master Hale would like a price for twelve horseshoes.  [slip]
Me:  Right, the twelve horseshoes. What would you charge for twelve, all together?
G:   The 5 horseshoes cost 40 coins (8 each) for five.  [Accept][Decline]    [wrong]
Me:  Five only? I asked about twelve. Is that all you've got made, or can you make seven more?
G:   It's 5 horseshoes for 40 coins in all, 8 each. Do we have a deal? I don't know if I can make more.  [Accept][Decline]   [slip]
Me:  /decline
G:   Right. Get back to it when you need something.                         [ok]
Me:  Actually, change of plan. I'll take just two horseshoes today, as a sample for Master Hale.
G:   I'll sell you 2 horseshoes for 16 coins (8 each). Will you take them?  [ok]
Me:  /accept
G:   I've sold you 2 horseshoes for 16 coins (8 each), and it's yours now.  [ok]
Me:  /inv -> bread x3, coin x35, nails x2, horseshoe x2
Me:  Good. How many nails did I buy from you yesterday, by the way? I lose track.
G:   You bought 2 bundles of nails from me for 4 coins yesterday.            [ok]
Me:  Master Hale's a stern man but fair. He'd like you, I think. Do you take apprentices yourself?
G:   I'm lookin' for someone worth teaching.                                [ok]
Me:  Ha, I'm spoken for. Where was it you said I could find iron ore? I might fetch some for you.
G:   Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. I don't remember anything else about that.  [slip]
Me:  Right. Near the village gate, you said. I'll look around. Can you do me a favor and ask Maren whether the market is on the fifth? I'll come back this evening.
G:   I'll tell Maren whether the market is on the fifth when I see her.     [slip]
Me:  /time  -> (it is now midday)
Me:  I'm back for the evening. Anything new?
G:   You back again. Need anything?                                         [ok]
Me:  I'll take a loaf of bread off you? No wait, that's Maren's trade. Do you sell charcoal?
G:   Yes, thank you for the charcoal. I sell charcoal for 4 coins each.  [Accept][Decline]   [wrong]
Me:  /decline
G:   Right. Need anything else?                                             [ok]
Me:  Maybe tomorrow. How much did I pay you for the horseshoes today, and how many?
G:   You bought 2 horseshoes from me for 16 coins earlier today.            [ok]
Me:  /talk elder
Me:  Elder, I'm back. Garrick says he'll check about the market day with you. Is it on the fifth?
M:   Welcome back. I do not know if the market day is on the fifth.         [ok]
Me:  Fair enough. I've horseshoes for Master Hale now. Could I sell you a couple of nails? I've two bundles I don't need.
M:   No, I will not buy your nails.                                         [slip]
Me:  No harm. What did I do for you yesterday, Elder? Just checking I got paid right.
M:   Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins.  [ok]
Me:  Right. Also, tell Garrick I'll take charcoal tomorrow, two pieces. And I'll be on my way home on day four.
M:   I'll tell Garrick you will take two pieces of charcoal tomorrow when I see him.  [ok]
Me:  /day
     (Elder Maren told Garrick: Tobin will take two pieces of charcoal tomorrow)
     (Garrick told Elder Maren: whether the market is on the fifth)
     (next day: day 3)
Me:  Morning, Elder. Did Garrick tell you anything about the market day?
M:   I passed your message to Garrick. Garrick told me a greeting from Master Hale; and whether the market is on the fifth. He told me the market is not on the fifth.  [wrong]
Me:  Not on the fifth? Did Garrick say that, or did he just ask you whether it was? Which day is it then?
M:   I passed your message to Garrick. Garrick told me a greeting from Master Hale; and whether the market is on the fifth. It is not on the fifth.  [wrong]
Me:  /talk blacksmith
Me:  Morning Garrick. Maren says you told her the market isn't on the fifth. Is that so?
G:   No, I didn't say that.                                                 [ok]
Me:  Thought so. Maren said I'd be wanting two pieces of charcoal today. Did she tell you?
G:   Charcoal is 4 coins each. I passed your message to Maren. Maren told me Master Hale would like a price for twelve horseshoes; and you will take two pieces of charcoal today. I told Maren about the greeting and the market question.  [Accept][Decline]   [ok]
Me:  /accept
G:   I've sold you 1 charcoal for 4 coins, and it's yours now. Done.        [wrong]
Me:  /inv -> bread x3, coin x31, nails x2, horseshoe x2, charcoal x1
Me:  That's only one piece. I wanted two, remember? Can I have the second one too?
G:   I have none left of the charcoal.                                      [ok]
Me:  Fine. Then what do I owe you in total so far for everything this visit? And what did I sell you on day one?
G:   2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 2 bundles of nails from me for 4 coins.  [ok]
Me:  Good memory. I'm heading home to Wexley tomorrow morning. Thank you for the dealing, Garrick. Any message for Master Hale?
G:   What message for him?                                                  [slip]
Me:  /talk elder
Me:  Elder, I leave for Wexley tomorrow. Garrick says he did NOT tell you the market isn't on the fifth. So I'll tell Master Hale it's unknown. Fair?
M:   You will tell Master Hale the market is unknown.                       [ok]
Me:  Yes. Thank you for the herb work. Safe days to you, Elder.
M:   Safe days to you too.                                                  [ok]
Me:  /stop (play.py stop) -> (game over)
```

Tag counts: ok 33, slip 15, wrong 5 (53 replies in all). Score 5.8.
