"""Go-between core, headless: spec GB1-GB3, GB5, GB7, GB9-GB11 (docs/NPC_BEHAVIOR_SPEC.md "Go-between").

Written from the design (docs/GO_BETWEEN.md) before the code. It drives the C++ FVillageCommissions through the native
life runner (tools/commissions_client.py; commands in docs/GO_BETWEEN.md §8.1). There is no Python mirror.
Orders (GB8) come with part 2 (GO_BETWEEN §10).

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


TESTS = {"gb1": gb1, "gb2": gb2, "gb3": gb3, "gb5": gb5, "gb7": gb7, "gb9": gb9, "gb10": gb10, "gb11": gb11}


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
