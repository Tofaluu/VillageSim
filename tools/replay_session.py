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
import audit  # noqa: E402

cp.STATE = os.environ.get("VILLAGE_REPLAY_STATE") or os.path.join(cp.ROOT, "Saved", "proto", "replay_village.json")  # a second replay at once needs its own
sys.stdout.reconfigure(encoding="utf-8")


# signs, read by code, that a reply misfired: each counts a line, with no judge (2026-11-27, after round 12's
# regressions showed short single-intent scenarios miss what long chatty lines set off)
SIGNS = {
    "swap note without a swap": lambda line, reply, L, seen, b: "swap" in (L.get("note") or "") and not re.search(r"\b(?:swap|trade|exchange|for (?:\w+ ){0,4}(?:loaf|loaves|bread|herb|ore|dagger|horseshoe|nails|charcoal|ale))", line.lower()),
    "raw record text": lambda line, reply, L, seen, b: bool(re.search(r"\(unknown\)|\byour (?:work|family|plans): |\bas i have it:|\bof you, i know:|\byou'?re from (?:moved|unknown|somewhere)|\bloaf of bread\b(?= as)|\b(?:[2-9]|\d\d+) loaf of\b|\b1 coins\b|\btold me (?:warn|tell|ask)\b", reply.lower())),
    "sentence repeated": lambda line, reply, L, seen, b: any(x.strip().lower() in seen for x in re.split(r"(?<=[.!?])\s+", reply) if len(x) > 25),
    "goods moved by typed words": lambda line, reply, L, seen, b: bool(L.get("moved_text")) and not b and not re.search(r"^\W*(?:yes|yeah|yep|ok|okay|sure|deal|fine|alright|done|aye)\b|\bhere(?:'s| are| you go)\b|\bbrought\b|\btake (?:these|them|this|it)\b|\bgift\b|\bfor you\b|\bi'?ll take (?:it|them|the|that|those|one|two|a)\b|\bit is\b|\b(?:right )?here\b", line.lower()),
}


def player_lines(path):
    """The player's own lines and commands from a report's transcript, in order, and the villager it started with."""
    text = open(path, encoding="utf-8").read()
    # the transcript section: the last heading that names it (a "transcript" said in the prose before, as in "the
    # full tagged transcript is at the end", had started the reading in the middle of the report)
    heads = [m.start() for m in re.finditer(r"(?im)^#+[^\n]*transcript[^\n]*$", text)]
    text = text[heads[-1]:] if heads else (text[text.find("Transcript"):] if "Transcript" in text else text)
    start, out = "blacksmith", []
    # newer reports: "**Player [3]:** line" / "1. **Player:** `line`" / "`> /inv`" (their "> `...`" lines are output)
    tagged = [re.sub(r"^`|`$", "", (m.group(1) or m.group(2)).strip()) for m in (
        re.match(r"^\s*(?:[-*]\s*)?(?:\d+\.\s*)?\*\*(?:Player|Command)(?: \[\d+\]| \([^)]*\))?:\*\*\s*(.+?)(?:\s*->.*)?\s*$|^\s*`>\s*(.+?)`\s*$", raw)
        for raw in text.splitlines()) if m]
    if tagged:
        cmds = [(m.start(), m.group(1)) for m in re.finditer(r"\(command `(/[^`]+)`", text)]
        if cmds:  # commands written inline: put them in order among the lines
            order = [(m.start(), re.sub(r"^`|`$", "", (m.group(1) or m.group(2)).strip())) for m in re.finditer(
                r"(?m)^\s*(?:[-*]\s*)?(?:\d+\.\s*)?\*\*(?:Player|Command)(?: \[\d+\]| \([^)]*\))?:\*\*\s*(.+?)(?:\s*->.*)?\s*$|^\s*`>\s*(.+?)`\s*$", text)]
            tagged = [t for _, t in sorted(order + cmds)]
        tagged = [re.sub(r"`.*$", "", t).strip() if t.startswith("/") else t for t in tagged]
        tagged = [re.sub(r"^/+", "/", t) for t in tagged]  # "//accept" (btb_p15)
        for line in tagged:
            line = re.sub(r'^python play\.py say\s+', "", line).strip().strip('"')
            if re.match(r"python play\.py|/help|/quit|/mem|/prompt", line):
                continue
            out.append(line)
        return start, out
    labelled = labelled_lines(text)
    for raw in text.splitlines():
        m = re.match(r"^\s*(?:\d+\.\s*|\[Line \d+\]\s*|\[\d+\]\s*)?(?:>|Player>|Player:|\$)\s*(.+)$", raw)  # "[1] Player: ..." (round 15)
        if not m:
            continue
        line = m.group(1).strip().strip("`")
        s = re.search(r"play\.py start (\w+)", line)
        if s:
            start = s.group(1)
            continue
        line = re.sub(r'^python play\.py say\s+', "", line).strip().strip('"')  # the line said, then what to skip
        if re.match(r"python play\.py|stop$|/help|/quit|/mem|/prompt", line):
            continue
        out.append(line)
    # the old reader took a tagged villager reply as the player's ("> Garrick: ... [ok]"): the labelled one then
    out = [re.split(r"\s+(?:\(|->|→)", re.sub(r"^/+", "/", l))[0].strip() if l.startswith("/") else l for l in out]
    if len(labelled) > len(out) or (labelled and any(TAG.search(l) for l in out)):
        s = re.search(r"play\.py start (\w+)|^\s*>\s*start (\w+)", text, re.M)
        return ((s.group(1) or s.group(2)) if s else start), labelled
    return start, out


TAG = re.compile(r"\[(?:ok|slip|wrong)\]", re.I)
LABEL = re.compile(r"^\s*(?:[-*]\s+|>\s*|\d+\.\s+)*(?:\[(?:ok|slip|wrong)\]\s*)?(?:\*\*)?([A-Za-z][A-Za-z .']{0,24}?)(?:\*\*)?\s*(?::|>)(?:\*\*)?\s+(.+)$")


def labelled_lines(text):
    """Transcripts in a speaker's-name layout, whatever the player named themselves ("- Me: ...", "Me> ...", "> Me: ...",
    "YOU: ...", "Jo: ...", Sonnet's reports): the villagers' replies are the tagged lines, so the player's label is the
    untagged one most often just before a tagged reply. Their game commands are kept, without the notes after them."""
    rows = [(m.group(1).strip(), m.group(2).strip(), bool(TAG.search(raw)))
            for m, raw in ((LABEL.match(r), r) for r in text.splitlines()) if m]
    count = {}
    for (lab, _, tagged), nxt in zip(rows, rows[1:]):
        if not tagged and nxt[2] and lab != nxt[0]:
            count[lab] = count.get(lab, 0) + 1
    if not count:
        return []
    me = max(count, key=count.get)
    out = []
    for lab, line, tagged in rows:
        if lab != me or tagged:
            continue
        line = line.strip().strip("`").strip()
        line = re.sub(r'^python play\.py say\s+', "", line).strip().strip('"')
        if line.startswith("/"):  # "//inv (iron_ore x3...)", "//day → (...)": the command alone, a doubled slash single
            line = re.sub(r"^/+", "/", line)
            line = re.split(r"\s+(?:\(|->|→|—|-\s)", line)[0].strip()
            if re.match(r"/(?:help|quit|mem|prompt|inv)\b", line):
                continue
        if line:
            out.append(line)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("transcript")
    ap.add_argument("--model", default=cp.TIERS["16gb"])
    ap.add_argument("--reply-model", help="a different model for the reply only (the understanding step keeps --model)")
    ap.add_argument("--drafts", action="store_true", help="read each reply back and write it again when false")
    ap.add_argument("--full-memory", action="store_true", help="everything between them in every prompt (see chat_proto)")
    ap.add_argument("--no-plans", action="store_true", help="no reply plan for lines asking several things")
    ap.add_argument("--think", action="store_true", help="the reply model thinks before answering (hybrid models)")
    ap.add_argument("--records", action="store_true", help="the shared past told back in the game's own sentence")
    ap.add_argument("--no-diet", action="store_true", help="the whole memory and every place in the prompt (the diet is the default)")
    ap.add_argument("--dump", help="write each turn's exact model input and reply here (JSON lines), for training examples")
    ap.add_argument("--claims", action="store_true", help="turn on the claim check (tools/claims.py)")
    ap.add_argument("--no-facts", action="store_true", help="the model states facts itself (the old way)")
    args = ap.parse_args()
    start, lines = player_lines(args.transcript)
    v = cp.Village(args.reply_model or args.model, args.model, fresh=True, claims=args.claims, facts=not args.no_facts, drafts=args.drafts, diet=not args.no_diet, records=args.records, think=args.think, plans=not args.no_plans, full_memory=args.full_memory)
    cur = v.villagers[start]
    tally = {k: [] for k in SIGNS}
    audits = []  # (line, finding) from tools/audit.py
    times = []
    seen = []  # sentences said in this conversation
    print("== replay of %s (%d lines), %s, starting with %s\n" % (os.path.basename(args.transcript), len(lines), args.model, cur.name))
    for n, line in enumerate(lines, 1):
        cmd = line.split()[0] if line.split() else ""
        if cmd == "/talk":
            cur.end_conversation(); cur = v.villagers[re.sub(r"\W+$", "", line.split()[1].lower())]; print("%d. %s" % (n, line)); seen = []; continue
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
        before = audit.snapshot(cur)
        reply = cur.say(said, button)
        L = cur.last
        found = audit.audit(cur, said, reply, before)
        audits += [(n, f_) for f_ in found]
        times.append(L.get("t", 0))
        if args.dump:
            import json as _json
            with open(args.dump, "a", encoding="utf-8") as fh:
                fh.write(_json.dumps({"n": n, "villager": cur.name, "line": line, "msgs": L.get("msgs"), "reply": reply,
                                      "note": L.get("note", ""), "moved": L.get("moved_text", ""), "train": L.get("train"), "rewrote": L.get("rewrote")}, ensure_ascii=False) + "\n")
        print("%d. you> %s\n   %s> %s" % (n, line, cur.name, reply))
        if L.get("moved_text"):
            print("   (%s)" % L["moved_text"])
        for d_, why in getattr(cur, "draft_log", []) or []:
            print("   [draft redone: \"%s\" -> %s]" % (d_[:80], why[:100]))
        cur.draft_log = []
        for g_, one_, how_ in getattr(cur, "cover_log", []) or []:
            print("   [cover %s: \"%s\" -> \"%s\"]" % (how_, str(g_)[:80], one_[:120]))
        cur.cover_log = []
        for q, c in L.get("claim_faults") or []:
            print("   [claim fixed: \"%s\" -> %s]" % (q, c))
        if L.get("note"):
            print("   [decided: %s]" % L["note"])
        print("   [inv: %s]" % ", ".join("%s x%d" % (k, c) for k, c in v.inv.items() if c))
        for f_ in found:
            print("   [audit: %s]" % f_)
        for k, test in SIGNS.items():
            if test(line, reply, L, seen, button):
                tally[k].append(n)
        seen += [x.strip().lower() for x in re.split(r"(?<=[.!?])\s+", reply) if len(x) > 25]
    print("\n== audit: the village against what was said (tools/audit.py)")
    for kind in ("transaction", "commitment", "message", "recital"):
        ns = [n_ for n_, f_ in audits if f_.startswith(kind)]
        print("  %-28s %d  %s" % (kind, len(ns), ns))
    print("\n== misfire signs (lines)")
    for k, ns in tally.items():
        print("  %-28s %d  %s" % (k, len(ns), ns))
    print("  %-28s %d" % ("total", sum(len(x) for x in tally.values())))
    if times:
        st = sorted(times)
        print("  seconds per turn: mean %.1f, median %.1f, slowest 10%% from %.1f" % (sum(st) / len(st), st[len(st) // 2], st[int(len(st) * 0.9)]))


if __name__ == "__main__":
    main()
