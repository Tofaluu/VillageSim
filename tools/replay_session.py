"""
Replay a blind playtest's player lines through today's game (Claude, 2026-11-27): the same inputs, before and after the
fixes, with the game's decision and what really moved beside every reply, so faults can be counted line by line
without any judge. Its own state file; the owner's village is untouched.

    python tools/replay_session.py tools/feel_scripts/gemini_blind3_1126.md > Saved/eval/replay_r3.txt
    python tools/replay_session.py <transcript.md> --model gemma4:12b-it-q4_K_M
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402

cp.STATE = os.path.join(cp.ROOT, "Saved", "proto", "replay_village.json")
sys.stdout.reconfigure(encoding="utf-8")


def player_lines(path):
    """The player's own lines and commands from a report's transcript, in order, and the villager it started with."""
    text = open(path, encoding="utf-8").read()
    text = text[text.find("Transcript"):] if "Transcript" in text else text
    start, out = "blacksmith", []
    for raw in text.splitlines():
        m = re.match(r"^\s*(?:\d+\.\s*|\[Line \d+\]\s*)?(?:>|Player>|\$)\s*(.+)$", raw)
        if not m:
            continue
        line = m.group(1).strip().strip("`")
        s = re.search(r"play\.py start (\w+)", line)
        if s:
            start = s.group(1)
            continue
        if re.match(r"python play\.py|stop$|/help|/quit", line):
            continue
        line = re.sub(r'^python play\.py say\s+', "", line).strip('"')
        out.append(line)
    return start, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--model", default=cp.TIERS["16gb"])
    ap.add_argument("--claims", action="store_true", help="turn on the claim check (tools/claims.py)")
    ap.add_argument("--no-facts", action="store_true", help="the model states facts itself (the old way)")
    args = ap.parse_args()
    start, lines = player_lines(args.transcript)
    v = cp.Village(args.model, args.model, fresh=True, claims=args.claims, facts=not args.no_facts)
    cur = v.villagers[start]
    print("== replay of %s (%d lines), %s, starting with %s\n" % (os.path.basename(args.transcript), len(lines), args.model, cur.name))
    for n, line in enumerate(lines, 1):
        cmd = line.split()[0] if line.split() else ""
        if cmd == "/talk":
            cur.end_conversation(); cur = v.villagers[line.split()[1]]; print("%d. %s" % (n, line)); continue
        if cmd in ("/bye",):
            cur.end_conversation(); print("%d. %s" % (n, line)); continue
        if cmd == "/day":
            cur.end_conversation(); print("%d. /day  %s" % (n, "; ".join(v.next_day()))); continue
        if cmd == "/meet":
            cur.end_conversation(); print("%d. /meet  %s" % (n, "; ".join(v.meet()))); continue
        if cmd == "/time":
            v.state["period"] = (v.period + 1) % len(cp.PERIODS); print("%d. /time -> %s" % (n, cp.PERIODS[v.period])); continue
        if cmd == "/inv":
            print("%d. /inv  %s" % (n, ", ".join("%s x%d" % (k, c) for k, c in v.inv.items() if c))); continue
        if cmd in ("/mem", "/prompt"):
            continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        said = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button] if button else line
        reply = cur.say(said, button)
        L = cur.last
        print("%d. you> %s\n   %s> %s" % (n, line, cur.name, reply))
        if L.get("moved_text"):
            print("   (%s)" % L["moved_text"])
        for q, c in L.get("claim_faults") or []:
            print("   [claim fixed: \"%s\" -> %s]" % (q, c))
        if L.get("note"):
            print("   [decided: %s]" % L["note"])
        print("   [inv: %s]" % ", ".join("%s x%d" % (k, c) for k, c in v.inv.items() if c))


if __name__ == "__main__":
    main()
