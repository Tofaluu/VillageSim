"""
Game rules that need no model, checked headless (each row is written from the spec before the code; see
docs/NPC_BEHAVIOR_SPEC.md). Run: python tools/test_rules.py   (about a second; exit status 1 on any failure)

  T14  a job's items may be brought in parts: they add up, and the job completes when all are in
  F7   what the game counts from the judge follows the judge's own reading (sarcasm, rudeness without anything rude)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import village_prompts as vp  # noqa: E402
import village_quests as vq  # noqa: E402
import village_world as w  # noqa: E402

FAILS = []


def check(spec, ok, detail):
    print("%s %-5s %s" % ("PASS" if ok else "FAIL", spec, detail))
    if not ok:
        FAILS.append(spec)


def hand_over(q, inv, npc, items, trust=0):
    """The player hands items over with the give button (the game moves them first, then resolves)."""
    gift = w.make_gift(items, inv)
    if gift["verified"]:
        for it, n in items:
            w.transfer(inv, "player", npc, it, n)
    return q.handle_action(npc, "give", trust, gift, items)


def t14():
    inv = w.new_inventories()
    inv["player"]["iron_ore"] = 3
    q = vq.Quests(inv)
    q.handle_action("blacksmith", "ask_work", 0, w.make_gift([], inv))
    q.handle_action("blacksmith", "accept", 0, w.make_gift([], inv))
    task = q.active_task("blacksmith")
    coins0 = w.count(inv, "player", "coin")
    first = hand_over(q, inv, "blacksmith", [("iron_ore", 1)])
    mid_active = q.active_task("blacksmith") is not None
    mid_coins = w.count(inv, "player", "coin")
    second = hand_over(q, inv, "blacksmith", [("iron_ore", 2)])
    ok = (task is not None and first["event"] == "delivered" and "2" in first["notes"] and mid_active and mid_coins == coins0
          and first["trust_delta"] == 0 and second["event"] == "completed" and q.status.get(task["id"]) == "done"
          and w.count(inv, "player", "coin") == coins0 + task["reward"]["coin"])
    # something the job does not need is a gift as before, and counts for nothing
    inv2 = w.new_inventories()
    inv2["player"]["iron_ore"] = 3
    q2 = vq.Quests(inv2)
    q2.handle_action("blacksmith", "ask_work", 0, w.make_gift([], inv2))
    q2.handle_action("blacksmith", "accept", 0, w.make_gift([], inv2))
    other = hand_over(q2, inv2, "blacksmith", [("bread", 1)])
    ok2 = other["event"] != "delivered" and not q2.progress.get(task["id"]) if hasattr(q2, "progress") else False
    check("T14", ok and ok2, "1 of 3 ore: event %r, notes %r, task still open %s, coins %d -> %d; 2 more: event %r, status %r, coins %d; "
                             "bread: event %r" % (first["event"], first["notes"][:90], mid_active, coins0, mid_coins, second["event"],
                                                  q.status.get(task["id"]) if task else None, w.count(inv, "player", "coin"), other["event"]))


def t15():
    # Assert state and transactions, not a particular model sentence or the production guard's verdict.
    for item, npc in [("bread", "elder"), ("horseshoe", "blacksmith")]:
        for follow in ["ill take four, how much?", "I'll take 4", "I will take four"]:
            inv = w.new_inventories()
            inv[npc][item] = 4
            inv["player"]["coin"] = 100
            before = w.count(inv, "player", item)
            q = vq.Quests(inv)
            gift = w.make_gift([], inv)
            first = q.handle(npc, "can I buy 5 " + item, 0, gift)
            mid = q.handle(npc, follow, 0, gift)
            quoted = dict(q.pending.get(npc, {}))
            unmoved = w.count(inv, "player", item) == before and w.count(inv, "player", "coin") == 100
            # A price question repeats the quote; a matching unqualified acceptance completes it.
            final = q.handle(npc, "deal", 0, gift) if "?" in follow else mid
            want = w.CATALOGUE[item]["value"] * 4
            check("T15", first["event"] == "quoted" and first["price"] == want
                  and final["event"] == "traded" and w.count(inv, "player", item) == before + 4
                  and w.count(inv, "player", "coin") == 100 - want
                  and ("?" not in follow or (mid["event"] == "quoted" and unmoved and quoted.get("qty") == 4)),
                  "%s: request beyond stock then %r -> %s/%s/%s" % (item, follow, first["event"], mid["event"], final["event"]))
    inv = w.new_inventories()
    inv["player"]["coin"] = 100
    q = vq.Quests(inv)
    gift = w.make_gift([], inv)
    q.handle("elder", "buy 3 bread", 0, gift)
    changed = q.handle("elder", "ill take 2", 0, gift)
    pending = dict(q.pending.get("elder", {}))
    unrelated = q.handle("blacksmith", "ill take 2", 0, gift)
    no_context = vq.Quests(w.new_inventories()).handle("elder", "ill take 2", 0, gift)
    check("T15", changed["event"] == "quoted" and pending.get("qty") == 2
          and pending.get("price") == 4 and w.count(inv, "player", "coin") == 100
          and not unrelated["event"] and not no_context["event"],
          "changed quantity requires confirmation; missing/cross-villager context never guesses an item")


def f7():
    def read(sentiment, act, judgement):
        return vp.judge_counts({"sentiment": sentiment, "act": act, "about": "nothing", "judgement": judgement})
    cases = [  # (judge's reply) -> what the game must count
        (("rude", "question", "blames"), ("neutral", "neither")),       # a sincere question is not rude, even if it questions them
        (("rude", "request", "neither"), ("neutral", "neither")),
        (("rude", "apology", "blames"), ("neutral", "neither")),
        (("rude", "insult", "blames"), ("rude", "blames")),             # an insult is rude
        (("rude", "accusation", "blames"), ("rude", "blames")),
        (("rude", "compliment", "praises"), ("rude", "neither")),       # sarcasm: hostile, the praise not counted
        (("rude", "compliment", "neither"), ("rude", "neither")),       # a hostile compliment is sarcasm, not a misreading
        (("threatening", "request", "blames"), ("threatening", "blames")),  # a threat inside a request stands
        (("threatening", "request", "neither"), ("neutral", "neither")),
        (("threatening", "threat", "neither"), ("threatening", "neither")),
        (("kind", "question", "praises"), ("kind", "praises")),         # friendly readings are left alone
        (("neutral", "question", "blames"), ("neutral", "blames")),
    ]
    bad = [(c, read(*c), want) for c, want in cases if read(*c) != want]
    check("F7", not bad, "%d cases; wrong: %s" % (len(cases), bad))


def main():
    t14()
    t15()
    f7()
    print("\n%d failed: %s" % (len(FAILS), ", ".join(FAILS)) if FAILS else "\nall passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
