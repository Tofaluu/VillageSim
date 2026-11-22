# The home (ROADMAP §9 step 4, third part)

Status: **design, 2026-11-21 (Claude).** Spec rows HM1-HM12 in `docs/NPC_BEHAVIOR_SPEC.md` ("The home"). Tickets T-033 to
T-038 in `docs/TASKS.md`. Part 1 is `docs/GO_BETWEEN.md` (the go-between loop), part 2 is `docs/INN_AND_FARM.md` (four
villagers, trade routes). Points marked **(owner may revise)** are Claude's choices under the zero-interruption rule, not owner
decisions.

Owner direction this part serves (docs/OWNER_DIRECTION.md, 2026-11-18): "a home that goes from run-down to furnished
(villagers visit)", as part of the go-between's progression; and (2026-11-21) "take the more immersive experience + gameplay
experience".

Not in this part: income that refills purses, debts being honoured, prices that move (part 4, E30); decay, weather damage, theft
(world drivers, later); a garden or a trade of the player's own (the owner: a trade may come later as a side activity, never the
core); new villagers.

---

## 1. Intention

The player arrives as a stranger who lodges at the inn. An empty cottage stands at the edge of the village, run-down: a holed
roof, a door off its hinges, a cold hearth, bare boards. When the village has come to trust the go-between, it is offered to
them. Fixing it up is the player's own project, and it runs through the same people as everything else:
- the materials are the village's goods (straw from the farmer, nails from the smith, firewood from the woods), so the home
  ties into the trade routes of part 2, and what the player spends goes into villagers' purses;
- the better work is done by villagers with the craft. Whether they agree, what they charge and when they come is their own
  decision, from their stock, affection for the player and free time, as with orders (NV5);
- once the home is fit to live in, villagers may visit, unasked, as they visit friends. The player can also invite them. A
  visit is a conversation on the player's ground: who comes, how often and how long they stay come from each villager's
  loneliness, affection and the comfort of the home (a lit hearth, a seat), never from a schedule.

What the player feels in the 30-minute session (step 5): paying for a bed at the inn, then being told the cottage is theirs;
patching the roof with straw they bought; asking Tobi to rethatch it properly and seeing him come by in the afternoon to do it;
coming home to find that Julia knocked while they were out (she says so next time); inviting Maren for the evening and having
her sit by the fire. Two players get different homes and different visitors, because the people they befriended differ.

Freedom and variety (owner, 2026-11-17): every rule here runs through the villager's own state. No fixture, item or villager is
named in code (NV1 applies), and nothing happens at a fixed time.

## 2. The cottage (shipped data, `data/home.json`)

**The plot:** north-east, across the lane from the forge and behind the tavern: x 1000-1450, y 950-1400, door S (toward the
camera) at y 1175 **(owner may revise)**. `tools/build_village.py` builds it with the existing `building()` helper (plaster
walls, a gable roof) and adds the plot to the trees' `keep_clear`. It is a place in `data/life.json` of kind `home`, owned by
`"player"`, with seats from `data/furniture.json` once it has them.

**Visible stages.** Each fixture's pieces are built for every stage and tagged `home:<fixture>:<stage>` (as gather pieces are
tagged `gather:<id>:<n>`). The game shows the pieces of the current stage only, on load and the moment a stage changes. A lit
hearth also turns on a warm light in the window, so a lived-in home shows at night. The art is grey-box, like the rest of the
village (the owner: art as is).

**Fixtures (first values; T-034 may tune only toward §5's aims):**

| Fixture | Stage 0 | Stage 1: by hand (the player) | Stage 2: by craft (a villager) | What it gives |
|---|---|---|---|---|
| roof | holed thatch | patched: straw ×4, 60 min | rethatched: craft `thatch`, straw ×6, 3 h | ≥1 with the door: habitable. 2: a snug home (comfort +1) |
| door | off its hinges | rehung: nails ×3, 30 min | hinges and latch: craft `metalwork`, nails ×2, iron ore ×1, 2 h | ≥1 with the roof: habitable. 2: deliveries can be left inside (§6) |
| bed | bare boards | straw pallet: straw ×3, 20 min | a bed frame: craft `joinery`, nails ×4, 3 h | ≥1 and habitable: the player sleeps at home. Wake hour by stage (§4) |
| hearth | cold, choked with soot | swept and lit: firewood ×2, 30 min | a pot and hook: craft `metalwork`, iron ore ×1, 1 h | lit: guests stay longer, the window glows (§7). 2: comfort +1 |
| table | none | boards on trestles, one stool: nails ×2, 40 min | a table and three stools: craft `joinery`, nails ×4, 3 h | seats for guests: 1 at stage 1, 3 at stage 2 (§7) |

Rules for every fixture:
- A stage is reached only through its requirement, and only from the stage below. Stages never go down in this part. Decay
  is a world driver for later **(owner may revise)**.
- The hearth is the one upkeep: a lit hearth burns `firewood_per_day` (1) each morning from the home's firewood. With none
  left it goes cold (stage kept, `lit` false) until the player brings firewood and lights it again (E, no time).
- Comfort = the number of stage-2 fixtures plus 1 if the hearth is lit. It feeds visits (§7) and what villagers say (§8).

**Crafts are villager data:** each villager entry in `data/life.json` gains `crafts` (list): the farmer `thatch` and `joinery`
(he mends his own fences and roof), the smith `metalwork`. The innkeeper and the elder have none for now **(owner may
revise)**. The rule reads the list; no code names a craft's villager.

**New items** (`data/items.json`):
- `straw` (value 1). The farmer makes it during work (`makes`, no inputs, as NV3) and sells it.
- `firewood` (value 1). Gathered at a new spot `deadwood` in the trees east of the cottage (`data/gather.json`, as I1). Nobody
  sells it yet. That is a deliberate gap for part 4's economy, listed in `known_shortages`.

## 3. Getting the home

**Lodging first.** Until the player has a habitable home, they sleep in the inn's guest bed, as now (Z1). From part 3 the bed
has a price (`data/home.json` `lodging`):
- the first `free_nights` (2) are a welcome;
- after that, each night costs `price` (2) coins;
- the cost is taken from the player's coins on waking and goes to the purse of the villager named by `lodging.host` (the
  innkeeper's id, data);
- a shortfall becomes coins owed to the host, recorded as GB8's owed coins are. Part 4 decides what owing does to the host's
  view of the player.

Nothing is minted (GB8). The player can still sleep at the inn after moving out, at the same price.

**The offer.** The cottage belongs to the village. It is offered when the village has come to trust the go-between:
- **standing** = the mean trust of the in-game villagers for the player;
- once the standing is at least `offer.standing` (20), on day `offer.min_day` (2) or later, the offer is made;
- the villager named by `offer.keeper` (the elder's id, data: she speaks for the village) gets a topic to raise with the
  player, the same pull that makes villagers speak first (C1);
- the HUD notes that the cottage can be taken, so the offer is never lost because a talk went elsewhere;
- before the offer, E at the door says it is boarded up; afterwards E takes it.

Taking is permanent: trust that falls later never takes the home back (a continuous life, no punishing loop) **(owner may
revise)**. Asking any villager about the cottage gets K1's grounded answer: whose it is, what state it is in, or "don't know".

Why trust and not coins: the owner's progression is "more sensitive commissions as trust grows ... a home that goes from
run-down to furnished". Being given the home says the village has accepted the player; the coins go into fixing it up.

## 4. Fixing it up

**By hand (stage 1).** The player stands at the fixture with the items and presses E:
- the items are used, the fixture's minutes pass as game time (the screen fades as sleep does, villagers live through it as Z2
  requires), and the stage rises;
- missing items are listed ("You need 2 more straw");
- nothing is decided by the model.

**By craft (stage 2).** The player asks a villager ("could you rethatch my roof?"). That is a request by meaning (A7/A8), handled
by a new capability `repair` in the handler registry (A6), so no phrase list grows. The villager's decision is its own state, the
same rule as an order's supplier (NV5):
1. It has the craft, the fixture is at the stage below, and its affection for the player is at least
   `crafts.refuse_below_affection`. Otherwise it refuses, and the reply gives the game's reason (no such skill, not yet, not for
   you).
2. **Price** = `hours × crafts.rate_per_hour` × the affection factor `orders.price_by_affection` uses (friends pay less), plus
   any materials the player lacks that it can spare from its own stock (stock minus its own keep), at its sale price. If
   materials are missing and it cannot spare them, it says what to bring.
3. If the player agrees (the usual yes/no turn), the materials the player holds are handed over at once (they leave the
   inventory, so nothing is double-spent), and the job becomes a promise (V12) with a deadline `crafts.within_days` (2).

The job is a life activity, `craft`, scored like work:
- it comes in the villager's free time or its work hours, whichever its utility picks (a dutiful smith may come after the
  forge closes; an idle farmer may come at once);
- it walks to the home, works at the fixture for the job's hours (shown with the work pose), and the stage rises;
- the bill is paid from the player's coins when the work is done. A shortfall is owed (GB8);
- if the deadline passes first, the job lapses: the villager remembers failing it and raises it when they next talk (a topic),
  and the materials stay in the home's stock for the next try. Its traits decide how likely that is, through the score alone.

The player does not need to be at home. The villager works whether they are in or not; it is a village, doors are open.

**Sleeping at home.** Habitable and bed ≥ 1: E beside the home's bed sleeps (Z1, same hours), with no lodging cost. The wake hour
comes from the bed's stage (`bed_wake_hour`: pallet 6.5, frame 6.0; the inn's bed 6.0) **(owner may revise)**. `data/player.json`
gains a list of beds; the home's bed counts only while the home is habitable.

## 5. Aims for the numbers (what T-034 may tune toward)

- A player who carries commissions normally can afford the stage-1 materials for roof and door by day 3. One stage-2 craft costs
  about a day's fees.
- Lodging costs less per day than an ordinary commission pays. Staying at the inn is a small drain, never a trap.
- The farmer's straw output covers the roof and bed in about two days, without starving his own sales.
- Over 10 headless days with a scripted player that repairs whenever it can, every fixture reaches stage 2 in at least one
  seed, and no purse goes negative.

## 6. Deliveries to the home

With the door at stage 2 the home has a lock and a shelf. Goods a villager owes the player, such as an order's goods or a gift
it promised, can be left there when the player is out:
- the villager walks to the home, puts them in the home's stock, and the player gets a HUD line and a JUST NOW note when they
  next enter;
- the home's stock is the player's own (the ledger owner `"player_home"`). E at the shelf moves it to the player's inventory;
- before stage 2, villagers keep the goods and hand them over in person, as now.

## 7. Visits and invitations

**Unasked visits** extend the life's `visit` activity, which today takes a villager to its best friend. The player becomes a
candidate friend:
- score = `visit.lonely_friend × loneliness × affection for the player` + `home.comfort_pull × comfort`;
- only while the home is habitable, has a free seat, and the villager is not within its `home.visit_cooldown_hours` of its last
  visit;
- the villager does not know whether the player is in: it finds out at the door.
  - **In:** it comes in, takes a seat (poses, PO2), and may speak first with what it has to tell (C1). How long it stays follows
    C3's stay rule, plus `home.hearth_stay` while the hearth is lit.
  - **Out:** it waits `approach.await_minutes`, leaves, and remembers that it came by and found nobody. That becomes a topic for
    the next talk ("I knocked yesterday").
- Over many seeds, villagers fond of the player and lonely visit more; one who dislikes the player never comes. No two
  playthroughs get the same visitors.

**Invitations.** "Come by this evening" (or "tomorrow") is a request by meaning, the capability `invite`:
- the game decides, never the model: the villager's affection for the player at least `home.invite_min_affection`, and its
  traits and its free time in the window (its sleep and work hours) not ruling it out. The window is `home.invite_windows`:
  this evening if asked before evening, else tomorrow evening **(owner may revise: specific hours later)**;
- an accepted invitation is a promise (V12) the life keeps, through an `invited` bonus on that visit in the window;
- sleep, fear or duty can still outscore it. Then the villager remembers that it did not come, and raises it next time (a
  topic). A conscientious one rarely misses; a moody one sometimes does, only through the score.

**Hosting.**
- "Eat with me" at home works as `eat_with` does (A5), at the home's table seats, with the food the player holds.
- With the hearth lit, a guest's stay is longer, and its memory of the visit records the warmth (an event with a kind valence,
  so the usual memory and trust rules apply; no direct trust bonus).

## 8. What the village knows and says

- **Knowledge (K1):** where the player lives (the inn or the cottage), and the cottage's state, each true for the current
  state.
- **Events, remembered and gossiped as any event is:**
  - the offer and the taking;
  - each finished stage, with who did it ("Tobi rethatched the stranger's roof");
  - a visit and how it went;
  - a missed visit or a lapsed job.
- **Comfort** is a fact villagers can mention, phrased by the model from the game's words ("a snug cottage", "still
  half-ruined"), not from a number it invents.

## 9. Where the code goes (one implementation)

- **`FVillageHome`** is a plain C++ core beside `FVillageCommissions`, in the native life runner, with no Python mirror (as
  GO_BETWEEN §8). It owns:
  - the stages, the offer rule and lodging;
  - by-hand repairs and the craft decision (reusing the commissions core's affection-price and spare-stock functions, not a
    copy of them);
  - jobs and their deadlines, the home's stock, and fuel.
- **Shared ledger.** It shares the runner's ledger (coins and stock) with the commissions core, so conservation is checked
  across both.
- **The life rules** gain `craft` (an activity) and the player as a visit candidate, with `SetPlayerHome(habitable, seats,
  comfort, x, y)` and `Invite(villager, from_minute, to_minute)` beside `SetTopic` and `SetShortage`. While
  `tools/village_life.py` exists, both go into the mirror with `test_life` parity, as every life rule does (T-017 retires it).
- **`UVillageHomeSubsystem`** runs it in the game:
  - pieces by stage, E at the door, the fixtures and the shelf;
  - the `repair` and `invite` handlers;
  - lodging at waking;
  - HUD lines and JUST NOW notes;
  - saves to `Saved/Village/home.json`.
- **Runner calls** (T-033 fixes the exact shapes, as T-020 did for part 1):
  - `home_world {standing, day, stock, coins, fixtures}`;
  - `home_state`;
  - `home_take`;
  - `home_by_hand {fixture}` → `{done, missing}`;
  - `home_ask {villager, fixture}` → `{agreed, price, bring, reason}`;
  - `home_agree {villager, fixture}`;
  - `home_work {villager, fixture}` → `{done, bill_paid, owed}`;
  - `home_night {where}` → `{paid, owed}`;
  - `home_morning` (fuel);
  - `invite {villager, window}` → `{accepted, reason}`.
- **Console commands for the in-game tests** (T-033 lists them):
  - `village.Home` (prints the state);
  - `village.HomeOffer` (forces the offer conditions in a test save);
  - `village.HomeStage <fixture> <n>`.
- **Save.** A save without `home.json` loads with the shipped start (lodging at the inn, run-down, not offered), and every other
  record is unchanged (as NV2). Tests never use the owner's save.

## 10. Risks

- **Coins at night.** Lodging changes the player's coins overnight. Any check that compares coins across a night must set
  `free_nights` high in its fixture or count the lodging. T-038 audits for this.
- **Layout.** The plot moves trees: the seeded loop places differently once `keep_clear` changes. Walkways (B1), the navmesh
  and the camera-visibility fades must be rechecked (`test_village_layout`).
- **Visits crowding out the village.** If a fond player draws every villager home every evening, the tavern empties. The
  cooldown and the seat count bound it. NV4-style headless checks over 10 days show the tavern still keeps company.
- **Two places for a promise.** Craft jobs and invitations are promises the life keeps. They must use the V12 promise guard's
  record, not a second list, so the reply never promises a visit or a repair the game did not decide.

## 11. Build order

1. **T-033** (Claude): tests from intentions, red before the code. Headless (`test_commissions`-style for the home core, `test_life`
   for visits) and in the game.
2. **T-034** (Codex): data and `FVillageHome` with its runner calls. After T-028, which it reuses.
3. **T-035** (Codex): visits, invitations and `craft` in the life rules, both mirrors.
4. **T-036** (Codex): the cottage in the level, the gather spot, the items and straw production. After T-029, so the level
   has four villagers.
5. **T-037** (Codex): into the game. After T-031, T-034, T-035 and T-036.
6. **T-038**: regression and audit; then playtest checkpoint PT5 (the home).
