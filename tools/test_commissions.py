"""Go-between core, headless: spec GB1-GB3, GB5, GB7, GB9-GB11 (docs/NPC_BEHAVIOR_SPEC.md "Go-between").

Written from the design (docs/GO_BETWEEN.md) before the code. It drives the C++ FVillageCommissions through the native
life runner (tools/commissions_client.py; commands in docs/GO_BETWEEN.md §8.1). There is no Python mirror.
Part 2 (docs/INN_AND_FARM.md, T-026): orders (GB1 for orders, NV5, GB8) and send or go for goods (NV8), on fixture routes.

Personality is varied through traits and values set on a villager, never by choosing a villager by name: any two
villagers in data/life.json would do, and the tests take the first two.

    python tools/test_commissions.py [--only gb5]
"""
import argparse
import json
import pathlib
import sys
import traceback

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from village_life_client import LIFE, Sim  # noqa: E402
from commissions_client import Commissions  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
DAY = 1440
RESULTS = []


def data():
    return json.loads((ROOT / "data/commissions.json").read_text(encoding="utf-8"))


def check(spec, ok, detail):
    RESULTS.append((spec, bool(ok), detail))
    print(("PASS " if ok else "FAIL ") + spec + ": " + detail)


A, B = list(LIFE["villagers"])[:2]  # sender, receiver (roles swap where a test says so)


def fresh(seed=1, minute=3 * DAY + 11 * 60):
    """A village on day 4, late morning; every pair met a minute ago; nobody stirred; the player trusted and solvent."""
    sim = Sim(seed)
    sim.minute = minute
    for v in sim.v.values():
        for e in list(v.emo):
            v.emo[e] = 0.0
        v.needs["social"] = 80.0
    c = Commissions(sim)
    top = max(data()["trust_for"]) + 5
    c.world(trust={n: top for n in sim.v}, coins={**{n: 60 for n in sim.v}, "player": 0},
            beliefs={n: {} for n in sim.v}, last_met={pair(a, b): minute - 1 for a in sim.v for b in sim.v if a < b})
    # No trade routes unless a test makes one (T-026): the word tests stay about words once the shipped data has routes.
    c.world(trade={n: {"sells": [], "buys": []} for n in sim.v}, needs={n: [] for n in sim.v})
    return sim, c


def pair(a, b):
    return "|".join(sorted((a, b)))


def absent(sim, c, frm=A, to=B, affection=0.9):
    """frm is fond of to, has not met it for twice the out-of-touch time, and is lonely."""
    sim.v[frm].r(to)["affection"] = affection
    sim.v[frm].needs["social"] = 5.0
    c.world(last_met={pair(frm, to): sim.minute - 2 * data()["out_of_touch_hours"] * 60})


def feeling(sim, frm=A, to=B, emo="gratitude", amount=0.8, cause="helped mend the roof", about="village"):
    sim.v[frm].emo[emo] = amount
    sim._set("emo_source", to, frm, key=emo)
    sim._set("emo_cause", cause, frm, key=emo)
    sim._set("emo_about", about, frm, key=emo)


def mentions_player(rec):
    words = (rec.get("text", "") + " " + json.dumps(rec.get("gist", {}))).lower()
    return "player" in words


def offer_word(sim, c, frm=A):
    rec = c.offer(frm)
    return rec if rec and rec["kind"] == "word" else None


# --------------------------------------------------------------------------------------------------------------------------

def gb1():
    """A commission comes only from the sender's real state; the gist names only what that state holds."""
    quiet = []
    for seed in range(1, 6):
        sim, c = fresh(seed)
        quiet.append(c.consider(A)["offer"] is None and c.consider(B)["offer"] is None)
    check("GB1 nothing to send", all(quiet), "with every pair just met and nobody stirred, no offers (%d/5 seeds)" % sum(quiet))

    sim, c = fresh()
    absent(sim, c)
    rec = c.consider(A)["offer"]
    cause_ok = rec is not None and rec["gist"].get("cause", "") in ("", sim.v[A].mood_cause)
    check("GB1 absence", rec is not None and rec["from"] == A and rec["to"] == B and cause_ok and not mentions_player(rec),
          "absence gives a word %s -> %s whose cause is empty or its own mood cause: %r" % (A, B, rec))

    sim, c = fresh()
    feeling(sim, cause="helped mend the roof")
    rec = c.consider(A)["offer"]
    check("GB1 feeling", rec is not None and rec["to"] == B and rec["gist"].get("cause") == "helped mend the roof"
          and not mentions_player(rec), "a feeling sourced at %s gives a word to it with that cause: %r" % (B, rec))

    sim, c = fresh()
    feeling(sim, to="player")
    rec = c.consider(A)["offer"]
    check("GB1 not about the player", rec is None, "a feeling about the player gives no commission: %r" % (rec,))


def gb2():
    """Send or go: timid villagers send more than brave ones; busy (at work) more than idle."""
    def sends(bravery, diligence, at_work, seeds=range(1, 21)):
        n, scores = 0, []
        for seed in seeds:
            sim, c = fresh(seed)
            sim._set("traits", bravery, A, key="bravery")
            sim._set("traits", diligence, A, key="diligence")
            sim.v[A].activity = "work" if at_work else "idle"
            feeling(sim, emo="anger", amount=0.7, cause="spoke ill of my work")
            r = c.consider(A)
            word = [s["score"] for s in r["scores"] if s["source"] == "word" and s["to"] == B]
            scores.append(word[0] if word else float("-inf"))
            n += r["offer"] is not None and r["offer"]["to"] == B
        return n, sum(scores) / len(scores)

    lo, mid, hi = sends(0.15, 0.5, False), sends(0.5, 0.5, False), sends(0.9, 0.5, False)
    check("GB2 bravery", lo[1] > mid[1] > hi[1] and lo[0] >= mid[0] >= hi[0] and lo[0] > hi[0],
          "sends (count/20, mean score) timid %s, middling %s, brave %s" % (lo, mid, hi))
    busy, free = sends(0.5, 0.9, True), sends(0.5, 0.9, False)
    check("GB2 busy", busy[1] > free[1] and busy[0] >= free[0],
          "a diligent villager at work sends more than idle: %s vs %s" % (busy, free))


def gb3():
    """Trust opens work; fees fixed, stated, affordable and higher for higher sensitivity; at most max_open accepted."""
    d = data()
    sim, c = fresh()
    feeling(sim)
    rec = c.consider(A)["offer"]
    s = rec["sensitivity"] if rec else 1
    c.world(trust={A: d["trust_for"][s] - 1})
    below = c.consider(A)["offer"]
    c.world(trust={A: d["trust_for"][s]})
    at = c.consider(A)["offer"]
    check("GB3 trust gate", rec is not None and below is None and at is not None,
          "sensitivity %d: nothing at trust %d, offered at %d" % (s, d["trust_for"][s] - 1, d["trust_for"][s]))

    sim, c = fresh()
    feeling(sim)
    c.world(beliefs={A: {d["blocking_beliefs"][0]: d["belief_block"] + 0.1}})
    check("GB3 belief gate", c.consider(A)["offer"] is None,
          "a '%s' belief above belief_block stops offers" % d["blocking_beliefs"][0])

    sim, c = fresh()
    feeling(sim)
    c.world(coins={A: 3})
    rec = c.offer(A)
    fee0 = rec["fee"] if rec else None
    if rec:
        c.accept(rec["id"])
        c.world(coins={A: 60})
        after = [r for r in c.list() if r["id"] == rec["id"]][0]["fee"]
    check("GB3 fee", rec is not None and 0 <= fee0 <= 3 and after == fee0,
          "the fee is within the sender's coins and fixed at the offer: %r" % (rec,))

    fees = {}
    for about, cause in (("village", "kept the well clear"), (sim.v[A].d["guards"][0], "kept my secret")):
        sim, c = fresh()
        feeling(sim, cause=cause, about=about)
        rec = c.consider(A)["offer"]
        if rec:
            fees[rec["sensitivity"]] = rec["fee"]
    check("GB3 sensitivity pays", len(fees) == 2 and fees[max(fees)] > fees[min(fees)],
          "at equal distance a more sensitive word pays more: %r" % fees)

    sim, c = fresh()
    taken, refused = 0, False
    for i in range(d["max_open"] + 1):
        frm, to = (A, B) if i % 2 == 0 else (B, A)
        absent(sim, c, frm, to)
        rec = c.offer(frm)
        if not rec:
            continue
        try:
            c.accept(rec["id"])
            taken += 1
        except Exception:
            refused = True
    check("GB3 max_open", taken == d["max_open"] and refused,
          "accepted %d (max_open %d), the next refused: %s" % (taken, d["max_open"], refused))


def _delivered(sim, c, sentiment, judgement, act="news", about="village", frm=A, to=B):
    feeling(sim, frm, to)
    rec = c.offer(frm)
    c.accept(rec["id"])
    heard = "%s says something about %s" % (frm, to)
    return rec, c.deliver(rec["id"], "twisted" if sentiment in ("rude", "threatening") else "faithful", heard,
                          sentiment=sentiment, act=act, about=about, judgement=judgement)


def gb5():
    """The receiver reacts to what it heard, attributed to the sender; the player gets only the messenger share."""
    d = data()
    for sentiment, act, judgement, sign in (("rude", "insult", "blames", -1), ("kind", "thanks", "praises", 1)):
        sim, c = fresh()
        before_s = sim.v[B].r(A)["affection"]
        before_p = sim.v[B].r("player")["affection"]
        _, out = _delivered(sim, c, sentiment, judgement, act=act)
        ds = sim.v[B].r(A)["affection"] - before_s
        dp = sim.v[B].r("player")["affection"] - before_p
        share = d["messenger_share"] * (1.3 - sim.v[B].d["traits"]["stability"])
        check("GB5 %s" % sentiment, ds * sign > 0 and abs(dp - share * ds) <= 0.02 + 0.1 * abs(share * ds)
              and out["player_trust_delta"] == 0,
              "toward the sender %+.3f, toward the player %+.3f (messenger share %.2f of it), trust %r"
              % (ds, dp, share, out["player_trust_delta"]))

    moved = []
    for frm, to in ((A, B), (B, A)):
        sim, c = fresh()
        before = sim.v[to].r(frm)["affection"]
        _delivered(sim, c, "rude", "blames", act="insult", about="craft", frm=frm, to=to)
        moved.append(round(sim.v[to].r(frm)["affection"] - before, 4))
    check("GB5 by values", moved[0] != moved[1], "the same heard message moves two villagers differently: %r" % moved)


def gb7():
    """Both versions kept; 'none' delivers nothing; Pass on is the gist, faithful."""
    sim, c = fresh()
    feeling(sim)
    rec = c.offer(A)
    c.accept(rec["id"])
    out = c.deliver(rec["id"], "none", "", sentiment="neutral", act="small_talk")
    still = [r for r in c.list() if r["id"] == rec["id"]][0]
    check("GB7 none", still["state"] == "accepted" and still["delivery"] is None and out["sender_affection_delta"] == 0,
          "a line that passes nothing on leaves it open: %r" % still["state"])
    out = c.deliver(rec["id"], "twisted", "%s says you are a fraud" % A, sentiment="rude", act="insult", judgement="blames")
    dl = out["record"]["delivery"]
    check("GB7 both kept", dl and dl["gist_text"] == rec["text"] and dl["heard"].endswith("fraud") and dl["relay"] == "twisted",
          "the record holds the gist and the heard sentence: %r" % dl)

    sim, c = fresh()
    feeling(sim)
    rec = c.offer(A)
    c.accept(rec["id"])
    dl = c.pass_on(rec["id"])["record"]["delivery"]
    check("GB7 pass on", dl and dl["relay"] == "faithful" and dl["heard"] == rec["text"],
          "Pass on delivers the rendered gist as faithful: %r" % dl)


def gb9():
    """Fee on the next talk with the sender after delivery, not before; tips only for welcome news; coins conserved."""
    sim, c = fresh()
    feeling(sim)
    rec = c.offer(A)
    c.accept(rec["id"])
    early = c.player_meets(A)["paid"]
    c.deliver(rec["id"], "faithful", rec["text"], sentiment="kind", act="thanks", judgement="praises")
    paid = c.player_meets(A)["paid"]
    again = c.player_meets(A)["paid"]
    check("GB9 fee", early == 0 and paid == rec["fee"] and again == 0,
          "before delivery %r, after %r (fee %r), a second time %r" % (early, paid, rec["fee"], again))

    for sentiment, judgement, act, want_tip in (("kind", "praises", "thanks", True), ("rude", "blames", "insult", False)):
        sim, c = fresh()
        c.world(coins={B: 5})
        _, out = _delivered(sim, c, sentiment, judgement, act=act)
        ok = (out["tip"] > 0 if want_tip else out["tip"] == 0) and out["tip"] <= 5
        check("GB9 tip %s" % sentiment, ok, "tip %r from a receiver with 5 coins" % out["tip"])


def gb10():
    """Finding out: through the share rule; a twist hurts trust by the sender's honesty; a faithful one does not."""
    falls = []
    for honesty in (0.1, 0.5, 0.95):
        sim, c = fresh()
        sim._set("values", honesty, A, key="honesty")
        rec, _ = _delivered(sim, c, "rude", "blames", act="insult")
        found = [f for f in c.meet(A, B, force=True) if f["cid"] == rec["id"]]
        f = found[0] if found else {}
        falls.append(f.get("trust_delta"))
        if honesty == 0.95:
            mem = f.get("memory", "")
            check("GB10 memory", (rec["text"] in mem or rec["gist"]["cause"] in mem) and "says something" in mem,
                  "the sender's memory names what it sent and what was said: %r" % mem)
    check("GB10 twisted", all(x is not None and x < 0 for x in falls) and falls[0] > falls[1] > falls[2],
          "trust falls ordered by the sender's honesty (0.1, 0.5, 0.95): %r" % falls)

    sim, c = fresh()
    feeling(sim)
    rec = c.offer(A)
    c.accept(rec["id"])
    c.pass_on(rec["id"])
    f = [x for x in c.meet(A, B, force=True) if x["cid"] == rec["id"]]
    check("GB10 faithful", f and f[0]["trust_delta"] >= 0, "a faithful delivery found out: %r" % f)

    hurt = {}
    for about, cause in (("village", "kept the well clear"), (sim.v[A].d["guards"][0], "kept my secret")):
        sim, c = fresh()
        feeling(sim, cause=cause, about=about)
        rec = c.offer(A)
        c.accept(rec["id"])
        sim.run(DAY * 3)
        c.tick()
        f = [x for x in c.meet(A, B, force=True) if x["cid"] == rec["id"]]
        hurt[rec["sensitivity"]] = f[0]["trust_delta"] if f else None
    check("GB10 never delivered", all(v is not None and v < 0 for v in hurt.values()) and len(hurt) == 2
          and hurt[max(hurt)] < hurt[min(hurt)], "an expired word found out, by sensitivity: %r" % hurt)

    agree = []
    for seed in range(1, 11):
        sim, c = fresh(seed)
        rec, _ = _delivered(sim, c, "rude", "blames", act="insult")
        for f in c.meet(A, B):
            if f["cid"] == rec["id"]:
                agree.append(f["told"] == (f["share"]["score"] > 0))
    check("GB10 share rule", agree and all(agree), "told exactly when the share rule says so (%d/%d)" % (sum(agree), len(agree)))


def gb11():
    """Replies come from the receiver's state after the message."""
    for sentiment, judgement, act, sign in (("rude", "blames", "insult", -1), ("kind", "praises", "thanks", 1)):
        sim, c = fresh()
        sim._set("traits", 0.95, B, key="sociability")
        _, out = _delivered(sim, c, sentiment, judgement, act=act)
        reply = out["reply"]
        check("GB11 reply %s" % sentiment, reply is not None and reply["from"] == B and reply["to"] == A
              and reply["kind"] == "reply" and reply["valence"] * sign >= 0,
              "the reply follows the receiver's feeling toward the sender: %r" % (reply,))

    counts = []
    for soc in (0.1, 0.9):
        n = 0
        for seed in range(1, 11):
            sim, c = fresh(seed)
            sim._set("traits", soc, B, key="sociability")
            _, out = _delivered(sim, c, "kind", "praises", act="thanks")
            n += out["reply"] is not None
        counts.append(n)
    check("GB11 sociability", counts[1] > counts[0], "replies out of 10, unsociable vs sociable: %r" % counts)


# --- part 2: orders (docs/INN_AND_FARM.md §3.3-§3.4a; GB1 for orders, NV5, GB8, NV8). Written before the code (T-026). ------
# Routes come from fixture data set through `world` (trade, needs, stock), so the checks hold whatever the shipped routes are.

ITEMS = json.loads((ROOT / "data/items.json").read_text(encoding="utf-8"))["items"]
ITEM = "horseshoe"  # any catalogue item: the fixture makes the route, and no rule may care which item it is


def orders_data():
    return data().get("orders", {})


def route(sim, c, buyer=A, supplier=B, keep=6, have=0, spare_stock=10, supplier_keep=None, item=ITEM):
    """Fixture: `buyer`'s work uses `item` and it keeps `keep`, holding `have`; only `supplier` sells it, holding
    `spare_stock`, and keeps `supplier_keep` for its own work (None: it does not use it)."""
    trade = {v: {"sells": [], "buys": []} for v in sim.v}
    trade[supplier] = {"sells": [item], "buys": []}
    trade[buyer] = {"sells": [], "buys": [item]}
    needs = {v: [] for v in sim.v}
    needs[buyer] = [{"item": item, "keep": keep}]
    if supplier_keep is not None:
        needs[supplier] = [{"item": item, "keep": supplier_keep}]
    c.world(trade=trade, needs=needs, stock={buyer: {item: have}, supplier: {item: spare_stock}})


def ordered(sim, c, buyer=A, **kw):
    route(sim, c, buyer=buyer, **kw)
    rec = c.consider(buyer)["offer"]
    return rec if rec and rec["kind"] == "order" else None


def placed(sim, c, buyer=A, **kw):
    """Offer, accept and pass on an order: (record, pass_on result)."""
    route(sim, c, buyer=buyer, **kw)
    rec = c.offer(buyer)
    if not rec or rec["kind"] != "order":
        return None, None
    c.accept(rec["id"])
    return rec, c.pass_on(rec["id"])


def purses(c):
    return sum(c.ledger()["coins"].values())


def held(c, owner, item=ITEM):
    return c.ledger()["stock"].get(owner, {}).get(item, 0)


def gb1_orders():
    """GB1 for orders: an order only from a real shortage of something another villager sells and has to spare."""
    mq = orders_data().get("max_qty", 4)
    sim, c = fresh()
    check("GB1 order: no shortage", ordered(sim, c, keep=6, have=6) is None, "a full stock gives no order")
    sim, c = fresh()
    route(sim, c, keep=6, have=0)
    c.world(trade={B: {"sells": [], "buys": []}})
    rec = c.consider(A)["offer"]
    check("GB1 order: nobody sells it", not rec or rec["kind"] != "order", "a shortage nobody sells gives no order: %r" % (rec,))
    sim, c = fresh()
    check("GB1 order: the supplier has none", ordered(sim, c, keep=6, have=0, spare_stock=0) is None,
          "a seller with no stock gives no order")
    sim, c = fresh()
    rec = ordered(sim, c, keep=6, have=1)
    want = min(6 - 1, mq)
    check("GB1 order: traced to the shortage", rec is not None and rec["from"] == A and rec["to"] == B
          and rec["gist"].get("item") == ITEM and rec["gist"].get("qty") == want and not mentions_player(rec)
          and 0 <= rec["fee"] <= 60 and bool(rec.get("text")),
          "short by 5 of %s: an order to its only seller for %d (max_qty %d): %r" % (ITEM, want, mq, rec))


def nv5():
    """NV5: the supplier decides by its own state: spare stock, affection for the sender, a price by affection."""
    refuse = orders_data().get("refuse_below_affection", -0.6)
    rec, out = placed(*fresh(), keep=6, have=2, spare_stock=10)
    s = (out or {}).get("supply", {})
    check("NV5 sends what was ordered", rec is not None and s.get("sent") == rec["gist"]["qty"] and not s.get("refused")
          and (out["record"].get("carried") or {}).get(ITEM) == s.get("sent"),
          "no use of its own, 10 in stock: sends all %s; supply %r" % (rec and rec["gist"]["qty"], s))

    sim, c = fresh()
    rec, out = placed(sim, c, keep=6, have=2, spare_stock=5, supplier_keep=3)
    s = (out or {}).get("supply", {})
    want = rec and min(rec["gist"]["qty"], 2)
    check("NV5 keeps its own", rec is not None and s.get("sent") == want and held(c, "player") == want and held(c, B) == 5 - want,
          "5 in stock, keeps 3 for its own work: sends %r of %r; supply %r" % (want, rec and rec["gist"]["qty"], s))

    sim, c = fresh()
    route(sim, c, keep=6, have=0, spare_stock=10, supplier_keep=3)
    rec = c.offer(A)
    if rec and rec["kind"] == "order":
        c.accept(rec["id"])
        c.world(stock={B: {ITEM: 3}})  # by the time the order arrives it has nothing to spare
        out = c.pass_on(rec["id"])
    else:
        out = {}
    s, reply = out.get("supply", {}), out.get("reply")
    check("NV5 nothing to spare", s.get("sent") == 0 and s.get("refused") and out["record"]["state"] == "refused"
          and reply is not None and reply["from"] == B and reply["to"] == A and held(c, "player") == 0,
          "supply %r, state %r, reply %r" % (s, out.get("record", {}).get("state"), reply))

    sim, c = fresh()
    sim.v[B].r(A)["affection"] = refuse - 0.1
    rec, out = placed(sim, c, keep=6, have=0, spare_stock=10)
    s = (out or {}).get("supply", {})
    check("NV5 unwilling", out is not None and s.get("sent") == 0 and s.get("refused") and out["record"]["state"] == "refused"
          and out.get("reply") is not None, "affection %.2f below %.2f: supply %r" % (refuse - 0.1, refuse, s))

    unit = []
    for aff in (0.8, 0.0, max(refuse + 0.05, -0.3)):
        sim, c = fresh()
        sim.v[B].r(A)["affection"] = aff
        rec, out = placed(sim, c, keep=6, have=2, spare_stock=10)
        s = (out or {}).get("supply", {})
        unit.append(s["bill"] / s["sent"] if s.get("sent") else None)
    value = ITEMS[ITEM]["value"]
    check("NV5 friends pay less", None not in unit and unit[0] <= unit[1] <= unit[2] and unit[0] < unit[2]
          and all(0 < u <= 2 * value for u in unit),
          "price per unit at the supplier's affection 0.8 / 0.0 / low (catalogue %d): %r" % (value, unit))

    same = []
    for buyer, supplier in ((A, B), (B, A)):
        sim, c = fresh()
        sim.v[supplier].r(buyer)["affection"] = 0.3
        sim.v[buyer].r(supplier)["affection"] = 0.3
        rec, out = placed(sim, c, buyer=buyer, supplier=supplier, keep=6, have=2, spare_stock=5, supplier_keep=1)
        s = (out or {}).get("supply", {})
        same.append((rec and rec["gist"]["qty"], s.get("sent"), s.get("bill")))
    check("NV5 no names", same[0] == same[1] and None not in same[0], "the same state with the roles swapped: %r" % same)


def gb8():
    """GB8: goods complete an order only at its receiver; the bill moves receiver -> supplier; nothing is minted."""
    sim, c = fresh()
    total = purses(c)
    rec, out = placed(sim, c, keep=6, have=2, spare_stock=10)
    s = (out or {}).get("supply", {})
    sent, bill = s.get("sent", 0), s.get("bill", 0)
    before = c.ledger()
    g = c.give(A, {ITEM: sent}) if rec else {}
    fee = c.player_meets(A)["paid"] if rec else 0
    after = c.ledger()
    moved = (after["coins"][B] - before["coins"][B] == bill and before["coins"][A] - after["coins"][A] == bill + fee
             and after["coins"]["player"] - before["coins"]["player"] == fee and fee == rec["fee"]
             and after["stock"][A].get(ITEM, 0) == 2 + sent and after["stock"]["player"].get(ITEM, 0) == 0)
    check("GB8 completed at the receiver", rec is not None and g.get("completed") and g.get("bill_paid") == bill
          and g.get("owed", 0) == 0 and moved and purses(c) == total,
          "sent %d, bill %d, fee %r; give %r; coins conserved %s" % (sent, bill, rec and rec["fee"], g, purses(c) == total))

    sim, c = fresh()
    rec, out = placed(sim, c, keep=6, have=2, spare_stock=10)
    s = (out or {}).get("supply", {})
    c.world(coins={A: 1})
    total = purses(c)
    g = c.give(A, {ITEM: s.get("sent", 0)}) if rec else {}
    owed = [r.get("owed") for r in c.list() if rec and r["id"] == rec["id"]]
    check("GB8 owed", rec is not None and g.get("bill_paid") == 1 and g.get("owed") == s.get("bill", 0) - 1
          and owed == [s.get("bill", 0) - 1] and c.ledger()["coins"][A] == 0 and purses(c) == total,
          "a receiver with 1 coin against a bill of %r: give %r, recorded owed %r" % (s.get("bill"), g, owed))

    third = [v for v in sim.v if v not in (A, B)][0]
    sim, c = fresh()
    rec, out = placed(sim, c, keep=6, have=2, spare_stock=10)
    s = (out or {}).get("supply", {})
    total, coins_a = purses(c), c.ledger()["coins"][A]
    g = c.give(third, {ITEM: s.get("sent", 0)}) if rec else {}
    state = [r["state"] for r in c.list() if rec and r["id"] == rec["id"]]
    check("GB8 astray", rec is not None and not g.get("completed") and g.get("astray") and state == ["astray"]
          and c.ledger()["coins"][A] == coins_a and purses(c) == total,
          "the goods given to someone else: give %r, state %r" % (g, state))

    sim, c = fresh()
    total, done, bad = purses(c), 0, []
    for day in range(10):
        route(sim, c, keep=6, have=0, spare_stock=10)
        rec = c.offer(A)
        if rec and rec["kind"] == "order":
            steps = [lambda: c.accept(rec["id"]), lambda: c.pass_on(rec["id"])]
            for step in steps:
                step()
                if purses(c) != total:
                    bad.append((day, "after accept/pass_on", purses(c)))
            carried = [r.get("carried") or {} for r in c.list() if r["id"] == rec["id"]][0]
            g = c.give(A, carried)
            c.player_meets(A)
            done += bool(g.get("completed"))
        elif rec:
            c.decline(rec["id"])
        sim.run(DAY)
        c.tick()
        led = c.ledger()
        if purses(c) != total or min(led["coins"].values()) < 0:
            bad.append((day, purses(c), led["coins"]))
    check("GB8 nothing minted", not bad and done >= 5, "10 days of orders: %d completed; coin total %d kept: %r" % (done, total, bad))


def nv8():
    """NV8: send or go. Free, bold villagers fetch in person; busy, diligent or timid ones send; never both."""
    life = LIFE["villagers"][A]
    start, end = life["work_hours"]
    at_work = 3 * DAY + int((start + end) / 2 * 60)
    free = 3 * DAY + int(min(end + 1.5, life["bed"] - 2.5) * 60)

    def trial(seed, minute, bravery, diligence):
        sim, c = fresh(seed, minute)
        sim._set("traits", bravery, A, key="bravery")
        sim._set("traits", diligence, A, key="diligence")
        route(sim, c, keep=6, have=0, spare_stock=10)
        c.set_shortage(A, ITEM, 0.6, B)
        sim.run(30)
        went = sim.v[A].activity == "fetch"
        rec = c.consider(A)["offer"]
        sent = bool(rec) and rec["kind"] == "order" and rec["gist"].get("item") == ITEM
        return went, sent, sim, c

    def rates(minute, bravery, diligence):
        go = send = both = 0
        for seed in range(1, 21):
            went, sent, _, _ = trial(seed, minute, bravery, diligence)
            go, send, both = go + went, send + sent, both + (went and sent)
        return go, send, both

    bold_free, timid_free = rates(free, 0.9, 0.5), rates(free, 0.15, 0.5)
    busy = rates(at_work, 0.5, 0.9)
    check("NV8 go", bold_free[0] > timid_free[0] and busy[0] == 0,
          "fetched in person /20: free and bold %d, free and timid %d, at work %d" % (bold_free[0], timid_free[0], busy[0]))
    check("NV8 send", busy[1] > bold_free[1] and timid_free[1] > bold_free[1],
          "sent an order /20: at work and diligent %d, free and timid %d, free and bold %d" % (busy[1], timid_free[1], bold_free[1]))
    check("NV8 never both", bold_free[2] == timid_free[2] == busy[2] == 0,
          "a fetch and an order for the same shortage: %r" % [bold_free[2], timid_free[2], busy[2]])

    result = None
    for seed in range(1, 21):
        went, _, sim, c = trial(seed, free, 0.9, 0.5)
        if went:
            total, coins_b, stock_a = purses(c), c.ledger()["coins"][B], held(c, A)
            sim.run(240)
            led = c.ledger()
            got = led["stock"][A].get(ITEM, 0) - stock_a
            paid = led["coins"][B] - coins_b
            orders = [r for r in c.list() if r["kind"] == "order"]
            result = (got, paid, purses(c) == total, held(c, B), orders)
            break
    check("NV8 the trade in person", result is not None and result[0] > 0 and result[1] > 0 and result[2]
          and result[3] == 10 - result[0] and not result[4],
          "(goods bought, coins paid to the supplier, coins conserved, the supplier's stock, orders made): %r" % (result,))


TESTS = {"gb1": gb1, "gb2": gb2, "gb3": gb3, "gb5": gb5, "gb7": gb7, "gb9": gb9, "gb10": gb10, "gb11": gb11,
         "gb1o": gb1_orders, "nv5": nv5, "gb8": gb8, "nv8": nv8}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=sorted(TESTS))
    ap.add_argument("--trace", action="store_true")
    args = ap.parse_args()
    for name, fn in TESTS.items():
        if args.only and name != args.only:
            continue
        try:
            fn()
        except Exception as error:  # a missing command or file is a failure of that spec, not of the suite
            check(name.upper(), False, "raised %s: %s" % (type(error).__name__, error))
            if args.trace:
                traceback.print_exc()
    passed = sum(ok for _, ok, _ in RESULTS)
    print("\n%d/%d passed" % (passed, len(RESULTS)))
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
