# Playtest report: Pip Thistlewick, playful joker (4 in-game days, both villagers)

## 1. Verdict

Trades, coins and memory of past days were solid. Both villagers recalled deals correctly, the inventory always matched, and Maren's "No, I did not miss you" felt like a person. Open chat and message-passing fell apart. Garrick often dodged or answered a different question. He twice mangled messages I asked him to relay, and once offered a deal nobody had asked for.

**Tags over 55 villager replies: ok 34 / slip 17 / wrong 4.** That is one wrong reply in about 14.

**Score: 6.5**

## 2. What felt real

- Maren, day 2: "Do you remember what I sold you yesterday?" Reply: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins. No, I did not miss you." The recall was exact and the dry put-down was funny.
- Maren on hats: "A bell rings out, a feather just sits there." A real answer to a silly question, in character.
- Maren on cheese: "It is a small village. I do not know of any local cheese." Plain and believable.
- Maren, day 3: "I do remember you told me Garrick sent a message that the village needs more cheese and that he refused to punch you, which you took as affection." She remembered a joke accurately.
- Garrick on his ledger: "You bought one horseshoe for eight coins yesterday. I don't know of any promise." Right, because he never agreed to my promise.
- Garrick, when I said "Say it back to me": "I will tell Elder Maren that the cheese plan is on when I see her." This was delivered on /day: "(Garrick told Elder Maren: the cheese plan is on)".
- Garrick: "I am a blacksmith, not some tool." A dry reply to my silly question.
- Money and items were always consistent. Inventory went from 20 to 35 to 55 to 58 coins and back down by 8 for each horseshoe. The give and accept buttons did what they said.

## 3. What felt wrong, worst first

1. **Garrick invented a deal and mangled a message request (wrong).**
   - Me: "Two horseshoes! ... Garrick, please give Maren this message: 'the cheese wheel plan is on, bring bread tomorrow'. Can you tell her?"
   - Garrick: "I will tell Maren about 2 horseshoes and I offered 16 coins (8 each) for two. [Accept] [Decline]"
   - He never offered to buy anything. He turned my message into a fake offer with buttons. A real person would say "Sure, I'll tell her" or ask what I meant.
   - My next try got "Yesterday, you bought 1 horseshoe from me for 8 coins; earlier today..." This was a ledger recital instead of an answer. The message only worked on the third attempt.

2. **Garrick contradicted himself after offering work (wrong).**
   - He had just offered the ore job with Accept/Decline buttons.
   - Me: "Three iron ore for 15 coins? Garrick, I already have three lumps in my bag..."
   - Garrick: "We've made no deals, you and I. That's fine. No job right now."
   - He withdrew his own pending offer. A real person would say "Yes, three ore, fifteen coins, still on."
   - It still worked when I pressed /accept.

3. **Garbled message relay (wrong).**
   - Me: "Want me to tell her anything... 'Garrick says hi and thinks you're gorgeous'?" Garrick: "No need to tell her anything for me. Yes, I think you're gorgeous." He seemed to say that I was gorgeous.
   - Me: "You tell ME what to say to her. Message for Maren, go: I'll carry it." Garrick: "I will tell Maren you will carry it."
   - The game then delivered "(Garrick told Elder Maren: Pip will carry it)". Maren repeated that nonsense on days 3 and 4: "Garrick told me you will carry it."
   - A real person would have said something like "Tell her the forge needs coal."

4. **Dodges on simple questions (slips).**
   - "what's the strangest thing anyone's ever asked you to forge?" got "I don't know. You need to say what you want me to pass on." Then "I don't know."
   - "Go on, punch me" got "No." That one is funny.
   - "I promise I'll bring you more iron ore tomorrow..." got "No job for you tomorrow either." He cannot know that.
   - "Maren, will you be doing anything fun?" got a recap of the day's deals instead of a plan.
   - "I do not have hats to offer you." She answered a request I never made.
   - Haggling ("make it two each"): she repeated the same offer word for word.
   - "Want it back for 10 coins?" got "I don't know about your lucky horseshoe. I don't know about that price." He had just recited that sale.

5. **Recap reflex (slips).** When Maren is asked anything she doesn't know, she lists the deals. "Do you think [the horseshoe]'ll bring luck, or just a limp?" got the herbs-and-bread recital. "...did you agree to pay me ten coins for a cheese wheel?" got "3 days ago, you sold me 3 loaves of bread for 3 coins." The plan was never answered. She said "Let me think on that" twice and never decided. When I told her about the horseshoe she did not comment on it.

6. **Small oddities (slips).**
   - "I am only here for water this morning" has no context.
   - "Garrick needs more cheese then" misread my relay.
   - "Garrick told me ... the cheese wheel plan is on, bring bread today" was relayed word for word. I had no bread, and she never agreed to a plan.

## 4. Three changes that would help most

1. **Message passing.** Pass the player's exact words to the other villager. Don't let the NPC paraphrase them, don't produce "Pip will carry it", and don't build offer buttons out of a relay request. A relay that fails on the first try, or is garbled, breaks the sense that they are people.
2. **Stop the ledger recital as a fallback.** Open and silly questions (favourite thing to hammer, what is the strangest forge job, plans for the day) should get a short in-character answer or an honest "no idea". Today they get "I don't know", a deal recap, or a refusal to talk. The memory is good. It is just used where nobody asked for it.
3. **Keep offers and promises consistent.** A pending offer should not be withdrawn in the next line. A haggle should get a counter, a refusal or a "that's my price", not a copy of the old offer. "Let me think on that" needs a decision by the next line or the next day.

## Full transcript with tags

Player lines are marked **P**. Villager replies carry the tags.

```
P: Ha! Morning, Garrick. Name's Pip Thistlewick, wandering cheese-taster. Is it true you hammer metal for a living, or do you just glare at it until it behaves?
Garrick: Hammer it. You here to work or just passing through?                                  [ok]
P: /help
P: Both! Passing through, but my wallet is lighter than a goose feather. Got any odd jobs? ...
Garrick: Bring me a measure of 3 iron ore for 15 coins. Will you do that? [Accept][Decline]   [ok]
P: /inv  -> iron_ore x3, bread x3, coin x20, healing_herb x2
P: Three iron ore for 15 coins? Garrick, I already have three lumps in my bag. Suspiciously convenient. Did you slip them in while I was admiring your biceps?
Garrick: We've made no deals, you and I. That's fine. No job right now.                        [wrong]
P: /accept
Garrick: Bring the 3 iron ore. [Give]                                                          [ok]
P: /give
Garrick: Thanks. You earned your 15 coins.                                                     [ok]
P: /inv -> bread x3, coin x35, healing_herb x2
P: Easiest fifteen coins of my life. ... Do you want to buy some bread? ... one of which I've named Gerald.
Garrick: No need for bread.                                                                    [ok]
P: Gerald will be devastated. Tell me, Garrick, what's the strangest thing anyone's ever asked you to forge?
Garrick: I don't know. You need to say what you want me to pass on.                            [slip]
P: Pass on? ... A golden spoon? A sword for a chicken?
Garrick: I don't know.                                                                         [slip]
P: Fair enough, a man of mystery. ... Want me to tell her anything for you? Like 'Garrick says hi and thinks you're gorgeous'?
Garrick: No need to tell her anything for me. Yes, I think you're gorgeous.                    [wrong]
P: Garrick, I'm touched, but I meant the elder, not me. ... what's your favourite thing to hammer?
Garrick: Nothing specific. No work for you now.                                                [slip]
P: /talk elder
P: Greetings, Elder Maren! ... Garrick the blacksmith says hello. And that you're gorgeous, though he may have been talking about me.
Maren: Hello there. Pip, you say.                                                              [ok]
P: That's me! Is this a nice village? Any local cheese I should know about, or is it all turnips and gossip?
Maren: It is a small village. I do not know of any local cheese.                               [ok]
P: Tragic. ... Is there any work an honest rogue like me could do for you? I've got bread and healing herbs ...
Maren: I need two healing herbs brought to me for twenty coins when you do. Will you? [Accept][Decline]  [ok]
P: /accept
Maren: Thank you. Bring me the two healing herbs. [Give]                                       [ok]
P: /give
Maren: That's all of it. Here's your twenty coins.                                             [ok]
P: /inv -> bread x3, coin x55
P: Maren, you're a lifesaver. Fifty-five coins! ... feather or a bell on the hat?
Maren: I do not have hats to offer you.                                                        [slip]
P: Ha, no, I wasn't asking you for a hat! ... Feather or bell?
Maren: A bell rings out, a feather just sits there.                                            [ok]
P: Do you want any bread? Three loaves ... One is called Gerald but he's negotiable.
Maren: I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do? [Accept][Decline]  [ok]
P: One coin each for Gerald's family? Daylight robbery! Make it two each and I'll throw in a bow.
Maren: I could pay you 3 coins (1 each) for your 3 loaves of bread. Would that do?             [slip]
P: /accept
Maren: You've sold me 3 loaves of bread, and here's your 3 coins (1 each). Is settled.         [ok]
P: Poor Gerald. ... Any plans for the day? Will you be doing anything fun, like arguing with Garrick?
Maren: Earlier today, you brought me 2 healing herbs ... and you sold me 3 loaves of bread for 3 coins. I do not know about arguing with Garrick.   [slip]
P: /day  -> day 2
P: Good morning, Maren! Did you miss me? Be honest. Do you remember what I sold you yesterday?
Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins and you sold me 3 loaves of bread for 3 coins. No, I did not miss you.   [ok]
P: Ouch! ... Do you have any new work for me today?
Maren: I have no new work for you today. You might look for something else around the village. [ok]
P: /talk blacksmith
P: Morning, Garrick! Pip again. Remember me? What did I do for you yesterday?
Garrick: Morning. You are Pip.                                                                 [ok]
P: Right! And the ore? Did I bring you something, and what did you pay me?
Garrick: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. Nothing else. [ok]
P: Correct, you've got a memory like an anvil. Any job today?
Garrick: No job for you today.                                                                 [ok]
P: Then at least sell me something. ... Got any nails, a small knife, a horseshoe for luck?
Garrick: You can have 1 horseshoe for 8 coins. Deal? You want them? [Accept][Decline]         [ok]
P: /accept
Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Done.                      [ok]
P: Lucky horseshoe acquired. ... Go on, punch me to test it. Gently.
Garrick: No.                                                                                   [ok]
P: I promise I'll bring you more iron ore tomorrow if you promise to have a job for me. Deal?
Garrick: No job for you tomorrow either.                                                       [slip]
P: Harsh! Fine. I'm going to the elder ... Anything you want me to relay? A message, an apology, a love poem?
Garrick: Maren hasn't told me anything about you. What do you want me to say?                   [slip]
P: No no, you tell ME what to say to her. Message for Maren, go: I'll carry it.
Garrick: I will tell Maren you will carry it.                                                  [wrong]
P: Ha, close enough. I'll tell her: Garrick says the village needs more cheese. Cheers, Garrick. /bye
Garrick: Nothing else.                                                                         [slip]
P: /talk elder
P: Maren! Garrick sent a message: he says the village needs more cheese. Also he refused to punch me ...
Maren: Garrick needs more cheese then, and I'm glad he didn't punch you.                       [slip]
P: I have a horseshoe now. Garrick sold it to me for 8 coins. Do you think it'll bring luck, or just a limp?
Maren: Yesterday, you brought me 2 healing herbs ... 3 coins.                                  [slip]
P: /day -> day 3 ("Garrick told Elder Maren: Pip will carry it")
P: Morning, Maren! Day three ... What do you remember about me, and did Garrick say anything to you?
Maren: Garrick told me you will carry it. You told me your work is a glorious career and it is day three.   [slip]
P: Carry what, exactly? ... Do you remember what I told you about the horseshoe?
Maren: I do remember you told me Garrick sent a message that the village needs more cheese and that he refused to punch you, which you took as affection.   [ok]
P: Great memory! ... Anything you want to buy or any errand today?
Maren: No, I do not want to buy your horseshoe. I am only here for water this morning.        [slip]
P: Water! I could fetch you water. ... imaginary water?
Maren: I do not have any work for you now.                                                     [ok]
P: Cruel but fair. ... tomorrow I'll find you a wheel of cheese ... you'll pay me ten coins. Agreed?
Maren: Hm. Let me think on that.                                                               [ok]
P: Take your time. While you think: how old are you, honestly?
Maren: I am about seventy years old.                                                           [ok]
P: So, about that cheese plan. Yes or no?
Maren: I will think on it a bit longer before saying yes or no.                                [ok]
P: /talk blacksmith
P: Garrick! Day three. Remember what you sold me yesterday? And did I give you any promise?
Garrick: You bought one horseshoe for eight coins yesterday. I don't know of any promise.      [ok]
P: Good memory. I promised iron ore if you promised a job, but you said no. Cold! Do you have a job today?
Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. I have no job for you today.   [ok]
P: Then buy something from me? ... lucky horseshoe ... Want it back for 10 coins?
Garrick: I don't know about your lucky horseshoe. I don't know about that price.               [slip]
P: It's the one YOU sold me. Eight coins. ... Are you messing with me, Garrick?
Garrick: 2 days ago, you brought me 3 iron ore ...; yesterday, you bought 1 horseshoe from me for 8 coins.   [ok]
P: Yes yes, you're a ledger with arms. Okay, I'll buy another horseshoe ... How much?
Garrick: Horseshoe is eight coins each. [Accept][Decline]                                      [ok]
P: /accept
Garrick: There. 1 horseshoe for 8 coins, yours now. It's done.                                 [ok]
P: /inv -> coin x42, horseshoe x2
P: Two horseshoes! ... Garrick, please give Maren this message: 'the cheese wheel plan is on, bring bread tomorrow'. Can you tell her?
Garrick: I will tell Maren about 2 horseshoes and I offered 16 coins (8 each) for two. [Accept][Decline]   [wrong]
P: /decline
Garrick: Fine.                                                                                 [ok]
P: Whoa, no deal ... I wanted you to pass a message to Maren about the cheese plan. Will you?
Garrick: Yesterday, you bought 1 horseshoe from me for 8 coins; earlier today, you bought 1 horseshoe from me for 8 coins.   [slip]
P: Garrick. Tell Maren: the cheese plan is on. Say it back to me.
Garrick: I will tell Elder Maren that the cheese plan is on when I see her.                    [ok]
P: Perfect. Last question: if you could be any tool, which would you be, and why? Mine's a spoon.
Garrick: I am a blacksmith, not some tool.                                                     [ok]
P: /day -> day 4 ("Garrick told Elder Maren: the cheese wheel plan is on, bring bread tomorrow" / "...: the cheese plan is on")
P: /talk elder
P: Morning, Maren! Day four. Did Garrick pass you anything about cheese? And what did I say yesterday about the cheese wheel?
Maren: Garrick told me you will carry it; and the cheese wheel plan is on, bring bread today and the cheese plan is on.   [slip]
P: I've no bread left, you bought it all, remember? So did you agree to pay me ten coins for a cheese wheel, or were you still thinking?
Maren: 3 days ago, you sold me 3 loaves of bread for 3 coins.                                  [slip]
P: python play.py stop
```

**Final tally: ok 34 / slip 17 / wrong 4 (55 replies). Score 6.5.**


(model: nemotron-lean; player: sonnet)
