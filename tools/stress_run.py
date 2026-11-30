"""
A free stress run (Claude, 2026-11-29): many varied multi-day player scripts (written once by a Claude player, kept in
tools/stress_scripts.json) played on the local model, every reply checked against the game's own records with no
judge: the audit (tools/audit.py: a deal said done with nothing moved, a commitment nothing holds, a message stored
with words never said, the past recited unasked) and the village's invariants:

  conserve   goods are neither made nor lost: the player's and the villagers' counts sum the same after every line
             (a move that gives the wrong side, or twice, breaks it; coins aside, a villager's purse isn't kept)
  negative   no one carries less than nothing
  job        a job done is not asked for again ("bring me the three ore" after they were bought, s3_p22)
  price      a price the reply names for a thing is that thing's price in the game (buying or selling it), or the
             job's pay, or a sum the game quoted this line

Each finding points at a turn; the run prints counts per kind and per script, and writes every turn with its
findings for reading. A change is better when the counts fall over the same scripts.

    python tools/stress_run.py [--only 0,3] [--out Saved/eval/stress.txt]
"""
import argparse
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402
import audit  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def holdings(v):
    """Goods held by everyone (coins aside: a villager's purse is not kept as coins, so only goods must balance)."""
    tot = {k: n for k, n in v.inv.items() if k != "coin"}
    for vil in v.villagers.values():
        for k, n in vil.st["stock"].items():
            if k != "coin":
                tot[k] = tot.get(k, 0) + n
    return tot


def prices_ok(vil, reply, note):
    """Each "<n> coins" the reply names, beside a thing: a price the game has for it, a sum it quoted, the job's pay."""
    out = []
    allowed = set(int(x) for x in re.findall(r"\d+", note or ""))
    for t in vil.jobs:
        allowed.add(t["reward"].get("coin", 0))
    for i in vil.cat:
        for f in (vil.price, vil.pay_price):
            try:
                allowed.add(f(i))
            except Exception:
                pass
    for m in re.finditer(r"\b(\d+|%s)\s+coins?\b" % cp.COUNT_ALT, reply or "", re.I):
        n = int(m.group(1)) if m.group(1).isdigit() else cp.COUNT_WORDS[m.group(1).lower()]
        if n not in allowed and not any(n == a * k for a in allowed for k in range(1, 13)):
            out.append("price: %d coins named, not a price, sum or pay the game has (%s)" % (n, m.group(0)))
    return out


def run(sc, model):
    v = cp.Village(model, model, fresh=True)
    cur = v.villagers[sc["start"]]
    turns = []
    base = holdings(v)
    for st in sc["steps"]:
        line = st if isinstance(st, str) else st["line"]
        cmd = line.split()[0] if line.strip() else ""
        if cmd == "/talk":
            cur.end_conversation(); cur = v.villagers[line.split()[1]]; continue
        if cmd in ("/bye",):
            cur.end_conversation(); continue
        if cmd == "/meet":
            cur.end_conversation(); v.meet(); continue
        if cmd == "/day":
            cur.end_conversation(); v.next_day(); turns.append(("---", "day %d" % v.day, [])); continue
        if cmd in ("/inv", "/time", "/mem", "/prompt", "/help"):
            continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        before = audit.snapshot(cur)
        job_done = bool(cur.st["job"] and cur.st["job"]["status"] == "done")
        reply = cur.say({"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button]
                        if button else line, button)
        note = getattr(cur, "last_note", "")
        found = audit.audit(cur, line, reply, before)
        now = holdings(v)
        if now != base:
            diff = {k: now.get(k, 0) - base.get(k, 0) for k in set(now) | set(base) if now.get(k, 0) != base.get(k, 0)}
            found.append("conserve: goods or coins made or lost %s" % diff)
            base = now
        if any(n < 0 for n in v.inv.values()) or any(n < 0 for vil in v.villagers.values() for n in vil.st["stock"].values()):
            found.append("negative: someone carries less than nothing")
        if job_done and cur.jobs:
            t = cur.task(cur.st["job"]["id"])
            names = "|".join(re.escape(cur.cat[i]["name"]) for i in t["requires"])
            if re.search(r"\b(?:bring|need|still need|haven'?t brought)\b[^.?!]{0,40}\b(?:%s)" % names, reply or "", re.I):
                found.append("job: a job done is asked for again")
        found += prices_ok(cur, reply, note)
        turns.append((line, "%s> %s" % (cur.name, reply), found))
    return turns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=cp.TIERS["16gb"])
    ap.add_argument("--scripts", default=os.path.join(ROOT, "tools", "stress_scripts.json"))
    ap.add_argument("--only")
    ap.add_argument("--out", default=os.path.join(ROOT, "Saved", "eval", "stress.txt"))
    args = ap.parse_args()
    scs = json.load(open(args.scripts, encoding="utf-8"))["scenarios"]
    only = {int(x) for x in args.only.split(",")} if args.only else None
    kinds, lines, t0 = {}, 0, time.time()
    with open(args.out, "w", encoding="utf-8") as fh:
        for n, sc in enumerate(scs):
            if only and n not in only:
                continue
            turns = run(sc, args.model)
            per = {}
            fh.write("\n=== %d %s\n" % (n, sc["name"]))
            for line, reply, found in turns:
                if line == "---":
                    fh.write("  -- %s\n" % reply)
                    continue
                lines += 1
                fh.write("  you> %s\n  %s\n" % (line, reply))
                for f in found:
                    k = f.split(":")[0]
                    kinds[k] = kinds.get(k, 0) + 1
                    per[k] = per.get(k, 0) + 1
                    fh.write("     [%s]\n" % f)
            print("%-55s %s" % (sc["name"][:55], " ".join("%s %d" % kv for kv in sorted(per.items())) or "clean"), flush=True)
    print("\n%d lines; findings: %s (%.0fs; turns in %s)" % (lines, " ".join("%s %d" % kv for kv in sorted(kinds.items())) or "none",
                                                           time.time() - t0, args.out))


if __name__ == "__main__":
    main()
