# The go-between loop (ROADMAP §9 step 4, first part)

Status: **design, 2026-11-21 (Claude).** Spec rows GB1-GB12 in `docs/NPC_BEHAVIOR_SPEC.md` ("Go-between"); tickets
T-018 to T-022 in `docs/TASKS.md`. The owner's direction is in `docs/OWNER_DIRECTION.md` (2026-11-18: the player is the village
go-between with a home). This document is an agent design. The points marked **(owner may revise)** are choices Claude made
under the zero-interruption rule. They are not owner decisions.

Not in this part: the innkeeper and farmer in the game (part 2, needed before the loop has more than one route), the home
(part 3), brokering and the closed economy (part 4, E30), memory summarising (E13), world drivers.

---

## 1. Intention

The player's work is talking. Villagers hand the player **commissions**: words and goods to carry to another villager.
Each commission comes from that villager's real state, never from a script. Delivering words is a conversation, so the
player can pass them on faithfully, soften them, embellish them, twist them or keep them back. The receiver reacts to
**what it heard**, and holds the **sender** responsible for it. The sender can find out what was said, through the
ordinary gossip rule, and judges the player by its own values. So the player shapes how the villagers feel about each
other, not only about the player. Fees and tips give the player an income.

What makes it more than fetch quests:
1. The content is the villagers' own: their shortages, feelings and absence. A message means something to both ends.
2. The player chooses the words, and the game knows exactly what the player changed (it holds the original and the
   version heard).
3. Consequences come through systems that already exist (appraisal by values, memory, gossip, beliefs, trust). Nothing is
   written for a particular message.

## 2. The loop in play

> Morning. The smith is short of something another villager sells, and he can't leave the forge in his working hours. When the
> player comes by, he asks them to take an order to that villager: three of it, at their price. The supplier hears the order
> and decides by its own trade rule. It hands the player the goods and the bill. The player gives the goods to the smith. The
> game moves the coins from smith to supplier, and the smith pays the player's fee. (Today's data has no such route: neither
> villager needs anything the other sells. Orders get their routes when the innkeeper and farmer join in part 2. Headless
> tests use fixture data.)
>
> Later, Maren hasn't seen Garrick for two days. She's fond of him and timid, so she asks the player to tell him she misses
> their talks. The player tells Garrick, "Maren says you never visit and she's tired of it." Garrick hears a complaint from
> Maren and is hurt, *by Maren*. His affection for her drops. He sends a sharp reply back. When the two meet, Garrick brings
> it up. Maren learns her words were twisted. She values honesty, so the player loses her trust, and her memory says why.

## 3. A commission (game state)

One record per commission. The game owns it, saves it (`Saved/Village/commissions.json`, through `VillageSave`) and shows it
in the HUD's errand list as the game's own text.

| Field | Meaning |
|---|---|
| `id`, `kind` | `order` (goods with a bill), `word` (a message), `reply` (an answer to a word or an order) |
| `from`, `to` | Villagers. Never the player, and never the same villager. |
| `gist` | What the sender means, as structured slots: `{intent, about, cause, item, qty, price}`. The game renders it to a sentence from `data/commissions.json` templates. This is the original; the model never writes it. |
| `valence` | How good the gist is for the receiver to hear, in −1..1. It comes from its `intent`. |
| `sensitivity` | 0 public (orders, greetings), 1 personal (feelings), 2 private (the gist's `about` is one the sender guards) |
| `fee` | Coins from the sender on completion, priced in §6. Never more than the sender has. |
| `goods`, `bill` | Order only: what the supplier hands over, and what the receiver pays the supplier when the goods arrive |
| `state` | `offered → accepted → delivered → paid`; or `declined`, `expired`, `abandoned`, `refused` (supplier said no) |
| `delivery` | Filled in on delivery: `{relay, heard, at}`. `relay` is one of `faithful`, `softened`, `embellished`, `twisted`, `none`. `heard` is the sentence the receiver was actually told. |
| `expires` | Game time. A word goes stale (`data/commissions.json` per intent). An order expires when its shortage ends another way. |

At most `max_open` (3) accepted commissions at once, so it doesn't turn into a list of chores. A villager offers at most one at a
time.

## 4. Where commissions come from (sources, all from real state)

The general rule: **a commission is something the villager would do itself, handed to the player because its own life won't
get it done soon, or because its personality would rather not do it in person.** Each source is a data entry with a score.
A villager offers its best-scoring source above zero, read from its own traits and state. No villager, message or time of
day is named in data.

**4.1 `order`, from J1 needs.** The sender is short of an item (data/tasks.json `needs`) that another villager sells with
stock. The sender can't fetch it during its working hours (it is in a `work` activity, and its life rules give the walk no
slot before the shortage hurts). Score: `short / keep` × the sender's diligence, minus its affection penalty if it dislikes
the supplier. The supplier's answer uses its own trade rule: stock, what it keeps for itself (its own `needs`), and its
affection for the sender. If it says no, that becomes a `reply` saying so (`refused`).
**(owner may revise)** J1 is unchanged. "Bring me the shortfall" is still the job the villager offers when the player asks
for *work*. An order is the errand it offers when a supplier exists. If both could apply, the villager's own score picks
one. Orders move coins between villagers, the first piece of E30.

**4.2 `word`, from feelings and absence.**
- *Feeling:* the sender holds an emotion whose source is another villager (`emo_source`, as moods already record: grateful
  to, angry at, hurt by), with its cause. Send or go: villagers with courage and temper go themselves (the life rules'
  visit or confront), and timid or busy ones send word. The score is `w_feel × strength + w_timid × (1 − bravery) for
  negative feelings + w_busy × diligence while at work − the life's own pull to visit`. Today few villager-to-villager
  feelings exist (encounters move affection, small events have no source). D4 will add them, and this source starts
  working without changes.
- *Absence:* affection for the receiver above `min_affection`, no meeting in `out_of_touch_hours`, and loneliness. The
  gist is "misses you" or "wants you to know {its mood cause}" (its own state, never a fact about the player).
- Never: facts about the player (gossip carries those), and anything the sender doesn't hold as state.

**4.3 `reply`.** When a word or an order is delivered, the receiver decides whether to answer: sociability, affection for
the sender, how strongly the heard message moved it (§5), plus `reply_wanted` when the intent asks for an answer (a weight,
not a gate). The reply's gist comes
from the receiver's resulting feeling toward the sender. For an order, it is "sends the goods" or "can't spare any".
Replies are commissions like any other, so they can be twisted too.

**How it is offered.** Through what already exists: the villager's work section (the `give_work` capability, the
"YOUR WORK FOR THE PLAYER" block, accept and decline buttons as for jobs), and speaking first (the life's approach with
an errand as its topic, using the RS1 arrival line). The offer text is the game's rendered gist, the fee and the receiver.
T17's rule applies: an offered commission must be stated.

**Trust gates (progression).** A commission of sensitivity *s* is offered only if the sender's trust in the player is at
least `trust_for[s]` and it holds no `dishonest` or `untrustworthy` belief about the player above `belief_block`. Private
commissions pay more and hurt more when betrayed. So trust opens better work, and a reputation for twisting words closes it.

## 5. Delivering (the core)

**Words.** When the player talks to a villager while holding an accepted word or reply for it, the game reads the player's
line for the relay. The model gets the original gist and the line, and returns:
- `relay`: `faithful` (same meaning), `softened` (same point, gentler or less), `embellished` (same point, stronger, or with
  details added), `twisted` (a different or opposite meaning), `none` (not passed on in this line);
- `heard`: one third-person sentence saying what the receiver was told ("Maren says Garrick never visits and she is tired of
  it").

The game then:
1. Records `delivery` on the commission. `none` leaves it open.
2. Makes the receiver feel what it **heard**, attributed to the **sender**: the heard sentence goes through the ordinary
   judge reading (act, about, judgement) and `FVillageLife::LineEvent`, with `source = sender`. Its feelings and affection
   move toward the sender, by the receiver's own values (spec F2). This is the first way the player's words move one
   villager's feelings toward another.
3. Spills a share of the reaction onto the messenger: `messenger_share` × (1.3 − stability) of the event's affection
   change goes to the player. An unsteady villager holds bad news against whoever brought it, and good news warms it to
   them too.
4. Writes the receiver's memory from its own point of view, keeping the source (G7): "{sender} sent word through the
   player: {heard}". The receiver's reply prompt gets it as a JUST NOW note, so the receiver answers the message, not the
   player. The G7 guard catches "you told me" where the sender said it.
5. The receiver may tip: `tip_base × trust × max(0, valence of what it heard)`, in coins it has.

Whatever the player says on top of the message (their own insult or compliment) is still judged as the player's own line,
with the usual trust rules. Only the relayed part is attributed to the sender.

A **Pass on** button appears in the box while the player holds a word for this listener. It relays the rendered gist word
for word (`faithful`). That is the path with the model off, and for players who would rather not type. Typing is how the
player bends the message.

**Which call reads the relay (decided by measurement, GB4).** Either (a) one extra small call on relay turns only, or
(b) the judge prompt gains the two fields on relay turns. (b) costs no extra latency. Take (b) only if the F1 judge fields
stay within noise on `eval_appraisal`, and the relay target is met. RS3 rejected moving the memory sentence after it
changed 4/8 readings, so measure before choosing. Either way the P1 latency bound still has to hold.

**Goods.** The supplier's goods go into the player's inventory, marked as carried for the commission. Handing them over
uses the existing verified Give: the right items to the right receiver complete it. A carried item given to anyone else, or
sold, counts as goods gone astray (§7). The bill moves coins from the receiver to the supplier at handover (the receiver
pays what it agreed, never more than it has; short coins become a debt the order records, honoured in part 4).

## 6. Payment

- **Fee:** `fee_base + fee_per_100m × the walking distance between the sender's and receiver's usual places`, times
  `sensitivity_mult[s]`, and times `0.5 + affection for the player`, clamped by the sender's coins. Fixed when offered
  and stated in the offer.
- **When:** the fee is paid when the player next talks to the sender after delivery (it greets them with it, as the
  arrival line does). **(owner may revise)** In this part the game knows the delivery happened, so the player cannot
  falsely claim a delivery. Lying about delivery, with the sender's belief decided by trust and caught later, is a part-2
  extension that fits the same records.
- **Coins only move between purses.** The fee comes from the sender, the tip from the receiver, the bill from receiver to
  supplier. Nothing is minted. Part 4 adds the income that refills purses.

## 7. Finding out (the consequence)

A delivered word becomes a fact both ends care about. When the sender and receiver meet (a live talk or skipped time, G8),
the receiver may bring it up by the ordinary share rule (G6). It is about the sender, so `relevant` is high. Its own
temper, mood and secrecy still decide. If it does, the sender compares what was heard with what it sent, and the game
makes it an event the sender appraises by its own values:
- `faithful`: a small positive event (the player carried its words true), weighted by the sender's honesty value.
- `softened` or `embellished`: by direction and by the sender's values. Softening a hard message may please a
  mild villager, and a hot-tempered one may resent it.
- `twisted`: a deed against the sender, about honesty and reputation. Desirability is −distortion × (honesty value +
  how much the receiver's feeling toward it changed). Memory: "The player told {to} '{heard}' when {from} had said '{gist}'".
  That is evidence for overnight beliefs (TH: dishonest).
- `none` past expiry, or goods gone astray: the sender learns it was never delivered. That is a broken promise, weighed by
  sensitivity.

The receiver can also learn the original if the sender mentions what it sent. Then the same comparison is made from the
receiver's side, and it may forgive the sender. No rule here names an outcome. Each villager's values and mood decide.

## 8. Where the code goes (one implementation)

- **`FVillageCommissions`** (plain C++, like `FVillageLife`): sources, scores, gates, fees, the state machine and the
  finding-out comparison. It reads life state through `FVillageLife`'s accessors. It is exposed through the native life
  runner's JSON-lines interface (step 3, T-014), so headless tests drive the C++ directly. **No Python mirror.** It starts
  after T-015 lands.
- **`UVillageCommissionSubsystem`**: runs it in the game. Its save file, the HUD errand list, offers through the work section
  and arrival lines, the Pass on button, goods marking. It registers handler `commissions` with `VillageCapabilities`
  (capability `carry`: "carry words or goods to another villager", target `person`, promise verbs carry, take, bring,
  deliver). The villager's acceptance of the player's offer to carry ("I can take a message to Garrick") goes through the
  same handler.
- **Life rules:** two small additions. `LineEvent` takes a `source` other than the player (for heard messages), and a
  `messenger_share`. These go into the C++ only after T-017. Before then, into both mirrors.
- **Prompts:** the relay reading (`prompts/relay.json`, or two fields in `prompts/appraisal.json` per GB4), the JUST NOW
  notes (`data/capabilities.json` notes), the offer line (`prompts/goods.json` style).
- **Data:** `data/commissions.json`. Sources and their weights, intents (template, valence, reply_wanted, stale hours),
  sensitivity gates, fees, `max_open`, `messenger_share`, tips.

### 8.1 The runner interface (T-020 defines it, T-021 implements it)

**The record.** One commission is a JSON object with these fields:
- `id`, `kind` (`word`, `reply`; `order` in part 2), `from`, `to`;
- `gist` `{intent, about, cause}`, and `text`, the rendered gist;
- `valence`, `sensitivity`, `fee`, `state`, `expires`, `reply_to` (the id it answers, or "");
- `delivery`: null until delivered, then `{relay, heard, gist_text, at}`.

**Requests.** Every request is `{"op": "commission", "id": <life session>, "cmd": ..., ...}`. The commission state belongs
to that life session. The client is `tools/commissions_client.py` (`Commissions(sim)`).

| cmd | Arguments | Result |
|---|---|---|
| `world` | any of `trust` {villager: n}, `coins` {villager or "player": n}, `beliefs` {villager: {word: strength}}, `last_met` {"a\|b": minute} | `null`. Merges in the state other game systems own (memory trust, inventory, thoughts). The core also updates `last_met` itself from the life's talk events. |
| `consider` | `villager` | `{offer: <record or null>, scores: [{source, to, score, why}]}`. Scores only; nothing is created. |
| `offer` | `villager` | The best record above zero, now `offered`, or null |
| `accept`, `decline` | `cid` | The record. `accept` beyond `max_open` raises an error and changes nothing. |
| `deliver` | `cid`, `relay`, `heard`, `sentiment`, `act`, `about`, `judgement` (the judge's reading of the heard sentence) | `{record, sender_affection_delta, player_affection_delta, player_trust_delta, tip, reply}`. `relay` `none` returns the record unchanged and zero deltas. |
| `pass_on` | `cid` | As `deliver`, with `relay` `faithful` and `heard` = `text` (the reading is the gist's own) |
| `player_meets` | `villager` | `{paid, tip_total}`: fees due from it are paid now |
| `meet` | `a`, `b`, `force` (bool: tell regardless of the share rule; for tests of the appraisal only) | `[{cid, teller, learner, told, share, event_desirability, trust_delta, memory}]` |
| `tick` | | Expires records whose time has passed. Returns the expired ids. |
| `list` | | All records |

**Orders (part 2; T-026 defines them, T-028 and T-032 implement them; `docs/INN_AND_FARM.md` §3.3-§3.4a).**
- `world` also takes `stock` {owner: {item: n}} (merged per item), `trade` {villager: {sells, buys}} and `needs`
  {villager: [{item, keep}]}. Trade and needs replace that villager's entry from `data/tasks.json`, so tests make their own
  routes. Unknown keys stay ignored.
- An order record has `kind` `order`, `gist` `{intent: "order", item, qty}`, `carried` {item: n} once the supplier has handed
  goods to the player, and `owed` (coins still due to the supplier). Its states add `refused` and `astray`.
- `pass_on` / `deliver` on an order: the result also has `supply` `{sent, bill, refused}`. The goods move supplier → player,
  and `reply` is the supplier's answer (always one when refused).
- New `give` `{villager, items: {item: n}}`: the player hands items over. Result:
  `{cid, completed, bill_paid, owed, astray}`. The order's goods given to its sender complete it: the bill moves sender →
  supplier, at most what the sender has, and the rest is recorded as `owed`. Given to anyone else, they are `astray`. The fee is
  still paid by `player_meets`.
- New `ledger`: `{coins: {owner: n}, stock: {owner: {item: n}}}` for every villager and "player".
- Life: a new `call` `set_shortage(villager, item, severity, supplier)`, beside `set_topic`. A fetch that arrives makes the
  same supplier decision through the commissions core, moving coins and goods at once.

**Runner additions.** `set` accepts `traits`, `values`, `emo_source`, `emo_cause` and `emo_about` by `key`. `emo_about`
is new life state: the `about` of the line or event that last raised that emotion (`LineEvent` stores it). Sensitivity 2
comes from it, when the sender guards that topic. Tests vary personality
through these, never through a villager's name.

**`data/commissions.json`.** Keys read by the tests:
- gates: `max_open`, `trust_for` [s0, s1, s2], `belief_block`, `blocking_beliefs`;
- relay and payment: `messenger_share`, `fee_base`, `fee_per_100m`, `sensitivity_mult`, `tip_base`;
- absence: `out_of_touch_hours`, `min_affection`;
- `intents` {name: {template, valence, reply_wanted, stale_hours}}, and `sources`.

## 9. Risks

- **The 3B model's relay reading** is the crux. `softened` versus `embellished` versus `twisted` is a fine judgement. GB4 sets
  separate targets: `none` and `faithful` must be reliable (wrong ones break the loop); the three bends may be coarser,
  because a confusion between neighbours (softened ↔ faithful) costs little in play. If `twisted` cannot be read reliably,
  fall back to a sign test: the game compares the valence of `heard` (judged as an ordinary line) with the gist's valence.
- **Only two villagers today:** every commission goes elder ↔ smith, and no order has a route: the smith needs iron ore and
  charcoal, the elder needs healing herbs, and neither sells what the other needs (data/tasks.json). In the game, part 1 is
  words and replies. Orders are tested headless on fixture data and come alive with part 2. Test the loop with two
  villagers; judge it with four.
- **Latency:** see GB4. Relay turns must not break P1.
- **Feeling sources are sparse** until D4. Absence carries part 1 in the game.

## 10. Build order (revised 2026-11-21, after Antigravity's review)

Only build what can be played. The review pointed out that orders, bills and debt have no route with two villagers, and
that the relay reading is the riskiest bet. So:
1. **The relay reading goes first, and fails fast (T-018, T-019).** It is the gate for the whole loop. GB4 already
   accepts softened or embellished read as faithful. If the 3B model cannot meet GB4 within T-019's time box, drop to the
   coarse taxonomy `faithful` / `twisted` / `none`. `twisted` then comes from the sign test: the heard sentence, judged as an
   ordinary line, against the gist's valence. Don't keep tuning prompts.
2. **Part 1 builds words and replies only (T-021, T-022):** the absence and feeling sources, relay, attribution, messenger
   share, tips, fees, finding out. GB1-GB7 and GB9-GB12 apply. Their order parts are deferred.
3. **Orders, bills and debt (GB8, §4.1) are built with part 2,** when the innkeeper and farmer give them routes. Part 2 is
   designed in `docs/INN_AND_FARM.md` (2026-11-21: the route table, production, the supplier's decision, spec NV1-NV8,
   tickets T-024 to T-032).
4. North star: step 5's 30-minute session played by the owner. If a piece can't be felt in that session, it waits.
