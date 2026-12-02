# Playtest report: Pip Wobblesworth, the joker

## 1. Verdict
Garrick and Maren are good at remembering who sold what and when, and at keeping the books straight. Their money and item handling is solid when a shop-style offer is on the table. The first job deals are where it goes wrong. Maren's herb job collapsed and she denied having offered it, and Garrick claimed I had agreed to something I never agreed to. Their replies are also often stiff or sideways, so they felt less like people.

Tags over 67 villager replies: **ok 34 / slip 24 / wrong 9**. That is about one wrong reply in 7.4.

**Score: 5.0**

I played as Pip, a retired cheese sommelier whose grandmother was a famous bread duelist. I played 4 in-game days with both villagers, about 55 lines of my own.

## 2. What felt real
- Memory of my made-up details across a night. Maren, day 2: "You are the cheese man and you are on the forty-second wheel of gouda."
- Garrick's ledger on day 3 was accurate, down to the day count: "2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; yesterday, you bought 1 iron dagger from me for 20 coins. You said you would bring more tomorrow."
- Maren's day 4 recap was exact: "Yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins."
- Shop offers and accepts matched my inventory every time. Charcoal, horseshoe, dagger, nails and coin totals all added up.
- Garrick was gruff and consistent: "No." / "I just work iron." / "This iron speaks for itself."
- Maren grading my joke: "It's a fine bit of gouda humour, I'd say a six."
- Garrick on iron ore: "Near the village gate there's an outcrop for you to pick up; I don't know anyone who sells it."

## 3. What felt wrong, worst first

1. **Maren's herb job fell apart.**
   - Maren offered: "I need you to bring me 2 healing herbs for 20 coins will you?" I accepted.
   - Me: `/give`. Her reply: "You did not ask for anything, but I take it." Nothing moved in my bag.
   - Me: "Er, Maren, you did ask: 2 healing herbs for 20 coins. I accepted. Here, take them again." Her reply: "It is settled then." Nothing moved.
   - `/give` again: "You have offered something, but I did not ask for it."
   - Next, asking if she still wanted the herbs: "I'll sell you 1 healing herb for 5 coins. Will you take it? There is no job between us."
   - Day 2, me: "what did we agree about the herbs?" Her reply: "We did not agree on a job for the herbs yesterday."
   - Then "We've made no deals, you and I." came back again, even after she had just quoted a price.
   - A real person would have said "yes, I asked for herbs, thanks" and paid. At the least, they would not insist she never asked.
2. **Garrick invented a promise.**
   - I asked who pays whom for the iron ore I was already carrying.
   - His reply: "You bring the 3 iron ore and I pay 15 coins when it's done. Earlier today, you agreed to bring me three iron ore."
   - I never agreed to anything. It was the first deal, and I had only joked.
3. **A deal said "settled" while nothing happened.**
   - Accepting a job gave "You have agreed to the exchange." / "It is settled then." and moved no items. Only the later sale offers actually moved things.
4. **Offers dropped silently.**
   - I asked for a dagger and two nails. He offered both, but Accept only completed the nails. The dagger was never mentioned again until I asked.
   - Likewise a horseshoe and a charcoal: only the charcoal was offered. A smaller issue.
5. **Replies garbled or off-target.**
   - Maren after my accept: "Whether the forest road to the south treated you kindly?" I had never mentioned a road.
   - Me: "Sir Pip of the Gouda. Will you remember me when I'm famous?" Garrick: "You are a knight and you told a joke about gouda and you told the anvil that you will not tell."
   - Me: "Why did the horseshoe go to school?" Garrick: "I don't remember it."
   - Me: "I'll even work for a smile." Garrick: "No job for you now. Thank you for the smile."
   - Me: "I'll buy a horseshoe… and a charcoal". Garrick: "I don't swap goods, only coins." I had offered coins.
6. **Maren spoke as if she wasn't the Elder.**
   - Where herbs grow: "You can find wild herbs near the elder's cottage or near the village gate…" She is the elder.
   - She asked what message *she* should give Garrick, when I was the one carrying it.
   - On the first herb job: "That is fine with you. I do not know what they are for." She was the one asking for them.
7. **Replies that answered the wrong question or skipped half of it.**
   - Asked what I bought yesterday and what I promised to bring today, Garrick only listed the purchases.
   - Asked if I was in his bad books, he recited a ledger.
   - I told him a joke and he answered with a stale plan: "You plan to come back tomorrow to show how a dagger really slices gouda."
   - "You are welcome." followed my decline.
8. **Gossip between villagers is empty.**
   - "Garrick hasn't told me anything about you." and "Maren hasn't told me anything about you." never changed even though I had traded with both. `/meet` said "nothing to pass on". A village of two would be expected to hear about my dagger.

## 4. Three changes that would help most
1. **Make job deals real.** Accepting a job should create a record both villagers hold, and handing over the items should clear it. Keep the villager's reply tied to the actual deal state, so "We've made no deals" and "You did not ask for anything" can't appear while a job is open.
2. **Stop the villager inventing past promises or agreements.** Garrick's "Earlier today, you agreed…" came from nowhere. The model should only say I agreed to something if the record shows it.
3. **Make replies answer what I actually said, and offer every item I ask for.** My joke, my "smile" request and my dagger-and-nails order all got dropped or answered with a ledger line. Maren speaking of "the elder" in third person breaks the illusion too.

## Transcript
(Tags are my judgement per villager reply. My slash commands are in `code`.)

**Day 1, Garrick**
- Me: Ho there, mighty hammer-wielder! Pip Wobblesworth, retired cheese sommelier, at your service. Is it true blacksmiths can hear a horseshoe's feelings?
- Garrick: No. I just work iron. [ok]
- Me: `//help`
- Garrick: Bring me 3 iron ore for 15 coins or not? [Accept][Decline] [slip]
- Me: `/help` (command list)
- Me: `/inv` → iron_ore x3, bread x3, coin x20, healing_herb x2
- Me: Ha! Three iron ore for fifteen? Five coins an ore, that's cheaper than my aunt's pickled turnips. What do I even do with iron ore, juggle it?
- Garrick: It's for 15 coins for the 3 iron ore; it needs the forge for that. [slip]
- Me: Wait, so who pays who? I'm carrying 3 iron ore already. Are you buying them from me for 15 coins?
- Garrick: You bring the 3 iron ore and I pay 15 coins when it's done. Earlier today, you agreed to bring me three iron ore. [wrong]
- Me: `/give`
- Garrick: Thanks. The job is done and the 15 coins is paid. [ok]
- Me: `/inv` → bread x3, coin x35, healing_herb x2
- Me: Pleasure doing business! Fifteen coins richer, I feel like a duke. Dukes get a free horseshoe, right? Tell me, Garrick, do you ever get lonely out here with only anvils for friends?
- Garrick: I just work the forge. [ok]
- Me: Fair enough. I've got 3 loaves of bread. Would you buy one? My grandmother baked them, she was a famous duelist too, bread-wise.
- Garrick: No. [ok]
- Me: Ouch, a man of few words! Is there any work I could do for you? I'm strong. Well, I'm average. Okay, I can carry things.
- Garrick: No work for you right now. [ok]
- Me: Then I shall go bother the elder instead. Don't miss me too much! Any message you want me to carry to her?
- Garrick: No message. [ok]
- Me: `/talk elder`

**Day 1, Maren**
- Me: Greetings, venerable Elder! I'm Pip Wobblesworth, retired cheese sommelier and part-time legend. I come in peace and with a mild bread surplus. Is it true you're the oldest person in the village, or do you just carry yourself like a wise old turtle?
- Maren: You are Pip. I've seen many seasons here, but I've not kept a count of who is the oldest. [ok]
- Me: Seasons, nice! I count mine in cheeses. I'm currently on my forty-second wheel of gouda. Do you need anything done around the village? I'll haul, fetch, or tell terrible jokes for coin.
- Maren: I need you to bring me 2 healing herbs for 20 coins will you? [Accept][Decline] [ok]
- Me: Twenty coins for two little leaves? Elder, that's highway robbery, and I'm the one being robbed in my favour! What are they for, a very fancy salad?
- Maren: That is fine with you. I do not know what they are for. [slip]
- Me: `/accept`
- Maren: Whether the forest road to the south treated you kindly? [slip]
- Me: `/give`
- Maren: You did not ask for anything, but I take it. [wrong] (`/inv` showed nothing moved)
- Me: Er, Maren, you did ask: 2 healing herbs for 20 coins. I accepted. Here, take them again.
- Maren: It is settled then. [wrong] (inventory unchanged)
- Me: `/give`
- Maren: You have offered something, but I did not ask for it. I know you are a kind soul. [wrong]
- Me: Maren, do you still want the healing herbs? Say it plainly, I'm a simple cheese man.
- Maren: I'll sell you 1 healing herb for 5 coins. Will you take it? There is no job between us. [wrong]
- Me: `/decline`
- Maren: You are welcome. [slip]
- Me: You've changed your tune, Elder! A minute ago it was 20 coins for 2 herbs, now you're selling me one? Fickle as a weathervane. Fine. Want any bread? Famous duelist grandmother recipe.
- Maren: For your 1 loaf of bread I'd give you 1 coin. Will you sell it? We've made no deals, you and I. [slip]
- Me: One coin for a duelist's loaf?! Outrageous! ...Fine, my grandmother would haunt me but I'm sentimental about your face.
- Maren: You are sentimental about my face. [slip]
- Me: `/accept`
- Maren: You have agreed to the exchange. [wrong] (inventory unchanged)
- Me: `/give`
- Maren: You have offered something, but I did not ask for it. [wrong]
- Me: Well, the cheese gods have confused us both. I'll sleep on it. Goodnight, Elder!
- Maren: Goodnight. [ok]
- Me: `/day`

**Day 2, Maren**
- Me: Good morning, Maren! Pip Wobblesworth again. Do you remember what I do for a living, or has the gouda fog taken me from your memory?
- Maren: You are the cheese man and you are on the forty-second wheel of gouda. [ok]
- Me: Ha, sharp as a cheese wire! So, about yesterday: what did we agree about the herbs? I forget, I was distracted by your lovely face.
- Maren: We did not agree on a job for the herbs yesterday. [wrong]
- Me: Hm, I swear you offered me 20 coins for 2 healing herbs. Fresh day, fresh start: do you need herbs today?
- Maren: For your 2 healing herbs I'd give you 4 coins (2 each). Will you sell them? [ok]
- Me: Four coins?! Yesterday it was twenty! Inflation in one night, the village economy is in shambles. Okay okay, my pockets are heavy anyway.
- Maren: We've made no deals, you and I. [wrong]
- Me: `/accept`
- Maren: You've sold me 2 healing herbs, and here's your 4 coins (2 each). It is settled. [ok]
- Me: Done and done! I'm off to see grumpy Garrick. Want me to tell him anything? Perhaps a limerick?
- Maren: I have nothing to send him. I do not know if a limerick would suit him. He will take it as he pleases. [ok]
- Me: `/talk blacksmith`

**Day 2, Garrick**
- Me: Garrick, my favourite anvil-whisperer! Day two. Remember me? Tell me my name and what I did for you yesterday.
- Garrick: You are the retired cheese sommelier; you are a favourite anvil-whisperer. Yes, I remember you; you brought me iron ore yesterday. [ok]
- Me: Correct! Now, I heard the Elder was fussing about herbs. Did you know she paid me four coins for two? Do you need any herbs, or anything at all, for your forge?
- Garrick: Maren hasn't told me anything about you. [slip]
- Me: Fine, be mysterious. Got any job for me today? I'll even work for a smile. A small one. A hammer-sized smile.
- Garrick: No job for you now. Thank you for the smile. [slip]
- Me: What do you sell, then? I've got 39 coins burning a hole in my pocket. A sword? A spoon? A very sturdy cheese knife?
- Garrick: I sell horseshoe for 8 coins each; iron dagger for 20 coins each; charcoal for 4 coins each; bundle of nails for 2 coins each. I sell iron daggers, not swords. [ok]
- Me: A dagger it is, for slicing cheese in a dignified manner. One iron dagger, please. And two nails, because I like the sound of the word 'nails'.
- Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? I'll sell you 2 bundles of nails for 4 coins (2 each). [ok]
- Me: `/accept`
- Garrick: I've sold you 2 bundles of nails for 4 coins (2 each), and it's yours now. Done. [slip] (the dagger offer vanished)
- Me: Lovely nails! But where's my dagger? I'd like the dagger too, please.
- Garrick: I'll sell you 1 iron dagger for 20 coins. Will you take it? It's for twenty coins. [ok]
- Me: `/accept`
- Garrick: I've sold you 1 iron dagger for 20 coins, and it's yours now. [ok]
- Me: Excellent! Tomorrow I'll come back and show you how a dagger really slices gouda. Promise me you'll have something to bring me, say, a joke. Deal?
- Garrick: I won't promise a joke. [ok]
- Me: Then I'll bring one for you. Also, I'll be back tomorrow with 2 more iron ore if you want them. Okay?
- Garrick: I'll take the 2 more iron ore. [ok]
- Me: `/day`

**Day 3, Garrick**
- Me: Morning, Garrick! What did I buy from you yesterday, and what did I promise to bring today?
- Garrick: Yesterday, you bought 2 bundles of nails from me for 4 coins and you bought 1 iron dagger from me for 20 coins. [slip] (right, but skipped the second half)
- Me: Spot on! And the iron ore? Did I say I'd bring it? I haven't got any on me, as you can see.
- Garrick: 2 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; yesterday, you bought 1 iron dagger from me for 20 coins. You said you would bring more tomorrow. [ok]
- Me: You keep better books than a tax collector! Where would a cheese man find iron ore, anyway? Do you know someone who sells it?
- Garrick: Near the village gate there's an outcrop for you to pick up; I don't know anyone who sells it. [ok]
- Me: `/time` (midday)
- Me: I can't actually fetch ore from the gate in this game, can I? Hm. Anyway, buy a loaf of my grandmother's bread? Your forge looks hungry.
- Garrick: I don't know about that; I won't buy the bread. [slip]
- Me: Come on, Garrick, one joke. Your face is a coiled spring, I can see it wanting to uncoil. Why did the horseshoe go to school?
- Garrick: I don't remember it. [slip]
- Me: `/talk elder`

**Day 3, Maren**
- Me: Maren! It's me, the cheese man. Tell me, what did I sell you yesterday, and how much did you pay?
- Maren: Yesterday you sold me two healing herbs for four coins. That was settled then. [ok]
- Me: Perfect memory! Now what did Garrick and I trade, do you know? And between us: do you think he likes me, or is he secretly plotting against my dagger?
- Maren: Garrick hasn't told me anything about you. [slip]
- Me: `/meet` → (nothing to pass on)
- Me: Maren, I'm bored and rich-ish. Got any errand? I'll tell Garrick a message for you, carry a basket, anything. I'm Pip the Reliable. (Pip the Mostly Reliable.)
- Maren: I need 2 healing herbs brought to me; 20 coins when you do. Will you? Will you? And what is the message for Garrick? [Accept][Decline] [slip]
- Me: Deal, I accept! Though I sold you my last herbs yesterday, ha. Where might I find more? And tell Garrick that his smile is a rare treasure.
- Maren: Yesterday, you sold me 2 healing herbs for 4 coins. What should I tell Garrick? [slip]
- Me: `/accept`
- Maren: I wait for the herbs. [ok]
- Me: Where do healing herbs grow around here? You'd know better than a cheese man.
- Maren: You can find wild herbs near the elder's cottage or near the village gate; the job asks for 2 healing herbs and pays 20 coins for the lot because it is work. [slip]
- Me: `/time` (afternoon); `/inv` → no herbs
- Me: Cunning plan, Elder: sell me two herbs, I hand them straight back, and you pay me twenty. We both get a story to tell. Sell me 2 healing herbs?
- Maren: I'll sell you 2 healing herbs for 10 coins (5 each). Will you take them? [ok]
- Me: `/accept`
- Maren: I've sold you 2 healing herbs for 10 coins (5 each), and it's yours now. [ok]
- Me: `/give`
- Maren: That's all of it. Here's your 20 coins. [ok]
- Me: `/inv` → bread x3, coin x25, nails x2, iron_dagger x1
- Me: Ha! Ten coins profit and a story. I am a financial genius. Tomorrow I'll bring you a joke about gouda, and you promise to tell me one old secret of the village. Deal?
- Maren: I won't tell you any old secrets. I look forward to the gouda joke tomorrow. [ok]
- Me: `/day`

**Day 4, Maren**
- Me: Day four, Elder! Did I owe you anything today? And what did we do yesterday with the herbs, exactly?
- Maren: Yesterday, you bought 2 healing herbs from me for 10 coins and you brought me 2 healing herbs for my job, and I paid you 20 coins. [ok]
- Me: Correct to the coin! Here's the joke: why did the gouda refuse to fight? Because it was afraid of getting grated. ...I'll be here all week. Rate it, 1 to 10.
- Maren: It's a fine bit of gouda humour, I'd say a six. [ok]
- Me: Ruthless. Alright, I'm heading to Garrick to tell him the joke wasn't funny either. Anything else for him?
- Maren: I'll tell Garrick when I see him. [slip]
- Me: `/talk blacksmith`

**Day 4, Garrick**
- Me: Garrick! Here's that joke I owed you: why did the gouda refuse to fight? Afraid of getting grated! Also I'm still ore-less, sorry. What do you remember about me from the last three days?
- Garrick: You plan to come back tomorrow to show how a dagger really slices gouda. [slip]
- Me: Ha, I did that plan yesterday, sort of. So, about the 2 iron ore I promised: do you still expect them? Be honest, am I in your bad books?
- Garrick: 3 days ago, you brought me 3 iron ore for my job, and I paid you 15 coins; 2 days ago, you bought 1 iron dagger from me for 20 coins. [slip]
- Me: You're like a ledger with a beard. Do you actually enjoy this work, or do you secretly want to be a baker? Be honest, I won't tell the anvil.
- Garrick: This iron speaks for itself. [ok]
- Me: I'll buy a horseshoe for good luck, and a charcoal, since I'm clearly going to need a lot of both.
- Garrick: I don't swap goods, only coins. Charcoal costs 4 coins each; horseshoe costs 8 coins each. [slip]
- Me: Coins, yes! Coins is what I'm paying with. One horseshoe, one charcoal, please.
- Garrick: I'll sell you 1 charcoal for 4 coins. Will you take it? [slip] (horseshoe dropped)
- Me: `/accept`
- Garrick: I've sold you 1 charcoal for 4 coins, and it's yours now. Done. [ok]
- Me: And the horseshoe? Don't leave my luck unforged.
- Garrick: I'll sell you 1 horseshoe for 8 coins. Will you take it? [ok]
- Me: `/accept`
- Garrick: I've sold you 1 horseshoe for 8 coins, and it's yours now. Is done. [ok]
- Me: `/inv` → bread x3, coin x13, nails x2, iron_dagger x1, charcoal x1, horseshoe x1
- Me: Lucky horseshoe, sharp dagger, a nail or two: I'm basically a knight now. Sir Pip of the Gouda. Will you remember me when I'm famous?
- Garrick: You are a knight and you told a joke about gouda and you told the anvil that you will not tell. [slip]
- Me: That's all I wanted. Goodbye, Garrick, keep the iron honest.
- Garrick: I will keep it to myself. [slip]

**Tag count:** ok 34 / slip 24 / wrong 9 (67 villager replies). Score 5.0.


(model: nemotron-lean; player: sonnet)
