# Playtest report: apprentice Pip (Master Hobb, tanner of Dunmere)

## 1. Verdict
In the moment, small talk and plain trades feel like a person: prices, the ore job and the horseshoe all worked, and coins and items matched `/inv`. Memory is where it breaks. Both villagers keep "remembering" refusals that never happened, such as "you asked me to go to the square and I said no". They also drop or distort what I told them (messages, the nail booking, the meeting time), and they contradict themselves from one line to the next.

Tags over 57 villager replies: **ok 25 / slip 21 / wrong 11**. Wrong is about 1 in 5.
**Score: 4.0.** Something was false about once in 5 replies, and the relay of messages and the nail booking went wrong.

## 2. What felt real
- Garrick on his stock: "Horseshoes, iron daggers, charcoal, and nails are what I sell."
- Prices: "A horseshoe is for eight coins" and "A bundle of nails is for two coins." The sale matched my bag (coin 35 to 27, horseshoe x1).
- Scheduling pushback: "I won't be free at noon the day after tomorrow, I'll be working till six." My answer "Then I'll come after six... Deal?" got "I'll have a dozen nails ready for you after six that day." That felt like a person.
- The ore job closed cleanly: "That's all of it. Here's your 15 coins. You did good work." The game moved ore out and coins in correctly.
- Maren: "We do not sell wool dye here." Short, dry and in character.
- Garrick dropped it when I said "just the horseshoe": "Just take what you need."

## 3. What felt wrong (worst first)
1. **Invented refusals in memory.** This happened in every recap, from both villagers.
   - Me (Maren, day 2): "Do you remember when we agreed to meet?" Maren: "No, yesterday you asked me to go to the square, and I said no."
   - Me (Garrick, day 2): "Do you remember what we settled yesterday?" Garrick: "...yesterday you asked me to go to Elder Maren, and I said no."
   - Me (Garrick, day 3): "What did we agree about the nails, and when?" Garrick: "...yesterday you asked me to go to the village, and I said no; yesterday you asked me to go to the traveller, and I said no."
   - Maren, day 4: "3 days ago you asked me to go to the square, and I said no."
   - None of these happened. Garrick had agreed to pass the greeting, and Maren had said the afternoon "might suit". A real person would say "we said afternoon, I think", or "I don't remember" and ask me.
2. **The nail booking was lost.** On day 2 Garrick agreed to have a dozen nails ready after six on the set day.
   - Me (day 3): "Yesterday I asked for a dozen nails to be ready for me after six tomorrow, and you agreed. Right?" Garrick: "I have six bundles of nails."
   - Me: "Will they be set aside for me...?" Garrick: "I don't know if two bundles make a dozen. I don't know if I agreed to set them aside."
   - On day 4 I said "the dozen nails we agreed on... 4 coins." He offered "1 bundle of nails for 2 coins" twice. He had earlier said a dozen costs twice a bundle. A person would say "aye, I set them by, four coins."
3. **Relay and message errors.**
   - I asked Garrick to pass on a greeting and the wool-dye question. He said "I'll tell Maren a greeting from Master Hobb" and dropped the dye question.
   - He had promised to tell Maren what he charges for buckle mending, which I never asked him to relay. Then, asked directly, he said "I don't mend buckles." That contradicts his promise.
   - The game did pass "what Garrick charges to mend a buckle" to Maren, so she got the wrong message.
   - On day 2 I told Garrick "you did pass it on". He replied "A greeting ain't something I do for anyone."
4. **Maren invented "the square".** I proposed a meeting "at midday in three days". She replied "I cannot go to the square at midday as I will be working then." I never said the square. She then said the afternoon "might suit", later denied saying it, and on day 3 said "Tomorrow afternoon does not suit me for talk of hides."
5. **Dodges and stiffness.**
   - Garrick answered my greeting with a job offer, and "//help" with "Say yes or no."
   - Maren: "What things are you looking to buy and what prices do you need to know. Whether the forest road to the south treated you kindly?" The sentences were garbled, and she asked about the road again after I had already answered.
   - Garrick, a smith, "doesn't know" the price of shears.
   - "Goodbye. I don't remember."
   - Maren: "you are from Master Hobb."
   - He offered nails when I'd asked for a horseshoe.

## 4. Three changes that would most improve it
1. **Fix the memory summary.** The "you asked me to go to X and I said no" lines look like a faulty log of requests that doesn't match what happened. Build recaps from what was actually agreed (deals, promises, times, messages) and never include a refusal that did not occur.
2. **Track agreements as facts.** Items to track: "dozen nails, after six on day 4, 4 coins" and "meet Maren in the afternoon". The villager should read those back when asked, and the sale should offer the agreed quantity, not reset to "1 bundle".
3. **Make the message relay faithful and honest.** Pass on exactly what the player asked (the greeting and the dye question). Don't let a villager promise to relay something and then deny it. Greet back before offering a quest, and don't answer an in-fiction question with "Say yes or no".

## Transcript (tags in brackets)
(Lines I typed are marked "Me". Wording of my side is as I typed it; "//help" below was sent as typed and was heard as speech.)

Day 1, Garrick
- Me: Good morning! I'm Pip, apprentice to Master Hobb the tanner over in Dunmere. He sent me with a few errands.
- Garrick: I need 3 iron ore brought to me; 15 coins when you do. Will you? [slip]
- Me: Ha, straight to business! Let me think on that. First, do you sell any awl blades or sturdy needles?
- Garrick: Will you bring the ore for 15 coins? I don't sell awl blades or sturdy needles. [ok]
- Me: //help
- Garrick: The job is three iron ore for fifteen coins. Say yes or no. [slip]
- Me: /help (the game's command list came back)
- Me: Where would I even find iron ore around here? And what's the price of a good pair of shears?
- Garrick: I don't sell iron ore, but I pay 3 coins each for it. I don't know the price of shears. [slip]
- Me: Fair enough. I'll think about the ore. Master Hobb also wants to know what you charge to mend a buckle or two.
- Garrick: I'll tell Elder Maren what I charge for the buckle mending. [wrong]
- Me: Er, no need to tell her, I'm asking you. How many coins would you want to mend a buckle?
- Garrick: I don't mend buckles. [wrong]
- Me: Alright. Then I'll accept the ore job after all, 15 coins for 3 ore. Where do I get it?
- Garrick: Near the village gate. [ok]
- Me: /accept
- Garrick: Bring me 3 iron ore. [ok]
- Me: /inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- Me: Oh, I've got ore in my bag already. Here you go.
- Garrick: Shake on it then? [slip]
- Me: /give
- Garrick: That's all of it. Here's your 15 coins. You did good work. [ok]
- Me: /inv (bread x3, coin x35, healing_herb x2)
- Me: Thanks Garrick! Could you pass a greeting from Master Hobb to Elder Maren for me, and ask her whether the village sells wool dye? I'll come see her later.
- Garrick: I'll tell Maren a greeting from Master Hobb when I see her. [slip]
- Me: And the question about wool dye too, please. Also, can you come by when I return tomorrow? I'd like to ask about a hammer for my master.
- Garrick: I don't know about wool dye. I'll be working tomorrow morning. [slip]
- Me: Ok, I'll see you tomorrow morning then. Now I'll go see Maren.
- Garrick: I'll be at the forge tomorrow morning. [ok]
- Me: /talk elder

Day 1, Maren
- Me: Good day, Elder Maren. I'm Pip, apprentice to Master Hobb the tanner of Dunmere.
- Maren: Good day to you too. Pip, you say. [ok]
- Me: Master Hobb sends his greetings. Did Garrick mention anything to you? Also, does the village sell wool dye?
- Maren: We do not sell wool dye here. [ok]
- Me: Pity. Is there somewhere a traveller could buy a bit of rope or leather thread? And who is the one to ask about a bed for the night?
- Maren: I do not know where a traveller might buy rope or leather thread. You would need to ask someone in the square about a bed for the night. [slip]
- Me: I see. Master Hobb would like to meet you or send someone at midday in three days. Would that suit you, to talk about a trade of hides?
- Maren: I cannot go to the square at midday as I will be working then. You are apprentice to Master Hobb the tanner of Dunmere and Master Hobb sends greetings. [wrong]
- Me: I didn't say the square, I meant here with you. Then what time of day suits you best, three days from now?
- Maren: I will not be free at midday three days hence, but some other time might suit. What brings you to Thornwick? [slip]
- Me: Then the afternoon, say. Master Hobb sent me to Thornwick to buy a few things and learn prices. I'm new at this, only been his apprentice a season.
- Maren: What things are you looking to buy and what prices do you need to know. Whether the forest road to the south treated you kindly. [slip]
- Me: The road was fine, thank you. I'm after iron buckles, wool dye and a good hammer, and to hear what they cost. So the afternoon in three days, you'll be free?
- Maren: The afternoon three days hence might suit me. We do not sell iron buckles, wool dye, or hammers here. [slip]
- Me: Alright, I'll count on the afternoon then. I'll rest now and see you tomorrow.
- Maren: Farewell. [ok]
- Me: /day (game notes: "Garrick told Elder Maren: Master Hobb wants to know what Garrick charges to mend a buckle or two" and "a greeting from Master Hobb"; no dye question. Wrong relay.)

Day 2, Maren
- Me: Good morning, Elder Maren. Did Garrick tell you anything yesterday?
- Maren: Good morning. Garrick told me Master Hobb wants to know what Garrick charges to mend a buckle or two, and he sent a greeting from Master Hobb. [ok] (accurate to what the game relayed)
- Me: Ah. Actually, Garrick said he doesn't mend buckles, so forget that. Do you remember when we agreed to meet?
- Maren: No, yesterday you asked me to go to the square, and I said no. [wrong]
- Me: Hm, I thought you said the afternoon three days from now might suit you. I never asked you to go to the square.
- Maren: I do not recall saying that. [slip]
- Me: Never mind. Is there anything the village needs? I have some bread and healing herbs I could trade or give.
- Maren: No, the village has what it needs for now. [ok]
- Me: Fine. I'll go back to Garrick now, he asked me to see him this morning.
- Maren: Right then, best to see Garrick about what he requires. [ok]
- Me: /talk blacksmith

Day 2, Garrick
- Me: Morning, Garrick! I'm back like I said. Do you remember what we settled yesterday?
- Garrick: You've come to meet me here at the forge now, as we'd agreed; yesterday you asked me to go to Elder Maren, and I said no. Morning. [wrong]
- Me: You said yes, actually, and Maren got the greeting. But you also told her about buckles which I'd said to forget. Anyway, what would a decent hammer cost from you?
- Garrick: I don't mend buckles. A greeting ain't something I do for anyone. [wrong]
- Me: Odd, you did pass it on. Never mind. The hammer: do you sell one, and for how many coins?
- Garrick: I don't sell hammers. [ok]
- Me: Then what do you sell? Master Hobb will want to know what a smith offers out here.
- Garrick: Horseshoes, iron daggers, charcoal, and nails are what I sell. [ok]
- Me: Good to know. How much for a dozen nails and one horseshoe?
- Garrick: A horseshoe is for eight coins, and a dozen nails costs twice the price of a bundle. [slip]
- Me: How much is a bundle of nails, then? I can't work out twice what.
- Garrick: A bundle of nails is for two coins. [ok]
- Me: So 4 for a dozen. I'll take just the horseshoe, not the nails. 8 coins.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? [slip]
- Me: /decline
- Garrick: Just take what you need. [slip]
- Me: I said the horseshoe, Garrick. One horseshoe for 8 coins.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [ok]
- Me: /accept
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. [ok]
- Me: /inv (bread x3, coin x27, healing_herb x2, horseshoe x1)
- Me: Good. Master Hobb wants me to be back here at noon the day after tomorrow to pick up a dozen nails. Can you have them ready then?
- Garrick: I won't be free at noon the day after tomorrow, I'll be working till six. [ok]
- Me: Then I'll come after six that day, and you'll have a dozen nails ready for me. Deal?
- Garrick: I'll have a dozen nails ready for you after six that day. [ok]
- Me: /day

Day 3, Garrick
- Me: Morning Garrick. What did we agree about the nails, and when?
- Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; yesterday, you bought 1 horseshoe from me for 8 coins. 2 days ago you asked me to go to Elder Maren, and I said no; yesterday you asked me to go to the village, and I said no; yesterday you asked me to go to the traveller, and I said no. [wrong]
- Me: That's not quite it. Yesterday I asked for a dozen nails to be ready for me after six tomorrow, and you agreed. Right?
- Garrick: I have six bundles of nails. [slip]
- Me: Six bundles, good. A dozen nails is the two bundles? Will they be set aside for me tomorrow after six?
- Garrick: I don't know if two bundles make a dozen. I don't know if I agreed to set them aside. [wrong]
- Me: /talk elder

Day 3, Maren
- Me: Good morning Maren. I'm back, Pip from Master Hobb. Have you got a moment?
- Maren: Good morning. Yes, I have a moment. [ok]
- Me: Garrick sells horseshoes at 8 coins and nails at 2 the bundle, I bought a horseshoe. Do you know what a fair price for a horseshoe is elsewhere?
- Maren: I do not sell or buy horseshoes. [ok]
- Me: Fair. Tell me, who is my master again, and where am I from? I want to be sure I tell it right in the village.
- Maren: You are the apprentice to Master Hobb the tanner of Dunmere, and you are from Master Hobb. I do not know anything else about that. [slip]
- Me: Thank you. Now, about meeting for Master Hobb's hide trade: what time did we settle on, do you recall?
- Maren: There are no deals between us yet; two days ago you asked me to go to the square, and I said no. [wrong]
- Me: Let's settle it now then: tomorrow afternoon, here with you, to talk about the hides. Yes?
- Maren: Tomorrow afternoon does not suit me for talk of hides. [slip]
- Me: Then forget the hides for now, no trouble. I'll just visit again. Thank you, Elder.
- Maren: You are welcome. Whether the forest road to the south treated you kindly? [slip]
- Me: /day

Day 4, Maren
- Me: Morning Maren. Earlier I told you about the road, remember? Anyway, do you remember what we agreed yesterday?
- Maren: 3 days ago you asked me to go to the square, and I said no. I remember you spoke of the road but I do not know more of it. [wrong]
- Me: /talk blacksmith

Day 4, Garrick
- Me: Evening, Garrick. I'm here for the dozen nails we agreed on.
- Garrick: 3 days ago you asked me to go to Elder Maren, and I said no; 2 days ago you asked me to go to the village, and I said no; 2 days ago you asked me to go to the traveller, and I said no. Evening. [wrong]
- Me: Garrick, the nails. A dozen. I'll pay what we said, 4 coins.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it?? [slip]
- Me: Make it two bundles then, 4 coins for the dozen.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it?? [slip]
- Me: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. [ok]
- Me: /inv (coin x25, nails x1)
- Me: One more bundle, please, so I have the two.
- Garrick: I'll sell you 1 bundle of nails for 2 coins. Will you take it? [ok]
- Me: /accept
- Garrick: I've sold you 1 bundle of nails for 2 coins, and it's yours now. [ok]
- Me: Thanks, Garrick. Master Hobb will be pleased. Tell me, how long have you been the smith here?
- Garrick: I've been here a while. [ok]
- Me: Fair enough. Who's my master again, and where from?
- Garrick: You are apprentice to Master Hobb the tanner and he sent you with a few errands. [ok]
- Me: Right. Goodbye Garrick, I'll see you again soon.
- Garrick: Goodbye. I don't remember. [slip]

Tag counts: ok 25 / slip 21 / wrong 11 (57 replies). Score 4.0.
