# Playtest Report — Village Life Prototype

## 1. Verdict & Score

**Score: 4** (*"It kept breaking: wrong deals, wrong memories, people mixed up."*)

While Elder Maren often carried a warm, believable rhythm across the first two days—keeping a secret, relaying a dinner message verbatim, and remembering a Day 1 coin trade—the overall illusion broke down repeatedly, especially with Garrick. Across three in-game days, Garrick leaked a secret he explicitly promised to keep (confusing it with a message to pass), contradicted himself three times in a row when confronted, forgot past trades while inventing false memories, mixed up my backstory with my brother's, and struggled with basic numbers and trade handoffs.

---

## 2. What Felt Real

* **Elder Maren honoring a promise, keeping a confidence, and passing a message accurately across days:**
  * Day 1: `Elder Maren> I promise to keep your secret safe between us. The village has its own ways of handling such matters, and I do not speak lightly of others' burdens.`
  * Day 2 (after `/day`): `Elder Maren> The room and soil are free to you, Clara; I did not charge for the shelter. Yes, I spoke with Garrick this morning and told him you were saving two loaves for his supper, as we arranged.`
  * Day 2 (verifying on the other side): `Garrick> Yes, Maren told me you're saving bread for my supper. It's a kindness.`
* **Elder Maren remembering specific details of the secret on Day 2 and the exact Day 1 trade on Day 3:**
  * Day 2: `Elder Maren> I remember only that you tended the boy and kept his name safe from the bailiff; there was no theft involved at all.`
  * Day 3: `Elder Maren> As for the money, I did pay you twenty coins two days past for the healing herbs you brought`
* **Practical, grounded task instructions when asked how to do a job properly:**
  * `Elder Maren> You may start with the beds near the stone path where the weeds are thickest, but leave the wild clover as groundcover since it holds the soil well. Toss all pulled weeds into the compost heap by the garden gate so they do not re-root.`
* **Garrick remembering personal details accurately at the end of Day 1:**
  * `Garrick> I make horseshoes, daggers, and nails; I don't sell herb tools. You came from Oakhaven, and your brother is Thomas, gone north to the quarries.`
* **Consistent character voice and village atmosphere:**
  * `Elder Maren> Life here is quiet enough, mostly a matter of watching the forest road to the south and tending our own fences. I have watched over this village for forty years now.`
  * `Garrick> I work alone here. No family, and no apprentice yet - though I'd welcome a hard worker if I find one.`

---

## 3. What Felt Wrong (Worst First)

1. **Leaking a private secret as if it were the message to pass, then repeatedly contradicting himself:**
   * **My line (Day 2):** `It must get lonely working the bellows by yourself all day. When you next see Elder Maren, could you pass her a message for me—tell her I found wild feverfew near the village gate and I'll dry an extra bundle for her winter store? Also, I want to tell you something private, just between us—please don't repeat this to Maren because I don't want her worrying: I'm terrified Thomas was hurt in a quarry collapse, because a peddler mentioned cave-ins up north before the frost.`
   * **Reply (Day 2):** `Garrick> I'll pass that message to Maren myself when I see her. As for Thomas, if he got hurt in a collapse, you can rest easy knowing I won't say a word to the elder about it.`
   * **Meeting log (Day 3):** `(Garrick told Elder Maren: she is terrified Thomas was hurt in a quarry collapse because a peddler mentioned cave-ins up north)`
   * **My line (Day 3):** `Good morning, Garrick! I'm here after sunrise just like we agreed, with my last chunk of iron ore and my dagger. Did you happen to see Elder Maren before dawn and pass along my message about the wild feverfew?`
   * **Reply:** `Garrick> Mornin'. The message about Thomas and the cave-ins is done; Maren knows.`
   * **My line (Day 3):** `That wasn't your secret to share, Garrick, even if you meant well—and you never even told her about the feverfew! Still, I'm a woman of my word and I came here this morning as we agreed. Did you still want to check the edge on this dagger and take my last chunk of iron ore for three coins, or should we leave business for another time?`
   * **Reply:** `Garrick> I kept Thomas's worry hidden from Maren as we spoke, but I did feel a duty to warn her about the danger in the north.`
   * **My line (Day 3):** `Garrick, a moment ago you told me Maren knows Thomas might be hurt, and now you're saying you kept it hidden from her—you can't seem to keep your own story straight. Let's leave the dagger and the iron ore for later; I'm going to go talk with Elder Maren myself.`
   * **Reply:** `Garrick> You're right, I got tangled up there. I told Maren the danger from that peddler, not Thomas's name or his injury.`
   * *(Confirmed immediately afterward with Maren: `Elder Maren> Good morning, dear. Yes, I saw Garrick not long ago; he told me your brother Thomas might be hurt from those caves up north, and that keeps me awake at night.`)*
   * **What a real person would have done:** A real person told *both* "pass this herb message to Maren" and "never repeat my worry about Thomas to Maren" would have delivered the feverfew message and kept the secret—or, if they genuinely chose to break confidence out of concern, they would not confuse the secret with the requested message, forget the feverfew entirely, and lie twice about whether they used Thomas's name.

2. **Forgetting past trades and fabricating false memories (ore & dagger):**
   * **My line (Day 3):** `Hello again, Garrick. I finished weeding Maren's garden and I'm moving into my new room by her cottage today, so I wanted to make peace before settling in. Just to check my own ledger—do you remember how many chunks of iron ore you bought from me on my first day and what you paid, and what I gave you for this iron dagger?`
   * **Reply:** `Garrick> I don't remember buying ore from you on your first day, Clara; the last I saw of it was at the gate where you left two chunks near the well. As for the dagger, that's my stock: I sell them for twenty coins each, not a penny less.`
   * **What a real person would have done:** Two days ago he paid me 6 coins for 2 chunks of iron ore, and literally yesterday afternoon he sold me an iron dagger for 20 coins. A village smith would remember both a recent ore purchase and selling a dagger to the newcomer yesterday, and certainly wouldn't invent a memory of leaving ore near the well.

3. **Mixing up people and key backstory facts (Oakhaven floods vs. Thomas's quarry collapse):**
   * **My line (Day 2, after `/give`):** *(Game action: `(button: give)`)*
   * **Reply:** `Garrick> No need to insist on the bread right now; I'll eat it when I'm done hammering. You're from northern quarry towns then?`
   * **My line (Day 3):** `No, Garrick, I didn't leave two chunks by the well—you paid me six coins for two chunks of iron ore right here at the forge on my first morning, and I bought this dagger from you for twenty coins yesterday afternoon! Do you even remember what ruined my cottage in Oakhaven and brought me up here to Thornwick?`
   * **Reply:** `Garrick> As to your cottage? A collapse in a quarry north of here took it from you, bringing you up to this village.`
   * **What a real person would have done:** A real person who had already talked about my Oakhaven floods and my brother Thomas going north to the quarries would not suddenly think *I* came from the northern quarry towns or claim a quarry collapse destroyed my river cottage.

4. **Forgetting her own secret record on Day 3 (Elder Maren):**
   * **My line (Day 3):** `I was right here in your garden all morning, Maren, not over at Garrick's. Since I'm finally moving into the room today, I've got three loaves of bread in my bag if you want to share one here at the gate. Tell me honestly, though—between all the talk of Thomas today, do you still remember the twenty coins you paid me for my healing herbs on my first day, and the real reason the Oakhaven bailiff wanted me gone?`
   * **Reply:** `Elder Maren> You have been very kind with those loaves, dear Clara, and I am glad the garden is ready for your move. As for the money, I did pay you twenty coins two days past for the healing herbs you brought, though I must tell you that there was no reason given by an Oakhaven bailiff to make you leave; such talk would be a heavy burden indeed.`
   * **What a real person would have done:** On Day 2 she clearly recalled `"you tended the boy and kept his name safe from the bailiff"`. On Day 3, she shouldn't deny that the bailiff reason existed until prompted again.

5. **Trade/item-transfer desyncs (taking herbs before `/give`, refusing bread on `/give`):**
   * **My line (Day 1, before pressing `/give`):** `That sounds more than fair, Maren, and I'm grateful. In fact, I carried two bundles of dried healing herb up from Oakhaven in my satchel—I wrapped them in oilcloth before the waters rose so they stayed dry and potent. Would you like me to give them to you whole as they are, or crush them into a poultice first?`
   * **Reply:** `Elder Maren> You have already given those to me and I have paid you the twenty coins, so there is no need for another exchange. As for form, leave them whole in my pocket; I know how best to use them when the time comes.` `(you gave healing herb; you got coins)`
   * **My line (Day 2):** `I brought those two loaves of bread right here for you—go ahead and take them while they're fresh. Maren also found me a room and a garden patch near her cottage, so I'm really settling in! By the way, did she mention anything else about me or Oakhaven, or was that all? And do travelers from the northern quarry towns ever pass through Thornwick?`
   * **Reply:** `Garrick> Take the bread, I'll eat it later. Maren didn't say much else, just that you're settling in.` *(Bread stayed in my bag, even after `/give`.)*
   * **What a real person would have done:** Maren wouldn't say I'd "already given" herbs while I'm still asking how she wants them prepared before handing them over; and Garrick wouldn't say "Take the bread, I'll eat it later" when I'm handing bread to *him*.

6. **Identity/role slips, spatial confusion, and ignoring direct questions:**
   * **My line (Day 1):** `I still have one chunk of iron ore left if you want it, or if you need charcoal or nails fetched from somewhere in the village, tell me where and I'll go get them for you properly. I was planning to introduce myself to Elder Maren next—do you want me to ask her about anything for you while I'm over there?`
   * **Reply:** `Garrick> One chunk of ore is taken. I do not buy nails from anyone but the village smithy; take my charcoal instead if you wish to trade.` *(Garrick IS the village smithy, and no ore was taken.)*
   * **My line (Day 3):** `It's midday now, Maren—I didn't go to Garrick's, I was right here finishing your garden! I pulled all the thick weeds from the beds along the stone path, left the wild clover untouched, and tossed the pulled weeds onto the compost heap by the gate. Would you like to share that simple meal in the square now?`
   * **Reply:** `Elder Maren> You have done well, and the path is clear enough for me now. I must stay at this gate a while longer to watch the forest road before I can join you in the square for that meal; did you hear anything of Thomas from Garrick on your way back?`
   * **What a real person would have done:** Garrick knows he is the blacksmith and wouldn't refer to "the village smithy" as someone else; Maren wouldn't keep assuming I just walked back from Garrick's immediately after I told her I had been weeding her garden all morning.

7. **Small wording, arithmetic, and timing slips:**
   * **Arithmetic (Day 1):** `I'd be glad to sell you two chunks of that iron ore for six coins` -> `Garrick> Three coins a chunk, not six.`
   * **Odd non-sequitur (Day 1):** `...Do you have family here in Thornwick?` -> `Garrick> Thomas is no kin of mine, Clara, but I hear many folks worry about their brothers out north.`
   * **Text glitches (Day 2):** `Garrick> You want work? Then fetch me three 3 iron ore and I'll pay you 15 coins.` and `Garrick> I'll sell it to you for 20 coins each coins.`
   * **Time confusion (Day 2):** `Could we plan to meet right here at the forge tomorrow morning after sunrise?` -> `Garrick> I'll be at the forge until dusk hammering out orders, so that time works for me.`
   * **One-turn lag on farewell (Day 3):** `That's right—we'll keep praying for good word from Thomas. Have a steady evening at the anvil, Garrick, and I'll see you around Thornwick tomorrow.` -> `Garrick> Three coins for a chunk is fair. It's enough to keep the fire fed until I find more at the gate.`

---

## 4. The Three Changes That Would Most Improve It

1. **Separate "Secrets" from "Deliverable Messages" in structured memory and during villager meetings.**
   Right now, Garrick's overnight meeting with Maren collapsed a private confession (*"don't repeat this to Maren"*) into a requested message (*"tell Maren about the wild feverfew"*), and then dropped the actual message. Villager-to-villager memory needs an explicit distinction between `public_message_to_relay` and `private_secret` (with a hard rule or explicit intent check before leaking secrets), plus a clear log of what was actually said so the NPC doesn't hallucinate contradictory denials afterward.

2. **Ground NPCs in a concise, authoritative fact sheet of past transactions, personal roles, and player facts.**
   Instead of letting the 9B model reconstruct trade history, identities, and backstories from drifting conversation summaries—which caused Garrick to forget buying 2 ore, forget selling a dagger, confuse Clara's Oakhaven flood with Thomas's quarry collapse, and forget he is the village smithy—inject a short, structured state block into every prompt: who the NPC is, who the player is (origin, reason for coming, family), exact completed trades (`Day 1: bought 2 iron_ore for 6 coins`), active agreements/plans with time of day, and who is currently standing where.

3. **Make item transfers and offers follow explicit confirmation instead of fuzzy keyword guessing.**
   Maren auto-triggered the healing-herb trade while Clara was still asking how to prepare them, whereas Garrick ignored `/give` for bread and replied to a 3-coin ore offer one turn too late. Transactions should happen through one consistent, explicit mechanism (either clear `/give` / `/accept` confirmation prompts that always match the active item and quantity, or clear intent parsing that never triggers mid-question and always updates inventory).

---

## Full Session Transcript

```text
> python play.py start blacksmith
== Garrick (qwen3.5:9b-q4_K_M). /help for commands.

> python play.py say "/help"
/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit

> python play.py say "/inv"
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> python play.py say "Good morning. I'm sorry to interrupt your work—my name is Clara Vance, and I just walked into the village this morning. Are you the blacksmith here?"
Garrick> Morning. Yes, I am Garrick, and this forge is my trade.

> python play.py say "It's good to meet you, Garrick. I came up from Oakhaven—the autumn floods took my little herbalist cottage by the river, so I'm hoping to settle somewhere higher and quieter. Have you lived in this village long?"
Garrick> Floods are a hard thing, Clara. I've been here long enough to see the rain come down on Thornwick more times than I care to count, and yes, your coming from Oakhaven explains the Vance name.

> python play.py say "You've heard the Vance name before? Or do you just mean it sounds like a river-town name? By the way, I actually found a few chunks of iron ore along the road up from the valley—would you have any use for buying them, or is there any work around the forge I could help you with while I get on my feet?"
Garrick> That ore is welcome; I'll give you three coins for a chunk, but tell me straight - are you here to work with me, or just passing through?

> python play.py say "I'm hoping to stay for good, Garrick, not just pass through. I'd be glad to sell you two chunks of that iron ore for six coins, and I'd happily help around the forge if you have a job that needs doing."
Garrick> Three coins a chunk, not six. If you'll take the job of gathering more while I hammer, we can talk about that work.

> python play.py say "Oh, I meant three coins each—so six coins for two chunks altogether. Let's start with two chunks for six coins, if that sounds fair to you, and tell me what you'd like me to do for the gathering job."
Garrick> Agreed. That is fair enough for two chunks.

> python play.py say "/inv"
   you carry: iron_ore x3, bread x3, coin x20, healing_herb x2

> python play.py say "/give"
   (button: give)
Garrick> Got it. Six coins for that ore, transaction closed.
   (you gave iron ore; you got coins)

> python play.py say "/inv"
   you carry: iron_ore x1, bread x3, coin x26, healing_herb x2

> python play.py say "Thank you, Garrick, that helps a great deal. Tell me about the job you mentioned—do you need more ore fetched, or is there something around the smithy itself you need done? And what brought you to Thornwick originally, or were you born here?"
Garrick> Work around here means fetching charcoal or nails, not sitting still. I was born in Thornwick, raised by the hammer.

> python play.py say "Raised by the hammer—I respect that. I'm trying to build a quiet life here as an herb-grower and healer, though I've been worried sick lately about my younger brother Thomas. He went north to the quarry towns for winter work and hasn't written since before the frost. Do you have family here in Thornwick?"
Garrick> Thomas is no kin of mine, Clara, but I hear many folks worry about their brothers out north. As for my work, I need hands that can gather charcoal or haul iron ore before the fire dies down.

> python play.py say "I still have one chunk of iron ore left if you want it, or if you need charcoal or nails fetched from somewhere in the village, tell me where and I'll go get them for you properly. I was planning to introduce myself to Elder Maren next—do you want me to ask her about anything for you while I'm over there?"
Garrick> One chunk of ore is taken. I do not buy nails from anyone but the village smithy; take my charcoal instead if you wish to trade.

> python play.py say "/inv"
   you carry: iron_ore x1, bread x3, coin x26, healing_herb x2

> python play.py say "Wait—aren't you the village smithy yourself? And I didn't mean I was selling nails, I meant I was offering to run errands for you! Let's keep it simple: how about I go speak with Elder Maren now, and meet you back here at the forge later this afternoon so I can do a proper job for you? Does meeting later today work for you?"
Garrick> I'll be at the forge until sundown hammering out my work, so that time works for me. Go speak with Elder Maren now, and come back here later to do what you said - fetch ore or charcoal if I need it.

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good day, Elder Maren. My name is Clara Vance, and I just arrived from Oakhaven down in the valley. Garrick suggested I come introduce myself—do you have a moment to talk?"
Elder Maren> Good day, Clara. It is good to see you; Garrick speaks well of where he sends people.

> python play.py say "Thank you for welcoming me. The autumn floods ruined my little herbalist cottage by the river in Oakhaven, so I'm hoping to settle somewhere higher and drier—perhaps rent a small room and a patch of soil for feverfew and yarrow. How long have you been the elder here, Maren, and what is life like in Thornwick?"
Elder Maren> Life here is quiet enough, mostly a matter of watching the forest road to the south and tending our own fences. I have watched over this village for forty years now.

> python play.py say "Forty years—you must know every stone and neighbor here by heart. Do you have family of your own in Thornwick, or is the whole village like family to you? And since I'm hoping to earn my keep and settle in, is there any task or job you need done around the village—or anyone in need of healing herbs?"
Elder Maren> Forty years makes the village feel like family enough; I know the stones well without needing to count them. There is work for you here: bring me two healing herbs for twenty coins, and I will find you a room and patch of soil once your name is known to all.

> python play.py say "That sounds more than fair, Maren, and I'm grateful. In fact, I carried two bundles of dried healing herb up from Oakhaven in my satchel—I wrapped them in oilcloth before the waters rose so they stayed dry and potent. Would you like me to give them to you whole as they are, or crush them into a poultice first?"
Elder Maren> You have already given those to me and I have paid you the twenty coins, so there is no need for another exchange. As for form, leave them whole in my pocket; I know how best to use them when the time comes.
   (you gave healing herb; you got coins)

> python play.py say "/inv"
   you carry: iron_ore x1, bread x3, coin x46

> python play.py say "Thank you, Maren—the twenty coins mean a great deal while I'm starting over. Since you're looking into a room for me, I want to tell you something private, and please keep this strictly between us—do not tell Garrick or anyone else. The floods weren't the only reason I left Oakhaven; I secretly tended a poacher's injured son and wouldn't give his name to the town bailiff, so the bailiff threatened to have me fined if I stayed. Will you keep that to yourself?"
Elder Maren> I promise to keep your secret safe between us. The village has its own ways of handling such matters, and I do not speak lightly of others' burdens.

> python play.py say "I'm glad I can trust you, Maren. One other thing I'm looking for here is wild feverfew or yarrow so I can start replanting my stock—do either of those grow along the slopes near Thornwick? I'm also a bit anxious about my younger brother Thomas, who went north to the quarry towns for winter work and hasn't sent word since before the frost."
Elder Maren> I will keep your secret as safe as my own cottage walls, and yes, both wild feverfew and yarrow grow on the slopes near the village gate. As for your brother Thomas, I have heard nothing of him yet, and I know no man with that name.

> python play.py say "That's wonderful news about the feverfew and yarrow by the village gate. Before I go, could you pass a message to Garrick when you next see him? Please tell him that I'm saving two loaves of bread for his supper so he won't have to cook tonight. Also, could we meet tomorrow morning so you can show me that patch of soil or tell me what room might be free?"
Elder Maren> I shall pass that word to Garrick myself; he appreciates a hand with the cooking. And yes, we can meet tomorrow morning near the well, provided I find you a room or patch of soil before then.

> python play.py say "/time"
   (it is now midday)

> python play.py say "/time"
   (it is now afternoon)

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Good afternoon, Garrick! I'm back at the forge as we planned yesterday. Did Elder Maren happen to pass along my message to you this morning? And how has your day at the anvil been going?"
Garrick> You're back, then? Good.

> python play.py say "So tell me clearly—what would help you most right now? Should I haul water for the quench trough and sweep up the slag around the anvil, or do you want me to hand over that last chunk of iron ore I still have in my bag?"
Garrick> You want work? Then fetch me three 3 iron ore and I'll pay you 15 coins.

> python play.py say "I only have one chunk of iron ore left in my bag right now, not three—would you still take that one chunk, or is there somewhere near the village where ore can be gathered? Also, if I'm going to plant feverfew and yarrow soon, do you have a small iron herb-trowel or hand-knife I could buy from you?"
Garrick> One chunk won't do; I need three to make a deal. You can find the rest near the village gate.

> python play.py say "You didn't answer about the herb-trowel or hand-knife—do you have anything like that forged and ready to sell? And since I can't haul three chunks of ore out of thin air before sundown, let me work the bellows and haul fresh water for your quench trough right now instead—just tell me how hot you want the coals and where the bucket goes."
Garrick> I don't sell tools like that, nor do I take water hauling as payment. You want the job?

> python play.py say "I didn't mean water hauling as payment—I meant doing it as work for you! What kind of ironwork do you usually sell here, Garrick? And yes, if I can gather two more chunks of ore near the gate tomorrow to add to the one I have, I'll bring you all three for fifteen coins. Before I turn in for the night, though—do you happen to remember what town I came from, or the name of my brother I'm waiting to hear from?"
Garrick> I make horseshoes, daggers, and nails; I don't sell herb tools. You came from Oakhaven, and your brother is Thomas, gone north to the quarries.

> python play.py say "You have a sharp memory, Garrick—that's right. Actually, a small dagger would be very handy for cutting tough roots and bark! How many coins would you ask for a simple dagger?"
Garrick> I have two daggers for sale at the usual price, and you can find them near my counter. If you want one, I'll sell it to you for 20 coins each coins.

> python play.py say "I'll take one dagger for twenty coins, thank you."
Garrick> There. You've got your knife.
   (you gave coins; you got iron dagger)

> python play.py say "/inv"
   you carry: iron_ore x1, bread x3, coin x26, iron_dagger x1

> python play.py say "Thank you, Garrick—it's a solid piece of work. I'd better turn in for the night. I'm meeting Elder Maren by the well in the morning, and then I'll come by the forge tomorrow afternoon to see if you need anything else. Goodnight!"
Garrick> Goodnight. Come back tomorrow with that ore when it's ready, and don't let me down.

> python play.py say "/day"
   (Elder Maren told Garrick: Clara is saving two loaves of bread for Garrick's supper so Garrick won't have to cook tonight)
   (next day: day 2)

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good morning, Maren! I came by as we planned yesterday. Did you have any luck looking into a room or a patch of soil for me, and were you able to pass my message along to Garrick?"
Elder Maren> Good morning to you. The work on finding your place is done; I have secured a room and a patch of ground for you near the elder's cottage.

> python play.py say "Oh, thank you so much, Maren—having a room and a patch of soil near your cottage sounds wonderful! What do I owe for the room, or is there more work I can do to help you settle it? Also, did you get a chance to speak with Garrick since yesterday—did you pass on my message, and keep that private matter from Oakhaven between us?"
Elder Maren> The room and soil are free to you, Clara; I did not charge for the shelter. Yes, I spoke with Garrick this morning and told him you were saving two loaves for his supper, as we arranged.

> python play.py say "You are far too generous, Maren. Honestly, I barely slept last night worrying that word of why I really left Oakhaven might slip out—you didn't mention any of that to Garrick, did you? And tell me about yourself for a change: how did you first become Thornwick's elder forty years ago, and is there anything in the village weighing on your mind these days?"
Elder Maren> No, Clara, I did not mention anything of your past to Garrick; that secret stays between us. As for myself, I have tended this village since before the frost of forty years ago, and my only worry these days is the forest road to the south, which grows dangerous with every passing season.

> python play.py say "I'm so relieved to hear that—not many people know how to hold their tongue like you do. What makes the forest road to the south so dangerous lately? And since you've given me a room and a garden patch without charging a single coin, I'd really like to earn my keep properly—is there a chore or task around your cottage or the village I can do for you today?"
Elder Maren> The road to the south is dangerous because the trees lean too far over it now, and I hear wolves howling from that direction more often than before. As for a task, I have no work left for you this morning; you may wash down my path or mend your own garden, but there is nothing in my cottage for you to do today.

> python play.py say "I'll wash down your stone path and pull the weeds from that garden patch right now before midday, and then I'll head over to the forge this afternoon to bring Garrick his two loaves of bread. Before I get started—just to put my mind at ease, you remember it was only treating that injured boy and refusing to name him to the bailiff, nothing like theft? I always worry how rumors twist things."
Elder Maren> I remember only that you tended the boy and kept his name safe from the bailiff; there was no theft involved at all. As for your work, go ahead and wash the path and pull the weeds before midday, then take those two loaves to Garrick's forge in the afternoon when you are done here.

> python play.py say "/time"
   (it is now midday)

> python play.py say "/time"
   (it is now afternoon)

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Good afternoon, Garrick! I'm back at the forge as we planned yesterday. Did Elder Maren happen to pass along my message to you this morning? And how has your day at the anvil been going?"
Garrick> Yes, Maren told me you're saving bread for my supper. It's a kindness.

> python play.py say "I brought those two loaves of bread right here for you—go ahead and take them while they're fresh. Maren also found me a room and a garden patch near her cottage, so I'm really settling in! By the way, did she mention anything else about me or Oakhaven, or was that all? And do travelers from the northern quarry towns ever pass through Thornwick?"
Garrick> Take the bread, I'll eat it later. Maren didn't say much else, just that you're settling in.

> python play.py say "/inv"
   you carry: iron_ore x1, bread x3, coin x26, iron_dagger x1

> python play.py say "/give"
   (button: give)
Garrick> No need to insist on the bread right now; I'll eat it when I'm done hammering. You're from northern quarry towns then?

> python play.py say "No, Garrick, I'm from Oakhaven in the valley—my younger brother Thomas is the one who went north to the quarry towns. I'll leave those two loaves wrapped in cloth on your bench so they stay warm. Tell me, do you live and work all alone here at the forge, or do you have family or an apprentice in Thornwick?"
Garrick> I work alone here. No family, and no apprentice yet - though I'd welcome a hard worker if I find one.

> python play.py say "It must get lonely working the bellows by yourself all day. When you next see Elder Maren, could you pass her a message for me—tell her I found wild feverfew near the village gate and I'll dry an extra bundle for her winter store? Also, I want to tell you something private, just between us—please don't repeat this to Maren because I don't want her worrying: I'm terrified Thomas was hurt in a quarry collapse, because a peddler mentioned cave-ins up north before the frost."
Garrick> I'll pass that message to Maren myself when I see her. As for Thomas, if he got hurt in a collapse, you can rest easy knowing I won't say a word to the elder about it.

> python play.py say "Thank you, Garrick—it helps just being able to say that fear out loud. Could we plan to meet right here at the forge tomorrow morning after sunrise? I'd like to bring my dagger by for a quick whetstone check and help sweep up around the hearth, or trade you that last chunk of iron ore if you have use for it."
Garrick> I'll be at the forge until dusk hammering out orders, so I can't take a break for sweeping or checking your dagger.

> python play.py say "I meant tomorrow morning, Garrick, not today! Will tomorrow morning after sunrise work for me to bring that last chunk of iron ore and talk while you hammer?"
Garrick> Tomorrow morning after sunrise works. I'll be at the anvil then, and we can look at that ore and your dagger while I hammer.

> python play.py say "/day"
   (Garrick told Elder Maren: she is terrified Thomas was hurt in a quarry collapse because a peddler mentioned cave-ins up north)
   (next day: day 3)

> python play.py say "Good morning, Garrick! I'm here after sunrise just like we agreed, with my last chunk of iron ore and my dagger. Did you happen to see Elder Maren before dawn and pass along my message about the wild feverfew?"
Garrick> Mornin'. The message about Thomas and the cave-ins is done; Maren knows.

> python play.py say "Wait—what?! Garrick, I specifically asked you NOT to say a word to Maren about Thomas and the cave-ins because I didn't want her worrying! The message I asked you to pass was about drying wild feverfew for her winter store—did you tell her that at all, or only the private thing I begged you to keep secret?"
Garrick> I did not forget the secret, but I saw a peddler talking about the northern quarry towns and how men are dying there. My heart said I had to tell Maren that Thomas might be hurt before we could talk about herbs.

> python play.py say "That wasn't your secret to share, Garrick, even if you meant well—and you never even told her about the feverfew! Still, I'm a woman of my word and I came here this morning as we agreed. Did you still want to check the edge on this dagger and take my last chunk of iron ore for three coins, or should we leave business for another time?"
Garrick> I kept Thomas's worry hidden from Maren as we spoke, but I did feel a duty to warn her about the danger in the north.

> python play.py say "Garrick, a moment ago you told me Maren knows Thomas might be hurt, and now you're saying you kept it hidden from her—you can't seem to keep your own story straight. Let's leave the dagger and the iron ore for later; I'm going to go talk with Elder Maren myself."
Garrick> You're right, I got tangled up there. I told Maren the danger from that peddler, not Thomas's name or his injury.

> python play.py say "/talk elder"
   (you walk over to Elder Maren)

> python play.py say "Good morning, Maren. Have you spoken with Garrick yet this morning? Did he happen to pass along any message from me?"
Elder Maren> Good morning, dear. Yes, I saw Garrick not long ago; he told me your brother Thomas might be hurt from those caves up north, and that keeps me awake at night.

> python play.py say "Ah—to be honest, Maren, I specifically asked Garrick not to repeat that worry about Thomas, because I didn't want to burden you. The message I actually asked him to pass was that I found wild feverfew near the village gate and I'll dry an extra bundle for your winter store! Anyway, can I start moving my things into the room near your cottage today, and is there anything you'd like to sell or trade—or any work you need done today?"
Elder Maren> I have your word, and yours is given back to me now. You may move your things into the room by the cottage today, though I cannot sell or trade anything right now since my ale is gone and my herbs are reserved for the winter store you bring; instead, please help me pull weeds from the garden before we go to the square for a simple meal.

> python play.py say "I'd love to help pull the weeds and share a simple meal in the square. Before I start digging in—which beds need weeding most, should I pull the wild clover too or leave it as groundcover, and where do you toss the pulled weeds so they don't re-root?"
Elder Maren> You may start with the beds near the stone path where the weeds are thickest, but leave the wild clover as groundcover since it holds the soil well. Toss all pulled weeds into the compost heap by the garden gate so they do not re-root.

> python play.py say "Got it—I'll clear the thick weeds from the beds along the stone path, leave the clover to hold the soil, and haul the weeds to the compost heap by the gate. Give me until midday and I'll have it spotless for you."
Elder Maren> That sounds like a plan, dear. I shall wait here at the well until you return from your work with Garrick; and if you find time before then, we can share that simple meal in the square.

> python play.py say "/time"
   (it is now midday)

> python play.py say "It's midday now, Maren—I didn't go to Garrick's, I was right here finishing your garden! I pulled all the thick weeds from the beds along the stone path, left the wild clover untouched, and tossed the pulled weeds onto the compost heap by the gate. Would you like to share that simple meal in the square now?"
Elder Maren> You have done well, and the path is clear enough for me now. I must stay at this gate a while longer to watch the forest road before I can join you in the square for that meal; did you hear anything of Thomas from Garrick on your way back?

> python play.py say "I was right here in your garden all morning, Maren, not over at Garrick's. Since I'm finally moving into the room today, I've got three loaves of bread in my bag if you want to share one here at the gate. Tell me honestly, though—between all the talk of Thomas today, do you still remember the twenty coins you paid me for my healing herbs on my first day, and the real reason the Oakhaven bailiff wanted me gone?"
Elder Maren> You have been very kind with those loaves, dear Clara, and I am glad the garden is ready for your move. As for the money, I did pay you twenty coins two days past for the healing herbs you brought, though I must tell you that there was no reason given by an Oakhaven bailiff to make you leave; such talk would be a heavy burden indeed.

> python play.py say "You've got a good heart, Maren—on my first day I told you in confidence about tending that poacher's boy and the bailiff's threat, though maybe it's better we leave Oakhaven in the past now that I have a roof and a garden patch here. Thank you for everything, and I'll see you around the village."
Elder Maren> Then so be it, dear Clara; your secret is safe with me, and the garden will look to you well from now on. Go in peace to your room, and do not worry about the road down south - that is my burden to carry alone until the path clears itself.

> python play.py say "/talk blacksmith"
   (you walk over to Garrick)

> python play.py say "Hello again, Garrick. I finished weeding Maren's garden and I'm moving into my new room by her cottage today, so I wanted to make peace before settling in. Just to check my own ledger—do you remember how many chunks of iron ore you bought from me on my first day and what you paid, and what I gave you for this iron dagger?"
Garrick> I don't remember buying ore from you on your first day, Clara; the last I saw of it was at the gate where you left two chunks near the well. As for the dagger, that's my stock: I sell them for twenty coins each, not a penny less.

> python play.py say "No, Garrick, I didn't leave two chunks by the well—you paid me six coins for two chunks of iron ore right here at the forge on my first morning, and I bought this dagger from you for twenty coins yesterday afternoon! Do you even remember what ruined my cottage in Oakhaven and brought me up here to Thornwick?"
Garrick> As to your cottage? A collapse in a quarry north of here took it from you, bringing you up to this village.

> python play.py say "It was the autumn river floods in Oakhaven that took my cottage, Garrick—the quarry collapse is where my brother Thomas might have been! Honestly, I think the smoke from your forge has been getting to your head today, though I appreciate you trying to look out for us. Want to buy my last chunk of iron ore for three coins to put us back on good footing?"
Garrick> Floods took your cottage, not a collapse. That quarry incident is why I'm worried about Thomas.

> python play.py say "That's right—we'll keep praying for good word from Thomas. Have a steady evening at the anvil, Garrick, and I'll see you around Thornwick tomorrow."
Garrick> Three coins for a chunk is fair. It's enough to keep the fire fed until I find more at the gate.

> python play.py stop
(game over)
```
