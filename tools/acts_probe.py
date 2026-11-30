"""
Measure the model's reading of lines against the open record (tools/dialogue_state.py) before it drives anything
(Claude, 2026-11-29). Each probe plays its steps through the game as it is (setting up offers, jobs, messages), then
reads the probe line both ways: the new reading's acts, checked by code, against what a person would mean (expect: a
list of {does, item kind?, kind?}); the old routing's note is printed beside it for comparison.

    python tools/acts_probe.py [--model nemotron-3.5-bolt:e4b] [--only 0,3] [--show]
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402
import dialogue_state as ds  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def matches(acts, items, want):
    """Each wanted act is among the acts read: the same does, on an item of the wanted kind (or none), of the wanted
    new kind."""
    left = list(acts)
    for w in want:
        hit = None
        for a in left:
            if a["does"] not in (w["does"] if isinstance(w["does"], list) else [w["does"]]):
                continue
            if "on" in w:
                kind = items[a["item"] - 1][1][0] if a.get("item") else None
                if kind != w["on"]:
                    continue
            if "kind" in w and a.get("kind") != w["kind"]:
                continue
            hit = a
            break
        if not hit:
            return False
        left.remove(hit)
    # strict (2026-11-30): an extra act that would change the game is a misreading too (the reading had re-read the
    # earlier talk and added "asks about work", which offered the job again; lenient scoring hid it). Extra talk and
    # past questions do no harm.
    return not any(a["does"] not in ("talk", "ask_past") for a in left)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=cp.TIERS["16gb"])
    ap.add_argument("--reader", help="a model that only reads (e.g. village-reader); the game's steps play on --model")
    ap.add_argument("--cases", default=os.path.join(ROOT, "tools", "acts_cases.json"))
    ap.add_argument("--only")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--old", action="store_true", help="also play the line through the current routing and print its decision")
    args = ap.parse_args()
    cases = json.load(open(args.cases, encoding="utf-8"))["cases"]
    only = {int(x) for x in args.only.split(",")} if args.only else None
    ok = 0
    for n, c in enumerate(cases):
        if only and n not in only:
            continue
        v = cp.Village(args.model, args.model, fresh=True)
        cur = v.villagers[c["start"]]
        for s in c["steps"]:
            if s.startswith("/talk"):
                cur.end_conversation(); cur = v.villagers[s.split()[1]]; continue
            if s == "/day":
                cur.end_conversation(); v.next_day(); continue
            if s == "/meet":
                cur.end_conversation(); v.meet(); continue
            cur.say(s)
        items, acts = ds.read_acts(cur, c["line"], args.reader or args.model)
        good = matches(acts, items, c["expect"])
        if args.old:
            cur.say(c["line"])
            print("      old:  %s" % (getattr(cur, "last_note", "") or "(no decision)")[:220])
        ok += good
        print("%s %-60s %s" % ("ok  " if good else "MISS", c["name"][:60],
                               "" if good else "got %s" % [(a["does"], a.get("item"), a.get("kind")) for a in acts]))
        if args.show or not good:
            print("      open: %s" % ds.render(items).replace("\n", " | "))
            print("      line: %s" % c["line"])
            for a in acts:
                print("      act:  %s" % {k: a[k] for k in ("item", "does", "kind", "thing", "qty", "coins", "about", "checks") if a.get(k) not in (None, "", [])})
    print("\n%d/%d read as a person means" % (ok, len(cases) if not only else len(only)))


if __name__ == "__main__":
    main()
