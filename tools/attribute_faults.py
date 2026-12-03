"""tools/attribute_faults.py (Claude, 2026-12-02; the owner's rule: base fixes on results). Each reply a blind player tagged [wrong], beside the game's note for that turn: was the note itself wrong (system) or
did the writer misstate a right note (writer)? Usage: attribute.py <report.md> <turns.jsonl>

Reports lay the tag out in several ways (same line, '**Garrick>** ... `[wrong]`', or '[wrong]' alone on the line after
the reply): the reply is the villager line holding the tag, else the nearest villager line above it."""
import json, re, sys
sys.stdout.reconfigure(encoding="utf-8")
rep, turns = sys.argv[1], sys.argv[2]
rows = [json.loads(l) for l in open(turns, encoding="utf-8")]
lines = open(rep, encoding="utf-8").read().splitlines()
SPEAKER = re.compile(r"(?:Garrick|Elder Maren|Maren)\s*>\s*(?:\*\*)?\s*(.+)")


def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def reply_text(l):
    m = SPEAKER.search(l)
    if not m:
        return None
    t = re.sub(r"`?\[(?:wrong|ok|slip)\]`?.*$", "", m.group(1), flags=re.I)
    return t.replace("**", "").replace("`", "").strip()


wrongs = []
for i, l in enumerate(lines):
    if not re.search(r"\[wrong\]", l, re.I) or re.search(r"tag counts|^\s*-\s*`?\[wrong\]`?\s*:", l, re.I):
        continue
    t = reply_text(l)
    j = i - 1
    while not t and j >= 0 and i - j <= 4:  # the tag alone below its reply
        t = reply_text(lines[j])
        j -= 1
    if t:
        wrongs.append(t)
seen, found, missing = set(), 0, 0
for w in wrongs:
    key = norm(w)[:40]
    if not key or key in seen:
        continue
    seen.add(key)
    hit = next((r for r in rows if norm(r["reply"]).startswith(key[:30])), None) or \
        next((r for r in rows if key[:25] in norm(r["reply"])), None)
    if not hit:
        missing += 1
        print("? (no turn found):", w[:120])
        continue
    found += 1
    print("LINE :", hit["line"][:160])
    print("NOTE :", (hit["note"] or "(none)")[:330])
    print("REPLY:", hit["reply"][:200])
    print("-" * 60)
print("matched %d wrong replies, %d not found" % (found, missing))
