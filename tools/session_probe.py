"""
Regression tests from blind sessions (Claude, 2026-11-29): a fault seen deep in a long talk doesn't show in a short
made-up scenario (the s2 rounds' forgetting passed on main in three-line tests). So a test is the session's own player
lines up to the faulty one, then that line with checks on the reply (expect / not / note), for tools/test_feel.py.

    python tools/session_probe.py tools/feel_sessions_s2.json add tools/feel_scripts/sonnet_s2_p16.md \
        "what did I buy from you yesterday" --name "..." --expect "herb" --not "didn'?t buy|did not buy"
    python tools/session_probe.py tools/feel_sessions_s2.json list tools/feel_scripts/sonnet_s2_p16.md   (numbered lines)

The lines before it are the player's as they played them: after the first reply that differs the talk goes its own
way, so the checks are about what the game holds by then (a trade made, a message given, a plan agreed), written to
hold whichever way the talk went: a check that needs the old replies is no test.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from replay_session import player_lines  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("cmd", choices=["add", "list"])
    ap.add_argument("transcript")
    ap.add_argument("line", nargs="?", help="a piece of the player's line to probe (its first match)")
    ap.add_argument("--name")
    ap.add_argument("--expect")
    ap.add_argument("--not", dest="not_")
    ap.add_argument("--note")
    ap.add_argument("--nonote")
    args = ap.parse_args()
    start, lines = player_lines(args.transcript)
    if args.cmd == "list":
        for i, l in enumerate(lines):
            print("%3d  %s" % (i, l[:150]))
        return
    k = next((i for i, l in enumerate(lines) if args.line.lower() in l.lower()), None)
    if k is None:
        sys.exit("no player line has %r" % args.line)
    probe = {"line": lines[k]}
    for key, val in (("expect", args.expect), ("not", args.not_), ("note", args.note), ("nonote", args.nonote)):
        if val:
            probe[key] = val
    sc = {"name": args.name or "%s, line %d" % (os.path.basename(args.transcript), k), "start": start,
          "source": "%s line %d" % (os.path.basename(args.transcript), k), "steps": lines[:k] + [probe]}
    data = json.load(open(args.out, encoding="utf-8")) if os.path.exists(args.out) else {
        "_comment": "Blind-session regression tests (tools/session_probe.py): each is a session's own player lines up to "
                    "a fault, then that line with checks. Written from what a real person would answer.",
        "scenarios": []}
    data["scenarios"] = [s for s in data["scenarios"] if s["name"] != sc["name"]] + [sc]
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print("added %r: %d lines before the probe" % (sc["name"], k))


if __name__ == "__main__":
    main()
