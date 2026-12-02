# Playtest report: Pip Fiddlewick, the joker (days 1-4)

## 1. Verdict
The villagers were pleasant, in character, and good with trades. Every deal, coin and item moved correctly, and Maren's herb haggling was a highlight. The weak spot was memory and consistency in talk. Maren denied a promise she had just made, Garrick contradicted his own ore advice, and Maren said Garrick had told her nothing right after the game reported he had. Many replies also ignored what I had just asked.

Tags over 69 villager replies: **ok 42 / slip 22 / wrong 5**. Five wrong replies in 69 is about one in 14.
**Score: 6.8**

(Notes on the tester side: "//help" and "//accept" were heard as speech, so three early replies answer nonsense. I tagged those as slips. A single-slash command worked once I put a leading space in front of it, e.g. " /inv".)

## 2. What felt real
- Garrick on an imaginary horse: "Horseshoe is 8 coins each. I've never met or seen anyone named Biscuit; I know only what you tell me." A real person would say that.
- Maren on herb flipping: "I'd give you 4 coins (2 each) for your 2 healing herbs, if you'll part with them." She had just sold them to me for 10, so the lowball was in character. She then took my joke well: "Fair enough, the empire lives on. I hope the next goose fight goes better than the last."
- Garrick's day-2 recap was exact: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. I remember you."
- Maren played along with my teasing: "Wisest, eh? Garrick's a good man; I'll take the compliment." Later she said, "A tall hat can suit anyone who wears it with good humour."
- The relayed message worked: the game reported "(Garrick told Elder Maren: the blueberry pie is coming and Pip fought a goose)", and Maren later confirmed it.
- Garrick turned down my dagger buy-back at half price, and my bread barter attempt: "I don't buy loaves of bread."
- Every trade ended with the right items and coins, and the inventory after each one matched.

## 3. What felt wrong, worst first

1. **Maren denies a promise she had just accepted (day 2).**
   Day 1, me: "Well, I promise to bring you a pie one day. A big one. Blueberry. Write that down." Maren: "Sleep well, Pip. I'll look forward to that blueberry pie."
   Day 2, me: "A pie. What kind, Elder? Go on, you wrote it down." Maren: "I don't have anything written down about a pie, nor do I make them for anyone. I promise nothing."
   A real person would say "the blueberry one, you cheeky thing." Earlier that morning she had also asked "I do remember; what was it you promised?", which suggests her record wasn't reaching her words. On day 4 she remembered it ("You did promise that").

2. **Garrick contradicts his own advice (day 3).**
   Day 1 he said the ore outcrop was "free for anyone to pick up."
   Me: "Where did you say the ore outcrop was again? And is it free to take?" Garrick: "The ore outcrop is near the village gate, and no, it's not free to take."
   When I quoted him, he answered with a receipt of past deals instead: "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins." A real person would own up or explain.

3. **Maren says Garrick told her nothing, though he had (day 3).**
   Me: "Maren! Did Garrick bring you any news about me? Something about a goose and a pie?" Maren: "No, Garrick didn't bring me any news about you. You told me you fought a goose, and the goose won..."
   The game had just reported that Garrick told her. When I pushed, she said: "he only told me your name because you asked him to. He did pass on the news that the blueberry pie is coming and you fought a goose." That is muddled and contradicts her first answer.

4. **Maren says I never asked for work, right after I asked.**
   Me: "Any work today, Elder? And where would a man find healing herbs?" Maren: "I don't remember you asking about work today. You can find wild herbs near the elder's cottage or the village gate; I also sell them."
   I had just asked. She also referred to "the elder's cottage" as if she weren't the elder.

5. **Maren misremembers a refusal (day 4).**
   Me: "what did I buy from you yesterday, and what did I refuse to sell you?" Maren: "You bought 2 healing herbs from me yesterday for 10 coins, and you didn't refuse to sell me anything."
   I had declined her 4-coin offer for my herbs. She had made that offer and said "Very well" at the time.

Main slips, which were not false but broke the spell:
- Questions went unanswered:
  - Me: "I'd love to see the well. Does it grant wishes? ... what did I do for you yesterday, by the way?" Maren: "The well's over there by the square. No, I can't say it grants wishes." She skipped the yesterday part.
  - Asked about Maren's day, she described the well and cottage.
  - Me: "Let's make a plan: I'll bring you 3 more ore tomorrow and you'll make me a horseshoe." Garrick: "Yes, I'll be working at the forge tomorrow morning, so you can find me." He never accepted or declined the plan.
- He half-quotes the player back: "You told me you have "tall-hat energy." Also: "Sir, you told me "the horse is imaginary. Selling?" He misread "Sir Biscuit" as "Sir" and never recalled the horse's name.
- Maren's speech tics:
  - "I cannot say how much, I'm afraid" (said while quoting a price).
  - "I can't get one for you... I can't make it for you."
  - "I promise nothing" turns up often, even in friendly chat.
- A few replies repeated a deal summary instead of answering. Garrick's "Good work, Pip. Hand over the ore" came before I had handed anything over.
- The clearest dodge came when I asked who had asked what: "I can't tell you about anyone else's requests. What did you want me to pass on?"

## 4. Three changes that would most improve it
1. **Make memory of promises and plans reach the villager's speech reliably.** Pies, "bring ore tomorrow" and "tell Maren X" were all stored, but the replies sometimes denied them or never mentioned them. Recent exchanges, including "what did you ask me earlier today?", should be in what the model sees, so it cannot say "I don't remember you asking."
2. **Keep a villager's own statements consistent.** Facts the villager has told you (the ore is free, who passed on news) and what the game knows (the message was delivered) should be checked against the reply before it goes out, so Garrick doesn't flip on "free to take" and Maren doesn't say no news came.
3. **Answer the actual question, and stop the stock phrases.** The model often replied to part of a line and dropped the rest, or fell back on "I promise nothing", "I cannot say", or a deal receipt. Handling multi-part questions, and not turning every question about the past into a transaction recap, would remove most of the 22 slips.

---

## Transcript (T = what I typed, with the tag on each reply)

**Day 1, Garrick**
- T: Ho there, Garrick! Name's Pip Fiddlewick, retired professional pie-taster. Is it true you hammer metal for a living, or do you just glare at it until it gives up?
- Garrick> Hammering metal, aye. I hammer it to shape it, not just glare at it. [ok]
- T: Fair enough. That's a magnificent beard, by the way. Do birds nest in it or do you charge them rent?
- Garrick> No birds, and no rent. Are you here to work, or just passing through? [ok]
- T: //help (heard as speech)
- Garrick> Work, aye. Bring me 3 iron ore for 15 coins. [Accept][Decline] [slip]
- T: //help (heard as speech again)
- Garrick> Good. Now about that ore - can you do anything useful with your hands? [slip]
- T: Useful hands? I once juggled seven eggs and caught six. Three iron ore for 15 coins, you say? Where do I even find ore?
- Garrick> Useful hands can shape iron to keep a man from a blade. The ore outcrop near the village gate, free for anyone to pick up. [ok]
- T: //accept (heard as speech)
- Garrick> The job is for 3 iron ore and I'll pay 15 coins when you bring me the whole lot; that pays more than buying them outright because it's work I need done. Will you do it? [slip]
- T: Deal! Three ore, fifteen coins, handshake pending. I'll be back before your beard grows another inch.
- Garrick> Good work, Pip. Hand over the ore when you're here. [Give] [slip]
- T: /inv -> bread x3, coin x20, healing_herb x2, iron_ore x3
- T: Ha, turns out I was already carrying your ore, I'm a walking quarry! Here you go.
- Garrick> Good. Ore, then. [ok]
- T: /give
- Garrick> There. Glad the job's done; 15 coins paid, the ore's mine. (you gave iron ore; you got coins) [ok]
- T: Fifteen coins for rocks I found in my pocket. Best day of my life. Do you have anything to sell? I'm told I look like a man who needs a sword.
- Garrick> No ore on me; I only sell horseshoes, iron daggers, charcoal, and bundles of nails. Need a blade? [slip]
- T: I'll take a dagger, but only if it's ornamental enough to butter bread with. How much?
- Garrick> I'll sell you 1 iron dagger for 20 coins. Will you take it? [ok]
- T: Twenty?! For butter-knife duty? Tell you what, I'll give you 3 loaves of my bread for it. Fresh-ish.
- Garrick> I'll sell you 1 iron dagger for 20 coins; do you agree? I don't buy loaves of bread. [ok]
- T: Fine, fine, a man of principle. I accept.
- Garrick> Shake on it, then. [ok]
- T: /accept
- Garrick> I've sold you 1 iron dagger for 20 coins, and it's yours now. (inventory: coin x15, iron_dagger x1) [ok]
- T: Ha! I now own a dagger. Dangerous. Tell me Garrick, what's the silliest thing anyone's ever asked you to forge?
- Garrick> I can't tell you about anyone else's requests. What did you want me to pass on? [slip]
- T: A spoon for a giant? Now THAT I'd pay to see. Anyway, I'm off to meet the elder. Any advice on how to charm her?
- Garrick> A spoon for a giant? I'd never hammer one, I'd just make you laugh at me. [slip]
- T: Sorry, my own spoon joke got ahead of me. Anyway, tell the elder I said hello? No wait, I'll tell her myself. See you tomorrow, beard-lord.
- Garrick> Goodbye. I don't remember you telling me anything else. [slip]

**Day 1, Maren**
- T: Elder Maren! Pip Fiddlewick, retired pie-taster and professional loiterer. Garrick says you're the wisest person in the village. He also says you're the oldest. I'm choosing to believe only the first.
- Maren> Wisest, eh? Garrick's a good man; I'll take the compliment. [ok]
- T: Is there any work going in the village for a man of my many talents? Eating pies, whistling, standing near things?
- Maren> I have work for you: bring me 2 healing herbs for 20 coins. [ok]
- T: Twenty coins for two weeds? You've got a deal, I accept. Funny thing, I happen to have two in my pocket.
- Maren> Thank you, that will do just. Now, hand them over, and I'll pay you the twenty coins. [ok]
- T: /give
- Maren> Thank you, that was a good job. There, 20 coins for your trouble. (coin x35) [ok]
- T: Easiest twenty coins of my career. I'm thinking of buying a hat with it. A tall one. Do you think a tall hat would suit me, Elder?
- Maren> A tall hat can suit anyone who wears it with good humour. I can't promise it would suit you, as I have no say in hats. [ok]
- T: Do you sell anything? I'm hungry and I've only got stale bread. Also I told Garrick I'd see him tomorrow, so remind me: I owe him nothing, right?
- Maren> Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. [slip]
- T: Right, so no debts to the blacksmith. And do you have food or anything to sell? A bowl of soup, a pie? My pie-tasting license demands it.
- Maren> No, I don't sell pies, and I can't get one for you. I don't have soup either; I can't make it for you. [slip]
- T: Tragic. Well, I promise to bring you a pie one day. A big one. Blueberry. Write that down. I'm off to sleep under a tree now.
- Maren> Sleep well, Pip. I'll look forward to that blueberry pie. [ok]
- T: /day -> day 2

**Day 2, Maren**
- T: Good morning, Maren! Slept like a log, a very lumpy one. Do you remember what I promised you last night?
- Maren> Good morning to you, Pip. I do remember; what was it you promised? [slip]
- T: Ha, a test! A pie. What kind, Elder? Go on, you wrote it down.
- Maren> I don't have anything written down about a pie, nor do I make them for anyone. I promise nothing. [wrong]
- T: You said last night, and I quote, 'I'll look forward to that blueberry pie.' Did the night wipe your memory, or are you just teasing me?
- Maren> I promise nothing, Pip; I'm afraid the night didn't wipe my memory, I was only teasing you a little. How did your journey here go? [slip]
- T: My journey? Wild. I fought a goose. The goose won. Anyway, got any more work for me today?
- Maren> A goose beating you in a fight sounds like a wild journey indeed. I have no work for you today, I'm afraid. [ok]
- T: Shame. How much do you pay for a healing herb, if I find more? And what do you do all day besides being wise and elderly?
- Maren> Most of my day is spent at the well, and I keep my little cottage to the west. [slip]
- T: I'd love to see the well. Does it grant wishes? I'd wish for a bigger hat. Anyway, what did I do for you yesterday, by the way?
- Maren> The well's over there by the square. No, I can't say it grants wishes. [slip]
- T: And what did I do for you yesterday? Quick, the hat of my reputation depends on it.
- Maren> You brought me two healing herbs yesterday for the job. [ok]
- T: Perfect. Off to bother the blacksmith now. Farewell, Elder of Wells.
- Maren> Farewell, Pip. The blacksmith's all right, I'd wager. [ok]

**Day 2, Garrick**
- T: Garrick, my beardy friend! Remember me? What did I buy from you yesterday, and what did I sell you?
- Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. I remember you. [ok]
- T: Spot on. Did the elder say anything about me? I suspect she's secretly in love with my tall-hat energy.
- Garrick> You told me you have "tall-hat energy. [slip]
- T: Any work today? I'm flush with 35 coins and a dagger and no sense.
- Garrick> No work for you today. [ok]
- T: Then let's make a plan: I'll bring you 3 more ore tomorrow and you'll make me a horseshoe for my imaginary horse, Sir Biscuit. Deal?
- Garrick> Yes, I'll be working at the forge tomorrow morning, so you can find me. [slip]
- T: Perfect. So tomorrow: I bring ore, you make a horseshoe for Sir Biscuit. How much will the horseshoe cost me?
- Garrick> A horseshoe costs 8 coins. [ok]
- T: Eight coins for a horseshoe for an imaginary horse. Robbery! Sir Biscuit will be furious. Can I buy one right now then?
- Garrick> Horseshoe is 8 coins each. I've never met or seen anyone named Biscuit; I know only what you tell me. [ok]
- T: Ha! Fair. Sir Biscuit is shy. I accept, one horseshoe.
- Garrick> One 1 horseshoe for 8 coins. Do you agree? [ok]
- T: /accept
- Garrick> Done: you've bought 1 horseshoe for 8 coins. Mind how you use it. (coin x27, horseshoe x1) [ok]
- T: Do me a favour: next time you see Maren, tell her the blueberry pie is coming and that I fought a goose. Will you?
- Garrick> I'll tell Maren when I see her. [ok]
- T: Cheers, beard-lord. Sleeping now, same tree.
- Garrick> Good. Sleep well. [ok] (/day -> day 3; game: Garrick told Maren about the pie and the goose)

**Day 3, Garrick**
- T: Morning, Garrick! Remember what I wanted to bring you today, and what I bought yesterday?
- Garrick> You bought 1 horseshoe from me for 8 coins yesterday; we settled it then. Glad you came to the forge. [ok]
- T: I said I'd bring ore. I've got none, the quarry in my pocket is empty. Where did you say the ore outcrop was again? And is it free to take?
- Garrick> The ore outcrop is near the village gate, and no, it's not free to take. [wrong]
- T: Not free? On day one you told me it was 'free for anyone to pick up'. Are you charging for rocks now, you cheeky blacksmith?
- Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. [slip]
- T: That's not an answer, that's a receipt! Ha. Do you have a job for me today, ore or otherwise?
- Garrick> No job for you today, ore or otherwise. Are you after work, or just looking to argue about the ore? [ok]
- T: Just banter, mostly. Did Maren say anything to you about my goose fight? You were going to pass it along.
- Garrick> I passed your message to Maren. Maren hasn't told me anything about you. [ok]
- T: Right, off I go. Keep the horseshoe-making hot.
- Garrick> Goodbye. Keep at it. [ok]

**Day 3, Maren**
- T: Maren! Did Garrick bring you any news about me? Something about a goose and a pie?
- Maren> No, Garrick didn't bring me any news about you. You told me you fought a goose, and the goose won; you also told me you're a retired pie-taster with a license. [wrong]
- T: Funny, Garrick told me he'd passed the message on to you. Are you two feuding over the well?
- Maren> No feuding with Garrick; he only told me your name because you asked him to. He did pass on the news that the blueberry pie is coming and you fought a goose. [slip]
- T: Ha, so you do know. Teasing me, again. Any work today, Elder? And where would a man find healing herbs?
- Maren> I don't remember you asking about work today. You can find wild herbs near the elder's cottage or the village gate; I also sell them. [wrong]
- T: I literally just asked, you wily elder! Anyway, you sell herbs? Sell me one then. How much?
- Maren> 1 healing herb would be 5 coins from me. Would you like it? I cannot say how much, I'm afraid. [slip]
- T: Five coins and 'I cannot say how much'. Poetry. I'll take TWO, actually, can you do ten for both?
- Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? Poetry, you say? [ok]
- T: /accept
- Maren> There, you've bought 2 healing herbs from me for 10 coins (5 each). Use it well. (coin x17, healing_herb x2) [ok]
- T: Now I've got two herbs again. Would you buy them back for 20 like last time? I'm calling it my herb-flipping empire.
- Maren> I'd give you 4 coins (2 each) for your 2 healing herbs, if you'll part with them. 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you bought 2 healing herbs from me for 10 coins. [ok]
- T: Four coins?! You drive a hard bargain, Elder. Decline. The empire collapses. I'll keep them for the next goose fight.
- Maren> Fair enough, the empire lives on. I hope the next goose fight goes better than the last. [ok]
- T: /decline
- Maren> Very well. Take care, and may your next goose fight go your way. [ok]
- T: Maren, be honest: do you think Garrick likes me? He gets grumpy when I joke about his beard.
- Maren> He's gruff, not unkind; I couldn't say what he means by it. I'd rather you asked him directly. [ok]
- T: Sleep time. Same tree. Don't let the geese find me.
- Maren> I can't promise to keep geese away, I'm afraid, but I hope the tree keeps you safe for the night. Sleep well. [ok]

**Day 4**
- T: Morning, Maren! Quiz time: what did I buy from you yesterday, and what did I refuse to sell you?
- Maren> You bought 2 healing herbs from me yesterday for 10 coins, and you didn't refuse to sell me anything. [wrong]
- T: Hm, I declined your 4-coin offer for my herbs, but never mind. Do you remember what I promised you on day one?
- Maren> 3 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. [slip]
- T: I meant the pie! The blueberry one! A promise, Maren, a sacred promise.
- Maren> Ah, the blueberry pie. You did promise that. [ok]
- T: /talk blacksmith
- T: Garrick! Last test: what's my horse called, and what did I buy for him?
- Garrick> You told me you have a horse. As for what you bought for him, you bought a horseshoe from me two days ago for 8 coins. [slip]
- T: Close! His name is Sir Biscuit, and he's imaginary, remember? Anyway, can I sell you my dagger back? Buyer's remorse.
- Garrick> Sir, you told me "the horse is imaginary. Selling? [Accept][Decline] [slip]
- T: Not the horse, the DAGGER! How much would you give me for it?
- Garrick> I offered to buy 1 iron dagger for 10 coins. Do you agree to the deal? [ok]
- T: Ten! I paid twenty. Decline, I'm keeping it. You're a shrewd man, Garrick.
- Garrick> Fine, then. Keep the dagger. [ok]
- T: /decline
- Garrick> Right. Is there anything else I can help you with, or are you just passing by? [ok]
- T: Thanks for the games, Garrick. See you tomorrow.
- Garrick> Goodbye, then. [ok]
- T: /day -> day 5, then /stop

**Counts:** 69 replies: ok 42, slip 22, wrong 5. Score 6.8.


(model: village-teach; player: sonnet)
