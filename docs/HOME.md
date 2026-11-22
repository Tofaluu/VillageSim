# The home (ROADMAP §9 step 4, third part)

Status: **design, revised 2026-11-21 (Claude, with the owner's go-ahead).** Spec rows HM1-HM13 in `docs/NPC_BEHAVIOR_SPEC.md`
("The home"). Tickets T-033 to T-038 in `docs/TASKS.md`. Part 1 is `docs/GO_BETWEEN.md`, part 2 is `docs/INN_AND_FARM.md`. Points
marked **(owner may revise)** are Claude's choices under the zero-interruption rule, not owner decisions.

Owner direction this part serves (docs/OWNER_DIRECTION.md):
- "a home that goes from run-down to furnished (villagers visit)", 2026-11-18;
- no hardcoded events, and freedom and variety, 2026-11-17;
- "the more immersive experience + gameplay experience", 2026-11-21.

**Revision (owner, 2026-11-21).** The first draft was rejected as "a lot of scripted events":
- a trust threshold that made the elder offer the cottage;
- a fixed five-fixture, two-stage checklist that every player completed the same way;
- two free nights at the inn as a set gift.

This version has no triggered beats. The cottage is there from the start. The home is a set of qualities that anything can
raise, villagers react to it through their own values, and the inn is the innkeeper's own business. The inn's draw is social
(being where the village is), not a stat. The player gets no needs or comfort meters.

Not in this part:
- income that refills purses, debts honoured, moving prices (part 4, E30);
- decay, weather, theft (world drivers);
- a garden or a trade of the player's own;
- new villagers.

---

## 1. Intention

Where the go-between lives is a choice with no right answer, and the village has opinions about it.

- **The inn** costs coins, and the innkeeper decides how many. But it puts the player where the village spends its evenings:
  villagers socialise there, so a lodger is near them every night. Being near is what makes villagers walk up and speak first
  (C1), and it is how news and commissions reach the player.
- **The empty cottage** is free to take from the first day. It starts as a roofless shell. Making it a home costs materials,
  coins, favours and time, and taking it is something the villagers notice and judge, each by its own values and its view
  of the player.
- **A home** shows who the player befriended. Who repaired it, who brought what, and who comes to visit all differ from one
  playthrough to the next, because they come from the villagers' own state.

What two players might see in the 30-minute session (step 5):
- **Player A** moves into the ruin on day one to save coins. Maren, who values the village's ways and barely knows them,
  disapproves and tells them so. Garrick shrugs: a roof is a roof. Tobi, who likes them, comes by with straw.
- **Player B** lodges at the inn for a week. They hear every rumour first and are well liked before they settle in. Julia,
  fond of them by now, lets the last nights go unpaid, and Maren brings them an old blanket as a house-warming.

Nothing here is scheduled. Each of those moments falls out of a general rule meeting a villager's state.

## 2. The cottage and its qualities (`data/home.json`)

**The place.** North-east, across the lane from the forge and behind the tavern: x 1000-1450, y 950-1400, door S at y 1175
**(owner may revise)**. In `data/life.json` it is a place of kind `home` whose holder is `"village"` until the player settles in.
`tools/build_village.py` builds it run-down. Data describes the place and what it offers, never when anything happens there.

**Qualities, not a checklist.** The home has five qualities, each with a level:

| Quality | 0 | What raises it | What it does |
|---|---|---|---|
| shelter | holed roof, door off its hinges | roof patching, rethatching, rehanging the door, hinges | The home is **habitable** at `habitable_shelter` (2). Needed before villagers come in to visit (§6) |
| rest | bare boards | a straw pallet, a blanket, a bed frame | the wake hour (`rest_wake_hour`, §4) |
| warmth | a cold, sooty hearth | sweeping and lighting the hearth, a pot and hook, a blanket by the fire | while lit: guests stay longer and the window glows (§6) |
| seats | none | trestle boards, a stool, a table and stools | how many guests can come in at once |
| storage | none | a shelf, a latch, a chest | goods can be left for the player when they are out (§5) |

**What raises a quality** is data, and every quality has several ways up:
- **Improvements.** Entries like `{id, raises: {quality: +n}, by: "hand"|"<craft>", items, minutes or hours, replaces}`:
  - "patch the roof": by hand, straw ×4, 60 min, shelter +1;
  - "rethatch": by the craft `thatch`, straw ×6, 3 h, shelter +2, replaces the patch;
  - first values for every quality are in `data/home.json`, set by T-034.
- **Furnishings.** Items with a `furnishes` field in `data/items.json`: `stool` (seats +1), `blanket` (rest +1 or warmth +1,
  wherever it is placed), `pot` (warmth +1), `crate` (storage +1).
  - A furnishing is placed with E inside the home. It can be bought, received as a gift (§6), or brought from the player's own
    inventory.
  - Villagers hold some in their start stock: the inn has spare stools, the elder a spare blanket. The smith makes pots
    (`makes`, from iron ore).
- **Caps.** Each quality has a cap (`max`), so the home fills up, and different homes reach it by different mixes. A home that
  Tobi rethatched and Julia furnished with stools is not the home of a player who did it all by hand and bought a chest.

Improvements and furnishings are both tagged pieces in the level (`home:<id>`). The game shows what the home holds, on load and
at once when anything changes. A lit hearth turns on a warm window light. The art is grey-box, as the rest of the village.

**The hearth** is the one upkeep: while lit it burns `firewood_per_day` each morning from the home's stock, and goes out when
there is none left. E with firewood lights it again.

**New items:**
- `straw` (value 1), made by the farmer during work (NV3);
- `firewood` (value 1), gathered at a new spot `deadwood` in the trees east of the cottage. Nobody sells it yet, a known
  shortage for part 4;
- the furnishings above.

**Crafts and generosity are villager data** in `data/life.json`:
- `crafts` lists: the farmer `thatch` and `joinery`, the smith `metalwork`;
- a new trait `generosity` (0-1), used by the innkeeper's free nights and by gifts: innkeeper 0.7, elder 0.6, farmer 0.6,
  smith 0.3.

**(owner may revise)** both.

## 3. Settling in, and what the village thinks of it

**No offer, no threshold.** The cottage is empty from the first day. Any villager asked about it answers from K1 (it is empty and
in poor shape, or "don't know"), and nobody is scripted to raise it. The player settles in by pressing E at its door ("make this
your home"), or by first sleeping there. From then on the home is theirs: the holder becomes `"player"`. It can be given up
again with E at the door, but nobody takes it away **(owner may revise)**.

**Each villager judges it by its own lights.** Settling in is an **event** that villagers witness or hear through gossip, like
any event. How it lands is a general rule over the villager's own values and its view of the player:
- the event carries data tags: `takes_village_property`, and `sleeps_rough` while shelter is below habitable;
- `data/home.json` maps each tag to a pull on the values the villagers already have in `data/life.json`:
  - `takes_village_property`: `village` − (it is the village's), `wealth` + (thrift), `safety` − (a stranger's fire in an
    empty house);
  - `made_a_home`: `village` +, `craft` +;
  - first values in T-034. With today's values the elder (village 0.9) minds most and the smith (village 0.5, wealth 0.6)
    least;
- the villager's valence = Σ value weight × tag pull, softened by its trust in the player
  (× `1 − home.trust_softens × trust/100`);
- the valence goes through the usual path: memory, trust, mood, and a topic if it is strong enough to bring up (C1);
- so the same act brings disapproval from one villager, a shrug from another and approval from a third, and the reactions
  change with how well each knows the player. No villager and no outcome is named.

The same rule covers other home events:
- sleeping in a ruin (`sleeps_rough`): pity, or suspicion;
- a home brought up to habitable (`made_a_home`): approval, mostly;
- giving it up.

## 4. The inn is the innkeeper's business

The guest bed in the tavern stays the player's bed until they settle elsewhere, and they may use it again any night. The villager
named by `lodging.host` (the innkeeper's id, data) decides each night, from her own state, never the model's:
- **Price** = `lodging.price` (2) × the affection factor `orders.price_by_affection` uses. A friend pays less.
- **Free.** She lets the night go free when generosity × affection for the player is at least `lodging.waive_at`. A generous
  innkeeper who likes the newcomer may do so from the start; a tight-fisted one rarely. This replaces the fixed free nights.
- **Credit.** If the player cannot pay, she lets the night be owed while what they owe her stays under
  `lodging.credit_base × (affection + 0.5)`. Owed coins are recorded as GB8's are.
- **Turned away.** Past that, she refuses the bed, with the game's reason in her reply. The player can sleep at the cottage,
  whatever its state.
- Payment is taken on waking, from the player's coins to her purse. Nothing is minted.

**The inn's draw is social.**
- The lodger sleeps and wakes in the tavern, where villagers spend their evenings. Their existing rules then do the rest:
  speaking first needs the player near (`approach.radius`), and gossip and commissions reach those who are around.
- The innkeeper hears the most. A lodger she likes meets her every night, so her pull to share what she knows works on them
  most. HM13 measures this draw rather than adding a bonus.
- **Sleep** at home or at the inn is Z1's: same hours, and the wake hour comes from the bed's rest (`rest_wake_hour`: bare
  boards 7.0, a pallet 6.5, a frame 6.0; the inn 6.0) **(owner may revise)**. That is the only mechanical difference, and it is
  small on purpose.

## 5. Raising a quality

**By hand.** E at a spot in the home lists the improvements the player could make there with what they hold, and what each still
needs ("2 more straw"). Choosing one uses the items, and its minutes pass as game time (the screen fades as for sleep; the
village lives through it, Z2). Placing a furnishing takes no time.

**By craft.** The player asks a villager ("could you rethatch my roof?"). That is a request by meaning, the capability `repair`
(A7/A8, handler registry A6), so no phrase list grows. The villager decides from its own state, the rule an order's supplier
uses (NV5):
1. It needs the craft, and its affection for the player at least `crafts.refuse_below_affection`. Its view of how the player
   came by the home counts, through affection, as everything does. Otherwise it refuses, and the reply gives the game's reason.
2. **Price** = hours × `crafts.rate_per_hour` × the affection factor, plus any materials the player lacks that it can spare
   from its own stock (stock minus its keep), at its sale price. Otherwise it says what to bring.
3. If the player agrees, the materials they hold leave their inventory at once. The job becomes a promise (V12, its record)
   with a deadline of `crafts.within_days`.

The job is a life activity, `craft`, scored like work:
- it comes in the villager's free time or its work hours, whichever its own utility picks;
- it works at the home for the job's hours, the quality rises, and the bill is paid at the end (a shortfall is owed);
- if the deadline passes, the job lapses. The villager keeps a topic about it, and the materials stay in the home's stock.

**Deliveries.** With storage at least 1, goods a villager owes the player (an order's goods, a promised gift) can be left in the
home when they are out. The player gets a HUD line and a JUST NOW note when they come in. The home's stock is the ledger owner
`"player_home"`; E at the storage moves it to the player's inventory.

## 6. Visits, gifts and invitations

**Unasked visits** extend the life's `visit` activity, which today takes a villager to its best friend. The player at their home
becomes a candidate friend:
- **Score** = `visit.lonely_friend × loneliness × affection for the player` + `home.comfort_pull × comfort`. Comfort is the sum
  of the home's quality levels over their caps, plus 1 while the hearth is lit.
- **Only when** the home is habitable, a seat is free, and the villager is past `home.visit_cooldown_hours`.
- **Below** `visit.min_affection`, a villager never visits.
- **At the door** it finds out whether the player is in:
  - in: it sits (PO2), may speak first (C1), and stays by C3 plus `home.hearth_stay` while the hearth is lit;
  - out: it waits `approach.await_minutes`, leaves, and keeps a topic that it came by.

**Gifts for the home.** A villager on its way to visit, or deciding to after hearing the player settled in, may bring a
furnishing the home lacks:
- only one it holds beyond its own keep;
- with weight `home.gift_pull × generosity × affection`;
- through the same decision as visiting, never on a schedule.

That is how one player's home ends up with Julia's spare stools and another's with the elder's blanket. Gifts move goods between
owners; nothing is created.

**Invitations.** "Come by this evening" (or "tomorrow") is the capability `invite`:
- the game decides, from affection (`home.invite_min_affection`), traits and free time in the window, never the model. Windows
  are this evening, or tomorrow evening **(owner may revise: specific hours later)**;
- an accepted invitation is a V12 promise the life keeps through an `invited` bonus;
- sleep, fear or duty may still outscore it. Then the villager keeps a topic that it did not come.

**Hosting.** "Eat with me" at home is A5's `eat_with`, at the home's seats, with the player's own food. A visit by a lit hearth
is remembered as a warm event (a kind valence through the usual memory and trust rules; no direct trust bonus).

## 7. What the village knows and says

- **Knowledge (K1):** where the player lives (the inn or the cottage) and the home's state, phrased from the game's words ("a
  snug cottage", "still half a ruin"), true for the current state.
- **Events** villagers remember and gossip about, sourced:
  - settling in, and sleeping rough;
  - each improvement, with who did it;
  - gifts, visits, missed visits, lapsed jobs;
  - unpaid nights and being turned away from the inn.

## 8. Where the code goes (one implementation)

- **`FVillageHome`** is a plain C++ core beside `FVillageCommissions`, in the native runner, with no Python mirror. It owns:
  - the holder, the qualities, improvements and furnishings;
  - the innkeeper's lodging decision;
  - the craft decision, reusing the commissions core's affection price and spare-stock functions (called, not copied);
  - jobs, deliveries, the home's stock and fuel;
  - the home events' valence per villager (§3).
- **Shared ledger.** It shares the runner's ledger with the commissions core, so conservation is checked across both.
- **The life rules** gain `craft`, the player as a visit candidate and visit gifts. New calls `SetPlayerHome(habitable, seats,
  comfort, x, y)` and `Invite(villager, from_minute, to_minute)` sit beside `SetTopic` and `SetShortage`. Both mirrors keep
  parity while `tools/village_life.py` exists.
- **`UVillageHomeSubsystem`** runs it in the game:
  - the pieces, E at the door and inside;
  - the `repair` and `invite` handlers;
  - lodging on waking;
  - HUD lines and JUST NOW notes; events into memory and gossip;
  - saves to `Saved/Village/home.json`.
- **Runner calls** (T-033 fixes the shapes):
  - `home_world`, `home_state`;
  - `home_settle` → the event, with valence per villager;
  - `home_leave`;
  - `home_by_hand {improvement}` → `{done, missing}`;
  - `home_place {item}`;
  - `home_ask {villager, improvement}` → `{agreed, price, bring, reason}`;
  - `home_agree`;
  - `home_work` → `{done, bill_paid, owed}`;
  - `lodging_night` → `{price, waived, owed, refused, reason}`;
  - `home_morning`;
  - `invite {villager, window}` → `{accepted, reason}`.
- **Console commands for tests:** `village.Home`, `village.HomeSettle`, `village.HomeSet <quality> <n>`.
- **Save.** A save without `home.json` loads with the shipped start: lodging at the inn, the cottage empty and run-down. Every
  other record is unchanged (as NV2). Tests never use the owner's save.

## 9. Risks

- **The inn's draw may be too weak or too strong.** HM13 measures it. If a cottage-dweller hears as much news as a lodger, the
  rule that gives the inn its pull (being near) is not doing its work, and Claude decides the fix. The answer is never a
  lodging bonus.
- **Coins at night.** Lodging changes coins overnight. Checks that compare coins across a night set the fixture's host
  generous, or count the lodging. T-038 audits this.
- **Value tags are a new kind of data.** The `takes_village_property` pulls must give a spread across the four villagers
  (HM3's check), not four identical reactions.
- **Layout.** The plot moves trees. Walkways (B1), the navmesh and the camera fades need rechecking (`test_village_layout`).
- **Visits crowding out the tavern.** The cooldown and the seats bound them; HM7 checks the tavern keeps evening company.
- **Promises.** Craft jobs and invitations use V12's promise record, not a second list.

## 10. Build order

1. **T-033** (Claude): tests from intentions, red before the code. After T-028.
2. **T-034** (Codex): data and `FVillageHome`.
3. **T-035** (Codex): `craft`, visits, gifts and invitations in the life rules, both mirrors.
4. **T-036** (Codex): the cottage in the level. After T-029.
5. **T-037** (Codex): into the game. After T-031 and T-034 to T-036.
6. **T-038**: regression and audit, then playtest PT5.
