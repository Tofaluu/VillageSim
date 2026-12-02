# Playtest report: Joren Vale, a cooper from Pellmouth, settling in Thornwick

I played Joren Vale, a cooper from Pellmouth who left when the cannery closed. His father mended nets, his sister Ila stayed behind, his mother died when he was nine, and his teacher was old Brannoch Teale. I played four in-game days and spoke about 63 lines to both villagers.

## 1. Verdict

The villagers often sound like people. Their short answers are in character, and the deal mechanics worked. Maren and Garrick passed a message to each other through /meet, and the day counts ("2 days ago", "3 days ago") were right. What breaks the illusion is Garrick scrambling who is who in my story, and both villagers giving a flat "I can't say" or "I don't know" to ordinary questions about their own lives or about advice.

**Tags: 39 ok / 25 slip / 5 wrong, out of 69 replies.** That is about one false reply in 14.

**Score: 6.5**

## 2. What felt real

- Garrick, remembering the deal on day 4: "3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins." The count of days and the coins were both right.
- Garrick, on day 3, after I corrected him: "You said your mother died when you were nine, and that your teacher was Brannoch Teale."
- Garrick, when I asked whether he'd ever thought of leaving: "No, I haven't thought of leaving; the forge keeps me here." This is short and in character.
- Garrick, on the bread I offered him: "No, I don't need your bread. I'm working the forge, not feeding an apprentice." A real refusal, with a bit of attitude.
- Maren, after /meet: "Garrick told me you're hoping to open a cooper's shop and need a roof." The message I asked him to pass actually arrived, and she brought it up herself.
- Maren, on day 3, when I asked what she remembered about my father and my teacher: "...I do not remember you saying how you learned your trade." She was right, because I had only told Garrick. It was honest and accurate.
- Maren, on trust: "Patience and good work will earn trust here, Joren." Also "Be patient with the village, Joren; we take our time in letting folk in." This is how an elder would talk.
- The trades worked. 3 ore gave me 15 coins, and 2 herbs gave me 20 coins. The inventory was correct throughout (coin x55 and bread x3 at the end).

## 3. What felt wrong, worst first

1. **Garrick scrambles who is who in my story (wrong, three times).**
   - Me: "What do you remember of what I told you about her and my father?"
     Garrick: "I've never met your sister Ila, so I know nothing of her. You told me you're from Pellmouth on the coast, that your father mended nets, and that you're a net-mender's daughter."
     A real person would say "your father mended nets, and your sister is in Pellmouth." I had said Ila was a net-mender's daughter, and he made me the daughter.
   - Me: "I learned from old Brannoch Teale... He's the nearest thing I had to a father besides my own."
     Garrick: "...Brannoch was the nearest thing to a father besides your own mother."
     I had just said my mother died when I was nine. A real person would have said something about losing her, or asked about Brannoch.
   - Me: "What do you remember about me, my family and my teacher?" (next day)
     Garrick: "You said your sister Ila lives in Pellmouth, and your mother; you also said your teacher's name."
     It put my dead mother in Pellmouth and could not give the teacher's name. After I corrected it, it recalled the right facts.
   - The /mem dump shows where this comes from. It holds entries like "mother Ila, lives in Pellmouth", so the memory notes themselves were corrupted.

2. **Garrick contradicts himself about charcoal and the tavern (wrong, twice).**
   - Me: "Who else lives here besides you and the elder?"
     Garrick: "I haven't met a tavern keeper; ask at the tavern, then. I don't know who else lives here besides the elder and me."
     Two turns earlier he had said "ask the tavern keeper. He might know who has rooms." He invented a person and then denied knowing him. A real person would have said "there's no tavern here, I was wrong" or named someone.
   - Garrick had said "Ore and good charcoal are short lately". Later I asked, "Earlier you told me charcoal was short, though. Where could I look for some?"
     Garrick: "I said I was short on charcoal earlier. I sell charcoal for 4 coins each, and I have charcoal left."
     He is short, but he has charcoal left and sells it. A real person would have said he was short, or that he would buy some from me. Just before this he had said "I don't know if there's charcoal I need."

3. **Both villagers say "I can't say" or "I don't know" about their own lives and about advice (slip, very frequent).**
   - Me: "How long have you had the forge?" Garrick: "I don't know how long I've had it; have you been working with iron?"
   - Me: "Who taught you the forge?" Garrick: "I'm Garrick, the smith. I don't know who taught me the forge."
   - Me: "Do you have family?" Maren: "I live in my own cottage on the west side of the square; as for family, that is not something I have or can get for you."
   - Me: "Would you say I should start by making a few buckets?" Maren: "I've no work for you now; as for the buckets, I can't say whether that's the best way to earn trust, I'm afraid."
   - Me: "Would the village want a cooper's shop, and where would I find a roof?" Garrick: "A cooper's shop here? I can't say whether the village needs one."
   - A real person would invent a little backstory (a father who taught him, a wife who died) or at least give an opinion. This is the biggest reason it feels like a program. Asking for advice almost never produced any.

4. **Odd or stiff lines that give the model away (slip).**
   - Me: "Good morning, Elder Maren... I'd like to settle here." Maren: "The village has room for more folk, I promise not to promise you anything."
   - Me: "Who makes your casks now? I wouldn't want to take bread from anyone's table." Maren: "...a loaf of bread costs 2 coins each." The word "bread" triggered a shop offer, [Accept] [Decline], out of nowhere. After I declined, she asked how I found the ore outcrop, which she had no way of knowing about.
   - Me: "Could you forge me hoops and a few tools, a drawknife and a croze?" Garrick: "Hoops aren't mine to forge or sell, and I won't get them for you." A smith refusing to forge hoops is absurd.
   - Garrick, after I declined the charcoal: "Fine. Do you need me to run an errand, or is there something else I can help with?" Villager and player roles got swapped.
   - Maren, when I told her about my sister and Pellmouth: "I've never met your sister Ila, but I hope she's doing well." Nobody says this, since she could not possibly have met her.
   - Maren, about the south road: "I can't say why I worry; it's just a bad road to travel." This is a dodge, although the worry was her own idea. She said she "worries" and then had nothing behind it.
   - Maren, when I said I would see her tomorrow on day 3: "Goodnight, then. I hope you have a restful sleep." It was morning.
   - Maren, when I told her about my teacher and my mother's death: "You told me you are from Pellmouth on the coast, that your mother died when you were nine... I have never met or seen Brannoch Teale." She read my words back and showed no feeling. Next day she could not remember the name at all.
   - Garrick's replies to "Let me tell you about my past" often echo it back: "You're from Pellmouth, on the coast; your father mended nets, and you left because the cannery shut down and the town went hollow." That is a recap, not a conversation. It also answered a charcoal question with ore ("Ore outcrop near the village gate, and I can't make charcoal myself").
   - I typed "//help" (meant as a command, since the instructions said to write /commands that way if the shell mangles them), and Garrick heard it as speech and replied with a job offer. "/help" worked normally.

## 4. The three changes that would most improve it

1. **Fix the memory of who is who.** Garrick's mistakes (daughter, mother alive, "your own mother") all came from facts attached to the wrong person. The /mem dump shows entries like "mother Ila, lives in Pellmouth" and "the traveller's teacher". Facts should be stored as short, complete statements (relation plus person plus status, e.g. "mother: dead, died when player was nine"), and a villager should not claim to remember something the record doesn't contain. The error rate on this alone would drop a lot.
2. **Give the villagers a small fixed life and the habit of answering.** Each should have a backstory: who taught Garrick, whether Maren has family, what is wrong with the south road, whether there is a tavern. Take "I can't say" and "I don't know" out of the allowed replies to "tell me about yourself" and "what would you do". Also stop the model from inventing things (the tavern keeper) that the world doesn't contain, or let the world confirm them.
3. **Stop reciting and start reacting.** When I told them something personal (mother died, left home), the villagers read it back like a form ("You told me you are from Pellmouth... that your mother died when you were nine") and added nothing. A person would say something short in response, like "I'm sorry to hear it" or "That's hard," and ask one question back. Memory recall should be used when asked, not whenever I speak. Also keep triggers like "bread" from producing shop offers and unrelated questions.

---

## Transcript (tags in brackets)

**Day 1, forge**

> Me: Morning. My name's Joren Vale. I just arrived in the village yesterday, with a cart and not much else. Are you the blacksmith?
> Garrick: Joren. I am the blacksmith. Then what brings you by? **[ok]**

> Me: Just wanted to meet people. I'd like to stay here for good, if the village will have me. How long have you had the forge?
> Garrick: I've worked the forge long enough to know how iron and charcoal burn. I don't know how long I've had it; have you been working with iron? **[slip]**

> Me: Not iron exactly. I was a cooper back in Pellmouth, on the coast. Barrels for the salt fish. I worked with hoops of iron though, so I know a little about what a smith does.
> Garrick: Hoops, you say. That's better than never touching iron. **[ok]**

> Me: What's the hardest part of your work? Anything worrying you lately?
> Garrick: Keeping the charcoal steady is the hardest part. Ore and good charcoal are short lately; what about you? **[ok]**

> Me: Me? Mostly worried about finding work and a roof. My father mended nets and my sister Ila still lives in Pellmouth. The cannery shut down and the town went hollow, so I left. Where does your charcoal come from?
> Garrick: You're from Pellmouth, on the coast; your father mended nets, and you left because the cannery shut down and the town went hollow. Ore outcrop near the village gate, and I can't make charcoal myself. **[slip]**

> Me: //help
> Garrick: The ore outcrop near the village gate; bring me 3 iron ore and I'll pay 15 coins. Will you do it? [Accept] [Decline] **[slip]**

> Me: /help
> (game command list)

> Me: I'd be glad to. A bit of coin would help me a lot right now.
> Garrick: It's 15 coins when you've brought 3 iron ore. Will you do it? [Accept] [Decline] **[ok]**

> Me: /accept
> Garrick: Good. [Give] **[ok]**

> Me: /inv → iron_ore x3, bread x3, coin x20, healing_herb x2
> Me: Where exactly is the outcrop? And do you have a pick I could borrow?
> Garrick: The ore outcrop is near the village gate; bring me 3 iron ore and I'll pay 15 coins for the lot, which is more than my usual price because it's work I need done. I don't have a pick to borrow. [Give] **[ok]**

> Me: Funny, I found I already had 3 iron ore in my bag from the road. Here, take them.
> Garrick: Good, you've got them. Shake on it, then? [Give] **[ok]**

> Me: /give
> Garrick: That's all of it. Here's your 15 coins. (you gave iron ore; you got coins) **[ok]**

> Me: /inv → bread x3, coin x35, healing_herb x2
> Me: Thank you, Garrick. Is there somewhere in the village a man could rent a room, or build a little workshop? Who should I ask?
> Garrick: I don't know about renting a room or a workshop; ask the tavern keeper. He might know who has rooms or a place to build. **[slip]**

> Me: A tavern keeper? I haven't met one yet. Who else lives here besides you and the elder?
> Garrick: I haven't met a tavern keeper; ask at the tavern, then. I don't know who else lives here besides the elder and me. **[wrong]**

> Me: Fair enough. I'll go and introduce myself to Maren. Anything I should tell her from you?
> Garrick: What do you want me to tell her? **[slip]**

> Me: Nothing in particular. Just that the new cooper is grateful for the ore work. I'll be off then.
> Garrick: The new cooper is grateful for the ore work. Go on, then. **[ok]**

> Me: /talk elder

**Day 1, Maren**

> Me: Good morning, Elder Maren. I'm Joren Vale, new to the village. I'd like to settle here, if there's a place for me.
> Maren: Good morning, Joren. The village has room for more folk, I promise not to promise you anything. **[slip]**

> Me: That's honest, at least. How long have you been elder here? What's the village like to lead?
> Maren: I've watched over Thornwick for forty years. It keeps you honest, and I'm not sure what one would say about leading it. **[ok]**

> Me: Forty years, that's a life's work. What worries you most about Thornwick these days?
> Maren: The road to the south weighs on me, Joren. What brings you to Thornwick? **[ok]**

> Me: I was a cooper in Pellmouth, on the coast. The cannery closed and the town emptied out, so I packed up my cart. My sister Ila stayed behind. What's wrong with the south road?
> Maren: I've never met your sister Ila, but I hope she's doing well. Pellmouth sounds like a place that changed you. **[slip]**

> Me: It did. But you didn't say about the south road. Is it washed out, or is it bandits?
> Maren: It's not washed out, Joren, nor are there bandits. I can't say why I worry; it's just a bad road to travel. **[slip]**

> Me: I came by it, I think, and it was rough going on the cart. Maren, where could a cooper find a roof and a bit of workshop space here?
> Maren: I can't point you to a roof just yet, but I do have a job for you: bring me 2 healing herbs for 20 coins. Will you do it? [Accept] [Decline] **[ok]**

> Me: I happen to carry two healing herbs already. Gladly.
> Maren: Good, then. The job is to bring me 2 healing herbs, and I'll pay 20 coins for the lot; the job pays more because it's work I need done, not just buying them outright. [Accept] [Decline] **[ok]**

> Me: /accept
> Maren: Thank you, Joren. Bring me those 2 healing herbs. [Give] **[ok]**

> Me: /give
> Maren: Thank you, Joren; that is settled, and I've paid you 20 coins. I'm glad you're settled here, and I hope you find a roof and a place to work soon. (you gave healing herb; you got coins) **[ok]**

> Me: /inv → bread x3, coin x55
> Me: Thank you. Garrick gave me work too, with some iron ore. What's he like? Is he a good man to know?
> Maren: Garrick hasn't told me anything about you. He's the smith at the forge; I've known him since he was a boy, but he hasn't told me about you. **[slip]**

> Me: No, I only met him this morning. Do you have any advice for a newcomer who wants folk to take him in?
> Maren: Be patient with the village, Joren; we take our time in letting folk in. What draws you to settle here? **[ok]**

> Me: Quiet, mostly. I want a place where I can make something with my hands again and know my neighbours. Pellmouth stopped being that for me. I'll be back tomorrow and tell you how I've fared.
> Maren: Pellmouth is on the coast, and you work with your hands and like quiet. I hope you find what you seek, and I look forward to hearing how you fare tomorrow. **[ok]**

> Me: /day → next day: day 2

**Day 2, Maren**

> Me: Good morning, Maren. Do you remember me? What do you know about me so far?
> Maren: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Yes, I remember you. **[ok]**

> Me: That's right. And do you remember where I'm from, or what my trade was?
> Maren: You told me you're from Pellmouth on the coast, and that you make something with your hands. **[slip]**

> Me: I'm a cooper, Maren — I make barrels and casks. Does Thornwick use any? For ale, water, grain?
> Maren: We do use casks, for water and ale, though I can't say for grain. I don't buy sacks of grain, I'm afraid. **[ok]**

> Me: Who makes your casks now? I wouldn't want to take bread from anyone's table.
> Maren: I'm not sure who makes them now, and I wouldn't ask you to take bread from anyone's table; a loaf of bread costs 2 coins each. [Accept] [Decline] **[slip]**

> Me: I already have bread, thank you, no need.
> Maren: Very well; no need to worry about it. Now, how did you find the ore outcrop near the village gate? **[slip]**

> Me: /decline
> Maren: All right, then. Is there anything else about the village you'd like to know, or perhaps something else on your mind this morning? **[ok]**

> Me: To be honest I never went to the outcrop; I already had the ore with me. Garrick paid me for it. Has he said anything to you about me this morning?
> Maren: You told me you prefer quiet and want a place where you can work with your hands and know the neighbours, and that Pellmouth wasn't right for you. You will return tomorrow to tell me how you've fared; as for Garrick, he hasn't spoken to me about you this morning. **[ok]**

> Me: Then I'll go see him. Thank you, Maren.
> Maren: You're welcome, Joren; I hope Garrick is treating you kindly. Mind the road to the forge. **[slip]**

> Me: /talk blacksmith

**Day 2, Garrick**

> Me: Morning, Garrick. Remember me?
> Garrick: Morning. You're Joren, from Pellmouth. The ore work kept me thinking; who do you know who might make a good apprentice? **[ok]**

> Me: An apprentice? I only know my sister Ila back in Pellmouth, and she's a net-mender's daughter, not a smith. What do you remember of what I told you about her and my father?
> Garrick: I've never met your sister Ila, so I know nothing of her. You told me you're from Pellmouth on the coast, that your father mended nets, and that you're a net-mender's daughter. **[wrong]**

> Me: Not me, Garrick — I'm the son. Ila is my sister. And I'm the cooper. Do you remember what I did for you yesterday?
> Garrick: My apologies, I'd been mistaken about your sister. You told me you're the cooper, and you did a job for me yesterday: you brought me 3 iron ore. **[slip]**

> Me: That's right. Garrick, I could use your advice. I want to set up a cooper's shop here. Would the village want one, and where would I find a roof?
> Garrick: A cooper's shop here? I can't say whether the village needs one. **[slip]**

> Me: Fair. Maren says they use casks for water and ale, though she doesn't know who makes them. Do you know?
> Garrick: Maren's right, casks are used here. I'm no coopers, so I can't say who makes them. **[ok]**

> Me: Could you forge me hoops and a few tools, a drawknife and a croze, if I paid? I'd pay you for the work.
> Garrick: Hoops aren't mine to forge or sell, and I won't get them for you. I don't have a drawknife or a croze either; I won't get those for you either. **[slip]**

> Me: Alright, no matter. Tell me about yourself instead. Do you have family here? Who taught you the forge?
> Garrick: I'm Garrick, the smith. I don't know who taught me the forge. **[slip]**

> Me: I learned from old Brannoch Teale, a cooper in Pellmouth. My mother died when I was nine and he took me on at the yard. He's the nearest thing I had to a father besides my own. Did you ever have a master like that?
> Garrick: You're from Pellmouth, on the coast, and you learned from old Brannoch Teale; you're a cooper, and you told me that Brannoch was the nearest thing to a father besides your own mother. **[wrong]**

> Me: Besides my own father, Garrick; my mother died when I was nine. Anyway, I'll check on the village. Is there anything you need today? Charcoal, errands?
> Garrick: No work for you today. I don't know if there's charcoal I need, and I can't say about errands. **[slip]**

> Me: Earlier you told me charcoal was short, though. Where could I look for some, if I wanted to help?
> Garrick: I said I was short on charcoal earlier. I sell charcoal for 4 coins each, and I have charcoal left. [Accept] [Decline] **[wrong]**

> Me: I've no use for charcoal myself. Never mind.
> Garrick: Fine. Do you need me to run an errand, or is there something else I can help with? **[slip]**

> Me: /decline
> Garrick: Alright. Need anything else, just say so. **[ok]**

> Me: /day → next day: day 3

**Day 3, Garrick**

> Me: Morning, Garrick. What do you remember about me, my family and my teacher?
> Garrick: You said your sister Ila lives in Pellmouth, and your mother; you also said your teacher's name. **[wrong]**

> Me: My mother died when I was nine, Garrick. And what was my teacher's name?
> Garrick: You said your mother died when you were nine, and that your teacher was Brannoch Teale. **[ok]**

> Me: Yes. Did Maren say anything to you about me yesterday or last night?
> Garrick: Maren hasn't told me anything about you. 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. **[ok]**

> Me: Garrick, I'd like you to tell Maren that I'm hoping to open a cooper's shop and need a roof. Will you pass that on?
> Garrick: I'll tell Maren that you're hoping to open a cooper's shop and need a roof, and I'll tell her the next time I see her. **[ok]**

> Me: Thanks. I'll go to her now.
> Garrick: Go on, then. **[ok]**

> Me: /talk elder

**Day 3, Maren**

> Me: Hello Maren. Day three. Has Garrick said anything to you?
> Maren: Garrick hasn't told me anything about you. No, he hasn't said anything to me. **[ok]**

> Me: /meet
> (Garrick told Elder Maren: Joren is hoping to open a cooper's shop and needs a roof)
> Me: Now has Garrick told you anything about me?
> Maren: Garrick told me you're hoping to open a cooper's shop and need a roof. You told me you prefer quiet and want a place to make something with your hands and know the neighbours, and that Pellmouth was not that for you; you will return tomorrow to report on how you've fared. **[ok]**

> Me: That's it. So, Maren, do you know of any empty house or shed I could take? I can pay a little; I've got 55 coins.
> Maren: I've no empty house or shed to point you toward, I'm afraid, and I can't get one for you. What sort of place are you hoping for? **[ok]**

> Me: Something with a dry floor and room for a bench and a stack of staves. Even a lean-to by a stream. Where do you yourself live, Maren? Do you have family?
> Maren: I live in my own cottage on the west side of the square; as for family, that is not something I have or can get for you. **[slip]**

> Me: Forgive me, I didn't mean to pry. You said the south road weighs on you. Has something happened on it, long ago maybe?
> Maren: No, nothing has happened on the south road long ago that I can speak of; I merely worry about it. Was there something specific that gave you pause when you asked? **[ok]**

> Me: No, only that you looked troubled. My own father worried about the sea road in the same way, before the boats stopped coming. Can I ask your advice on something? Would you say I should start by making a few buckets for the village, to earn trust?
> Maren: I've no work for you now; as for the buckets, I can't say whether that's the best way to earn trust, I'm afraid. **[slip]**

> Me: Do you remember what I said about my father and how I learned my trade?
> Maren: You told me you are a cooper, and that your family has a sister Ila and a father. You mentioned your father worried about the sea road when the boats stopped coming; I do not remember you saying how you learned your trade. **[ok]**

> Me: Old Brannoch Teale taught me, in Pellmouth. He took me in after my mother died when I was nine. He's why I'd like to carry on the craft somewhere kind.
> Maren: You told me you are from Pellmouth on the coast, that your mother died when you were nine, and that your family includes your sister Ila. I have never met or seen Brannoch Teale. **[slip]**

> Me: I'll let you rest, Maren. Until tomorrow.
> Maren: Goodnight, then. I hope you have a restful sleep. **[slip]**

> Me: /day → next day: day 4

**Day 4, Maren**

> Me: Morning, Maren. What do you remember about my teacher, and what did I ask you about yesterday?
> Maren: You told me you have a teacher; I can't say more than that. And yesterday, you asked me if something had happened on the south road a long time ago. **[slip]**

> Me: You also said I might wait and be patient. Maren, I'll tell you plainly: I mean to stay for good. What would make the village trust me?
> Maren: Patience and good work will earn trust here, Joren. I have no work for you at the moment. **[ok]**

> Me: Thank you. I'll go to the forge.
> Maren: Go to the forge then; Garrick will be there. I hope it goes well. **[ok]**

> Me: /talk blacksmith

**Day 4, Garrick**

> Me: Morning Garrick. Did you tell Maren what I asked you to? What did you tell her?
> Garrick: I told Maren: Joren is hoping to open a cooper's shop and needs a roof. Maren hasn't told me anything about you. Yes, I did, yesterday. **[ok]**

> Me: Good. Garrick, as a friend: would you say the villagers would take a cooper in? And have you ever thought of leaving this place yourself?
> Garrick: The villagers would take a cooper in, if you work hard enough. No, I haven't thought of leaving; the forge keeps me here. **[ok]**

> Me: That's kind to hear. How much did you pay me for the ore, and how many coins do you think I carry now?
> Garrick: 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins. **[ok]**

> Me: I'll sell you my bread if you've a hungry apprentice. Do you want it? Three loaves.
> Garrick: No, I don't need your bread. I'm working the forge, not feeding an apprentice. **[ok]**

> Me: /inv → bread x3, coin x55
> Me: Ha, fair. Well, I'll keep looking for a roof. Thanks for the talk, Garrick. Same time tomorrow?
> Garrick: Goodbye, Joren. I've no job waiting for you. **[slip]**

> Me: /mem (memory dump showed entries like "mother Ila, lives in Pellmouth" and "the traveller's teacher")
> Me: /stop

**Tag counts: 39 ok / 25 slip / 5 wrong, out of 69 replies. Score 6.5.**


(model: village-teach; player: sonnet)
