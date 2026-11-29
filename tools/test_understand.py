"""
Does step 1 (understand.py) read the owner's real lines right? (Claude, 2026-11-26; cases: tools/understand_cases.json.)
Local only, no API cost.

    python tools/test_understand.py                       # the default model
    python tools/test_understand.py --model qwen3.5:9b-q4_K_M --only 31,33
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from understand import World, find_name, understand  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")


def alts(x):
    return [a.strip().lower() for a in (x if isinstance(x, list) else [x])]


def has(text, spec):
    """spec 'a|b' : text contains a or b."""
    return any(p in (text or "").lower() for p in spec.lower().split("|"))


def grade(c, u):
    bad = []
    # statement, answer and reaction drive the same behaviour (a reply; agrees is its own field), so they count as one;
    # a request is judged by its type, so a request kind may also read as a question
    says = {"statement", "answer", "reaction"}
    want = set(alts(c.get("kind", [])))
    if want & says:
        want |= says
    if c.get("request", {}).get("type") not in (None, "none") and u["request"]["type"] in alts(c["request"]["type"]):
        want |= {"request", "question"}
    if "kind" in c and u["kind"] not in want:
        bad.append("kind %s (want %s)" % (u["kind"], "/".join(alts(c["kind"]))))
    if "name" in c:
        want = (c["name"] or "").lower()
        if u["name"].lower() != want:
            bad.append("name %r (want %r)" % (u["name"], c["name"]))
    elif u["name"]:
        bad.append("name %r (want none)" % u["name"])
    req = c.get("request")
    if req:
        if u["request"]["type"] not in alts(req["type"]):
            bad.append("request %s (want %s)" % (u["request"]["type"], "/".join(alts(req["type"]))))
        else:
            for k in ("target", "content"):
                if k in req and not has(u["request"][k], req[k]):
                    bad.append("request %s %r (want %s)" % (k, u["request"][k], req[k]))
    elif u["request"]["type"] not in ("none",) and c.get("kind") not in ("request",) and "request" not in alts(c.get("kind", "")):
        bad.append("request %s (want none)" % u["request"]["type"])
    if "agrees" in c and u["agrees"] != c["agrees"]:
        bad.append("agrees %s (want %s)" % (u["agrees"], c["agrees"]))
    elif "agrees" not in c and u["agrees"] != "none" and c.get("kind") != "answer":
        bad.append("agrees %s (want none)" % u["agrees"])
    if "toward" in c:
        if u["toward"] not in alts(c["toward"]):
            bad.append("toward %s (want %s)" % (u["toward"], "/".join(alts(c["toward"]))))
    elif u["toward"] in ("insult", "apology"):
        bad.append("toward %s (want none)" % u["toward"])
    for slot, val in c.get("facts", []):
        if not any(has(f["slot"], slot) and has(f["value"], val) for f in u["facts"]):
            bad.append("fact %s~%s missing (got %s)" % (slot, val, u["facts"]))
    for m in c.get("meaning", []):
        if not has(u["meaning"], m):
            bad.append("meaning lacks %s" % m)
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="qwen3:4b-instruct-2507-q4_K_M")
    ap.add_argument("--only", help="case numbers, e.g. 3,31")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--cases", default="understand_cases.json")
    args = ap.parse_args()
    cases = json.load(open(os.path.join(ROOT, "tools", args.cases), encoding="utf-8"))["cases"]
    world = World()
    only = {int(x) for x in args.only.split(",")} if args.only else None
    fails, t0 = 0, time.time()
    for i, c in enumerate(cases):
        if only and i not in only:
            continue
        pname = None
        for who, t in c["ctx"]:
            if who == "player" and find_name(t):
                pname = find_name(t)
        u = understand(c["line"], [tuple(x) for x in c["ctx"]], c["v"], world, pname, c.get("offer"), model=args.model)
        bad = grade(c, u)
        if bad:
            fails += 1
            print("FAIL %2d %-45s %s\n        meaning: %s%s" % (i, json.dumps(c["line"], ensure_ascii=False)[:45], "; ".join(bad), u["meaning"],
                                                         ("\n        checks: " + "; ".join(u["notes"])) if u["notes"] else ""))
        elif not args.quiet:
            print("ok   %2d %-45s %s" % (i, json.dumps(c["line"], ensure_ascii=False)[:45], u["meaning"][:90]))
    n = len(only) if only else len(cases)
    print("\n%d/%d right (%s), %.1fs per line" % (n - fails, n, args.model, (time.time() - t0) / max(1, n)))


if __name__ == "__main__":
    main()
