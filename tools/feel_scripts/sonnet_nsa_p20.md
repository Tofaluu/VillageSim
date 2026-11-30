# Playtest report: Pip Fennimore, playful joker (4 in-game days, both villagers)

## 1. Verdict

The deals, items and coins were handled well, and the villagers felt like terse, dry country folk. Their memory and social flow were shakier. They often ignored my jokes, dodged questions, repeated an offer instead of answering, or got the facts of a promise wrong. I played 58 villager replies, with 31 [ok], 24 [slip] and 3 [wrong], so about one false reply in 19. Score: **7.5 / 10**.

Tag counts: ok 31 / slip 24 / wrong 3.

## 2. What felt real

- Garrick's dry deadpan answered my flattery like a real gruff smith: "No, it's not the forearms. No, I don't lift anvils for fun." Also "The blacksmith wins." when I asked who wins a fight with a goose.
- Garrick held his price when I haggled: "It's 1 iron dagger for 20 coins. Do we have a deal?"
- Every trade moved the right items and coins. The ore job paid 15 and charcoal cost 4. The herbs job paid 20 and I later bought herbs for 10. The dagger was 20 and nails 2. I checked `/inv` each time and it matched.
- Maren corrected herself when I pushed back: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you gave me 1 loaf of bread as a gift."
- Day-2 memory was good in places. Garrick said "You brought me 3 iron ore yesterday." and "Your name is Pip." Maren kept "You are a retired goose-wrangler." Maren's relay of my cookie message to Garrick showed in the game log, and she later confirmed it: "Yes, I told Garrick about bringing the horseshoe cookies..."
- Maren's "I do not run a scam, I speak plainly." answered my teasing in character.
- Garrick's day-3 prices matched his day-1 and day-2 stock, and he mentioned "Yesterday, you bought 1 iron dagger from me for 20 coins."

## 3. What felt wrong, worst first

1. **Garrick invented what I promised.**
   - Me: "Aye I did what, exactly? Say it out loud, you big softie."
   - Garrick: "You promised to bring me more ore."
   - I had promised horseshoe cookies, and Maren had told him so. A real person would say "cookies", or admit he forgot.
   - He then asked "What does Maren want?" when I said she had told him. Later he said "No work for you now. I don't remember it."

2. **Maren swapped who paid whom.**
   - Me: "Do you remember what I did for you yesterday?... Ring any bells? And the bread, you cheeky thing."
   - Maren: "I'll sell you 1 loaf of bread for 2 coins." Then, after I declined: "You gave me the herbs and the coins yesterday, and you also gave me a loaf of bread."
   - She paid me the coins. A real person would say "you brought me herbs and I paid you". She also tried to sell me back the bread I had given her, twice, instead of answering the question.

3. **Maren invented a plan.**
   - Me: "Plan for tomorrow: I'll bring you a bundle of nails as a gift, and you owe me one goose riddle. Shake on it?"
   - Maren: "Yes, we will go to the well tomorrow morning, and I will accept the bundle of nails as a gift."
   - There was no well in what I said, and she skipped the riddle. The next day she said "You've come to meet me here at the well now, as we'd agreed." and could not say what we had agreed. A real person would take the riddle or refuse it. She ended up refusing: "I have no riddle to give you, and I shall not make one for you."

Slips (not false, but they broke the illusion):
- Maren asked "What do you like to be called?" right after I gave my name.
- Maren replied "What is it you wish me to pass on?" to a plain story question.
- Maren said "Thank you for the loaf of bread; I'll take it." when I offered a slice in trade for a story. She then refused the story ("I have no silly stories to tell you.").
- On day 2 Garrick said "Morning. What got you?", which is garbled.
- "No deal. Yes, I'll be at the forge tomorrow morning." contradicts itself.
- Garrick said "Thanks for the cookies." when I only promised them, and "Done. Now tell me, can you do anything useful..." before I had handed over the ore.
- Garrick said "I don't know what you look like." while standing in front of me, and "I don't know if she bites" about Maren.
- Maren said "bringing the horseshoe cookies tomorrow" on day 3, with stale tense.
- The first `//help` was heard as speech and made Garrick offer a job out of nowhere.
- Both villagers mostly ignored jokes and flat-refused anything not in their trade script: riddles, stories, banter.
- Garrick's day-3 recital of my backstory ("...the goose ate the flour, you're the most dangerous goose-wrangler in Thornwick.") sounded like reading a notes list.

## 4. Three changes that would most improve it

1. **Make promises and messages exact.** Store what the player said they would bring or do, and feed it back verbatim, with "today" and "tomorrow" shifted when the day changes. Do the same for relayed messages. This would fix the ore-for-cookies swap, the invented well, and the stale "tomorrow".
2. **Keep who gave what to whom straight, and answer the question asked.** Maren's "you gave me the coins" and the repeated bread resale offer came from the model leaning on trade templates. Offers should come only when the player asks to buy or sell. A direct question about yesterday should get a plain recap.
3. **Let villagers play along with small talk.** Riddles, stories, a joke, and "what do I look like" all got "I don't know" or a flat refusal. Give each villager a few opinions, stories and a sense of humour they can use without needing a quest hook. Also stop them asking for facts the player just gave (name, what the player wants).

---

## Transcript (player lines, then villager reply with tag)

Day 1, Garrick
- P: Ha! Morning, big fella. Name's Pip Fennimore, retired goose-wrangler and part-time juggler. Is that a hammer or are you just happy to see me?
  - G: It's Garrick. It's a hammer. [ok]
- P: //help
  - G: Bring me three iron ore for fifteen coins. Will you do it? [Accept][Decline] [slip] (job offer out of nowhere; game command typed as speech)
- P: /help (game command list shown)
- P: Three iron ore for fifteen coins? ... Where would I even dig it up, Garrick? Do geese know about ore?
  - G: The job is for 3 iron ore and pays 15 coins. You find the ore near the village gate. [slip] (ignores the joke)
- P: /accept
  - G: Good. Bring me the three iron ore. [ok]
- P: /inv (bread x3, coin x20, ore x3, herbs x2)
- P: Well would you look at that, the ore was in my pockets the whole time. Goose magic! Here you go.
  - G: Done. Now tell me, can you do anything useful with your hands? [slip] (said "Done" before the give)
- P: /give
  - G: Thanks. The 15 coins was paid. [ok]
- P: /inv (coin x35)
- P: Useful hands? ... What else do you sell, Garrick? And don't say 'hammers'.
  - G: I don't know much about your hands. I sell horseshoes, iron daggers, charcoal, and bundles of nails. [ok]
- P: Charcoal! ... How much for one charcoal?
  - G: Charcoal is 4 coins each. [ok]
- P: /accept
  - G: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. [ok]
- P: Garrick, you're the finest blacksmith in the whole village... do you secretly lift anvils for fun?
  - G: No, it's not the forearms. No, I don't lift anvils for fun. [ok]
- P: Tell you what, I'll be back tomorrow with a dozen horseshoe-shaped cookies... Any flavor requests?
  - G: Thanks for the cookies. [slip]
- P: Haha, no cookies yet, Garrick, tomorrow! ... What's she like? Does she bite?
  - G: I don't know what she's like. I don't know if she bites. She's the elder of Thornwick. [ok]

Day 1, Maren
- P: /talk elder
- P: Greetings, venerable Maren! ... Garrick says you're the elder of Thornwick and that you don't bite...
  - M: Well now, Pip Fennimore, it is good to meet you. What do you like to be called? [slip]
- P: Pip is fine, or 'Your Magnificence'... Anything a goose-wrangler can do for you around Thornwick?
  - M: Bring me two healing herbs for 20 coins if you'd care to do that. [Accept][Decline] [ok]
- P: Twenty coins for two herbs? ... I happen to be carrying exactly two. Accepted!
  - M: The job asks for 2 healing herbs and pays 20 coins for the lot. Will you do it? [slip] (repeats the offer)
- P: /accept
  - M: Thank you, Pip. Bring me the two healing herbs. [ok]
- P: /give
  - M: That's all of it. Here's your 20 coins. [ok]
- P: /inv (coin x51)
- P: Pleasure doing business! ... what's the silliest thing a villager has ever asked you to settle?
  - M: What is it you wish me to pass on? [slip]
- P: Pass on? ... tell Garrick I'm bringing him horseshoe cookies tomorrow...
  - M: I will tell Garrick you are bringing horseshoe cookies to Garrick tomorrow when I see him. [slip] (stilted)
- P: Wonderful. Now, the story: ... I'll trade you a slice of my bread for it.
  - M: Thank you for the loaf of bread; I'll take it. [Give] [slip]
- P: /give
  - M: I am grateful for the gift. [ok]
- P: Now the story, Maren! A deal's a deal...
  - M: I have no silly stories to tell you. [slip]
- P: Ha, fair enough... Goodnight, Maren!
  - M: Goodnight, Pip. [ok]
- P: /day (log: Maren told Garrick about the cookies; day 2)

Day 2, Maren
- P: Good morning, Maren! Sleep well? Do you remember what I did for you yesterday?
  - M: Good morning, how are you? You are a retired goose-wrangler. [slip]
- P: Retired and thriving! But I meant the herbs, Maren. ... And the bread, you cheeky thing.
  - M: I'll sell you 1 loaf of bread for 2 coins. Will you take it? [slip]
- P: /decline
  - M: You gave me the herbs and the coins yesterday, and you also gave me a loaf of bread. [wrong] (she paid the coins)
- P: Selling me my own bread back! ... did Garrick say anything about me? I promised him cookies.
  - M: You told me you are bringing horseshoe cookies to Garrick tomorrow. I'll sell you 1 loaf of bread for 2 coins. [slip]
- P: /decline
  - M: You are welcome to stay as long as you wish. [slip]
- P: Maren, small correction: YOU gave ME the twenty coins... Got any more work for me today?
  - M: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you gave me 1 loaf of bread as a gift. I have no work for you today. [ok]

Day 2, Garrick
- P: /talk blacksmith
- P: Garrick, my friend! Day two. Guess what I've got for you?
  - G: Morning. What got you? [slip]
- P: Nothing! I mean, no cookies. The goose ate the flour. Do you remember what I promised you yesterday?
  - G: Aye, you did. [ok]
- P: Aye I did what, exactly? Say it out loud, you big softie.
  - G: You promised to bring me more ore. [wrong] (I promised cookies)
- P: Ore? No no, COOKIES... Maren even told you...
  - G: What does Maren want? [slip]
- P: Maren wants nothing... Got any work today? I can fetch ore again.
  - G: No work for you now. I don't remember it. [slip]
- P: Fine, fine. What would an iron dagger cost me?
  - G: I'll sell you 1 iron dagger for 20 coins. Will you take it? You want to look dangerous, I don't know that. [ok]
- P: Twenty?! ... Ten and I'll tell all the geese you're my friend.
  - G: It's 1 iron dagger for 20 coins. Do we have a deal? [ok]
- P: /accept
  - G: I've sold you 1 iron dagger for 20 coins, and it's yours now. Done. [ok]
- P: /inv (coin x31, dagger x1)
- P: Behold, the most dangerous goose-wrangler in Thornwick! ... Scale of one to ten.
  - G: I don't know what you look like. [slip]
- P: You wound me. Do you at least remember my name?
  - G: Your name is Pip. I don't know if that's how you are now. [ok]
- P: Correct! And what did I do for you on day one? Hint: it involved rocks.
  - G: You brought me 3 iron ore yesterday. [ok]
- P: Spot on. New promise... tomorrow I'll bring you a loaf of bread, free, for the road. Deal?
  - G: No deal. Yes, I'll be at the forge tomorrow morning. [slip]
- P: Grumpy. Right, see you at the forge.
  - G: See you. [ok]
- P: /day (day 3)

Day 3, Garrick
- P: Morning, Garrick! Day three. What do you remember about me and the cookies?
  - G: You're here. Your name is Pip, you were a retired goose-wrangler, and the goose ate the flour, you're the most dangerous goose-wrangler in Thornwick. [slip]
- P: Ha! Right. Any work for me today? I've got a dagger and a dream.
  - G: No work for you now. [ok]
- P: Then I'll buy some nails. ... And I'm giving you this bread, free, as promised yesterday.
  - G: I'll sell you 1 bundle of nails for 2 coins. Will you take it? Yesterday, you bought 1 iron dagger from me for 20 coins. [ok]
- P: /accept
  - G: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. [ok]
- P: /give
  - G: I didn't ask for anything. [ok]
- P: /inv (bread x2, coin x29, charcoal, dagger, nails)
- P: Fine, keep your pride... if a goose and a blacksmith got into a fight, who wins?
  - G: The blacksmith wins. [ok]

Day 3, Maren
- P: /talk elder
- P: Maren! Day three... Did you ever tell Garrick about my cookies?
  - M: Yes, I told Garrick about bringing the horseshoe cookies tomorrow. You are here on day three. [slip]
- P: Bang on. Garrick forgot though, the rascal. Maren, ... Tell me a riddle. A goose-themed one...
  - M: No, I will not tell a riddle, and I have no work for you now. [slip]
- P: Brutal. ... what do you sell then? I've got 29 coins...
  - M: I have a loaf of bread for two coins and a healing herb for five coins. [ok]
- P: Two healing herbs, please. I hear they're good for goose bites.
  - M: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [ok]
- P: /accept
  - M: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. [ok]
- P: Funny: you buy herbs from me for twenty and sell them to me for ten. Maren, are you running a scam?
  - M: I do not run a scam, I speak plainly. [ok]
- P: Plan for tomorrow: I'll bring you a bundle of nails as a gift, and you owe me one goose riddle. Shake on it?
  - M: Yes, we will go to the well tomorrow morning, and I will accept the bundle of nails as a gift. [Give] [wrong] (invented the well; the riddle dropped)
- P: /day (day 4)

Day 4, Maren
- P: Morning Maren! What did we agree on yesterday?
  - M: Yesterday, you bought 2 healing herbs from me for 10 coins. You've come to meet me here at the well now, as we'd agreed. Morning. [slip] (could not say the actual agreement)
- P: /give
  - M: You haven't asked me for anything, so you need not. [ok]
- P: Aw, you're sweet. Last one: the riddle you owe me...
  - M: I have no riddle to give you, and I shall not make one for you. Goodbye. [slip]
- P: /stop (game over)

Totals: 58 villager replies. ok 31, slip 24, wrong 3.
