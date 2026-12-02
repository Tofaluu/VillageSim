# Playtest report: the helpful go-between (Tam)

I played Tam, a traveller with a cart and a bad knee. Tam offers help, takes jobs, carries greetings between Garrick and Maren, promises to come back at set times, and once or twice doesn't. I played 5 in-game days and 77 inputs (about 50 spoken lines, the rest commands such as /give, /talk and /day).

## 1. Verdict

Talking with them is pleasant and mostly believable. The deals, items and coins were all right: 3 ore for 15 coins, 2 herbs for 20, and the bread. Where it breaks is on promises and plans. Garrick said I'd made no promises, both villagers invented plans nobody had made, and each kept answering "can I help / what did X say" with a stock line.

Tags over 51 villager replies: **ok 31 / slip 16 / wrong 4**.
Wrong is about 1 in 13 replies, which puts it between 7 (1 in 15) and 6 (1 in 10).

**Score: 6.5**

## 2. What felt real

- Maren handled my missed visit like a person would: "You did promise to come by yesterday evening, but a bad knee has a way of changing plans."
- She took the bread gift warmly: "I would gladly take one, thank you kindly. It will certainly make up for the morning's meal."
- She read the message trip back correctly the next morning: "I remember you agreed to give Garrick my regards and thanks, asked if there was anything else before you went to him, and said you'd come back this morning to tell me how he took it."
- Garrick forgave my failures kindly: "No harm done about yesterday - how's that knee holding up?"
- The pay was correct: "3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins." The day count was right too.
- Maren answered a world question sensibly: "There's no mine here, just an ore outcrop near the village gate to the south where anyone can pick it up."
- Maren took my correction well: "I'll save my old legs the walk and wait for you here at the well this evening."
- Garrick sent a real message back: "Give Maren my thanks. Watch your knee on the way."
- The first-day job offers felt natural: "My forge is out of iron ore, so bring me 3 iron ore for 15 coins - will you do it?"

## 3. What felt wrong, worst first

1. **Garrick denies the promise I made.**
   Me: "Good. And what did I promise you, if anything? I lose track of what I've said."
   Garrick: "You didn't promise me anything."
   I had promised him ore from the gate, and he had answered "Bring the ore by if you want." When I pushed ("I thought I said I'd bring you some lumps"), he agreed, so the memory exists but is not used. A real person would have said "You said you'd bring ore from the gate, and you haven't yet."

2. **Maren invents a plan to come with me.**
   Me: "Maren, I'm out to the gate for ore for Garrick. I'll come by this evening and tell you if I found any. Is that alright?"
   Maren: "That's quite alright, Tam. I'll go with you to the village gate this evening - let's meet here at the well."
   I never asked her to come, and she had said her legs were old. A real person would have said "Fine, I'll be at the well when you get back." Her earlier line "Let us walk to the well together now" had the same problem, an action that can't happen.

3. **Garrick invents a meeting.**
   Me: "Fair enough. I'll sleep at the inn and see you tomorrow."
   Garrick: "I can't go to the tavern tomorrow morning, I'll be working until six in the evening."
   Nobody proposed a tavern meeting. This is the same misreading as the repeated "I can't go to the gate with you" (see 5). A real person would have said "Aye, sleep well."

4. **Garrick gives a stale date for my promise.**
   Me (day 3): "Will do. I'll go see Maren, I owe her a visit since I missed yesterday evening."
   Garrick: "...You're to pick up a few lumps of ore at the gate and bring them by tomorrow at noon for my stock, and I won't pay you until it's needed."
   I had said "tomorrow at noon" on day 2, so it was already day 3. He also ignored that I had just said I'd missed it, and he answered my line about Maren with my old promise. A real person would have said "You said noon yesterday. Never mind, I'm not short."

5. **Garrick contradicts himself on ore and work.**
   - Day 2: "I have no work for you right now, Tam. The job pays fifteen coins for three iron ore, no more."
   - Day 3: "Got plenty to hammer out here."
   - Day 4: "I'm always short on ore."
   My question was whether he wanted ore, and the answers conflict. He also answers with the "2 days ago, you brought me 3 iron ore..." recap twice in a row, and the second time it ignored my clarification ("Yes, that deal's done. I mean fresh ore.").

6. **Slips: stock replies, dodges and misreadings (16 in all).**
   - Maren asks about "the forest road to the south" when I said I came by the hill road.
   - Garrick, after I relay Maren's thanks, goes on to "I don't deal in herbs myself", then loops: "I heard her thanks... Aye, I caught it - Maren's always fair... Aye, I heard you - Maren's always good about giving credit."
   - Maren, asked "What did I carry for you to Garrick?", lists the herb job and the bread and forgets the greeting she sent.
   - Maren answers "has Garrick sent any word?" with a non-answer the first time.
   - Maren says "I'll keep an eye on that knee of yours" and "I will gladly tell Garrick that you said hello" when I'm the one carrying the message.
   - The game's day-roll line "Elder Maren told Garrick: Tam said hello" was followed by Garrick saying "Not since yesterday, no", which looks like an event that didn't register for him.
   - Garrick says "I can't go to the gate with you" twice when I only said I was going. The same go-with-me/tavern misreading appears again.
   - `/mem` dumped raw JSON with hundreds of floats. That is a debug tool, not something a player should see.

## 4. Three changes that would most improve it

1. **Make open promises and plans first-class in the prompt.** Hold "Tam said he'd bring ore by noon day 2, not delivered" as an open item with the real day. Ask "what did I promise?", "did I say I'd come back?" and "what did she tell you?" should read from that, and a promise past its day should be called overdue rather than "tomorrow".
2. **Stop villagers from inventing joint plans and movements.** They should not propose "I'll go with you", "walk to the well together" or "tavern tomorrow" unless the player asked, and the model shouldn't treat a mention of a place as an invitation. A simple check against the player's last line would catch "I can't go with you" when the player only said where they were going.
3. **Replace the stock recap and loop lines with answering what was asked.** "N days ago you brought me..." and "Aye, I heard you" should only appear when the question is about the past. Add a check that the reply addresses the player's last message (clarifications like "I mean fresh ore", or a question about what the other villager said). Keep each villager's stance consistent across turns, for example whether Garrick needs ore, and hide `/mem` and `/prompt` from players.

## Transcript (T = Tam, G = Garrick, M = Maren)

Day 1
- T: Morning! I'm Tam, I just came over the hill road with a cart and a bad knee. Anything I can help with around here?
- G: Morning, I'm Garrick. My forge is out of iron ore, so bring me 3 iron ore for 15 coins - will you do it? [Accept][Decline] **[ok]**
- T: /accept
- G: Thanks. Bring those three lumps of ore back here - and can you do anything useful with your hands? [Give] **[ok]**
- T: /inv -> iron_ore x3, bread x3, coin x20, healing_herb x2
- T: Funny, I'm already carrying 3 iron ore. Can I hand them over now? And yes, I can mend harness and carry loads, knee permitting.
- G: Hand over the 3 iron ore and I'll pay you 15 coins. Mending harness is good, steady work, even with a bad knee. [Give] **[ok]**
- T: /give
- G: That's all of it. Here's your 15 coins, and thank you. (gave iron ore; got coins) **[ok]**
- T: /inv -> bread x3, coin x35, healing_herb x2
- T: Done, that's 35 coins in my purse now. Is there anyone in the village I should say hello to? I could carry word for you.
- G: We're square on the ore, and I've no word to send. Go say hello to Elder Maren in her cottage to the west. **[ok]**
- T: I'll go say hello to Maren and come straight back by this evening to tell you what she says. Anything you want me to ask her?
- G: Nothing to ask her. I'll be here at the forge if you come back. **[ok]**
- T: /talk elder
- T: Good day, Elder. I'm Tam, newly arrived. Garrick the smith sent me over to say hello. Is there any work I can help with?
- M: Good day to you, Tam; I am Elder Maren. I need 2 healing herbs brought to me, and 20 coins when you do - will you? [Accept][Decline] **[ok]**
- T: /accept
- M: Thank you kindly, Tam. Bring me 2 healing herbs when you have them, and I will have your 20 coins ready. [Give] **[ok]**
- T: /give
- M: Thank you kindly, Tam, and here is your 20 coins as promised. Tell me, did the forest road to the south treat you kindly? **[slip]**
- T: /inv -> bread x3, coin x55
- T: I came by the hill road actually, not the forest one. Long walk with the cart. Garrick told me you live here, he said to say hello. Does he and you need anything passed between you?
- M: A long walk with a cart is no small thing, and I am glad you took the hill road instead. I will gladly tell Garrick that you said hello when I next see him. **[slip]**
- T: No need, I'll tell him myself. Is there a message you'd like me to carry back to Garrick? I'm going back to him this evening.
- M: I only meant I would let him know you stopped by, though you can tell him yourself if you are heading back to him this evening. Please give Garrick my regards and thank him for sending a helpful hand my way. **[ok]**
- T: Will do, regards and thanks. Anything else? Otherwise I'll be off to Garrick, and I'll come back to you tomorrow morning to tell you how he took it.
- M: Nothing else at all, Tam. Safe travels back to the forge, and I will be glad to hear how he took it. **[ok]**
- T: /talk blacksmith
- T: I'm back. Maren sent her regards and thanks for sending a helpful hand her way. She gave me herb work, 20 coins for 2 herbs.
- G: Good to see you back, Tam. Good on Maren for paying fair, though I don't deal in herbs myself - just iron and charcoal here. **[slip]**
- T: Did you catch the part about her thanks? She seemed fond of you. Anything you need me to fetch before the day's out?
- G: I heard her thanks, though I don't remember anything about her being fond of me. I've got no work for you to fetch right now. Aye, I caught it - Maren's always fair about thanking folks who pull their weight. Aye, I heard you - Maren's always good about giving credit where it's due. **[slip]**
- T: Fair enough. I'll sleep at the inn and see you tomorrow. Might have news from Maren.
- G: I can't go to the tavern tomorrow morning, I'll be working until six in the evening. See you tomorrow, Tam. **[wrong]**
- T: /day -> (Elder Maren told Garrick: Tam said hello) (next day: day 2)

Day 2
- T: Morning, Garrick. Did Maren say anything to you overnight? I'm off to see her like I promised.
- G: Morning. Not since yesterday, no. **[slip]**
- T: /talk elder
- T: Morning, Maren, I said I'd come back. I gave Garrick your regards and thanks. He said he heard it. He didn't have any message for you, though.
- M: Morning, Tam. I remember you agreed to give Garrick my regards and thanks, asked if there was anything else before you went to him, and said you'd come back this morning to tell me how he took it. **[slip]**
- T: Right, and I did. He took it plainly, said you're fair about thanking folks. Do you have any work for me today? My knee is better.
- M: I'm glad your knee is better, and it sounds like Garrick took it well enough. I have no work for you today, though. **[ok]**
- T: Then is there anything you'd like me to ask Garrick for you? Or something the village needs? I'm happy to run errands.
- M: I have nothing for you to ask Garrick, and no errands for you today. As for what the village needs, I don't know of anything right now, though I thank you for asking. **[ok]**
- T: Garrick was out of iron ore yesterday. I sold him three. Does the village have a mine, or do traders bring it?
- M: I don't know about you selling ore to Garrick yesterday, as I don't trade in it. There's no mine here, just an ore outcrop near the village gate to the south where anyone can pick it up. **[ok]**
- T: Good to know. I'll gather a few lumps for Garrick in case he runs short again. I'll be back here by evening to tell you if he wants more.
- M: That's kind of you, Tam. I'll be around this evening if you come by. **[ok]**
- T: /time -> midday
- T: /talk blacksmith
- T: Garrick, Maren says there's an ore outcrop by the south gate. Want me to pick up more iron ore for you? What would you pay?
- G: I have no work for you right now, Tam. The job pays fifteen coins for three iron ore, no more. **[slip]**
- T: So no ore needed right now, but if you run out the price is 15 for three. Got it. Did Maren say anything to you today? She told me she'd let you know I said hello.
- G: Aye, Maren told me you said hello earlier today. Nothing else. **[ok]**
- T: I'll pick up a few lumps at the gate anyway and bring them by tomorrow at noon, so you have stock. Don't pay me till you need them.
- G: I'll be working tomorrow midday until six in the evening, so I can't go with you. Bring the ore by if you want, and I'll pay you when I need it. **[slip]**
- T: /day (I did not go back to Maren that evening) -> day 3
- T: /inv -> bread x3, coin x55

Day 3
- T: Morning Garrick. Sorry, I never got to the gate for ore yesterday. My knee again. Do you still need any?
- G: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. Morning. **[slip]**
- T: Yes, that deal's done. I mean fresh ore. Are you low again, and do you want me to fetch some today?
- G: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. Got plenty to hammer out here, and you'd best rest that knee. **[slip]**
- T: Will do. I'll go see Maren, I owe her a visit since I missed yesterday evening.
- G: Aye, you're off to see Maren. You're to pick up a few lumps of ore at the gate and bring them by tomorrow at noon for my stock, and I won't pay you until it's needed. **[wrong]**
- T: /talk elder
- T: Maren, I'm sorry, I promised to come by yesterday evening and didn't. Knee. What have you been up to?
- M: You did promise to come by yesterday evening, but a bad knee has a way of changing plans. As for me, I've only had a bad meal this morning and come out to the well to start the day. **[ok]**
- T: A bad meal, that's a shame. I've got three loaves of bread in my bag, want one? No charge.
- M: I would gladly take one, thank you kindly. It will certainly make up for the morning's meal. [Give] **[ok]**
- T: /give
- M: Thank you, Tam. This will do nicely, and it is much appreciated. (gave loaf of bread) **[ok]**
- T: /inv -> bread x2, coin x55
- T: Do you need more healing herbs? I could look for some. Also Garrick wants me to bring him ore. Is there anything you'd like me to tell him?
- M: I have plenty of healing herbs for now, so I have no work for you. As for Garrick, you may tell him I wish him well, though I have no other word to send. **[ok]**
- T: I'll tell him you wish him well. Then I'll go to the gate for ore, and I'll be back here after dark to tell you how he took it. Promise.
- M: I'll hold you to that promise, Tam, provided your knee lets you keep it. Let us walk to the well together now. **[slip]**
- T: /talk blacksmith
- T: Garrick, Maren wishes you well. That's all she sent. I'm off to the gate for ore, back later.
- G: Give Maren my thanks. Watch your knee on the way, and I'll see you when you're back. **[ok]**
- T: /time -> midday
- T: /time -> afternoon
- T: Garrick, back from the gate, but my bag's empty. No lumps at all, sorry. Do you still want me to try again tomorrow?
- G: No harm done. I've no work for you right now, so don't trouble yourself tomorrow. **[ok]**
- T: /talk elder
- T: Maren, I'm back as promised. Garrick sends thanks for your good wishes. He said to watch my knee too.
- M: Welcome back, Tam, and I'm glad to hear Garrick is keeping well. I'll keep an eye on that knee of yours, though you'd do best not to go tripping over your own feet. **[slip]**
- T: What did I carry for you to Garrick, and what did he send back? Just checking we've got it straight.
- M: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you gave me 1 loaf of bread as a gift. As for what he sent back, I know of nothing beyond the thanks you just told me. **[slip]**
- T: I carried your good wishes to him this morning. Anyway, I'll sleep now and come see you tomorrow at breakfast. Will you be at the well?
- M: So you did, and I thank you for it. Yes, I'll meet you at the well tomorrow morning at breakfast - sleep well, Tam. **[ok]**
- T: /day -> day 4

Day 4
- T: Good morning, Maren. At the well like we said. Did you sleep well?
- M: You've come to meet me here at the well now, as we'd agreed. I slept well enough, thank you - how are you this morning? **[slip]**
- T: Much better, the knee is quiet today. Is there any task at all you could use a hand with? Or has Garrick sent any word to you?
- M: I am glad to hear your knee is quiet, though I have no tasks for you today. **[slip]**
- T: And Garrick, has he sent any word to you?
- M: No, he has sent no word to me, though I expect you'll see him this evening. **[ok]**
- T: /talk blacksmith
- T: Morning Garrick. Maren had no word for you today. Anything you want me to ask her, or any job going?
- G: Morning. No job for you today, and nothing I need from Maren. **[ok]**
- T: Alright. What did I bring you on my first day, and what did you pay? I want to be sure I wasn't overpaid.
- G: 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. I pay fair for honest work, so you weren't overpaid. **[ok]**
- T: Good. And what did I promise you, if anything? I lose track of what I've said.
- G: You didn't promise me anything. **[wrong]**
- T: Really? I thought I said I'd bring you some lumps of ore from the gate.
- G: Aye, you did say you'd fetch some from the gate. I'm always short on ore, so bring it by if you have it. **[ok]**
- T: /help, then /mem (raw data dump, not tagged)
- T: I'll try the gate again this afternoon and bring you whatever I find. If I don't turn up by dusk, assume the knee won.
- G: I can't go to the gate with you this afternoon, I'll be working the forge until six in the evening. Mind that knee, and bring the ore by if you manage it. **[slip]**
- T: /talk elder
- T: Maren, I'm out to the gate for ore for Garrick. I'll come by this evening and tell you if I found any. Is that alright?
- M: That's quite alright, Tam. I'll go with you to the village gate this evening - let's meet here at the well. **[wrong]**
- T: You don't need to come along, Maren, just wait for me at the well this evening and I'll tell you what I found.
- M: Very well, Tam, I'll save my old legs the walk and wait for you here at the well this evening. Mind how you go near the gate. **[ok]**
- T: /time -> midday, /time -> afternoon
- T: Evening, Maren. I'm here at the well like I said. I found no ore, I'm afraid, my knee gave out before I got to the gate.
- M: I'm glad you came as you said you would, Tam. I'm sorry to hear your knee gave out on you, though - better no ore than a sore leg. **[ok]**
- T: Thanks. Last thing: would you like me to tell Garrick anything tomorrow, or ask him something for you?
- M: Just give him my good wishes, Tam, and tell him I hope he's keeping well. Rest that knee tonight. **[ok]**
- T: /day -> day 5

Day 5
- T: /talk blacksmith
- T: Morning Garrick. Maren sends her good wishes and hopes you're keeping well. I didn't get ore yesterday, sorry.
- G: Morning, Tam, and tell Maren I'm well enough. No harm done about yesterday - how's that knee holding up? **[ok]**
- T: Knee's fine. Before I go: what has Maren said to you these past days, as far as you remember?
- G: Nothing new from Maren since three days ago. **[ok]**
- T: /stop

**Final count: 51 villager replies. ok 31 / slip 16 / wrong 4. Score 6.5.**


(model: gemini-4-hydrogen; player: sonnet)
