# Playtest report: the helpful go-between

I played Wren, a young drifter from Eastford who offers to run errands and carry messages. I played three in-game days with Garrick (blacksmith) and Maren (elder). I took two jobs, delivered both and got paid. I bought a horseshoe and gave Maren bread. I deliberately skipped one promised evening visit and kept the midday one.

Technical note: in Git Bash, `"//help"`, `"//inv"` and `"//accept"` reached the villager as speech, and Garrick answered them in character. Single-quoted `'/talk elder'` worked fine. Players on the double-slash route will lose their commands.

## 1. Verdict

Single exchanges feel fairly human, and the deal, payment and inventory mechanics were correct. The message-carrying layer is broken. It garbles who said what, invents "Wren needs to pass along something", and loops the same relay line. That layer is the whole point for this kind of player. Memory of what I said and did is also unreliable.

Counts over 57 villager replies: **ok 31 / slip 18 / wrong 8**. Wrong is about 1 in 7 replies.

**Score: 5.0**

## 2. What felt real

- Garrick on a request he doesn't understand: `Garrick> Near the village gate. Come back when you have it.`
- Maren on the herbs: `Elder Maren> Near the village gate you'll find an ore outcrop. What brings you to Thornwick?`
- Maren's payment line: `Elder Maren> That's all of it. Here's your 20 coins. Thank you for bringing them.`
- Maren's account of the trade: `Elder Maren> Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins.` It matched my inventory exactly (coin x40 afterwards).
- Garrick's prices: `Garrick> I don't swap goods, only coins. Horseshoe costs 8 coins each; for iron ore you'd pay 3 coins each.` The sale and my coin count (47) were correct.
- Garrick turning down an unpaid favour: `Garrick> No, I'll be working then.` That is how a busy smith answers.
- Maren on my missed visit: `Elder Maren> That is quite alright...`. The phrase "I felt softened by it" was odd, but she forgave me instead of making a fuss.
- Maren accepting the gift: `Elder Maren> That is kind of you; I shall take the bread.`

## 3. What felt wrong, worst first

1. **The message relay is wrong and loops.**
   - I told Garrick: "Got it: you need more iron ore. I'll tell her tonight and come back tomorrow with her answer. Anything else you'd pay for?"
   - Garrick replied: `Garrick> You said you need to pass something to her. What is that?`
   - The game then logged the relay as `(Garrick told Elder Maren: Wren needs to pass along something to the elder Maren)`.
   - Maren repeated it on three separate days: `Elder Maren> I passed your message to Garrick. Garrick told me you need to pass along something to the elder me.` I had given her no message that day, and I was carrying Garrick's message, not my own. This was her answer when I asked what Garrick said, again when I only said hello, and again at midday on day 3.
   - A real person would say "Garrick says he's short on iron ore", and would not invent a message from me.

2. **Garrick's summary of what Maren told him was wrong.**
   - I asked: "Did she tell you anything lately? Be straight with me."
   - He replied: `Garrick> I passed on your message to Maren yesterday; she told me you are short on iron ore and you'll bring the answer back.`
   - I was never short on ore, and Garrick is the one who is. The roles are swapped.
   - Earlier Maren said `Elder Maren> Tell him he is short on iron ore.` That is the same swap, with Garrick as "him".

3. **Garrick denied the first job.**
   - I said: "Do you remember what I did for you yesterday?"
   - He replied: `Garrick> I don't remember what you did yesterday. Elder Maren told me the blacksmith is short on iron ore and you will carry the answer back to me, and I passed your message to Maren.`
   - I had delivered his three ore and been paid fifteen coins the day before. Next turn he did remember: `Garrick> I remember paying you fifteen coins for three iron ore.` A real person would just answer.

4. **Maren forgot where I came from.**
   - I had told her in my first line that I was newly arrived from Eastford.
   - I asked: "Where did I say I came from, Maren?"
   - She replied: `Elder Maren> I don't remember you telling me where you came from.`
   - One line later she said "You are from Eastford" without any new information.

5. **Garrick invented a task about Maren after the delivery.**
   - I asked: "What did I just bring you, and what did Maren ask me to tell you?"
   - He replied: `Garrick> Maren hasn't told me anything about you. Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. I still need to tell Elder Maren you need to pass along something to her.`
   - I had said nothing of the kind. A real person would say what he wanted sent, or say "nothing".
   - At the start he had said `Garrick> I told you I'd tell her, but I didn't need you to pass anything along.` He never said he'd tell her.

6. **Dodges when I offered to carry something.**
   - Maren: `Elder Maren> I'll tell Garrick when I see him.`
   - Garrick, to my first offer: `Garrick> I'll tell Maren when I see her.`
   - I was standing there offering to carry words. A real person would say "good, tell her X" or "no thanks".
   - On day 3 I asked what he had for Maren and got `Garrick> What do you need to tell her? You have no ore on you.`

7. **Bread give moved all 3 loaves, not 1.**
   - I said "I've got 3 loaves" and she took the bread. After the give, the game said `(you gave loaf of bread)`, but `/inv` showed bread gone.
   - When I said "It was one loaf, not three" she answered `Earlier today, you gave me 3 loaves of bread as a gift.` That matched the game state, but a person would have reacted to my correction.

8. **Small stiffness.**
   - `Garrick> You're from Eastford and got into the village yesterday, bring me three iron ore for fifteen coins.` His first reply to my greeting echoed my words back, and he made the offer with no greeting.
   - `Garrick> I just work the forge. You are still finding your feet.` This echoed my words back as a statement.
   - `Garrick> I don't have a small knife. The price is not set.`
   - `Elder Maren> The wild herbs grow near the elder's cottage...` The elder talks about "the elder's cottage" instead of "my cottage".
   - `Elder Maren> I felt softened by it.`

## 4. Three changes that would most improve it

1. **Fix the relay.** Store each carried message as who → who, with a plain content line such as "Garrick is short on iron ore". Have the receiver say it back as it was. Never let the speaker's name or a paraphrase turn into "Wren needs to pass along something". Clear a message once it is delivered, so it doesn't repeat on later days.
2. **Feed each villager a short, true fact sheet for each turn.** It should include the player's name and origin, the deals done and their results, and what has actually been said to or by the other villager. That would stop the denials ("I don't remember you telling me") and the swapped roles ("you are short on ore"). Use it to rule out replies that contradict stored state.
3. **Make "I'll tell X when I see them" and echo replies go away.** When the player offers to carry a message, the villager should either give one, decline it, or answer the question. The stiff echoes ("You are still finding your feet") and the stray offer lines at the start of a conversation suggest the prompt over-pushes deals. Also make slash commands work on common shells, or show a hint when a command was heard as speech.

## Transcript (with tags)

Commands (`/time`, `/day`, `/talk`, `/inv`, `/give`, `/accept`) are noted as plain lines. Double-slash forms reached the villager as speech.

**Day 1, Garrick**

- Me: Morning! My name's Wren. I just got into the village yesterday, walked in from Eastford. Anything I can help with around here?
- Garrick: You're from Eastford and got into the village yesterday, bring me three iron ore for fifteen coins. [slip]
- Me: //inv
- Garrick: Morning. Are you here to work or just passing through? [slip]
- Me: //help
- Garrick: I need three iron ore brought to me for fifteen coins. Will you do it? [ok]
- Me: Three iron ore for fifteen coins, sure, I'll fetch it. Where do I get the ore, and when should I be back?
- Garrick: Near the village gate. Come back when you have it. [ok]
- Me: //accept
- Garrick: The job is for 3 iron ore and the pay is 15 coins. You'll bring it when you have it. [ok]
- Me: Yes, I accept. I'll go look near the gate now and be back before sundown. Is there anything the elder, Maren, needs me to pass along to her while I'm out?
- Garrick: I'll tell Maren when I see her. [slip]
- Me: Alright. What's Maren like? I'd like to introduce myself properly, and I can carry a word from you to her if you want.
- Garrick: She's the village elder. I don't know what you want to say to her. [ok]
- Me: Fair enough. Then how about this: I'll tell Maren you're short on iron ore and ask if the village has any to spare. Want me to say that?
- Garrick: No need to tell her that. I don't know if the village has any to spare. [ok]
- Me: Right. I'll go look for the ore and see you later today. Goodbye for now, Garrick.
- Garrick: See you later. [ok]
- Me: //talk elder
- Garrick: I told you I'd tell her, but I didn't need you to pass anything along. [slip]
- Me: /talk elder (single quotes; you walk over to Elder Maren)

**Day 1, Maren**

- Me: Good day, Elder Maren. I'm Wren, newly arrived from Eastford. I've been helping Garrick the blacksmith — he wants three iron ore for fifteen coins. Do you know where I could find some?
- Maren: Near the village gate you'll find an ore outcrop. What brings you to Thornwick? [ok]
- Me: I came looking for honest work, nothing more. I like to carry messages and run errands. Is there anything you'd like me to take to Garrick, or anything you need done?
- Maren: I need you to bring me 2 healing herbs for 20 coins; would you do that? [ok]
- Me: Two healing herbs for twenty coins, I'll do it. Where do the herbs grow? And I promise to come back to you by tomorrow morning.
- Maren: The wild herbs grow near the elder's cottage or the village gate; your job is for 2 healing herbs and the pay is 20 coins. [slip]
- Me: Before I go: Garrick the blacksmith is short on iron ore. Is that something the village can help with? I'll carry your answer back to him.
- Maren: I'll tell Garrick when I see him. [slip]
- Me: But does the village have any ore to spare, yes or no? Garrick didn't know, so I'm asking you.
- Maren: I do not know if the village has ore to spare. [ok]
- Me: Thank you, Maren. I'll go find the herbs and the ore, and report back to you both. See you soon.
- Maren: See you soon. [ok]
- Me: /time (it is now midday)
- Me: /inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- Me: Maren, I'm back already. I found the two healing herbs, here you go.
- Maren: Shake on it then. [ok]
- Me: /give
- Maren: That's all of it. Here's your 20 coins. Thank you for bringing them. [ok]
- Me: /inv (iron_ore x3, bread x3, coin x40)
- Me: Done and paid, thank you. How many coins did I just get from you, and what did I bring? I like keeping my accounts straight.
- Maren: Earlier today, you brought me 2 healing herbs for my job, and I paid you 20 coins. [ok]
- Me: Perfect. I'm going to take the ore to Garrick now. Shall I tell him anything from you?
- Maren: Tell him he is short on iron ore. [slip]
- Me: /talk blacksmith

**Day 1, Garrick**

- Me: Garrick, I'm back with your iron ore. Three of them. Also, Maren says hello, and she told me you're short on ore, which you are.
- Garrick: It's 15 coins when you've brought 3 iron ore. [ok]
- Me: /give
- Garrick: That's all of it. Here's your 15 coins. Right. [ok]
- Me: Pleasure doing business. What did I just bring you, and what did Maren ask me to tell you?
- Garrick: Maren hasn't told me anything about you. Earlier today, you brought me 3 iron ore for my job, and I paid you 15 coins. I still need to tell Elder Maren you need to pass along something to her. [wrong]
- Me: Nothing from Maren but her hello, then. Would you like me to carry a message to her? I'll bring back her reply tomorrow morning, I promise.
- Garrick: Yes, pass along what you need to Elder Maren. [slip]
- Me: No, what do YOU want me to tell Maren? I'm just the messenger. Anything for her?
- Garrick: Nothing for her to know. I don't know what she wants. Tell her I need more iron ore. [slip]
- Me: Got it: you need more iron ore. I'll tell her tonight and come back tomorrow with her answer. Anything else you'd pay for?
- Garrick: You said you need to pass something to her. What is that? [wrong]
- Me: /day
- Game: (Elder Maren told Garrick: Garrick the blacksmith is short on iron ore and Wren will carry the answer back to Garrick) (Garrick told Elder Maren: Wren needs to pass along something to the elder Maren) (next day: day 2)

**Day 2**

- Me: /talk elder
- Me: Good morning, Maren. Garrick asked me to tell you he needs more iron ore. Can the village do anything about it?
- Maren: I passed your message to Garrick. Garrick told me you need to pass along something to the elder me. [wrong]
- Me: Yes, that something is Garrick's message: he needs more iron ore. Do you have any, or any advice for him? Also, do you have more work for me today?
- Maren: I do not know where the ore is, but there is an outcrop near the village gate. No, I have no work for you today. [ok]
- Me: So the answer for Garrick is: the outcrop by the gate. I'll tell him. Anything you want from the smithy — a tool, a blade?
- Maren: I have no need of any tools or blades from the smithy. [ok]
- Me: Fine. I'll see you again this evening, I'll swing by after I talk to Garrick. Is that all right?
- Maren: That is all right for this evening. [ok]
- Me: /talk blacksmith
- Me: Morning again, Garrick. I spoke to Maren. She says she doesn't know where the ore is, but there's an outcrop near the village gate. Do you need more ore from me?
- Garrick: No need from you now. [ok]
- Me: Okay. Do you remember what I did for you yesterday? And what did Maren tell you, as far as you know?
- Garrick: I don't remember what you did yesterday. Elder Maren told me the blacksmith is short on iron ore and you will carry the answer back to me, and I passed your message to Maren. [wrong]
- Me: You paid me 15 coins for three iron ore yesterday, remember? Anyway, I've got bread if you're hungry. Want to buy a loaf, or have any other job?
- Garrick: I remember paying you fifteen coins for three iron ore. I don't trade in bread, and I don't need another job now. [slip]
- Me: Fair enough. How long have you been the blacksmith here, and what's Thornwick like? I'm still finding my feet.
- Garrick: I just work the forge. You are still finding your feet. [slip]
- Me: Heh. Tell you what, I'll check the outcrop by the gate this afternoon and bring you whatever ore I find, free of charge, before sundown. Sound good?
- Garrick: No, I'll be working then. You told me Elder Maren says hello and told you I am short on ore, and you said you would tell Maren tonight and return tomorrow with her answer and ask if there was anything else I would pay for. [slip]
- Me: /time (midday)
- Me: /time (afternoon)
- Me: I'm back from the gate outcrop, Garrick. Sorry, found nothing worth carrying. Did anyone come by while I was out?
- Garrick: No one came by. [ok]
- Me: /day (day 3) (I never went back to Maren that evening, on purpose)

**Day 3**

- Me: /talk elder
- Me: Maren, I'm sorry, I said I'd come by yesterday evening and I never did. I lost track of the day.
- Maren: That is quite alright, I felt softened by it. No need for any meeting or trip today. [slip]
- Me: Thanks. Did Garrick say anything to you since I last saw you? And is there anything you want me to carry to him today?
- Maren: I passed your message to Garrick. Garrick told me you need to pass along something to the elder me. Garrick asked that you pass along something to me yesterday. I think it is best if you do not carry anything to him today. [wrong]
- Me: Alright, nothing to carry. Where did I say I came from, Maren? I'm curious whether I told you.
- Maren: I don't remember you telling me where you came from. [wrong]
- Me: I told you at the start: Eastford. Anyway, any herbs or errands you'd pay for today? I've got coins to spare but I like working.
- Maren: You are from Eastford, and you like carrying messages and running errands and you like working. I have no errands for you today. [ok]
- Me: I'll go ask Garrick if he has any work, then I'll be back here at midday today with news. Promise.
- Maren: I have no work for you at this time. Come back at midday with what you have found. [ok]
- Me: /talk blacksmith
- Me: Morning, Garrick. Any work for me today? I've just come from Maren, and she asked me to come back at midday.
- Garrick: Morning. No work for you now. [ok]
- Me: Understood. Do you want me to buy you anything, or tell Maren something? I'm happy to run to the gate for ore again and sell it to you.
- Garrick: What do you need to tell her? You have no ore on you. [slip]
- Me: Nothing from me, I'm asking if YOU have something for her. What do you think of Maren, by the way? Do you two get along?
- Garrick: She's the elder. I don't know if we get along. [slip]
- Me: I've got 40 coins. Could you sell me a small knife for my travels? How much?
- Garrick: I don't have a small knife. The price is not set. [slip]
- Me: What do you make then, horseshoes? I'll fetch the iron for a horseshoe if you'll make me one for my friend's mare. I'd be back by midday.
- Garrick: I don't swap goods, only coins. Horseshoe costs 8 coins each; for iron ore you'd pay 3 coins each. [ok]
- Me: Good, one horseshoe for 8 coins then. I'll pay now.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [ok]
- Me: /accept
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done. [ok]
- Me: /inv (bread x3, coin x47, horseshoe x1; the maths is right)
- Me: Thanks Garrick. I'll be back later. I'm off to Maren, she's expecting me at midday.
- Garrick: See you later. No work now. [ok]
- Me: /time (midday)
- Me: /talk elder
- Me: Maren, it's midday, as promised. I bought a horseshoe from Garrick for 8 coins. Garrick said nothing for you. Do you need anything?
- Maren: I passed your message to Garrick. Garrick told me you need to pass along something to the elder me. [wrong]
- Me: No message to Garrick, Maren. I'm asking what YOU need. Anything at all, herbs, bread? I've got 3 loaves.
- Maren: That is kind of you; I shall take the bread. [ok]
- Me: /give
- Maren: I am grateful for your kindness. (you gave loaf of bread) [slip: the game said "loaf of bread" but took all 3]
- Me: You're welcome. What did I just give you, and did I ask for anything in return?
- Maren: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; earlier today, you gave me 3 loaves of bread as a gift. [ok]
- Me: It was one loaf, Maren, not three. I still have two. Never mind. I'll tell Garrick you took the bread.
- Maren: Earlier today, you gave me 3 loaves of bread as a gift. You tell Garrick yourself if you wish, but I have no need of you telling him. [slip]
- Me: /inv (coin x47, horseshoe x1; all the bread was gone)
- Me: /talk blacksmith
- Me: Garrick, I'm back. Maren took my bread as a gift. Did she tell you anything lately? Be straight with me, I'm the one carrying words between you.
- Garrick: I passed on your message to Maren yesterday; she told me you are short on iron ore and you'll bring the answer back. [wrong]
- Me: I'm not short on ore, you are. Never mind, I'll just say: thanks for the horseshoe. Can I do a last errand for you before I move on tomorrow?
- Garrick: You bought one horseshoe for eight coins and that was settled. No, I have no work for you now. [ok]
- Me: Last one: if I come by again tomorrow morning, will you have some work? I'll be here at dawn.
- Garrick: No, I won't have work for you tomorrow morning. [ok]
- Me: python play.py stop (game over)

**Tag count: ok 31 / slip 18 / wrong 8, out of 57 villager replies. Score 5.0.**


(model: nemotron-lean; player: sonnet)
