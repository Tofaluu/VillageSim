# Playtest report: "Pip", the go-between (4 in-game days, Garrick and Maren)

## 1. Verdict

The villagers stay in character and the first deals worked: iron ore for 15 coins, then two healing herbs for 20 coins. They felt like short-tempered, plain-spoken villagers. The conversation falls apart on the go-between part. Messages between the villagers arrive garbled or invented, and Maren's herb deal ran backwards, so I ended up buying a herb after she said she wanted herbs from me. Garrick also denied a promise he had made.

Tags over 54 villager replies: **20 ok / 25 slip / 9 wrong**. That is a false reply about 1 in 6.

**Score: 4.5**

## 2. What felt real

- Garrick, straight after the first greeting: "Bring me 3 iron ore for 15 coins or not?" He is gruff and gets to the point.
- Garrick closing the deal: "Thanks. Here's the 15 coins." The coins and ore moved correctly, and my bag matched (`coin x35`).
- Maren recalling the job on day 2: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins." This was exactly right.
- Garrick's "I got no jobs for you now." and "Nothing to tell her. I don't know anything else." were short and plausible.
- Maren, after I promised to come back: "Come by tomorrow as you say." She was polite and kept the promise in mind.
- Garrick agreeing to the new ore deal: "I'll take the ore at midday tomorrow."
- Maren's "For your 1 healing herb I'd give you 2 coins. Will you sell it?" was a believable haggle.

## 3. What felt wrong, worst first

1. **Relayed messages were garbled, and Maren said she had passed one on.** The game printed `(Elder Maren told Garrick: I'm will tell Garrick something from Elder Maren)`. Maren had never given me a real message. Then:
   - Me: "Good morning Maren, day four... Did you get to speak with Garrick?"
   - Maren: "I passed your message to Garrick. Garrick hasn't told me anything about you. There is nothing new today; no, I don't remember speaking with Garrick."
   - Me to Garrick: "That's garbled, Garrick. What did Maren actually say to you?"
   - Garrick: "Maren told me I'm will tell me something from Elder Maren. Maren said I'm will tell you something from Elder Maren."
   - A real person would have said what the message was, or said there was none. Maren contradicts herself in one reply, and Garrick is stuck in a loop.

2. **The herb deal ran backwards and the game moved the wrong items.**
   - Me: "I'll go look for more herbs and bring some by tomorrow in case you need them. What would you pay for two more?"
   - Maren: "I'll sell you 1 healing herb for 5 coins. Will you take it? I'll sell you 2 healing herbs for 10 coins (5 each)."
   - I corrected her twice ("I meant I'd bring herbs TO you and you'd pay me"). She said "I do want herbs from you.", then offered to sell to me again after each decline.
   - On day 3, after I admitted I had nothing: "I still want some healing herb for 5 coins each." I pressed Accept and the game said "I've sold you 1 healing herb for 5 coins" and took 5 coins from me.
   - A real person would have said "Yes, bring them and I'll pay 10 for two". She would not have sold me my own errand item.

3. **Garrick denied a promise he had made.**
   - Day 3, Garrick: "I'll take the ore at midday tomorrow."
   - Day 4, me: "yesterday you agreed to take 3 more at midday today, didn't you?"
   - Garrick: "No, I didn't agree to take 3 more ore at midday today. I don't know about that."
   - A real person would have said "Aye, you were meant to come, where were you?"

4. **Maren claimed I had said something she said.**
   - Me: "Garrick will take 3 iron ore... What was the thing you wanted to tell him?"
   - Maren: "You told me you would tell Garrick something and you will tell him that."
   - Earlier she had said "Yes, you will tell Garrick something from Elder Maren when I see him." Then "I will tell him something when the time is right." Then "Nothing to pass on to Garrick." She promised a message, then had none.

5. **Garrick would not say what a conversation contained.** Both villagers dodged "what did you two talk about?":
   - Maren: "We spoke plainly about a few things. I don't know what else to say of it."
   - Garrick: "Maren hasn't told me anything about you. I don't know what was said."
   - Both say they met, then say they don't know what was said.
   - Maren repeated "Garrick hasn't told me anything about you." on days 3 and 4, and Garrick said the same thing about Maren, almost word for word. This looks like a stock line.

6. **Role confusion about who carries what.** Twice I asked "should I tell Maren anything?" and Garrick answered "What do you need to tell Maren?" and "What is it you want me to tell her?" He treated me as the one with news, not as the carrier.

7. **Stiff or dodging answers.** These were slips, not falsehoods:
   - Garrick, on a direct price question ("15 coins like last time?"): "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins." He recites history and never says yes or no.
   - Garrick: "You don't have ore to fetch right now." and "You have no ore on you now." He answers an offer with a statement about my bag.
   - Garrick, asked what I did yesterday: "You did errands for me." A real person would say "the ore."
   - Maren: "Thank you; bring me two healing herbs." right after I had accepted. The deal was already stated.
   - Maren, as I accepted: "Whether the forest road to the south treated you kindly?" This is a broken question.
   - Maren: "I do not know what specifically worries me about the south road." A person can say what worries them or say it is only a feeling, but this answer is neither.

## 4. The three changes that would most improve it

1. **Make carried messages real objects.** Store each message as sender, recipient, text and delivered. Have the receiving villager see it as a quote and keep it, and never let a villager say "I passed it on" or "something to tell" unless a stored message exists. The placeholder-style line `(Elder Maren told Garrick: I'm will tell Garrick something...)` must never be produced. If a villager has nothing to send, they should say so the first time.

2. **Lock the deal direction and state.** When the player offers to bring something, the villager's reply should be "I'll buy" and not "I'll sell". Accept/Decline should show exactly what will happen, such as "You give 2 herbs, you get 10 coins". A villager should not re-offer a deal the player just declined. Open promises with a time, such as "ore at midday tomorrow", should be kept as facts. They should be recalled and acknowledged, and not denied the next day.

3. **Tell the villagers what happened between them.** The two villagers should each have a short log of what they said to each other when they met. When asked "what did you two talk about?" they can answer from it, instead of using the stock "X hasn't told me anything about you." Add a rule that a direct question gets a direct answer, with "yes" or "no" first, so that "15 coins like last time?" is not answered with a recital of past events.

---

# Full transcript (tags in brackets)

(Day 1, Garrick)

- **Me:** Morning! I'm Pip, I just got to the village last week from Dunmere. Anything I can help with today? I'm good for errands.
- **Garrick:** Bring me 3 iron ore for 15 coins or not? [Accept][Decline] **[ok]**
- **Me:** Iron ore, sure, where would I find it? And is that 15 coins paid to me when I bring it?
- **Garrick:** Near the village gate you'll find it. Yes, you get the 15 coins when you bring it. **[ok]**
- **Me:** /accept
- **Garrick:** See that you bring 3 iron ore. [Give] **[ok]**
- **Me:** /help (command list shown)
- **Me:** /inv → iron_ore x3, bread x3, coin x20, healing_herb x2
- **Me:** Alright Garrick, I'll go look near the gate and be back with 3 iron ore. Anything else you need, or anything I should tell Maren?
- **Garrick:** It's 15 coins when you've brought 3 iron ore. What do you need to tell Maren? **[slip]**
- **Me:** Ha, I meant do YOU want me to pass anything to Maren. Anyway, I actually already have 3 iron ore on me, here you go.
- **Garrick:** Shake on it then? **[slip]**
- **Me:** /give
- **Garrick:** Thanks. Here's the 15 coins. **[ok]**
- **Me:** /inv → bread x3, coin x35, healing_herb x2
- **Me:** Pleasure. So is there anything you want me to tell Maren? I'm heading over to see her.
- **Garrick:** What is it you want me to tell her? **[slip]**
- **Me:** No no, I'm asking you: what message should I carry to Maren from you? Anything at all?
- **Garrick:** Nothing to tell her. I don't know anything else. **[ok]**
- **Me:** Fair enough. I'll stop by tomorrow morning to see if you need more ore. Take care, Garrick.
- **Garrick:** See you tomorrow. **[ok]**
- **Me:** /talk elder

(Day 1, Maren)

- **Me:** Hello Elder Maren. I'm Pip, new in the village, from Dunmere. I just did a little iron ore job for Garrick. Is there anything I can do for you?
- **Maren:** You might bring me some wild herbs for 20 coins for two of them. What brings you to Thornwick? [Accept][Decline] **[ok]**
- **Me:** I came from Dunmere looking for steady work. I have two healing herbs on me, would those do for the wild herbs? 20 coins for the two?
- **Maren:** My job asks for two healing herbs and pays 20 coins for the lot, that pays more because it is work you need done, the whole lot. It is 20 coins when you've brought 2 healing herbs. **[slip]**
- **Me:** /accept
- **Maren:** Thank you; bring me two healing herbs. **[slip]**
- **Me:** Here you go then, two healing herbs.
- **Maren:** It is settled then. Whether the forest road to the south treated you kindly? **[slip]**
- **Me:** /give
- **Maren:** Thank you; that is all of it. Here is your twenty coins. **[ok]**
- **Me:** /inv → bread x3, coin x55
- **Me:** Thanks Maren. Garrick says he's got nothing for you right now, but he did buy iron ore from me. Do you have anything you'd like me to tell him?
- **Maren:** Nothing to pass on to Garrick. **[ok]**
- **Me:** Understood. Could I do more work for you? I'll come back tomorrow around noon either way, to check in.
- **Maren:** I have no work for you at this time. Come by tomorrow as you say. **[ok]**
- **Me:** /day → day 2

(Day 2, Maren)

- **Me:** Good morning, Maren. I'm back like I said. Anything new today? Did Garrick send word?
- **Maren:** Hm. Let me think on that. No, not much new from Garrick. **[slip]**
- **Me:** Not much, but something? What did you two talk about when you met?
- **Maren:** We spoke plainly about a few things. I don't know what else to say of it. The road to the south worries me a bit. Garrick is still tending to his forge. **[slip]**
- **Me:** The south road? What worries you about it? I could walk it and see, then tell Garrick too if it matters for his ore.
- **Maren:** I do not know what specifically worries me about the south road. I don't know if it matters for Garrick's ore. **[slip]**
- **Me:** That's all right. I'll ask Garrick if he's heard anything about it and report back to you this afternoon. Sound good?
- **Maren:** That sounds fine to me. **[ok]**
- **Me:** /talk blacksmith

(Day 2, Garrick)

- **Me:** Morning Garrick, I said I'd come by. Maren's a little uneasy about the south road. Have you heard anything about it? And do you need more ore?
- **Garrick:** No, I haven't heard nothin' about the south road. I don't know if I need more ore. **[slip]**
- **Me:** Did you and Maren talk when you met this morning? What was said?
- **Garrick:** Maren hasn't told me anything about you. I don't know what was said. **[slip]**
- **Me:** Fine. Do you remember what I did for you yesterday?
- **Garrick:** You did errands for me. **[slip]**
- **Me:** Right, the iron ore, 3 pieces for 15 coins. Want another batch? I'll bring 3 more by this evening.
- **Garrick:** You don't have it now. **[slip]**
- **Me:** Right, I don't have it now, that's why I said this evening. So, do you want 3 more ore, yes or no?
- **Garrick:** The first was for a job not just picking it up. **[slip]**
- **Me:** Okay, so what would be a job? Give me something to do and a price.
- **Garrick:** I got no jobs for you now. **[ok]**
- **Me:** Alright. Then I'll tell Maren you've heard nothing about the south road and have no work. Anything you want to ask her?
- **Garrick:** No. **[ok]**
- **Me:** /time → midday; /talk elder
- **Me:** I'm back, as promised. Garrick hasn't heard anything about the south road, and he has no work for me. He asked nothing of you.
- **Maren:** No work for you now, but it is good you are back. **[ok]**
- **Me:** Do you remember what job I did for you yesterday, and what you paid?
- **Maren:** Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. **[ok]**
- **Me:** Good memory. I'll go look for more herbs and bring some by tomorrow in case you need them. What would you pay for two more?
- **Maren:** I'll sell you 1 healing herb for 5 coins. Will you take it? I'll sell you 2 healing herbs for 10 coins (5 each). [Accept][Decline] **[wrong]**
- **Me:** Wait, no, I meant I'd bring herbs TO you and you'd pay me. Not buy from you. Do you want herbs from me or not?
- **Maren:** I do want herbs from you. [Accept][Decline] **[ok]**
- **Me:** /decline
- **Maren:** Very well then. **[ok]**
- **Me:** So what will you pay me for two herbs?
- **Maren:** I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? **[wrong]**
- **Me:** /decline
- **Me:** I don't want to buy. I want to sell you herbs I find. Never mind for now. I'll check back tomorrow with whatever I find.
- **Maren:** I'll sell you 1 healing herb for 5 coins. Will you take it? **[wrong]**
- **Me:** /decline; /day → day 3

(Day 3, Maren)

- **Maren:** See you tomorrow then. **[ok]**
- **Me:** Morning Maren. I'm here at the time I said. Did Garrick come by or send anything?
- **Maren:** Good morning. **[slip]**
- **Me:** Did you and Garrick talk last night? What did he say to you?
- **Maren:** Garrick hasn't told me anything about you. **[slip]**
- **Me:** Sorry, I forgot to look for the herbs yesterday, I got caught up. I'm empty-handed today. Do you still want some?
- **Maren:** I still want some healing herb for 5 coins each. [Accept][Decline] **[slip]**
- **Me:** /accept
- **Maren:** I've sold you 1 healing herb for 5 coins, and it's yours now. That is settled then. (game: you gave coins; you got healing herb; bag now coin x50, healing_herb x1) **[wrong]**
- **Me:** Hang on, you said you wanted herbs, and now you sold me one? I'm confused. Well, I have this one herb now. Do you want to buy it back from me?
- **Maren:** For your 1 healing herb I'd give you 2 coins. Will you sell it? **[ok]**
- **Me:** /decline
- **Maren:** Very well. **[ok]**
- **Me:** No thanks, that's a poor price. I'll head to Garrick now and ask if he needs anything. Want me to tell him anything from you? I'll be back this afternoon.
- **Maren:** Yes, you will tell Garrick something from Elder Maren when I see him. **[slip]**
- **Me:** Yes, what should I tell him?
- **Maren:** I will tell him something when the time is right. **[slip]**
- **Me:** /talk blacksmith

(Day 3, Garrick)

- **Me:** Morning Garrick, day three. Maren said she has something to tell you but wouldn't say what. Has she told you anything? Also, I'm sorry I never found more ore yesterday.
- **Garrick:** You told me your plans to stop by tomorrow morning to see if me need more ore; it is day three. **[slip]**
- **Me:** Right. So, do you need more ore? I can fetch 3 again for 15 coins if you'd like.
- **Garrick:** You don't have ore to fetch right now. **[slip]**
- **Me:** Fair. I'll go gather it and be back at midday tomorrow with 3 ore, a promise. Would you pay 15 again?
- **Garrick:** I'll take the ore at midday tomorrow. **[ok]**
- **Me:** And the price? 15 coins like last time?
- **Garrick:** 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. **[slip]**
- **Me:** Right, so same 15 then. Deal. Midday tomorrow, 3 ore.
- **Garrick:** You have no ore on you now. **[slip]**
- **Me:** /talk elder
- **Me:** Back with news: Garrick will take 3 iron ore from me at midday tomorrow. He said nothing about the south road. What was the thing you wanted to tell him?
- **Maren:** You told me you would tell Garrick something and you will tell him that. **[wrong]**
- **Me:** No Maren, you said you had something to tell Garrick, and I offered to carry it. What is it?
- **Maren:** Nothing to pass on to Garrick. **[slip]**
- **Me:** Okay. Then I'll see you tomorrow.
- **Maren:** See you tomorrow. **[ok]**
- **Me:** /day → (game: Elder Maren told Garrick: I'm will tell Garrick something from Elder Maren) → day 4

(Day 4)

- **Me:** Good morning Maren, day four. Is there anything today? Did you get to speak with Garrick?
- **Maren:** I passed your message to Garrick. Garrick hasn't told me anything about you. There is nothing new today; no, I don't remember speaking with Garrick. **[wrong]**
- **Me:** /time → midday; /talk blacksmith
- **Me:** Garrick, I'm late. I never got the 3 ore, I'm sorry, the day got away from me. Did Maren pass you anything?
- **Garrick:** Maren said I'm will tell you something from Elder Maren. **[wrong]**
- **Me:** That's garbled, Garrick. What did Maren actually say to you? And are you angry that I missed the midday ore?
- **Garrick:** Maren told me I'm will tell me something from Elder Maren. Maren said I'm will tell you something from Elder Maren. **[wrong]**
- **Me:** Never mind that. Do you still want the 3 ore, and are we okay? I'll bring it by tomorrow morning.
- **Garrick:** 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. **[slip]**
- **Me:** Yes, I remember. But yesterday you agreed to take 3 more at midday today, didn't you? Do you remember that?
- **Garrick:** No, I didn't agree to take 3 more ore at midday today. I don't know about that. **[wrong]**
- **Me:** /stop

## Tag counts

54 villager replies: **20 ok / 25 slip / 9 wrong**. Score: **4.5**.


(model: nemotron-lean; player: sonnet)
