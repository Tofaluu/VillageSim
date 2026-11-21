# The innkeeper and the farmer (ROADMAP §9 step 4, second part)

Status: **design, 2026-11-21 (Claude).** Spec rows NV1-NV8 in `docs/NPC_BEHAVIOR_SPEC.md` ("Four villagers"). Tickets T-024 to
T-032 in `docs/TASKS.md`. Part 1 (the go-between loop) is `docs/GO_BETWEEN.md`; this part gives its orders a route. Points marked
**(owner may revise)** are Claude's choices under the zero-interruption rule, not owner decisions.

Not in this part: coins flowing back to the innkeeper from meals, debts being honoured (all part 4, the closed economy, E30); the home (part 3); new places or buildings (the tavern, the farmer's
cottage and the fields already exist in the level and in `data/life.json`).

---

## 1. Intention

Two more villagers live in the village, so the go-between has somewhere to go: four people, six pairs, and real trade routes
between them. Each new villager is **data**, as the owner's rules require: its life, needs, goods, persona and name come from
data files, and no code names it. What the player feels in the 30-minute session (step 5):
- the tavern is open from late morning to near midnight with someone behind the counter; the fields are worked by day;
- the innkeeper runs short of grain and asks the player to take an order to the farmer; the farmer runs short of nails and
  sends to the smith; the elder may send to the farmer for herbs. Each order is a commission (part 1), so the player carries
  goods, a bill and, if they choose, a bent message;
- what the player does or neglects shows: an order not carried leaves a shortage, and a smith with no ore makes no nails,
  so the farmer's order is refused and the reply says so. Nothing here is scripted; it falls out of stock, needs and trade rules.

## 2. Who they are (data, `data/life.json` already holds their lives)

Their traits, values, guards, goals, homes, workplaces and hours are in `data/life.json` since stage L1 and have run headless
ever since (E48 notes the elder and the farmer become close in every seed). Part 2 adds a **name** to every villager entry
(`name`, the one the reply prompt, knowledge and guards use) and two personas. Names approved by the owner (2026-11-21:
Julia and Tobi). Ages and looks are Claude's.

| | Innkeeper | Farmer |
|---|---|---|
| Name | **Julia** | **Tobi** |
| Age, look (for the sprite) | about forty; stout woman, auburn hair in a bun, rolled sleeves, a long apron over a green dress | about fifty; lean, weathered man, straw hat, brown tunic, rope belt, patched trousers, boots |
| Persona core | Runs the Thornwick tavern and hears everything first. Warm, quick, a talker; proud of her kitchen and her good name; sharp with anyone who makes trouble in her hall. Sells ale and bread; always needs grain. | Works the fields west of the village, the land his parents worked. Patient, plain-spoken, slow to anger; thinks in seasons and weather. Sells grain and garden herbs; his fences need nails. |

Personas must not name people, places or kin the game does not hold (V9/V13 guards would flag them, and they would be made up).
The farmer's family value is about his care for family as a topic, not about relatives who exist.

**Bread and ale move to the inn (owner, 2026-11-21: "whatever suits best with the immersion").** When Julia joins the game
(T-029), the elder stops selling bread and ale. She sells and buys only healing herbs, as the village's keeper of remedies, and
her start inventory loses its bread. The move happens with Julia's arrival, so the village is never without bread. Tests that
used the elder's bread or ale as "something she sells" are re-pointed by Claude in T-026. The checks keep their meaning (a
villager quotes, sells and lists its own goods); only the item or the seller in the fixture changes. This is the owner's
authorised revision, not a loosened check.

**Sprite consistency (owner, 2026-11-21):** each character must look like the same person in every animation and direction.
That means the same outfit, colours, proportions, hair, and props held or not held, across idle, walk, run and the sit, eat
and lie poses. T-025 checks it with a contact sheet per character.

## 3. Trade routes (the reason for this part)

### 3.1 The route table (shipped data)

New items (`data/items.json`): `grain` ("sack of grain", value 3), `nails` ("bundle of nails", value 2). Aliases as usual.

| Villager | Sells | Buys | Needs (J1: uses during work, keeps) | Makes (§3.2) |
|---|---|---|---|---|
| blacksmith | horseshoe, iron_dagger, charcoal, **nails** | iron_ore, charcoal, horseshoe, iron_dagger | iron_ore, charcoal (unchanged) | **nails**, from iron ore |
| elder | healing_herb (bread and ale move to the inn) | healing_herb | healing_herb (unchanged) | none |
| innkeeper | ale, bread | grain | **grain** | **ale, bread**, from grain |
| farmer | grain, healing_herb | nails, grain | **nails** | **grain**, **healing_herb** (no inputs) |

Routes for orders (a need of one villager, sold by another):
- innkeeper → farmer: grain. The strong route: she uses it all day and works twelve hours.
- farmer → smith: nails. Supplied only while the smith has nails, and he makes them only from ore the player can gather.
- elder → farmer: healing herbs. A weak route (her diligence is low, her shift short); the rule decides whether she sends or
  offers a gathering job.
- smith: no route. Ore is gathered (a J1 job for the player), and charcoal has no source in the village (J1's tested known
  shortage, K1's "only Garrick sells it"). Kept as it is: the smith asks for work, the others send orders.

Coins in this part: the innkeeper pays the farmer, the farmer pays the smith, and the elder pays the farmer. The innkeeper
earns only from the player. Starting purses are sized so nobody is broke within three game days (§3.4). Part 4 closes the loop.

### 3.2 Production (`makes`, a general rule beside J1's `needs`)

Without it the farmer's grain is gone on day 2, and an order route that dries up at once is not playable.
`data/tasks.json` `makes`: per villager, a list of `{item, during, per_hour, max, inputs: {item: per_unit}}`.
Each game hour in the activity `during`, the villager makes `per_hour` units, while its stock is below `max` and only as far as it
holds the inputs, which are used up per unit made. Fractions accrue exactly as J1's `use` does. Nothing else creates goods.
It sits with `needs` in `VillageQuestSubsystem` and its mirror `tools/village_quests.py` (not the life rules). Both mirrors
must give the same stock, as J1 does.

### 3.3 The supplier's decision (orders, completing GO_BETWEEN §4.1)

When an order reaches the supplier (delivered by the player, faithful or not), the game decides, never the model:
- **Spare** = its stock minus what it keeps for its own needs (its `keep` for that item, 0 if it does not use it). It sends
  `min(qty, spare)`; nothing if spare < 1.
- **Willing** only if its affection for the sender is at least `orders.refuse_below_affection`.
- **Price** per unit = catalogue value × the percent for its affection toward the sender (`orders.price_by_affection`, first
  match wins: friends pay less), rounded once on the total. That is the bill.
- Refused or nothing spare: the order becomes `refused`, and the supplier's reply commission says it cannot spare any (GB11).
  Partly filled: the bill and the goods are for what was sent.
- The order's item and quantity are the game's record. **(owner may revise:** the supplier fills the recorded order whatever
  the player says; the relay reading of the player's words still moves feelings (GB5) and counts for finding out (GB10).
  Lying about quantities is a later extension on the same records.)

### 3.4a Send or go (owner, 2026-11-21: "the more immersive experience + gameplay experience")

Villagers also trade **in person**, as they would. Words already work this way (GB2). A short villager with free time walks
to the supplier and buys it: you see Tobi carry grain into the tavern in the evening. A villager whose work hours, timidity or
dislike of the supplier keep it away sends an order through the player. So the village does not stall when the player is
away, and the player's errands are the ones that matter: the trips villagers can't or won't make themselves.
- **Life rules:** a new activity `fetch` (go to the supplier, trade, come back). Its utility is
  `fetch.short × severity + company_pull − distance cost − fetch.timid × (1 − bravery) − fetch.dislike × max(0, −affection)`,
  weighed with everything else as usual. It never runs in work hours unless the shortage is critical. The life rules hold no
  stock: the game tells them `SetShortage(villager, item, severity, supplier)`, as it tells them topics (`SetTopic`).
- **The trade on arrival** is the game's: the same supplier decision (§3.3) through the commissions core, with the coins and
  goods moving at once. A refusal is a small event for the buyer, sourced to the supplier, so its feelings follow its values.
- **Orders** compare the two: the order source scores sending, and a villager whose `fetch` would win does not send. Over
  many seeds, diligent, timid or busy villagers send more and free, bold ones go more (NV8).

**Order source score** (GO_BETWEEN §4.1, made concrete): `w_short × short/keep × diligence + w_busy while in a work activity −
w_dislike × max(0, −affection for the supplier)`. It is offered only if a villager sells the item and has some in stock (what
a neighbour can see of a shop), and only when the life's `fetch` does not win (§3.4a). Whether the supplier is willing, and how
much it can spare, it decides when the order reaches it (§3.3).

### 3.4 Starting stock and rates (first values; T-027 may tune them only toward §3.4's aims)

Aims, checked headless over 3 game days (NV4): the innkeeper is short of grain on day 1, so an order arises early. The farmer is
short of nails on day 1. Nobody's purse goes below zero. No supplier's spare stock stays at zero for a whole day unless its input
has run out.
Starting values: innkeeper grain 5 (keep 6, uses 0.4/h at work), ale 8, bread 6, coin 60; farmer grain 12 (makes 0.8/h at
work, max 20), healing_herb 2 (makes 0.15/h, max 6), nails 2 (keep 4, uses 0.15/h), coin 30; smith nails 6 (makes 0.3/h from
0.5 iron ore each, max 10). The innkeeper makes ale and bread from grain (0.3/h each, 0.5 grain per unit, max 12).

## 4. Into the game

1. **Names are data (NV1).** `name` on every `data/life.json` villager. `VillageKnowledge.cpp` reads names from there (it holds
   a hardcoded map today), and so does anything else that maps an id to a name outside test scenarios. The LifeSim scenarios
   that name the elder and smith are test fixtures and may keep them.
2. **Art (T-025):** both characters through the existing PixelLab pipeline (AGENTS.md §5): same canvas, template and style as
   the three existing characters, 4 directions, idle, walk, run, with the drift check against the still before paying for the
   other directions. Then sheets in Lua, `import_characters.py`, `fix_sprite_pivots.py`, `pose_sprites.py` (sit, eat, lie)
   and `import_poses.py`. Endesga 32. If PixelLab has no credit, the procedural fallback in CLAUDE.md applies.
3. **Actors and lives:** `import_characters.py` places them at their homes with their personas. `"in_game": false` is removed.
   The tavern bed and the farmer's bed are already in `data/furniture.json`.
4. **The owner's save (NV2).** A save written with two villagers must load with every record of the two unchanged, and the new
   villagers start fresh: life at the current day and hour, start inventory, no memories, neutral relationships. No reset.
5. **Load (NV6).** Four villagers mean six pairs that can meet, more arrival lines and more reflection calls. The player's turn
   keeps priority 0, and P1 must still hold with all four living around the player.

## 5. Risks

- **Tests that assume two villagers.** Some in-game checks may watch "the other villager" or count lives. T-030 audits them. A
  check that measured the wrong thing for four is Claude's call (AGENTS.md §2.3); a game bug stays failing with an E-number.
- **Model load at night:** reflections run one call per new memory per villager. TH6 timed out once under load (T-005). NV6
  measures it.
- **Names:** two new names are two more chances for the model to pair a name with the wrong role. V13's guard covers it, because
  roles and names are data.
- **Economy drift** beyond three days is part 4's to close. Part 2's aims are three days, the step 5 session.

## 6. Build order

1. Data and names (T-024) and art (T-025) can start at once, in parallel.
2. Claude writes the tests from intentions (T-026): production and the route table headless, orders in `test_commissions.py`,
   the save migration in `test_in_engine.py`, and the `orders` scenario in `test_world.py`. Red runs first.
3. Production and the route data (T-027), then orders in `FVillageCommissions` (T-028, after T-021).
4. Into the game (T-029: actors, `in_game`, save migration, bread and ale to the inn), then the four-villager regression
   (T-030), then orders in the game (T-031, after T-022).
5. Trading in person (T-032, `fetch`, §3.4a) after T-028, in both life mirrors while `tools/village_life.py` still exists.
   It goes into the game with T-031, so PT3 plays both.
