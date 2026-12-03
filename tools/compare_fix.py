"""tools/compare_fix.py (Claude, 2026-12-02): a fix measured on the turns it was meant for, and on the turns it must
not spoil. Each reply a blind player tagged (tools/tag_table.py rows, sorted by cause in a causes file) is matched by
the player's own line to the same line replayed through the changed game (tools/replay_session.py output), and the
old note and reply are set beside the new ones.

    python tools/compare_fix.py <tagged.jsonl> <causes.json> <replay dir> [--causes S1,S5] [--ok]

--ok lists the turns the player tagged ok whose note changed (the ones to read for harm). No judge: the reading is done
by a person (or the agent) from what this prints; counts are of notes that changed or still carry the fault's mark."""
import argparse
import glob
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def norm(s):
    # ascii only: the blind rounds' records hold mangled dashes ("â€”") the replays don't
    return re.sub(r"[\W_]+", " ", re.sub(r"[^\x00-\x7f]+", " ", (s or "").lower())).strip()


def replay_turns(path):
    out, cur = [], None
    for l in open(path, encoding="utf-8"):
        m = re.match(r"\s*\d+\.\s+you>\s?(.*)", l)
        if m:
            cur = {"line": m.group(1).strip(), "reply": "", "note": ""}
            out.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"\s+\[decided: (.*)\]\s*$", l)
        if m:
            cur["note"] = m.group(1)
            continue
        m = re.match(r"\s+(?:Garrick|Elder Maren)>\s?(.*)", l)
        if m and not cur["reply"]:
            cur["reply"] = m.group(1).strip()
    return out


ap = argparse.ArgumentParser()
ap.add_argument("tagged")
ap.add_argument("causes")
ap.add_argument("replays")
ap.add_argument("--causes", dest="only", default="")
ap.add_argument("--ok", action="store_true")
a = ap.parse_args()
rows = [json.loads(l) for l in open(a.tagged, encoding="utf-8")]
causes = json.load(open(a.causes, encoding="utf-8"))
replays = {os.path.basename(p)[3:-4]: replay_turns(p) for p in glob.glob(os.path.join(a.replays, "rp_*.txt"))}


def find(rnd, line):
    key = norm(line)[:60]
    return next((t for t in replays.get(rnd, []) if norm(t["line"]).startswith(key)), None)


if a.ok:
    changed = same = missing = 0
    for r in rows:
        if r["tag"] != "ok":
            continue
        t = find(r["round"], r["line"])
        if not t:
            missing += 1
            continue
        if norm(t["note"]) == norm(r["note"]):
            same += 1
            continue
        changed += 1
        print("== %s turn %d (ok before)" % (r["round"], r["turn"]))
        print("LINE:", r["line"][:200])
        print("OLD N:", r["note"][:220])
        print("NEW N:", t["note"][:220])
        print("OLD R:", r["reply"][:200])
        print("NEW R:", t["reply"][:200])
    print("ok turns: note same %d, changed %d, not replayed %d" % (same, changed, missing))
    sys.exit()
for k, items in causes.items():
    if a.only and k.split()[0] not in a.only.split(","):
        continue
    print("#" * 20, k)
    for it in items:
        t = find(it["round"], it["line"])
        r = next((x for x in rows if x["round"] == it["round"] and x["turn"] == it["turn"]), {})
        print("== %s turn %d [%s]" % (it["round"], it["turn"], it["tag"]))
        print("LINE:", it["line"][:200])
        if not t:
            print("   (not replayed)")
            continue
        print("OLD N:", (r.get("note") or "")[:220])
        print("NEW N:", t["note"][:220])
        print("OLD R:", it["reply"][:160])
        print("NEW R:", t["reply"][:200])
