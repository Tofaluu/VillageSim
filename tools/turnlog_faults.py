"""
Sort blind-round tagged replies by likely fault using the game's per-turn log.

    python tools/turnlog_faults.py <round folder> [more folders] [--slips]

Each folder must contain turns.jsonl and report.md. No model is used.
"""
import argparse
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import replay_session as replay  # noqa: E402


def transcript_rows(report_path):
    """Return tagged villager rows paired with the nearest preceding player row."""
    text = open(report_path, encoding="utf-8").read()
    heads = [m.start() for m in re.finditer(r"(?im)^#+[^\n]*transcript[^\n]*$", text)]
    if heads:
        text = text[heads[-1]:]
    rows = []
    for raw in text.splitlines():
        m = replay.LABEL.match(raw)
        if m:
            rows.append((m.group(1).strip(), m.group(2).strip(), raw))
    counts = {}
    for (speaker, _, raw), (next_speaker, _, next_raw) in zip(rows, rows[1:]):
        if not replay.TAG.search(raw) and replay.TAG.search(next_raw) and speaker != next_speaker:
            counts[speaker] = counts.get(speaker, 0) + 1
    player = max(counts, key=counts.get) if counts else None
    found = []
    for i, (speaker, body, raw) in enumerate(rows):
        tag = replay.TAG.search(raw)
        if not tag or (tag.group(0).lower() == "[ok]"):
            continue
        status = tag.group(0)[1:-1].lower()
        reason = (raw[tag.end():]).strip().strip(" -*_`[]()")
        line = ""
        for prior in reversed(rows[:i]):
            if prior[0] == player and prior[0] != speaker:
                line = prior[1].strip().strip("` ")
                break
        # Keep only the villager's words before the evaluation tag. The text after
        # the tag is the player's reason and may be an incomplete parenthetical.
        body_start = raw.find(body)
        reply = body[:tag.start() - body_start].strip() if tag.start() >= body_start else body
        reply = reply.strip(" -*_`[]()")
        found.append({"status": status, "line": line, "reply": reply, "reason": reason})
    return found


def norm(value):
    value = (value or "").lower().replace("’", "'")
    return re.sub(r"[^\w]+", " ", value).strip()


def match_turn(tagged, turns, used):
    reply = norm(tagged["reply"])
    candidates = [(difflib.SequenceMatcher(None, reply, norm(t.get("reply"))).ratio(), i)
                  for i, t in enumerate(turns) if i not in used and reply]
    if candidates:
        score, index = max(candidates)
        if score >= 0.72:
            used.add(index)
            return turns[index]
    line = norm(tagged["line"])
    candidates = [(difflib.SequenceMatcher(None, line, norm(t.get("line"))).ratio(), i)
                  for i, t in enumerate(turns) if i not in used and line]
    if candidates:
        score, index = max(candidates)
        if score >= 0.72:
            used.add(index)
            return turns[index]
    return None


def cause(turn, tagged):
    note = str(turn.get("note") or "")
    acts = turn.get("acts") or []
    if not note.strip():
        return "no decision"
    line = norm(tagged["line"])
    if (not acts or all(str(a.get("does", "talk")).lower() == "talk" for a in acts if isinstance(a, dict))):
        if re.search(r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|price|cost|coins?|message|tell|ask|say|item|ore|herb|bread|loaf|nails|charcoal|ale|dagger|horseshoe)\b", line):
            return "reading"
    note_n = norm(note)
    reply_n = norm(tagged["reply"])
    terms = set(re.findall(r"\b\d+\b|\b[a-z]{3,}\b", note_n))
    if any(term not in reply_n for term in terms if term.isdigit()):
        return "said wrong"
    for item in re.findall(r"\b(?:ore|herb|bread|loaf|nails|charcoal|ale|dagger|horseshoe|coin|coins)\b", note_n):
        if item not in reply_n:
            return "said wrong"
    return "check"


def load_turns(folder):
    path = os.path.join(folder, "turns.jsonl")
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folders", nargs="+", help="blind round folders")
    ap.add_argument("--slips", action="store_true", help="include [slip] tags as well as [wrong]")
    args = ap.parse_args()
    totals = {"no decision": 0, "reading": 0, "said wrong": 0, "check": 0}
    unmatched = 0
    for folder in args.folders:
        turns = load_turns(folder)
        tags = transcript_rows(os.path.join(folder, "report.md"))
        used = set()
        print("\n== %s" % os.path.basename(os.path.normpath(folder)))
        for tagged in tags:
            if tagged["status"] != "wrong" and not (args.slips and tagged["status"] == "slip"):
                continue
            turn = match_turn(tagged, turns, used)
            if turn is None:
                unmatched += 1
                print("\n[%s] UNMATCHED\n  player: %s\n  reply: %s\n  reason: %s" %
                      (tagged["status"], tagged["line"], tagged["reply"], tagged["reason"]))
                continue
            guessed = cause(turn, tagged)
            totals[guessed] += 1
            moved = turn.get("moved") or turn.get("received") or turn.get("gave")
            print("\n[%s] %s\n  player: %s\n  reply: %s\n  reason: %s\n  acts: %s\n  note: %s\n  moved: %s" %
                  (tagged["status"], guessed, tagged["line"], tagged["reply"], tagged["reason"],
                   json.dumps(turn.get("acts"), ensure_ascii=False), str(turn.get("note") or "")[:200], bool(moved)))
    print("\n== totals")
    for name, count in totals.items():
        print("  %-12s %d" % (name, count))
    print("  unmatched    %d" % unmatched)


if __name__ == "__main__":
    main()
