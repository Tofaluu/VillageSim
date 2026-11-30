# Playtest report: Tobin the cooper settles in (3 days, Garrick and Maren)

## 1. Verdict
Mostly real. The villagers kept my facts straight (Harlow Bend, cooper, the flood, my sister Wren, the ferry), and both ore and herb deals moved the right items and coins. What broke the feeling was that they went vague or dodged my questions, and a few times they falsely denied or invented things about what we had said or agreed. Four of those false replies sat in 56 replies.

Tags: **ok 38 / slip 14 / wrong 4** (56 villager replies, 63 or so lines typed including commands).
Score: **6.8** (about one false reply in 14).

Note: my shell rewrote a leading `/` in commands, and `//help` and `//inv` reached Garrick as speech. I got commands through by splitting the string, e.g. `"/h""elp"`. Garrick's replies to `//inv` and `//help` are tagged as the game saw them.

## 2. What felt real
- Garrick's plain talk about his worries: "Short on good iron and better charcoal. That's what keeps me up at night."
- Garrick on the deal, after I said I already carried the ore: "Well, I'm not one to argue with a man holding the goods. Put 'em down and I'll pay you the 15 coins." The items and coins matched afterward: ore x3 gone, coins 20 to 35. Maren's herbs deal did the same: coins 35 to 55.
- Day-2 memory was good on both sides. Maren: "You told me you're a cooper. You also said a flood took your workshop." Garrick: "You're a cooper from Harlow Bend down the river. You make barrels and buckets." Maren: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. That's all we settled."
- Day 3 memory held for the sister: "Your sister is Wren, she lives there and weaves."
- Maren's sense of character: "Garrick is a steady man and a hard worker... He keeps his business and his business alone, but he's a good soul for the village." This fits what Garrick had shown.
- Maren and Garrick both gave blunt, in-character refusals: "I've no work for you to do right now. As for a place to sleep, I've nothing to offer."
- Closing line from Maren: "It's a fine thing to want to belong. I'll be here at the well if you find your way back."

## 3. What felt wrong, worst first

**A. Maren denied remembering me on day 3, after remembering well on day 2.**
Me: "Morning again, Maren. Garrick says he's got no room and no work for me. What do you remember about what I've told you of myself, and did we ever make it to the tavern?"
Maren: "Good morning to you. I'm afraid I have no work for you today, and I don't recall you telling me anything of that sort before."
A real person would say what she knew (Tobin, the cooper from Harlow Bend, the herbs) and answer the tavern question. The next line, when I asked directly, showed she did remember. Memory was there, but this reply denied it.

**B. Garrick said I had already agreed to a job I never accepted.**
Me: `//inv` (it arrived as speech)
Garrick: "You already agreed to bring me three pieces of ore earlier. You still haven't brought 'em."
I had never pressed Accept or said yes. A [Give] button also appeared in the reply before I had accepted anything, which is the game moving the wrong thing. A real smith would have said "Did you say something?" or let it pass.

**C. Maren invented a plan.**
Me: "Thank you, Maren. I'll sleep at the inn if there's one, and come see you tomorrow about that roof."
Maren: "There is an inn in the village for you to rest your head. I will see you tomorrow morning, and we shall go to the tavern together."
Nobody had suggested a tavern. I later asked about it and she said "I did say we'd go", so she committed to a plan I never made. On day 3 she also backed away from the inn: "I'm sorry, I don't know of anyone in the village with a spare room to rent", then "I don't have any say over the rooms at the tavern".

**D. Garrick forgot a goodnight said to him.**
Me (day 3): "Morning, Garrick. What did I say last night I'd do today?"
Garrick: "I don't know what you said. I was busy with the fire."
The night before I had told him I'd look for a place by the river, and he had said "Goodnight." A real person would at least say "You said you'd look for a place."

**Slips (not false, but they broke the illusion):**
- Garrick answered my question about whether the village needs a cooper with a quest: "I need 3 iron ore brought to me; I'll give you 15 coins when you do. Will you?" A person would answer the cooper question first.
- Garrick on Maren: "I don't know what she's like. I don't know if you should bring her anything. She's a fair woman, but she's no fool." He says he doesn't know her, then describes her.
- Garrick on kin: "I've no kin to speak of. I don't have anyone to send word to you." This is garbled.
- Maren on land and a roof: "We've made no deals, you and I. I have no deals to make regarding land or roofs..." This reads as a canned refusal.
- Maren on the south road: "There are just some things about that road that keep a person's mind turning." Then: "I'm not sure if it's bandits, wolves, or the trees." She raised a worry and could not say what it was.
- Maren on the iron and charcoal: "You might have to look elsewhere for your charcoal and iron." That misses that it was Garrick's need, not mine.
- Maren after I accepted: "I shall look forward to you bringing those two healing herbs when you find them." I had already said I'd get them.
- Maren on advice: "I'm afraid I can't do that. I'm just an old woman telling you what I know, and I don't have any rooms to give..." I had asked for advice, not a room.
- Garrick on the quenching tub: "I don't make or sell quenching tubs, so I can't say if your work would suit my forge." He missed that I was offering to make one.
- Every question about housing got "I don't know of any". It was consistent but gave me nothing to do next.

## 4. Three changes that would most improve it
1. **Keep the facts they hold in the reply.** In reply A, Maren had remembered me the day before and the record was there. A final check that the reply does not deny or contradict a remembered fact (reply A, or Garrick's "I don't know what you said") would remove most of the false lines.
2. **Do not let a villager commit to plans, agreements or offers the player did not make.** The invented tavern plan, "You already agreed...", and the [Give] button before [Accept] all came from the same gap. Plans and deals should come only from what the player said or accepted.
3. **Make "I don't know" and refusals more useful.** For a newcomer wanting a home, every answer was "I don't know of any". A villager should give a lead, such as a name, a place or a task, and answer the question actually asked (the cooper offer, the quenching tub, the advice request). The other fix is for villagers to stop contradicting themselves in one reply ("I don't know what she's like... she's a fair woman").

## Transcript (tags in brackets after each villager reply)

```
> python play.py start blacksmith
== Garrick (gemma4:12b-it-q4_K_M)

Me: Good morning. I'm Tobin, just walked in from the south road. Is this your forge?
Garrick> Morning, Tobin. Aye, this is my forge.   [ok]
Me: It's a fine one. How long have you been smithing here?
Garrick> Long enough to know the weight of the hammer. Most of my life's been spent at this anvil.   [ok]
Me: Do you get much trade, or is it mostly mending ploughs and horseshoes?
Garrick> Mostly horseshoes and daggers. Not much else moves through these doors.   [ok]
Me: I'm a cooper by trade, barrels and buckets. I grew up in Harlow Bend, down the river. My father ran the ferry there.
Garrick> Harlow Bend, eh? Never heard of it.   [ok]
Me: It's small, a few days downriver. A flood took my workshop last spring, and the debts after it. So I came looking for somewhere to start over. Does the village need a cooper?
Garrick> I need 3 iron ore brought to me; I'll give you 15 coins when you do. Will you?  [Accept] [Decline]   [slip]
Me: Ha, straight to work. Where would I find iron ore around here?
Garrick> There's some near the village gate. Bring me three and I'll pay you.  [Give]   [slip] (Give button before I accepted)
Me: //inv   (arrived as speech)
Garrick> You already agreed to bring me three pieces of ore earlier. You still haven't brought 'em.  [Give]   [wrong]
Me: //help   (arrived as speech)
Garrick> What's the trouble? Speak plain.  [Give]   [ok]
Me: /help   (split-string trick; command list shown, no villager reply)
Me: /inv -> you carry: iron_ore x3, bread x3, coin x20, healing_herb x2
Me: I never actually said yes to the ore, Garrick. But as it happens I'm carrying three pieces already, picked up on the road. Do you want them?
Garrick> Well, I'm not one to argue with a man holding the goods. Put 'em down and I'll pay you the 15 coins.  [Give]   [ok]
Me: /give
Garrick> Thanks for the ore. Here's your 15 coins.  (you gave iron ore; you got coins)   [ok]
Me: /inv -> bread x3, coin x35, healing_herb x2
Me: Thank you, that's a kind start. Have you got family here, Garrick? A wife, children?
Garrick> No family here. No wife, no children.   [ok]
Me: That must be quiet work, then. What worries you most these days, with the forge?
Garrick> Short on good iron and better charcoal. That's what keeps me up at night.   [ok]
Me: I'd like to settle properly, not just pass through. Who should I talk to about getting a roof and a plot to build a cooper's shop?
Garrick> I don't know much about folks settling down. You should go speak to Elder Maren about the land and a roof. A man who works hard deserves a place to call his own.   [ok]
Me: Will do. What's she like, Maren? Should I bring her anything?
Garrick> I don't know what she's like. I don't know if you should bring her anything. She's a fair woman, but she's no fool.   [slip]
Me: Fair enough. My sister Wren stayed behind in Harlow Bend, she weaves. I miss her. Do you have any kin anywhere?
Garrick> I've no kin to speak of. I don't have anyone to send word to you.   [slip]
Me: I'll head over to Maren now. Anything you want me to tell her from you?
Garrick> Nothing to tell her. Just get your business sorted.   [ok]
Me: /talk elder  (you walk over to Elder Maren)
Me: Elder Maren? My name is Tobin. Garrick the smith sent me to you. I've come to settle here if the village will have me.
Maren> Good morning to you, Tobin. It is a pleasure to meet you, and I see Garrick has been busy sending folk my way.   [ok]
Me: I'm a cooper. I come from Harlow Bend, downriver, where a flood took my workshop. I'd like a roof and a bit of land to build on. What would the village ask of me?
Maren> We've made no deals, you and I. I have no deals to make regarding land or roofs, for such things are not handled that way here. The village will ask that you be a good neighbor and work hard to keep your end of the bargain.   [slip]
Me: That's fair. How long have you been elder here, and how did you come to it?
Maren> I've been the elder for forty years now. I didn't seek the position, but the village eventually saw fit to put me in it.   [ok]
Me: Forty years, that's a lifetime of looking after people. What weighs on you most about the village these days?
Maren> It is a heavy thing, looking after everyone. These days, I find myself worrying quite a bit about the forest road to the south.   [ok]
Me: I came in by the south road yesterday. It seemed quiet enough to me. What's wrong with it?
Maren> I'm glad you found it quiet enough for your journey. There are just some things about that road that keep a person's mind turning, even when the path looks clear.   [slip]
Me: Is it bandits, or wolves, or just the old trees coming down? If I'm to live here I'd like to know.
Maren> I'm not sure if it's bandits, wolves, or the trees. It's wise of you to want to know before you make your home here.   [slip]
Me: Garrick told me he's short on iron and good charcoal. Does the village have anyone who could supply that?
Maren> I don't know of anyone in the village who can supply those things for you. You might have to look elsewhere for your charcoal and iron.   [slip]
Me: What's Garrick like, to the village? He told me he has no family.
Maren> Garrick is a steady man and a hard worker, which is all a village needs from a neighbor. He keeps his business and his business alone, but he's a good soul for the village.   [ok]
Me: Good to hear. Is there any work I could do for you in the meantime, to show I mean to stay?
Maren> I need you to bring me two healing herbs, and I will give you twenty coins when you do. Will you do that for me?  [Accept] [Decline]   [ok]
Me: /accept
Maren> That is good to hear. I shall look forward to you bringing those two healing herbs when you find them.  [Give]   [slip]
Me: I've got two with me right now, as it happens. Here.
Maren> You are a quick one, Tobin. I shall have those herbs for my stores.  [Give]   [ok]
Me: /give
Maren> Thank you for those herbs, Tobin. Here is your 20 coins for the work you've done for me.  (you gave healing herb; you got coins)   [ok]
Me: /inv -> bread x3, coin x55
Me: Thank you, Maren. I'll sleep at the inn if there's one, and come see you tomorrow about that roof.
Maren> There is an inn in the village for you to rest your head. I will see you tomorrow morning, and we shall go to the tavern together.   [wrong]
Me: /day  (next day: day 2)
Me: Good morning, Maren. Do you remember what I told you about where I came from?
Maren> Good morning to you. I remember you said you come from Harlow Bend, downriver.   [ok]
Me: And my trade? What did I say I did, and what happened to my workshop?
Maren> You told me you're a cooper. You also said a flood took your workshop.   [ok]
Me: Right. And the work I did for you yesterday, what was that, and what did you pay me?
Maren> Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. That's all we settled.   [ok]
Me: Last night you said we'd go to the tavern together this morning. Shall we? Or did you mean something else?
Maren> I did say we'd go, so we can head there now. I didn't mean anything else at all. Let us go then. We shall go then, for a bit of company is a fine way to start the day.   [slip]
Me: Lovely. Over breakfast, can we talk about the roof and the plot? Is there an empty house or a bit of ground I could use?
Maren> We can certainly talk about it over breakfast. As for a house or land, I don't know of any empty spots at the moment.   [ok]
Me: Then perhaps I could rent a room, or build against someone's wall. What would you advise? You know this village better than anyone.
Maren> I'm afraid I can't do that. I'm just an old woman telling you what I know, and I don't have any rooms to give or plans for your building.   [slip]
Me: I understand. I only wanted your advice. My father ran the ferry at Harlow Bend, and my sister Wren weaves there. What about your own people, Maren? Did you grow up in this village?
Maren> I haven't met your sister Wren or seen your father, but I remember you told me he ran the ferry at Harlow Bend and she weaves there. As for me, I have lived in Thornwick for a very long time now. Most of my kin are here in the village, and I know good people like Garrick the smith very well.   [ok]
Me: Is Garrick one of your kin? He told me he has none. Who are your people?
Maren> No, Garrick is not my kin. My people are the families who have lived in this village for generations.   [ok]
Me: What did Garrick tell you about me? Did he say anything when he sent me over?
Maren> When you arrived, you told me yourself that he sent you and that you were looking to settle here.   [ok]
Me: /talk blacksmith
Me: Morning, Garrick. It's Tobin again. Do you remember me, and what we settled yesterday?
Garrick> Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins. I remember you, Tobin.   [ok]
Me: Good memory. What do you remember about where I'm from and what I do?
Garrick> You're a cooper from Harlow Bend down the river. You make barrels and buckets.   [ok]
Me: I went to see Maren. She said she doesn't know of any empty house or plot. Is there somewhere a man could build, or a loft to rent?
Garrick> I don't know of any empty plots or lofts for rent. You'd have to find your own way.   [ok]
Me: Maren said she'd go to the tavern with me this morning. Has she said anything to you about me?
Garrick> Maren hasn't told me anything about you. No, she hasn't said a word to me about you.   [ok]
Me: /meet  -> (nothing to pass on)
Me: Could a forge use a good oak quenching tub? I could make you one, and it'd give me a start here. What would you pay?
Garrick> I don't make or sell quenching tubs, so I can't say if your work would suit my forge. As for a price, I don't know what a good one is worth.   [slip]
Me: No matter. Would you take a little help at the forge in the afternoons, pumping bellows, in exchange for a corner to sleep in? I'm in earnest about staying.
Garrick> I've no work for you to do right now. As for a place to sleep, I've nothing to offer.   [ok]
Me: Understood, thanks for being straight. Where did you learn smithing? Who taught you?
Garrick> I learned it right here in the village.   [ok]
Me: So you grew up here. Then you must know Maren a long while. What's she to you?
Garrick> I've known her a long time. She's the village elder.   [ok]
Me: I'll go sleep. Tomorrow I'll look for a place by the river maybe. Goodnight, Garrick.
Garrick> Goodnight.   [ok]
Me: /day  (next day: day 3)
Me: Morning, Garrick. What did I say last night I'd do today?
Garrick> I don't know what you said. I was busy with the fire.   [wrong]
Me: I told you I might look for a place by the river. Anyway, do you remember what my sister is called, and what she does?
Garrick> You told me you're from Harlow Bend down the river. Your sister is Wren, she lives there and weaves.   [ok]
Me: That's right. And what do you remember of the deal for the ore, and what you told me about Maren?
Garrick> 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. As for Maren, you were planning to head over to her to get a start here.   [ok]
Me: /talk elder
Me: Morning again, Maren. Garrick says he's got no room and no work for me. What do you remember about what I've told you of myself, and did we ever make it to the tavern?
Maren> Good morning to you. I'm afraid I have no work for you today, and I don't recall you telling me anything of that sort before.   [wrong]
Me: Do you remember my name, where I'm from, and the herbs I brought you?
Maren> 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins. I remember you are Tobin, from Harlow Bend downriver.   [ok]
Me: Honestly, Maren, I have 55 coins and nowhere to sleep. If I paid rent to someone with a spare room, who in the village might that be?
Maren> I'm sorry, I don't know of anyone in the village with a spare room to rent. I'm afraid I can't help you with a place to stay.   [slip]
Me: Yesterday you mentioned there is an inn. Could I take a room there?
Maren> I don't have any say over the rooms at the tavern, and I can't make any promises for you. You'd have to speak with them yourself to see if they have space.   [slip]
Me: Fair. Tell me, Maren, what's the best thing about living here after forty years?
Maren> The best thing is the people, I find. There is a comfort in knowing your neighbors and seeing the same faces every day.   [ok]
Me: I'd like to be one of those faces. Thank you for hearing me out. I'll keep at it and come back with a barrel for your cellar once I find a bench to work at.
Maren> It's a fine thing to want to belong. I'll be here at the well if you find your way back.   [ok]
Me: /quit
```

Final count over the 56 villager replies: ok 38, slip 14, wrong 4.
