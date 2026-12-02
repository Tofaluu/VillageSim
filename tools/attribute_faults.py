"""tools/attribute_faults.py (Claude, 2026-12-02; the owner's rule: base fixes on results). Each reply a blind player tagged [wrong], beside the game's note for that turn: was the note itself wrong (system) or
did the writer misstate a right note (writer)? Usage: attribute.py <report.md> <turns.jsonl>"""
import json, re, sys
rep, turns = sys.argv[1], sys.argv[2]
rows = [json.loads(l) for l in open(turns, encoding="utf-8")]
text = open(rep, encoding="utf-8").read()
wrongs = []
for l in text.splitlines():
    if re.search(r"\[wrong\]", l, re.I):
        m = re.search(r"(?:Garrick|Elder Maren|Maren)>\s*(.+?)(?:`|\*\*|\s+\[wrong\]|$)", l)
        if m:
            wrongs.append(m.group(1).strip()[:60])
seen = set()
for w in wrongs:
    key = re.sub(r"\W+", " ", w.lower())[:40]
    if key in seen:
        continue
    seen.add(key)
    hit = next((r for r in rows if re.sub(r"\W+", " ", (r["reply"] or "").lower()).startswith(key[:30])), None)
    if not hit:
        print("? (no turn found):", w)
        continue
    print("LINE :", hit["line"][:160])
    print("NOTE :", (hit["note"] or "(none)")[:330])
    print("REPLY:", hit["reply"][:200])
    print("-" * 60)
