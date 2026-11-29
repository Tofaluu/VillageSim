# Playtest report: Edrin the cooper, four in-game days

## 1. Verdict
The villagers are fine as short, plain talkers. Garrick answering "Speak to Elder Maren" and Maren saying "I would try to build a life here" both read like real people. They fall short on follow-through. Both flip between a perfect memory of me and having forgotten what happened a day earlier. Maren twice turned a deal around, trying to sell me things I already owned or had offered to give.

Tags over 66 villager replies: **ok 32 / slip 26 / wrong 8**. (The one reply to my mangled "/help" is counted as a slip.)
Wrong replies were about 1 in 8, and deals went wrong more than once.

**Score: 5.0**

## 2. What felt real
- Garrick's memory on day 3 was exact: *"You're a cooper from Pellmere with a father the ferryman; you gave me one iron ore two days ago and sold one iron ore for three coins yesterday."*
- Maren on day 4 recalled my background: *"You are from Pellmere, a river town to the south; your father was a ferryman and your mother wove baskets."* Then: *"You are a cooper with twelve years of experience, and the guild shut your workshop there."*
- Maren's life story: *"I have watched over Thornwick for forty years, and no, I was not born here."* and *"I do not have family here."*
- Garrick's gruff, short manner suited a blacksmith: *"The work keeps me going."*, *"You'd work hard here like anyone else."*, *"That guild closing it was a hard blow."*
- Buying and selling worked cleanly. The ore sale, the nails and the herb payment all showed the right items and coins in /inv.
- The message relay worked in the game: *(Garrick told Elder Maren: Edrin can build a water tub for the well)*.
- Maren gave sensible advice when I asked: *"I would try to build a life here."*

## 3. What felt wrong, worst first
1. **Maren's deal flipped to the opposite direction, and she repeated it.**
   - Me: "I have two healing herbs on me, as it happens. You'd pay me 20 coins for the pair? Are they for someone hurt on the road?"
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - Me: "Wait, you want to sell me herbs? I thought you asked me to bring you two herbs for 20 coins. I have the herbs already."
   - Maren: "I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them?"
   - A real person would have said "No, I'm the one asking you to bring them" and kept the 20 coins. Instead she stayed stuck in a canned offer.
2. **Maren tried to sell me bread when I offered a gift.**
   - Me: "I'd like to give you a loaf of bread for your kindness — would you take it?"
   - Maren: "I'll sell you 1 loaf of bread for 2 coins. Will you take it?"
   - A real person would say "thank you". Later "I am grateful for the bread" was fine, but only after I declined and rephrased.
3. **Garrick denied the gift I gave him.**
   - Me: "That's me. Do you remember what I gave you yesterday?"
   - Garrick: "I don't remember."
   - He had said "Aye, take it. Thanks." and I had /given the ore. The next day he recalled it exactly. His memory switches on and off.
4. **The relayed message did not reach Maren's replies.**
   - Me: "Did he say anything about a water tub for the well?"
   - Maren: "No, he did not mention a water tub for the well."
   - The game log had said Garrick told her. Earlier she had also said "Garrick said you plan to settle here for good". Garrick never said that.
5. **Maren said she did not know Pellmere, though I had told her on day 1.**
   - Me: "I lost touch with my sister Wyn when I left Pellmere… Do you ever miss the place you came from?"
   - Maren: "I do not know about Wyn or Pellmere."
   - Two days later she recited Pellmere correctly.
6. **Maren mixed up the herbs.**
   - Me: "I'd like to be someone you could come to… Anything you'd like me to tell him?"
   - Maren: "You told me you would happily give your two herbs to someone in the village who needs healing."
   - I had already given her the herbs and been paid. Earlier she said "You also told me you have two healing herbs" (day 2), when I no longer had them.
7. **Garrick's job offer contradicted itself.**
   - He said "Lookin' for an apprentice, maybe." On day 2 he said "I don't have a job for you yet."
8. **Evasive or empty replies** (slips, not false):
   - Garrick: "I don't know how long I've had it." and "I don't know how I came to be a smith."
   - Garrick: "Not much to say." right after I handed over ore.
   - Garrick answered my request for iron hoops with a price list (horseshoes, daggers, charcoal, nails).
   - Garrick: "I'm working till eighteen o'clock."
   - Maren: "I know little of the count of families", from someone who has been elder for forty years.
   - Maren: "I do not know much of him, only that he is the blacksmith."
   - Maren said "We shall walk to see" and "We are walking towards the elder's cottage", but nothing happened. Later: "I cannot offer you a room or a cottage."
   - Maren asked whether "the forest road to the south treated you kindly" after I had mentioned Pellmere, not my route.
   - Maren's trouble on the south road never got any detail: "a bit troubled lately".
   - Maren ignored my idea of buckets or tubs and repeated the herbs request.
   - Garrick ignored my offer of bread.
   - Maren, asked what I had just given her: "Hm. Let me think on that."

## 4. Three changes that would most improve it
1. **Make deals follow who is giving to whom.** Check the direction of the offer against what the player just said. Do not fire a sell or buy template when the player offers a gift or answers a request. Do not repeat the same offer line when the player says it is wrong.
2. **Give villagers a shared, reliable memory of past events.** This covers gifts, sales, promises and relayed messages. Right now it works on some days and fails on others ("I don't remember", "did not mention a water tub"). Feed it the game's own log, and make sure facts like "herbs already given" change what they say.
3. **Give each villager a small fixed backstory and some knowledge of the village.** Cover how long they have worked, their worries, and what they think of each other. Do not let them deflect with "I don't know" about their own life. Also make promised actions ("we shall walk to see") either happen or be left out.

---

## Transcript (tags in brackets after each villager reply)

Day 1, at the forge
- Me: Morning. I'm Edrin, just arrived in the village. Are you the blacksmith?
- Garrick> Aye, I am. You just arrived? [ok]
- Me: Yes, came in over the east road yesterday. I'm hoping to stay for good, if the village will have me. How long have you had the forge?
- Garrick> I don't know how long I've had it. Can you do anything useful with your hands? [slip]
- Me: I'm a cooper by trade — barrels, buckets, tubs. Twelve years at it back in Pellmere, a river town down south. My father was a ferryman there.
- Garrick> Right. You just got here. [slip]
- Me: I did, yes. Does the village have a cooper already? I use iron hoops, so I'd need a smith to work with, maybe.
- Garrick> You're a cooper who worked with barrels, buckets, and tubs for twelve years in Pellmere, and your father was a ferryman there. I don't know if the village has another cooper. [slip]
- Me: Fair enough. What's the work like here for a smith? Busy? Anything worrying you lately?
- Garrick> Just the work, mostly. Lookin' for an apprentice, maybe. [ok]
- Me: An apprentice? I'm no smith, but I'm handy and I learn quick. What would the work involve?
- Garrick> Hammering iron, shaping it. You got hands that work hard? [ok]
- Me: Twelve years of cooperage will do that. Calluses to prove it. I left Pellmere after the guild shut my workshop — the big yards upriver undercut everyone. Where might I find a place to sleep around here?
- Garrick> I'm working till eighteen o'clock. [slip]
- Me: /help (the shell mangled it into speech)
- Garrick> I work 'til the evening. [slip]
- Me: //help (the game's command list)
- Me: Sorry, I'll let you work. Just wondering whether anyone rents a room — do you know?
- Garrick> No rooms here. [ok]
- Me: //inv (iron_ore x3, bread x3, coin x20, healing_herb x2)
- Me: I've got a bit of iron ore on me, picked up on the road. Would you want it? I'd give it to you for free, as thanks for talking to me.
- Garrick> Aye, take it. Thanks. [slip]
- Me: //give
- Garrick> Not much to say. (you gave iron ore) [slip]
- Me: //inv (iron_ore x2)
- Me: That's the ore, Garrick. Hope it's of use at the forge. Tell me, how did you come to be a smith? Family trade?
- Garrick> I don't know how I came to be a smith. [slip]
- Me: Ha, fair. Who should I talk to about settling here? Is there someone who decides such things?
- Garrick> Speak to Elder Maren. [ok]
- Me: What's she like, Maren? Anything I should know before I go and ask her?
- Garrick> She's the elder. [slip]
- Me: Right. I'll go see her now. If I do settle, I'd like to set up a cooperage — would you do iron hoops for me at a fair price?
- Garrick> I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. [slip]
- Me: //talk elder

Day 1, with Maren
- Me: Good day, Elder. My name is Edrin. I've come to the village hoping to settle here for good. Garrick sent me to you.
- Maren> You wish to settle here for good. [ok]
- Me: I do. I'm a cooper — twelve years in Pellmere, a river town to the south, until the guild shut my workshop. My father was a ferryman, my mother wove baskets. I'd like a fresh start somewhere quiet.
- Maren> A quiet start is a fine thing to seek. Whether the forest road to the south treated you kindly? [slip]
- Me: I actually came by the east road, but it was kind enough, just long. Tell me about the village, Elder. How many families live here, and what are you worried about these days?
- Maren> I know little of the count of families, but I worry for the road to the south. [slip]
- Me: What's the trouble with the south road?
- Maren> It is just that it has been a bit troubled lately. [slip]
- Me: Troubled how — bandits, floods, fallen trees? If I'm to live here I'd like to help where I can.
- Maren> Bring me some 2 healing herbs for 20 coins and would you do that? [slip]
- Me: I have two healing herbs on me, as it happens. You'd pay me 20 coins for the pair? Are they for someone hurt on the road?
- Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [wrong]
- Me: Wait, you want to sell me herbs? I thought you asked me to bring you two herbs for 20 coins. I have the herbs already.
- Maren> I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [wrong]
- Me: //decline
- Maren> Very well. [ok]
- Me: Let me say it plainly: I'd happily give you my two herbs if someone needs them. Does anyone in the village need healing?
- Maren> I do not know who might need healing right now. [ok]
- Me: All right. Is there a room or a empty cottage I could take while I find my feet? I have 20 coins.
- Maren> We shall walk to see. [slip]
- Me: Thank you, Elder. Lead on. And how long have you been the elder here? Were you born in the village?
- Maren> I have watched over Thornwick for forty years, and no, I was not born here. [ok]
- Me: Forty years — then you came as a newcomer too, like me. Where did you come from, and why did you stay?
- Maren> I have seen many seasons pass in Thornwick. I stayed because this village is home to me now. [slip]
- Me: I hope to feel that someday. Now, about that room — where are we walking to?
- Maren> We are walking towards the elder's cottage. [slip]
- Me: Is there anything I can do for the village this week to earn my place? I could mend buckets or make a water tub for the well.
- Maren> Bring me 2 healing herbs for 20 coins and would you do that? [slip]
- Me: Yes, I'll do that. Here, take my two healing herbs.
- Maren> That's all of it. Here's your 20 coins. I am grateful for your help. (you gave healing herb; you got coins) [ok]
- Me: //inv (iron_ore x2, bread x3, coin x40)
- Me: //day (day 2)

Day 2, with Maren
- Me: Good morning, Elder. Do you remember me? What do you recall of what we talked about yesterday?
- Maren> Good morning. I remember you said you wish to settle here for good. [ok]
- Me: That's right. And what about my old trade, or the herbs? Do you remember what I did for you?
- Maren> You also told me you have two healing herbs. [slip]
- Me: I gave them to you, and you paid me 20 coins. Anyway — did you find me a room? And what do you make of Garrick? I met him yesterday.
- Maren> I have not found you a room. Garrick is the blacksmith. [slip]
- Me: I know he's the smith — I mean, is he a good man? He seemed gruff, and he mentioned wanting an apprentice.
- Maren> I do not know much of him, only that he is the blacksmith. [slip]
- Me: Forty years and you hardly know him? Well. Tell me about yourself then, Maren — what's a day like for an elder? Do you have family here?
- Maren> I have watched over this village for forty years, and I do not have family here. [ok]
- Me: That must be lonely. I lost touch with my sister Wyn when I left Pellmere; I miss her. Do you ever miss the place you came from?
- Maren> I do not know about Wyn or Pellmere. [wrong]
- Me: I told you yesterday — Pellmere, the river town where I was a cooper. Never mind. What do you do when you're troubled, Maren? Who do you go to for advice?
- Maren> I do not go to anyone for advice when troubled. [ok]
- Me: I'd like to be someone you could come to, in time. For now, I'll go see Garrick again about the apprenticeship. Anything you'd like me to tell him?
- Maren> You told me you would happily give your two herbs to someone in the village who needs healing. [wrong]
- Me: //talk blacksmith

Day 2, with Garrick
- Me: Morning, Garrick. Edrin, the cooper, remember? I came yesterday. I spoke to Maren; she says she doesn't know you well. What do you make of her?
- Garrick> Maren's just the village elder. You're the cooper from Pellmere with twelve years at it. [ok]
- Me: That's me. Do you remember what I gave you yesterday?
- Garrick> I don't remember. [wrong]
- Me: A piece of iron ore, from the road. Anyway, about that apprentice job — I'd like to try it. What would you pay, and when could I start?
- Garrick> I buy iron ore for 3 coins each. I don't have a job for you yet. [slip]
- Me: Earlier you said you were looking for an apprentice. Well, I'll sell you one of my ore for 3 coins, then.
- Garrick> For your 1 iron ore I'd give you 3 coins. Will you sell it? Agree? [ok]
- Me: //accept
- Garrick> You've sold me 1 iron ore, and here's your 3 coins. [ok]
- Me: //inv (iron_ore x1, bread x3, coin x43)
- Me: Thanks. I'm hungry — I've got bread. Want half a loaf? And tell me, do you have family, Garrick?
- Garrick> No, I don't have family. [slip: ignored the bread]
- Me: Then we're alike, a bit. My father the ferryman died when I was nineteen, and my sister's far away. What keeps you going at the forge all day?
- Garrick> The work keeps me going. [ok]
- Me: Fair. Maren said she worries about the south road. Have you heard anything about trouble there?
- Garrick> No, I haven't heard nothin' about trouble down south. [ok]
- Me: //day (day 3)

Day 3, with Garrick
- Me: Morning, Garrick. What do you remember about me? My trade, my family, what I've sold or given you?
- Garrick> You're a cooper from Pellmere with a father the ferryman; you gave me one iron ore two days ago and sold one iron ore for three coins yesterday. [ok]
- Me: Good memory. Now, would you sell me a bundle of nails? I'll need them for a workbench if I find a place.
- Garrick> I'll sell you 1 bundle of nails for 2 coins. Will you take it? [ok]
- Me: //accept
- Garrick> I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done. [ok]
- Me: //inv (iron_ore x1, bread x3, coin x41, nails x1)
- Me: Garrick, would you mind if I told you why I really left Pellmere? The guild shut my workshop, and I haven't had anyone to tell.
- Garrick> That guild closing it was a hard blow. [ok]
- Me: It was. Do you think a village this size could use a cooper, truly? Or would I be a burden?
- Garrick> You'd work hard here like anyone else. [ok]
- Me: Thank you, that means something. What did Maren say to you about me, if anything? Have the two of you talked?
- Garrick> Maren hasn't told me anything about you. No, we ain't talked. [ok]
- Me: //meet
- (nothing to pass on)
- Me: Would you carry a message to Maren for me? Tell her I'd still like a room and that I can make a water tub for the well.
- Garrick> No room. I just work the forge. [slip]
- Me: I mean, will you pass a message to Maren next time you see her? Just: Edrin can build a water tub for the well.
- Garrick> I'll tell Maren when I see her. [ok]
- Me: //day
- (Garrick told Elder Maren: Edrin can build a water tub for the well) (day 4)
- Me: //talk elder

Day 4, with Maren
- Me: Good morning, Maren. Has Garrick told you anything about me?
- Maren> Garrick said you plan to settle here for good. [wrong]
- Me: Did he say anything about a water tub for the well?
- Maren> No, he did not mention a water tub for the well. [wrong]
- Me: He was supposed to. Well, I'm telling you myself: I can build a water tub for the well. Would the village want one?
- Maren> The village would surely find that useful. [ok]
- Me: Then I'll make it. I'd need a place to work, though, and a bed. Any word on a room or cottage? I'm still sleeping rough.
- Maren> I cannot offer you a room or a cottage. [slip]
- Me: I understand. Do you remember what I told you about where I came from and my family?
- Maren> You are from Pellmere, a river town to the south; your father was a ferryman and your mother wove baskets. [ok]
- Me: Exactly. And what trade, and why did I leave?
- Maren> You are a cooper with twelve years of experience, and the guild shut your workshop there. [ok]
- Me: You have a good memory. Maren, what would you do in my place — try to build a life here with no home, or move on to a bigger town?
- Maren> I would try to build a life here. [ok]
- Me: Thank you. That's the advice I wanted. Is there anything the village is short of that a cooper could make? Buckets, barrels for the harvest?
- Maren> I do not know if the village is short of such things. [ok]
- Me: Alright. I'll ask around. I'd like to give you a loaf of bread for your kindness — would you take it?
- Maren> I'll sell you 1 loaf of bread for 2 coins. Will you take it? [wrong]
- Me: //decline
- Maren> Very well. [ok]
- Me: No no, I meant I give you bread. Here.
- Maren> I am grateful for the bread. (you gave loaf of bread) [ok]
- Me: What did I just give you?
- Maren> Hm. Let me think on that. [slip]
- Me: Take your time. I'll come back tomorrow. Thank you, Maren.
- Maren> Goodbye. [ok]
- Me: stop

**Final tags: ok 32 / slip 26 / wrong 8 (66 replies). Score 5.0.**


(model: nemotron-3.5-bolt:e4b; player: sonnet)
