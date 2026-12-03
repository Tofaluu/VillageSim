"""tools/tag_table.py (Claude, 2026-12-02): every reply a blind player tagged, beside the game's record of that turn.

    python tools/tag_table.py <report.md> <turns.jsonl> <round name> >> table.jsonl

One row per tagged reply: tag (ok / slip / wrong), the player's line, the game's note, the reply, and the player's own
words next to the tag if any (the report's comment). No judgement here: sorting the rows by cause is done by reading
them. Reports lay tags out in several ways (same line as the reply, or alone on the line below); a reply quoted twice
(transcript and summary) is kept once, with the comments of both."""
import json, re, sys

sys.stdout.reconfigure(encoding="utf-8")
rep, turns, name = sys.argv[1], sys.argv[2], sys.argv[3]
rows = [json.loads(l) for l in open(turns, encoding="utf-8")]
lines = open(rep, encoding="utf-8").read().splitlines()
SPEAKER = re.compile(r"(?:Garrick|Elder Maren|Maren)\s*(?:>|:\*\*|:)\s*(?:\*\*)?\s*(.+)")  # "Garrick> ..." or "**Garrick:** ..."
TAG = re.compile(r"`?\[(ok|slip|wrong)\]`?", re.I)


def norm(s):
    return re.sub(r"\W+", " ", (s or "").lower()).strip()


def split(l):
    m = SPEAKER.search(l)
    if not m:
        return None, ""
    body = m.group(1)
    t = TAG.search(body)
    reply = body[:t.start()] if t else body
    comment = body[t.end():] if t else ""
    reply = re.sub(r"`?\[(?:Accept|Decline|Give)\]`?", "", reply).replace("**", "").replace("`", "").strip()
    return reply, comment.strip(" -—:()*`")


found = {}
for i, l in enumerate(lines):
    t = TAG.search(l)
    if not t or re.search(r"tag counts|^\s*[-*]\s*`?\[(?:ok|slip|wrong)\]`?\s*:|\d+\s*`?\[(?:ok|slip|wrong)\]", l, re.I):
        continue
    reply, comment = split(l)
    j = i - 1
    while not reply and j >= 0 and i - j <= 4:  # the tag alone below its reply
        reply, _ = split(lines[j])
        comment = TAG.sub("", l).strip(" -—:()*`")
        j -= 1
    if not reply:
        continue
    key = norm(reply)[:40]
    hit = next((k for k, r in enumerate(rows) if norm(r["reply"]).startswith(key[:30])), None)
    if hit is None:
        hit = next((k for k, r in enumerate(rows) if key[:25] and key[:25] in norm(r["reply"])), None)
    if hit is None:
        continue
    e = found.setdefault(hit, {"round": name, "turn": hit, "tag": t.group(1).lower(), "comment": []})
    if comment and comment not in e["comment"]:
        e["comment"].append(comment[:300])
    if t.group(1).lower() == "wrong":  # a reply tagged twice keeps its worse tag
        e["tag"] = "wrong"
    elif t.group(1).lower() == "slip" and e["tag"] == "ok":
        e["tag"] = "slip"
for k in sorted(found):
    e, r = found[k], rows[k]
    e.update(villager=r.get("villager") or r.get("vid") or "", line=r["line"], note=r.get("note") or "", reply=r["reply"])
    print(json.dumps(e, ensure_ascii=False))
print("%s: %d tagged replies matched of %d turns" % (name, len(found), len(rows)), file=sys.stderr)
