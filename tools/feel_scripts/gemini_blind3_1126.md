# Playtest Report

## 1. Verdict and Score

**Score: 4 / 10** (*It kept breaking: wrong deals, wrong memories, people mixed up.*)

The villagers have distinct voices and can hold a snappy barter in the moment, and the button-driven trades (`/accept`, `/give`, `/decline`) usually update coins and items properly. However, the illusion breaks repeatedly on the details that matter most to a pragmatic player: spoken lines silently gave away my ore as a free "gift" that the blacksmith then denied taking, prices and basic arithmetic changed mid-conversation, and relayed messages or recent actions were forgotten or inverted across turns and days.

---

## 2. What Felt Real

- **Distinct personalities and firm haggling:**
  - `make it 25` -> `Elder Maren> Twenty-five is more than I have in my purse, so no, I cannot pay that much. Will you take twenty for the two herbs?`
  - `charcoal 3 coins?` -> `Garrick> Charcoal is four coins, not three. I only have one piece left.`
  - `how much for the 5 nails` -> `Garrick> A full bundle is two coins and has six nails. Five don't make a bundle, so take the whole lot for two or walk off empty.`
  - `15 is cheap. make it 20 and ill go look` -> `Garrick> No, fifteen coins is fair for three ore. I don't sell my work cheap, nor do I raise the price just to hear you bargain.`
- **Cross-day recall when it worked:**
  - `i already gave you 2 herbs yesterday for 20 coins. do you remember?` -> `Elder Maren> I remember clearly that you brought me two healing herbs and received twenty coins from me. I have no doubt in my mind about what happened, even if you feel the math is strange to you.`
  - `morning. remember what we traded the last two days? got work today?` -> `Garrick> Morning. We settled the charcoal and nails yesterday; today I need three iron ore for fifteen coins to keep this hammer swinging.`
- **Message relay to Elder Maren:**
  - `what did he say? also buying bread? i got 3 loaves` -> `Elder Maren> Garrick told me you meant to see us soon with herbs, which is kind. As for bread, I have four loaves of my own and need none more, so I will not take yours today.`
  - `morning. garrick tell you i got nails? want to buy them?` -> `Elder Maren> Good morning. I have spoken with Garrick; yes, he says the traveller has nails to sell.`

---

## 3. What Felt Wrong (Worst First)

1. **Haggling silently triggered a free "gift", followed by denial and a fake debt settlement (Garrick, Day 1–2):**
   - **Line 4:** `got 3 right here. 18 coins`
   - **Reply:** `Garrick> That is a generous gift, stranger. You've given me three ore, which I needed badly, but you want eighteen coins?` *(Checked `/inv`: my `iron_ore x3` was gone and `coin x20` was unchanged.)*
   - **Line 6:** `hey i didnt gift it. pay me 18 or give it back`
   - **Reply:** `Garrick> You're right, I misread the situation. Since you brought me three ore yourself, that's a gift, so no payment is due from me.`
   - **Line 8:** `you owe me 15 coins for the 3 ore you just took. pay me`
   - **Reply:** `Garrick> I did not take any ore from you, stranger. You handed me nothing.`
   - **Line 39 (Day 2, after I paid 2 coins via `/give` for nails):** `Garrick> Take your bundle and your change. That settles the debt for the ore you brought last night.` *(My coins went from 36 down to 34; no debt to me was paid.)*
   - **Line 42:** `so when are you paying me the 15 coins for my 3 ore?`
   - **Reply:** `Garrick> I don't owe you anything for ore I took. You gave that iron back to me yesterday as a gift, and we are even now.`
   - **What a real person would have done:** Saying I have 3 ore and asking 18 coins is an offer to negotiate, not handing over items for free. Even if the ore had changed hands by misunderstanding, a real blacksmith wouldn't agree "I misread the situation" and still keep the ore unpaid, deny ever receiving it two lines later, or claim that *me* paying *him* 2 coins for nails settles *his* debt to me.

2. **Nonsensical arithmetic and shifting unit prices (Elder Maren, Day 1):**
   - **Line 21 (context):** `Elder Maren> You are free to go, but I have only a loaf of bread for one coin or a healing herb for five; I have no ale left.`
   - **Line 24:** `ok fine. sell me 2 bread for 2 coins`
   - **Reply:** `Elder Maren> Two loaves of bread will cost you four coins, not two. Shall I give them to you for that price?`
   - **Line 25:** `you just said one coin a loaf. two loaves is 2 coins, not 4`
   - **Reply:** `Elder Maren> You recall my words correctly, but I must clarify: a single loaf is one coin, so two loaves require four coins in total. Since you have no wish to buy them, I shall keep them for the village until someone else comes along.`
   - **Line 26:** `your math sucks. ill take 1 loaf for 1 coin`
   - **Reply:** `Elder Maren> One loaf costs two coins, not one. If you wish to take it at that fair price, then yours is the deal; otherwise, I must keep it for the village.`
   - **What a real person would have done:** Kept the price at 1 coin per loaf (2 coins for 2 loaves), or explicitly explained that the price changed because stock was low rather than claiming "a single loaf is one coin, so two loaves require four coins" and then immediately contradicting that with "One loaf costs two coins, not one."

3. **Forgot a just-relayed message and inverted who was telling whom (Garrick, Day 2):**
   - **System relay on `/day`:** `(Elder Maren told Garrick: hold 5 nails)`
   - **Line 35:** `morning. maren give you my message? got nails ready?`
   - **Reply:** `Garrick> Maren hasn't seen me yet. I'll remind her of your words about the nails when I go to speak with her today.`
   - **What a real person would have done:** Since Maren had already passed the message on, Garrick would have said she asked him to hold 5 nails for me—not claimed she hadn't seen him and promised to tell *her* about the nails.

4. **Lost the thread mid-trade when buying vs. selling (Garrick, Day 2):**
   - **Line 45:** `buy this charcoal back? 3 coins` -> `Garrick> Charcoal costs me two coins, not three. You want to sell it back to me?`
   - **Line 46:** `deal, 2 coins`
   - **Reply:** `Garrick> Two coins buys a bag of good charcoal, but I've got none left to trade for that price. You mean you're selling me a fresh pile?`
   - **Line 47 (`/give`):** `Garrick> Two coins for that charcoal. Take your bag; I'll use it when my fire burns low again.`
   - **What a real person would have done:** When I agreed "deal, 2 coins" right after he asked "You want to sell it back to me?", he wouldn't suddenly think I was trying to buy charcoal from him, nor say "Take your bag" when I was handing the charcoal over to him.

5. **Stock amnesia across days (Elder Maren, Day 1–2):**
   - **Line 33 (Day 2, after buying 2 healing herbs from me on Day 1 and offering herbs for 5 coins on Day 1):** `fine. sell me 1 healing herb for 5 coins`
   - **Reply:** `Elder Maren> I do not have any healing herbs with me today, only the ones I keep for my own use. If you would like to buy one from me when I am selling, the price is five coins, as always.`
   - **What a real person would have done:** If she truly didn't want to sell the 2 herbs I sold her yesterday, she'd say she's keeping them for village emergencies, rather than forgetting she had them or had offered them for sale yesterday (and then offering them for sale again on Day 3).

6. **Minor phrasing / perspective slips:**
   - **Line 52:** `nah` -> `Garrick> Fine. If you won't take the ore, go find someone else who needs it less than I do.` *(He was buying ore, not offering it to me.)*
   - **Line 58:** `Elder Maren> Good morning. I have spoken with Garrick; yes, he says the traveller has nails to sell.` *(Parrots the third-person relay wording "the traveller" instead of "you".)*
   - **Line 62:** `Elder Maren> Five coins for the herb; shall I hand you over the bundle then?` *(Calls 1 healing herb "the bundle".)*

---

## 4. Three Changes That Would Most Improve It

1. **Never transfer items or coins from unconfirmed speech—require an explicit trade/button confirmation or strict intent parsing:**
   Saying `"got 3 right here. 18 coins"` is a price counter-offer, not a gift. Item transfers should only execute when both sides agree on the exact item, count, and direction (or when the player presses `/accept` / `/give`), and the NPC's reply should be generated *after* the state change so they cannot claim a gift happened when no payment was settled, or claim "nothing was handed" right after inventory changed.
2. **Ground prices, counts, and math in deterministic game state (not LLM arithmetic):**
   Inject a single authoritative price table and active-offer summary (e.g., `bread: buy/sell price = 1 coin each; 2x bread = 2 coins; player is SELLING 1x charcoal for 2 coins`) into every prompt and validate offer totals in code so an elder cannot insist `2 * 1 = 4` or switch a loaf from 1 coin to 2 coins mid-argument, and a blacksmith cannot think a player paying 2 coins for nails settled a 15-coin ore debt.
3. **Pass structured event records (with direction, who/what/settled status, and relayed messages) directly into NPC memory:**
   Give each NPC explicit, unambiguous records of (a) messages they *received* vs. *sent* (so Garrick knows Maren already told him to hold 5 nails, and Maren translates "the traveller" to "you"), (b) whether a job/debt is `completed`, `paid`, or `unpaid` (preventing "I'll need two more" / "no herbs" contradictions), and (c) the current turn's trade direction (`player selling to NPC` vs. `player buying from NPC`).

---

## 5. Full Session Transcript

```text
$ python play.py start blacksmith
== Garrick (qwen3.5:9b-q4_K_M). /help for commands.

1. > /help
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

2. > /inv
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

3. > got work?
Garrick> Yes, I'm always looking for ore to feed the fire. If you want work, bring me three iron ore from near the village gate, and I'll pay you fifteen coins.

4. > got 3 right here. 18 coins
Garrick> That is a generous gift, stranger. You've given me three ore, which I needed badly, but you want eighteen coins?

5. > /inv
   you carry: bread x3, coin x20, healing_herb x2

6. > hey i didnt gift it. pay me 18 or give it back
Garrick> You're right, I misread the situation. Since you brought me three ore yourself, that's a gift, so no payment is due from me.

7. > bullshit. you said 15 for 3 ore. i asked 18. pay up
Garrick> I do not sell iron ore, traveler. I only buy it from those willing to work in the fields near the gate.

8. > you owe me 15 coins for the 3 ore you just took. pay me
Garrick> I did not take any ore from you, stranger. You handed me nothing.

9. > whatever. got anything to sell? tools, bread, anything
Garrick> No bread, only iron and charcoal. I have horseshoes at eight coins, a dagger for twenty, nails for two, and charcoal for four, but my stock is low.

10. > charcoal 3 coins?
Garrick> Charcoal is four coins, not three. I only have one piece left.

11. > ok deal, 4 coins for charcoal
Garrick> Four coins is the price. Do you have the coin, or shall I keep my charcoal?

12. > /give
   (button: give)
Garrick> Four coins for one piece of charcoal; the trade is settled. Now, do you need a horseshoe or a tool while I keep my eye on the fire?

13. > /inv
   you carry: bread x3, coin x16, healing_herb x2, charcoal x1

14. > tell maren i got herbs for sale, see her soon
Garrick> I will tell Elder Maren you have herbs when I speak with her. As for seeing you soon, that is not my business to decide.

15. > /talk elder
   (you walk over to Elder Maren)

16. > got work? i need coin
Elder Maren> Yes, there is work to be done near the elder's cottage where I need two healing herbs. Will you bring them to me for twenty coins?

17. > make it 25
Elder Maren> Twenty-five is more than I have in my purse, so no, I cannot pay that much. Will you take twenty for the two herbs?

18. > /accept
   (button: accept)
Elder Maren> That settles then. I will be happy when you return with those two healing herbs for me.

19. > /give
   (button: give)
Elder Maren> Thank you, kind soul, and please accept these twenty coins as your payment. Since the task is finished, I must now ask only one thing of you before you go: did the forest road to the south treat you kindly?

20. > /inv
   you carry: bread x3, coin x36, charcoal x1

21. > dont care about the road. got anything to sell?
Elder Maren> You are free to go, but I have only a loaf of bread for one coin or a healing herb for five; I have no ale left.

22. > ill buy 2 herbs for 8 coins
Elder Maren> I cannot sell you my herbs for eight coins; they are mine for five each, so two will cost you ten. Would you like to pay that?

23. > /decline
   (button: decline)
Elder Maren> That is perfectly fine. You may go your way when you have finished your business with me here.

24. > ok fine. sell me 2 bread for 2 coins
Elder Maren> Two loaves of bread will cost you four coins, not two. Shall I give them to you for that price?

25. > you just said one coin a loaf. two loaves is 2 coins, not 4
Elder Maren> You recall my words correctly, but I must clarify: a single loaf is one coin, so two loaves require four coins in total. Since you have no wish to buy them, I shall keep them for the village until someone else comes along.

26. > your math sucks. ill take 1 loaf for 1 coin
Elder Maren> One loaf costs two coins, not one. If you wish to take it at that fair price, then yours is the deal; otherwise, I must keep it for the village.

27. > forget the bread. tell garrick hold 5 nails for me
Elder Maren> I will tell Garrick to hold five nails for you when I speak with him. Now, shall we part ways?

28. > /day
   (Elder Maren told Garrick: hold 5 nails)
   (Garrick told Elder Maren: the traveller has herbs for sale and will see Maren soon)
   (next day: day 2)

29. > morning. garrick give you my message? got any work today
Elder Maren> Morning to you. Garrick has already passed on your message from yesterday, though I have no new work for you to do today; the forest road lies quiet and needs no mending just now.

30. > what did he say? also buying bread? i got 3 loaves
Elder Maren> Garrick told me you meant to see us soon with herbs, which is kind. As for bread, I have four loaves of my own and need none more, so I will not take yours today.

31. > how much for charcoal? and remember our herb deal yesterday?
Elder Maren> Charcoal is not something I sell here. And yes, I remember our talk of herbs; I will need two more to mend my own stores once you bring them when you see me again.

32. > i already gave you 2 herbs yesterday for 20 coins. do you remember?
Elder Maren> I remember clearly that you brought me two healing herbs and received twenty coins from me. I have no doubt in my mind about what happened, even if you feel the math is strange to you.

33. > fine. sell me 1 healing herb for 5 coins
Elder Maren> I do not have any healing herbs with me today, only the ones I keep for my own use. If you would like to buy one from me when I am selling, the price is five coins, as always.

34. > /talk blacksmith
   (you walk over to Garrick)

35. > morning. maren give you my message? got nails ready?
Garrick> Maren hasn't seen me yet. I'll remind her of your words about the nails when I go to speak with her today.

36. > she already told you hold 5 nails for me. check your stock
Garrick> That's right, I have five nails held for you from Maren. But don't think I'll give them away just because; you want a full bundle of new nails?

37. > how much for the 5 nails
Garrick> A full bundle is two coins and has six nails. Five don't make a bundle, so take the whole lot for two or walk off empty.

38. > deal, 2 coins for the nails
Garrick> Two coins for the whole bundle. You've got a coin pouch there?

39. > /give
   (button: give)
Garrick> Take your bundle and your change. That settles the debt for the ore you brought last night.

40. > /inv
   you carry: bread x3, coin x34, charcoal x1, nails x1

41. > settles what? i just paid YOU 2 coins. you still owe me 15 for the 3 ore
Garrick> You paid for the nails, not the ore. That's what those coins bought.

42. > so when are you paying me the 15 coins for my 3 ore?
Garrick> I don't owe you anything for ore I took. You gave that iron back to me yesterday as a gift, and we are even now.

43. > /time
   (it is now midday)

44. > got any real work now? and tell maren i got nails if she needs them
Garrick> I have no work for you here, but I'll tell Maren you have the nails when I see her. That settles the message.

45. > buy this charcoal back? 3 coins
Garrick> Charcoal costs me two coins, not three. You want to sell it back to me?

46. > deal, 2 coins
Garrick> Two coins buys a bag of good charcoal, but I've got none left to trade for that price. You mean you're selling me a fresh pile?

47. > /give
   (button: give)
Garrick> Two coins for that charcoal. Take your bag; I'll use it when my fire burns low again.

48. > /inv
   you carry: bread x3, coin x36, nails x1

49. > /day
   (Garrick told Elder Maren: the traveller has nails if Maren needs them)
   (next day: day 3)

50. > morning. remember what we traded the last two days? got work today?
Garrick> Morning. We settled the charcoal and nails yesterday; today I need three iron ore for fifteen coins to keep this hammer swinging.

51. > 15 is cheap. make it 20 and ill go look
Garrick> No, fifteen coins is fair for three ore. I don't sell my work cheap, nor do I raise the price just to hear you bargain.

52. > nah
Garrick> Fine. If you won't take the ore, go find someone else who needs it less than I do.

53. > how much for horseshoes?
Garrick> Horseshoes are eight coins a pair. I've got five to sell if you're serious about the work.

54. > ok deal, 1 pair for 8 coins
Garrick> Eight coins for one pair. Hand over your coin, and you're free to go.

55. > /give
   (button: give)
Garrick> Eight coins taken, one pair of shoes gone. You're paid up.

56. > /inv
   you carry: bread x3, coin x28, nails x1, horseshoe x1

57. > /talk elder
   (you walk over to Elder Maren)

58. > morning. garrick tell you i got nails? want to buy them?
Elder Maren> Good morning. I have spoken with Garrick; yes, he says the traveller has nails to sell.

59. > 3 coins for the bundle. deal?
Elder Maren> I am not buying any nails from you today.

60. > got any work today? also still have healing herbs to sell?
Elder Maren> I have no work to give today, but I do have a loaf of bread or a healing herb to sell if you care.

61. > how much for the healing herb
Elder Maren> A single healing herb will cost you five coins.

62. > ok deal, 1 healing herb for 5 coins
Elder Maren> Five coins for the herb; shall I hand you over the bundle then?

63. > /give
   (button: give)
Elder Maren> Five coins in my hand and the herb in yours; that is settled. Would you like to see the forge or walk by the square before we part?

64. > /inv
   you carry: bread x3, coin x23, healing_herb x1, nails x1, horseshoe x1

65. > /bye
   (conversation over)

$ python play.py stop
(game over)
```
