# A village that sustains itself (ROADMAP §9 step 4, fourth part; E30)

Status: **design, 2026-11-21 (Claude).** Spec rows EC1-EC12 in `docs/NPC_BEHAVIOR_SPEC.md` ("The economy"). Tickets T-039
to T-045 in `docs/TASKS.md`. Earlier parts: `docs/GO_BETWEEN.md` (1), `docs/INN_AND_FARM.md` (2), `docs/HOME.md` (3). Points
marked **(owner may revise)** are Claude's choices under the zero-interruption rule.

Owner direction this part serves (docs/OWNER_DIRECTION.md):
- "a closed economy (production, restocking, coins circulating)" (2026-11-18);
- "10+ in-game days of continuous play without running dry or breaking" (ROADMAP §9 step 5);
- no hardcoded events, freedom and variety (2026-11-17); the home's lesson: no triggered beats (2026-11-21).

Not in this part: weather and seasons (world drivers, next); new villagers or a market town in the level; the player's own
trade (later, a side activity).

---

## 1. Intention

E30 today: purses and shops never refill, villagers buy whatever is offered, one item at a time at a fixed price. Over enough
days the village runs dry, because goods are used up and nothing pays anyone for their work.

After this part, the village works without the player and works better with them:
- **every villager earns from what it makes and spends on what it needs.** Coins go round: villagers eat at the inn,
  Julia buys grain, Tobi buys nails, Garrick buys salve, Maren buys herbs;
- **prices follow stock.** A villager short of something pays more for it; one with plenty sells cheaper. So the go-between
  can broker, buying where it is plentiful and selling where it is short, and the margins shrink as stocks even out;
- **what the village can't make comes up the road.** Villagers with surplus or a need nobody here fills may walk to town
  themselves, or send the player. The road is priced so trading at home always pays better;
- **debts are remembered.** Owed coins get paid when the debtor can, sooner by the honest, and a creditor's patience depends
  on how much it cares about money.

There is no market day, no fixed payday and no price script. Every flow happens because a villager's own state (stock, purse,
needs, values, traits) makes it its best choice at that moment.

## 2. Where everything comes from and goes

| | Comes from | Goes to |
|---|---|---|
| goods | production (`makes`, NV3), gathering (the player, and villagers, §7), the road (§6) | use at work (J1), meals (§3), fuel (HOME §2), the road |
| coins | the road: selling surplus (§6) | the road: buying what the village lacks (§6) |

Everything else moves between owners: trades, orders, fees, tips, meals, lodging, crafts, debts, gifts. **Inside the village no
coin is ever minted or destroyed** (GB8 and HM12 extend to everything here). The road is the only boundary. Its net flow is
logged, and the health checks keep it bounded (§8).

Why the road and not a fully closed pool: iron ore and charcoal come from outside the economy's makers. A closed pool with
consumption eventually stalls on them, or the coins pool in one purse and stay there. A priced boundary keeps the loop alive,
and how much is traded across it still follows from villagers' choices.

## 3. Meals

Eating today restores satiety at a `food` place and costs nothing. From this part a meal uses food and, at the inn, coins:
- **At the inn** (a `food` place whose holder is the host): the eater pays `meal.price` (1) × the host's affection factor (as lodging, HM2) per meal to the
  host's purse. The
  host's stock loses `meal.uses` (1 bread; or 1 ale with a meal at evening hours, if she holds it). If the host has no food,
  the inn isn't a food place until she has.
- **At home**: a villager holding food (`edible` items in `data/items.json`: bread) can eat at home. Its own stock is used and
  no coins move. The life learns this through `SetPantry(villager, meals_held)`.
- **Which, decided by the villager's state.** Its utility weighs the inn's company (sociability, loneliness) against the
  price (its `wealth` value × the share of its purse a meal is) and the walk. A thrifty loner eats at home; a sociable
  villager with coins eats at the inn. Bread for home is bought from the host like any good. A villager with neither coins nor
  food is hungry: it can still eat at the inn on credit (§5) if the host allows, as with lodging (HM2).

The player has no hunger. They can buy a meal for someone ("let me buy you a meal"). That is a gift through the usual gift rule,
paid to the host.

## 4. Prices that move, quantities and haggling

**Price follows stock.** Every buy and sell price (the player's trades, orders, crafts' materials, the road) starts from
the catalogue value, then:
- **scarcity:** × `price.scarcity` factor by stock against keep. Buying something it is short of, a villager pays up to
  `price.max_factor` (1.6) × value; selling something above its keep, it sells down to `price.min_factor` (0.6) × value. In
  between it is linear in (keep − stock) / keep;
- **affection or trust:** the existing multipliers (`pricing.multipliers`, `orders.price_by_affection`) apply on top;
- **refusal:** a villager does not buy what it neither needs nor sells. Today villagers buy anything on their `buys` list; now
  a buy needs stock below keep, or the item is one it sells on (stock below its `max`).
  A sale never takes a villager's stock below its keep, unless affection for the buyer is at least `price.below_keep_affection`.

**Quantities.** A deal is for an item and a number ("four bread", "all your grain"), read with `number_words`. The villager's
answer is the game's: it sells as many as it can spare and buys as many as it wants, each unit at the price of the stock it
leaves (so buying the last few costs more), and says so.

**Haggling.** "Would you take 6?" is a request by meaning, the capability `haggle`. The villager's floor:
- floor = price × (1 − `haggle.give` × affection × (1 − its `wealth` value));
- an offer at or above the floor is accepted at the offer;
- below the floor it counters at the floor, once;
- pushing below the floor again is a `haggled_hard` event. Its valence is scaled by the villager's temper, through memory and
  trust like any event.

The model never names a number the game didn't decide (V12 and the price guard).

**Brokering** needs no rule of its own. With prices following stock, buying grain from Tobi at his surplus price and selling it
to Julia at her shortage price earns a margin. As her stock rises the margin shrinks, so a broker earns most where the village
is out of balance, and it brings the village back into balance. A villager who learns (gossip) that the player resold its
goods at a large margin judges that event by its own values: `wealth` minds, `village` may approve of the help.

## 5. Debts

Owed coins (orders' bills GB8, lodging HM2, crafts HM5, meals on credit §3) become one record per creditor and debtor:
- **Paying.** A debtor pays down a debt when its purse is above its own reserve (`debt.reserve` meals' worth). An honest
  villager (its `honesty` value) pays at the first chance; a less honest one pays with daily chance = honesty. It pays its
  largest creditor first. A villager may also settle in goods the creditor wants, at the creditor's price.
- **The creditor's patience.** Each day a debt is overdue (`debt.grace_days`), the creditor has an event with valence −(size
  of the debt / the creditor's purse) × its `wealth` value, at most once a day, through memory and trust. It may become a topic
  it raises with the debtor (C1 for the player). The same rule works whether the debtor is a villager or the player.
- **Gossip.** Unpaid debts are facts creditors may tell others. A villager who hears the player owes Julia judges that by its
  own values.
- **The player** pays with "here's what I owe you", the capability `settle`: the game moves the coins it can, never more than
  is owed. Debts villagers owe the player follow the debtor's rules above.

## 6. The road

The gate leads to the road to town (off the map). It is a place in the data, not a character:
- `data/economy.json` `road`: travel hours each way (`road.hours`, 3), and the town's prices: it buys at `road.buy_percent`
  (60) and sells at `road.sell_percent` (140) of value. It has unlimited stock but a limit per trip (`road.max_value` coins of
  goods);
- it sells only what the data lists (`road.sells`: charcoal, iron ore, firewood, nails, bread, grain) and buys what villagers
  make.

**A villager's trip** is a life activity, `trip`, scored from its own state:
- surplus pull: the coins its stock above `max` would fetch on the road;
- need pull: a need nobody in the village can supply now (a known shortage, or every supplier refusing or spare-less), ×
  severity;
- × its bravery and diligence, − the hours away weighed against its duties, by daylight only, never when afraid;
- it walks out of the gate, is gone (hidden, like a sleeper) for the trip, and comes back with the goods and the coins. The
  trades happen on arrival at the road's prices. Others see that it went ("Garrick went to town for charcoal"): an event,
  gossiped.

**Sending the player** is NV8's send-or-go again: when the trip wins for a villager whose duties or traits keep it home, it may
offer the player the errand as a commission (an order to town, with the coins up front or owed). The player takes the road at
the gate (E there, a fade for the hours, Z2: the village lives through them), trades at the road's prices, and brings the goods
back like any order. **(owner may revise: a road the player can't take, if the fade feels wrong.)**

## 7. Villagers gather too

Fetch (NV8) takes a short villager to a supplier. A gather spot (I1) becomes a supplier too: a villager short of something
gatherable (iron ore, firewood, herbs) may walk there in free time and pick, from the same stock the player picks from. Who
goes and who sends the player follows NV8's send-or-go rule. So:
- Garrick may go to the outcrop himself on a quiet afternoon, and the ore is then gone when the player gets there;
- when ore is scarce and he is busy, he asks the player.
The village doesn't depend on the player for ore, and the player's ore runs are worth more when the spot is contested.

## 8. Health checks: the village lasts

The aim is the step 5 test: the village keeps going for weeks, and how the player plays changes how well, never whether. Three
scripted players, headless, 30 days, 20 seeds:
- **passive:** never trades;
- **hoarder:** takes every job and never spends;
- **busy:** trades, brokers, spends on the home.

For each one:
- no villager's purse is 0 for more than `health.broke_days` (2) days in a row;
- no single purse holds more than half the village's coins for more than a day;
- every need is met (stock at least 1) at least `health.need_met` (80%) of working hours;
- every made good is on sale (spare > 0) somewhere on at least 80% of days, unless its input is out everywhere, the road
  included;
- the coins inside the village stay within ±50% of the start total, so the road neither floods nor bleeds the village;
- the busy player's village scores better than the passive one's (more needs met, fewer broke days). The hoarder's is worse,
  but alive.

The numbers are first values (`data/economy.json` `health`). T-044 may tune the economy's numbers toward them, never the checks.

## 9. New data

- `data/economy.json`: `meal`, `price`, `haggle`, `debt`, `road`, `health`, each number with a `_comment`.
- `data/items.json`: `edible` on bread (and ale for evening meals); `salve` (value 4). The elder makes salve from healing
  herbs during work (NV3's `makes`). The smith and the farmer use salve slowly at work (J1's `needs`: burns, blisters). That
  gives the elder an income and the herb route a reason **(owner may revise)**.
- `data/tasks.json` `trade`: salve to the elder's `sells`, the smith's and the farmer's `buys`.
- The existing `pricing` multipliers stay, applied after scarcity.

## 10. Where the code goes (one implementation)

- **Quests on the runner first.** The economy needs life, needs, production and trade in one process for 30 days. Today the
  quest rules (`use`, `make`, pricing) live in `VillageQuestSubsystem` and `tools/village_quests.py`, a second mirror. T-040
  moves them into a plain C++ core in the native runner, as T-014 to T-017 did for the life. Python then calls it, with
  byte-identical `test_rules` output as the proof, and the quest mirror is retired.
- **`FVillageEconomy`** is a plain C++ core on the runner's shared ledger (with commissions and the home). It owns prices,
  quantities, haggling floors, meal bills, debts and their daily rule, and the road's trades.
- **The life rules** gain `trip`, eating at home (`SetPantry`), gather spots as fetch suppliers, and `SetSurplus(villager,
  item, value)` beside `SetShortage`. Only the C++ side, if T-017 has retired the life mirror by then; otherwise both.
- **The game:**
  - the inn bills meals;
  - a trip walks to the gate, hides the villager and brings it back;
  - the `haggle` and `settle` handlers (A6);
  - debts as topics and facts;
  - the HUD shows a price's reason ("short of grain", "plenty").
- **Runner calls** (T-039 fixes them):
  - `price {seller, buyer, item, qty}` → `{each, total, reason}`;
  - `deal {…}`, `haggle {…}`, `settle {…}`;
  - `meal {villager, where}`;
  - `debts`;
  - `trip {villager}`;
  - `run_days {n, player: passive|hoarder|busy}` → the daily health table.

## 11. Risks

- **Runaway loops**, such as a price spiral or every villager tripping at once. The factor bounds, the road's per-trip limit
  and §8's checks catch them, and tuning fixes the numbers, not the checks.
- **Broke spirals.** A broke villager can't buy its inputs, so it makes nothing to sell. Credit (§5) and the road's buying of
  surplus are the ways out. The broke-days check guards it.
- **The player trivialising it.** A broker with unlimited coins could empty a stock. Keep stops sales below a villager's own
  needs, and a sale's price rises as stock falls, so a corner gets dear.
- **Tests that assume fixed prices.** T15 and the trade checks in test_rules and the in-game suites quote `2 × value`-style
  prices. They must take the price from the runner's `price` call, with the reason, and keep their meaning (a villager quotes
  its own price truthfully). Claude re-points them in T-039, as was done for bread in T-026.
- **Usage.** The 30-day, 20-seed, three-player check must run in minutes: the runner's speed (T-015: the life suite in 20 s)
  makes this feasible.

## 12. Build order

1. **T-040** (Codex): quest rules on the runner. Can start now, beside T-028.
2. **T-039** (Claude): tests from intentions, red, after T-040 and T-028.
3. **T-041** (Codex): the data and `FVillageEconomy`.
4. **T-042** (Codex): `trip`, home meals, gathering villagers, in the life rules.
5. **T-043** (Codex): into the game, after T-031 and T-037.
6. **T-044** (Codex): 30-day tuning toward §8, with the table recorded.
7. **T-045**: regression and audit, then playtest PT6.
