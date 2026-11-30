# Playtest report: Pip Wobblesworth, joker

I played Pip Wobblesworth, a "professional cheese taster and part-time hero" who later turned out to be a retired pirate. I played about 68 lines over 3 in-game days, with both villagers.

## 1. Verdict

Trade and next-day memory work well. Garrick and Maren recalled yesterday's deals and gifts correctly, and the buttons mostly moved items and coins properly. Free chat is where it falls apart. The villagers parrot, dodge with "I don't know", and sometimes get basic facts wrong, like who I am or where we are.

**Tags (51 villager replies): ok 28 / slip 15 / wrong 8.**
8 wrong replies in 51 is about one in 6.4.

**Score: 4.8.** The scale gives 5 for one wrong reply in 7 and 4 for one in 5, so this falls between them.

## 2. What felt real

- Day-2 recall from Maren: "Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Good morning to you." Every detail was correct.
- Day-3 recall from Maren: "2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you gave me 1 loaf of bread as a gift." She even got the day counting right.
- Garrick on day 2: "Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins." Also right.
- Garrick on day 3: "You bought one bundle of nails from me for two coins yesterday."
- Garrick's counter-offer when I haggled for work: "The job is for 3 iron ore and pays 15 coins." That was a better deal than the 3 coins he first offered for the ore, and it felt like a shopkeeper nudging me toward the deal.
- Maren's short lines read as in character: "I need two healing herbs brought to me for twenty coins. Will you do it?" and "Very well then."
- The mechanics: ore for coins, herbs for coins and the dagger purchase all moved exactly what was said. `/inv` matched each time.
- Garrick got my name right on day 2 ("Pip. Yeah, I remember."). The overnight reset made him feel more alive.

## 3. What felt wrong, worst first

1. **Garrick doesn't know the name I just told him, three times.**
   - Me: "Good morning, master blacksmith! Pip Wobblesworth, professional cheese taster..." Garrick: "I don't know your name. I hammer things."
   - Me: "I just said it! Pip. Pip Wobblesworth..." Garrick: "I don't know your name. I sell horseshoes, iron daggers, charcoal, and bundles of nails."
   - Me: "Tell me my name, then... I'll give you a bread if you get it." Garrick: "I don't know your name."
   - A real person would say "Pip, right, got it". A gruff one would at least say "Pip. Fine."
   - I even spelled it out ("Pip. P-I-P. Remember it") and he still didn't use it.

2. **Maren garbles who is who.**
   - Me: "Greetings from Pip Wobblesworth, cheese taster of renown..." Maren: "You are a cheese taster of renown from Pip Wobblesworth."
   - A real person would say "Welcome, Pip".

3. **Maren invents a plan that doesn't exist, then contradicts the world.**
   - Me: "tomorrow I'll come back with some bread for you, and you tell me a secret about Garrick. Deal?" Maren: "We will go to Thornwick tomorrow morning."
   - Me: "Go to Thornwick? We're standing in it..." Maren: "For your 1 loaf of bread I'd give you 1 coin. Will you sell it? We are not standing in Thornwick. No, I have not been at the elderberry wine."
   - She introduced Thornwick as her village herself. A real person would answer the deal, or at least know where she lives.
   - She also stuck an unprompted sale offer in front of the answer.

4. **Maren says she has taken a gift that she hasn't been given.**
   - Me: "Do you want any bread? I'll give you one for free..." Maren: "I will take the bread, thank you."
   - Me: `/give` → Maren: "You did not ask me for anything, but I will take it." `/inv` showed bread still ×3.
   - Me: "Here, one loaf of bread, my gift to you. Did you get it?" Maren: "Yes, I did, and thank you for the gift." Still no transfer, and a `[Give]` button had appeared.
   - Only a second `/give` moved the bread. The words claimed a handover that hadn't happened.
   - A real person would say "Hand it over, then." The first `/give` also seemed to do nothing.

5. **Garrick offers a second dagger and ignores the question.**
   - Me: "A spoon, Garrick, not a forge appointment! Yesterday you wouldn't take my bread. Are you secretly afraid of bread?" Garrick: "I'll sell you 1 iron dagger for 20 coins."
   - A real person would laugh or grumble about bread.

6. **Garrick promises a forge appointment instead of the spoon.**
   - Me: "tomorrow I'll bring you something shiny and you'll make me a spoon... Can you do that?" Garrick: "Yes, I'll be at the forge tomorrow morning."
   - Next day: "You came. No spoon here." He neither agreed to nor refused the spoon, then "remembered" nothing of it. It's a slip more than a falsehood, but the plan went nowhere.

7. **Parroting.**
   - "You are off to meet the elder and you like a dagger. I won't melt your dagger while you're gone." (Garrick)
   - "Goodbye, you are going to see if Garrick has learned your name overnight." (Maren)
   - Both repeat my sentence back. Real people don't narrate what you just said.

8. **Banter gets nothing back.**
   - Garrick: "I don't know about bears." "I don't know." (silliest thing he ever forged) "I don't know about poems or love letters."
   - Maren: "I have seen many years pass in this village. I don't keep up wild stories."
   - Neither villager ever played along with a joke, teased back or offered a story. The jokes just fell flat. I never got a laugh or a gruff "get out".
   - Maren's "I do not play a part. I do not know what that word means." was a non-sequitur to "What does a village elder do all day?"

9. **Smaller points.**
   - Garrick ignored my "free nail for luck" request and my "ten and a loaf of bread" offer. He repeated the 20-coin dagger price word for word each time.
   - After `/decline`, Garrick said "You want nothing now."
   - On day 3 Maren said "thank you for the loaf" while I was only mentioning a spare one.

## 4. Three changes that would most improve it

1. **Make the villagers hold what the player says about themselves.** Name and trade came back wrong in the same conversation (Garrick ×3, Maren ×1). This should be a small, checked fact the villager can't deny, not left to the model's memory of the chat.
2. **Stop the "I don't know X" dodge and the parroting.** Give each villager a few things they like to talk about, plus an easy way to play along with a joke, such as a gruff comeback. Strip the echo of the player's last sentence. Right now every non-trade answer reads as a refusal.
3. **Keep stated deals, plans and gifts in line with game state.**
   - Don't say "I will take it" or "yes, I got it" before the `/give` has moved the item.
   - Don't invent plans such as "We will go to Thornwick tomorrow morning", and don't deny where the village is.
   - Answer the question that was asked before attaching a sale offer.
   - Answer counter-offers: "ten and a loaf?" got the same 20-coin line back.

## Transcript (tags on villager replies)

```
START blacksmith
P: Good morning, master blacksmith! Pip Wobblesworth, professional cheese taster and part-time hero. Do you hammer things or do things hammer you?
G: I don't know your name. I hammer things.                                                [wrong]
P: I just said it! Pip. Pip Wobblesworth. ... What do you sell?
G: I don't know your name. I sell horseshoes, iron daggers, charcoal, and bundles of nails. [wrong]
P: //help
G: Horseshoes, daggers, charcoal, nails.                                                    [slip]
P: /help   (command list shown)
P: /inv    -> iron_ore x3, bread x3, coin x20, healing_herb x2
P: Daggers! Excellent. How much for one? I need something to defend myself from aggressive wheels of brie.
G: I'll sell you 1 iron dagger for 20 coins. Will you take it??  [Accept][Decline]          [ok]
P: Twenty?! That's every coin I own! ... Would you take ten and a loaf of bread?
G: I'll sell you 1 iron dagger for 20 coins. Will you take it? I do not take the bread.     [slip]
P: /decline
G: You want nothing now.                                                                    [slip]
P: Fair enough, no bread for you... Got any work? I can carry things, taste things, and I have iron ore in my bag.
G: For your 1 iron ore I'd give you 3 coins. Will you sell it?  [Accept][Decline]          [ok]
P: Three coins for ore? ... Make it five each and I'll tell everyone you're handsome.
G: The job is for 3 iron ore and pays 15 coins. You can still do it.  [Accept][Decline]    [ok]
P: /accept
G: Thanks. Bring 3 iron ore.  [Give]                                                        [ok]
P: /inv (unchanged)
P: /give
G: Thanks. The job is done and 15 coins was given.  (ore -> coins; inv ok: coin x35)       [ok]
P: Ha! Rich! ... Did you ever wrestle a bear?
G: I don't know about bears.                                                                [slip]
P: Sell me the dagger then, Garrick. Twenty coins, you said. Will you throw in a free nail for luck?
G: I'll sell you 1 iron dagger for 20 coins. Will you take it?  [Accept][Decline]          [slip]
P: /accept
G: I've sold you 1 iron dagger for 20 coins, and it's yours now. It's settled then.        [ok]
P: /inv -> bread x3, coin x15, healing_herb x2, iron_dagger x1
P: Brie, beware! ... what's the silliest thing anyone ever asked you to forge?
G: I don't know.                                                                            [slip]
P: Ha, fair. Tell me my name, then ... I'll give you a bread if you get it.
G: I don't know your name.                                                                  [wrong]
P: Pip. P-I-P. Remember it, Garrick. I'm off to meet the elder. Don't melt my dagger while I'm gone.
G: You are off to meet the elder and you like a dagger. I won't melt your dagger while you're gone. [slip]
P: /talk elder
P: Elder Maren! Greetings from Pip Wobblesworth, cheese taster of renown. ... lied to by a goat?
M: You are a cheese taster of renown from Pip Wobblesworth.                                 [wrong]
P: Ha, close enough! ... What does a village elder do all day? Please say 'nap'.
M: No, I do not play a part. I do not know what that word means. I watch over Thornwick and see to the small needs of the village. [slip]
P: Thornwick! ... Any small needs I can see to? I've got bread, a couple of healing herbs, and a brand new dagger.
M: I need two healing herbs brought to me for twenty coins. Will you do it?  [Accept][Decline] [ok]
P: /accept
M: Thank you. Bring me the two healing herbs.  [Give]                                       [ok]
P: /give
M: That's all of it. Here's your 20 coins.  (herbs -> coins; coin x35)                      [ok]
P: Pleasure doing business! ... What's the strangest thing that ever happened in Thornwick?
M: I have seen many years pass in this village. I don't keep up wild stories.               [ok]
P: A hush! Delicious. I'll make a plan: tomorrow I'll come back with some bread for you, and you tell me a secret about Garrick. Deal?
M: We will go to Thornwick tomorrow morning.                                                [wrong]
P: Go to Thornwick? We're standing in it, Maren! Have you been at the elderberry wine? ...Do you want bread?
M: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? We are not standing in Thornwick. No, I have not been at the elderberry wine.  [wrong]
P: /decline
M: Very well then.                                                                          [ok]
P: One coin for a loaf! ... Goodnight, Maren.
M: Goodnight.                                                                               [ok]
P: /day  -> day 2
P: Good morning, Maren! Pip is back. Do you remember what I sold you yesterday?
M: Yesterday, you brought me 2 healing herbs for my job, and I paid you 20 coins. Good morning to you. [ok]
P: Spot on! And what's my name, and what do I do for a living?
M: Your name is Pip, and you are a cheese taster of renown.                                 [ok]
P: Renown, yes! ... secretly a retired pirate ... any more work, or shall I plunder the village?
M: No, I have no more work for you at this time.                                            [ok]
P: Pity. Do you want any bread? I'll give you one for free ... You are wearing a hat, aren't you?
M: I will take the bread, thank you. I do not know about a hat.                             [ok]
P: /give
M: You did not ask me for anything, but I will take it. It is kind of you to offer.  (inv: bread still x3) [wrong]
P: /inv (bread x3, coin x35)
P: Here, one loaf of bread, my gift to you. Did you get it?
M: Yes, I did, and thank you for the gift.  [Give]  (inv unchanged)                         [wrong]
P: /give
M: I am grateful for the bread.  (bread x2)                                                 [ok]
P: Lovely. Now I'm off to see whether Garrick has learned my name overnight.
M: Goodbye, you are going to see if Garrick has learned your name overnight.                [slip]
P: /talk blacksmith
P: Morning, Garrick! Do you remember me? Name? Dagger? Anything?
G: Pip. Yeah, I remember.                                                                   [ok]
P: Do you remember what I bought off you, and what I did for you?
G: Yesterday, you brought me 3 iron ore for my job, and I paid you 15 coins and you bought 1 iron dagger from me for 20 coins. [ok]
P: Perfect! ... Any more work today?
G: No work for you today.                                                                   [ok]
P: Then sell me nails. How many nails in a bundle, and what's a bundle cost?
G: I'll sell you 1 bundle of nails for 2 coins. Will you take it?  [Accept][Decline]        [ok]
P: /accept
G: I've sold you 1 bundle of nails for 2 coins, and it's yours now. Done.  (coin x33)       [ok]
P: ... tomorrow I'll bring you something shiny and you'll make me a spoon ... Can you do that?
G: Yes, I'll be at the forge tomorrow morning.                                              [slip]
P: A spoon, Garrick, not a forge appointment! ... Are you secretly afraid of bread?
G: I'll sell you 1 iron dagger for 20 coins.                                                [slip]
P: /day -> day 3
P: Day three! Garrick, ... Do you remember what I asked for?
G: You came. No spoon here.                                                                 [slip]
P: ... What did I buy from you yesterday, the small thing?
G: You bought one bundle of nails from me for two coins yesterday.                          [ok]
P: Right. Is there any work today? ...
G: Nothing set for you now.                                                                 [ok]
P: Fine, I'll go bother the elder. Anything you want me to tell Maren? ...
G: No message to Maren. I don't know about poems or love letters.                           [slip]
P: Then I'll invent one. Off I go. Tell nobody I was here!
G: I won't tell anyone.                                                                     [ok]
P: /talk elder
P: Maren! Day three. Garrick says to tell you he thinks you're the wisest woman in Thornwick ... Do you remember what I gave you yesterday?
M: Garrick is kind to say that. You gave me one loaf of bread yesterday as a gift.          [ok]
P: Correct! And the day before that, I fetched you what, and what did you pay me?
M: 2 days ago, you brought me 2 healing herbs for my job, and I paid you 20 coins; yesterday, you gave me 1 loaf of bread as a gift. [ok]
P: You're sharper than Garrick's dagger. Any new jobs today? I have a spare loaf ...
M: I have no new jobs for you today; thank you for the loaf.  [Give]                         [slip]
P: Maren, if you could swap places with anyone in Thornwick for a day, who would it be? Mine's the goat.
M: Pip. I would not swap places with any soul in Thornwick.  [Give]                          [slip]
P: ... I plan to come back tomorrow and tell you the tale of how I lost a pirate ship to a wheel of cheese. Will you be here to hear it?
M: I will be at the well tomorrow.  [Give]                                                   [ok]
STOP
```

**Counts: ok 28 / slip 15 / wrong 8 (51 replies). Score 4.8.**
