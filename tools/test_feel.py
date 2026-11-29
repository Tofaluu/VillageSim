"""
Whole-system feel scenarios (Claude, 2026-11-26): tools/feel_cases.json, each run several times (replies vary; one run
proves nothing). Local only, no API cost. Uses a separate state file, so the owner's prototype village is untouched.

    python tools/test_feel.py                 # every scenario, 3 runs each
    python tools/test_feel.py --runs 5 --only 0,4 --show
    python tools/test_feel.py --cases all --covers trade,job    # only what a change touches, across every feel_*.json
"""
import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402

ROOT = cp.ROOT
cp.STATE = os.path.join(ROOT, "Saved", "proto", "test_village.json")
sys.stdout.reconfigure(encoding="utf-8")

# game wording that must never reach the player
LEAKS = re.compile(r"\bthe traveller\b|\bwhat just happened\b|\bthey mean:|\(they |\bnote:|JUST NOW")


# what part of the game a scenario exercises, read from its lines (a scenario may also list its own "covers")
COVERS = [
    ("trade", r"\b(?:buy|sell|price|how much|deal|nails|horseshoe|dagger|lumps?|ore|coins?)\b|/accept"),
    ("job", r"\b(?:work|job|herbs?|errand|help)\b|/give|/decline"),
    ("message", r"\b(?:tell|pass|message|let the|let him|let her)\b|/meet"),
    ("name", r"\b(?:my name|call me|i'?m [a-z]+|name'?s)\b"),
    ("memory", r"/day|\b(?:remember|yesterday|again|earlier|before)\b"),
    ("plan", r"\b(?:tomorrow|come with|walk with|go with)\b"),
    ("gift", r"\b(?:have a|here,|would you like one|gift|brought)\b"),
    ("voice", r"\b(?:times|bro|flake|how long|npc|pretend|ghost|real|what\?|huh)\b"),
    ("social", r"\b(?:sorry|useless|idiot|stupid|thanks|insult|rude|secret|quiet|brother|sister|lost)\b"),
]


def covers(sc):
    text = " ".join((x if isinstance(x, str) else x["line"]) for x in sc["steps"]).lower()
    return set(sc.get("covers") or [k for k, rx in COVERS if re.search(rx, text)])


def run(sc, args):
    v = cp.Village(args.model, args.understand_model or args.model, fresh=True, full_memory=args.full_memory)
    cur = v.villagers[sc["start"]]
    fails, log = [], []
    for i, st in enumerate(sc["steps"]):
        st = {"line": st} if isinstance(st, str) else st
        line = st["line"]
        cmd = line.split()[0]
        if cmd == "/talk":
            cur.end_conversation(); cur = v.villagers[line.split()[1]]; continue
        if cmd == "/bye":
            cur.end_conversation(); continue
        if cmd == "/meet":
            cur.end_conversation(); v.meet(); continue
        if cmd == "/day":
            cur.end_conversation(); v.next_day(); continue
        if cmd == "/time":  # the time of day moves on (plans are kept at their hour)
            v.state["period"] = (v.period + 1) % len(cp.PERIODS); continue
        if cmd == "/inv":
            continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        reply = cur.say({"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button]
                        if button else line, button)
        note = cur.last["note"]
        log.append("  you> %s\n  %s> %s%s" % (line, cur.name, reply, ("\n      [%s]" % note) if note and args.show else ""))
        bad = []
        if st.get("expect") and not re.search(st["expect"], reply, re.I):
            bad.append("reply lacks /%s/" % st["expect"])
        if st.get("not") and re.search(st["not"], reply, re.I):
            bad.append("reply has /%s/" % st["not"])
        if st.get("note") and not re.search(st["note"], note or "", re.I):
            bad.append("decision lacks /%s/ (got %r)" % (st["note"], note))
        if st.get("nonote") and re.search(st["nonote"], note or "", re.I):
            bad.append("decision has /%s/ (got %r)" % (st["nonote"], note))
        for item, n in (st.get("inv") or {}).items():
            if v.inv.get(item, 0) not in (n if isinstance(n, list) else [n]):
                bad.append("player carries %d %s, should be %d" % (v.inv.get(item, 0), item, n))
        if LEAKS.search(reply):
            bad.append("leak: %s" % LEAKS.search(reply).group(0))
        if bad:
            fails.append((i, line, reply, bad))
    return fails, log


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=cp.TIERS["16gb"])
    ap.add_argument("--understand-model")
    ap.add_argument("--full-memory", action="store_true", help="everything between them in every prompt (see chat_proto)")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--only")
    ap.add_argument("--show", action="store_true", help="print every conversation")
    ap.add_argument("--cases", default="feel_cases.json", help="a file, or 'all' for every feel_*.json")
    ap.add_argument("--covers", help="only scenarios that cover any of these parts, e.g. trade,message (see each "
                                     "scenario's 'covers'): run what a change touches, all only when it touches everything")
    args = ap.parse_args()
    files = sorted(f for f in os.listdir(os.path.join(ROOT, "tools")) if f.startswith("feel_") and f.endswith(".json")) \
        if args.cases == "all" else [args.cases]
    scs = [s for f in files for s in json.load(open(os.path.join(ROOT, "tools", f), encoding="utf-8"))["scenarios"]]
    only = {int(x) for x in args.only.split(",")} if args.only else None
    if args.covers:
        want = set(args.covers.split(","))
        only = {n for n, s in enumerate(scs) if want & covers(s)} & (only or set(range(len(scs))))
    total = ok = 0
    t0 = time.time()
    for n, sc in enumerate(scs):
        if only and n not in only:
            continue
        checks = sum(1 for s in sc["steps"] if not (s if isinstance(s, str) else s["line"]).startswith("/") or
                     (s if isinstance(s, str) else s["line"]) in ("/give", "/accept", "/decline"))
        per = {}
        for r in range(args.runs):
            fails, log = run(sc, args)
            if args.show:
                print("--- %s, run %d\n%s" % (sc["name"], r + 1, "\n".join(log)))
            for i, line, reply, bad in fails:
                per.setdefault((i, line), []).append((reply, bad))
            total += checks
            ok += checks - len(fails)
        print("%-50s %d/%d lines right" % (sc["name"][:50], args.runs * checks - sum(len(x) for x in per.values()), args.runs * checks))
        for (i, line), xs in sorted(per.items()):
            print("    %d/%d wrong: %r" % (len(xs), args.runs, line))
            for reply, bad in xs:
                print("        %s  <- %s" % (reply, "; ".join(bad)))
    print("\n%d/%d lines right over %d run(s), %.0fs" % (ok, total, args.runs, time.time() - t0))


if __name__ == "__main__":
    main()
