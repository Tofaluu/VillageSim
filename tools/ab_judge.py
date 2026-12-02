"""
Side-by-side judging of two versions on the same player lines (Claude, 2026-12-01). Tagging every reply ok/slip/wrong on
its own proved too noisy to settle close calls: the same reply, word for word, was 'ok' in one run and 'wrong' in the
next (Codex, 12-01: identical deal sentences tagged both ways). A preference between two replies to the same moment is
a far steadier judgment, and only the turns where the versions differ need judging.

    JUDGE=codex python tools/ab_judge.py Saved/eval/x/rp_A_r1.txt Saved/eval/x/rp_B_r1.txt [A2 B2 ...] --name A_vs_B

For each pair of replays (version A, version B, the same transcript), each turn where the two replies differ goes in a
packet with the player's line and, for each reply, the game's own record under it; the two are shown as X and Y in an
order fixed by a hash (so neither side is always first). The judge (Codex, or JUDGE=claude with JUDGE_MODEL) says
which is better as a villager's reply, or a tie, and whether each says anything false against its record. Totals: A
wins / B wins / ties, and false replies on each side.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding="utf-8")
from judge_replay import turns  # noqa: E402

BRIEF = """You are comparing two versions of the villagers in a small village game. Read packet.md in this folder. For
each numbered moment it shows the talk just before (the player's lines), the player's line, and two replies, X and Y,
that two versions of the game gave at that moment. Under each reply are [game: ...] lines: that version's own record of
what it decided and what is true then (in "[game: decided: ...]" lines "you" is the villager and "they" the player; in
"[game: (you gave ...; you got ...)]" and "[game: inv: ...]" lines "you" is the player). The records are correct.

For each moment decide:
- better: "X", "Y" or "tie": which reply a player would find better from a real villager: true to its record, answers
  what the player said (all of it), natural, in character, not stiff or repetitive. Something false is worse than
  anything awkward. Say "tie" when neither is clearly better.
- x_false / y_false: true if that reply says something false against its own record or the talk (who gave or paid
  what, prices, what is owed, what someone said or did, plans, the player's details, an event that didn't happen).

Write verdicts.json in this folder: a JSON list, one object per moment:
{"n": <moment number>, "better": "X"|"Y"|"tie", "x_false": true|false, "y_false": true|false, "why": "<a few words>"}.
Nothing else."""


def flip(key):
    return int(hashlib.sha1(key.encode()).hexdigest(), 16) % 2 == 1


def build(a_path, b_path):
    ta, tb = {t["n"]: t for t in turns(a_path)}, {t["n"]: t for t in turns(b_path)}
    moments, lines = [], []
    hist = []
    for n in sorted(set(ta) & set(tb)):
        a, b = ta[n], tb[n]
        if a["you"] != b["you"]:
            break  # the transcripts parted (should not happen: same player lines)
        if not a["reply"] or not b["reply"]:
            hist.append("(%s)" % a["you"])
            continue
        if a["reply"].strip() != b["reply"].strip():
            f = flip("%s|%d" % (os.path.basename(a_path), n))
            x, y = (b, a) if f else (a, b)
            k = len(moments) + 1
            moments.append({"k": k, "n": n, "x_is": "B" if f else "A"})
            lines += ["## Moment %d" % k, "", "Before: " + (" / ".join(hist[-4:]) or "(start)"), "",
                      "Player: %s" % a["you"], "", "X: %s" % x["reply"]] + ["   [game: %s]" % g for g in x["game"]] + \
                     ["", "Y: %s" % y["reply"]] + ["   [game: %s]" % g for g in y["game"]] + [""]
        hist.append("Player: " + a["you"])
    return moments, "\n".join(lines)


def run(work, text):
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "verdicts.json")
    if not os.path.exists(out):
        open(os.path.join(work, "packet.md"), "w", encoding="utf-8").write(text)
        env = dict(os.environ, MSYS_NO_PATHCONV="1")
        if os.environ.get("JUDGE", "codex") == "gemini":  # agy, a lighter effort (owner 12-01: Claude's weekly usage is short)
            agy = shutil.which("agy") or shutil.which("agy.exe")
            cmd = [agy, "-p", BRIEF, "--model", os.environ.get("JUDGE_MODEL", "gemini-4-hydrogen-low")]
        elif os.environ.get("JUDGE", "codex") == "claude":
            cl = shutil.which("claude") or shutil.which("claude.exe")
            cmd = [cl, "-p", BRIEF, "--model", os.environ.get("JUDGE_MODEL", "sonnet"), "--effort", os.environ.get("JUDGE_EFFORT", "low"),
                   "--allowedTools", "Read,Write", "--permission-mode", "acceptEdits"]
        else:
            codex = shutil.which("codex") or shutil.which("codex.cmd")
            cmd = [codex, "exec", "-m", os.environ.get("JUDGE_MODEL", "gpt-6-luna"), "--skip-git-repo-check", "-s", "workspace-write", "-C", work, BRIEF]
        with open(os.path.join(work, "log.txt"), "w", encoding="utf-8") as log:
            subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
    try:
        txt = open(out, encoding="utf-8").read()
        return {int(v["n"]): v for v in json.loads(txt[txt.find("["):txt.rfind("]") + 1])}
    except (OSError, ValueError, KeyError, TypeError):
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+", help="A1 B1 A2 B2 ...")
    ap.add_argument("--name", required=True)
    args = ap.parse_args()
    pairs = list(zip(args.files[0::2], args.files[1::2]))
    tot = {"A": 0, "B": 0, "tie": 0, "A_false": 0, "B_false": 0, "moments": 0, "same": 0}
    for a, b in pairs:
        moments, text = build(a, b)
        tot["same"] += sum(1 for t in turns(a) if t["reply"]) - len(moments)
        if not moments:
            continue
        work = os.path.join(ROOT, "Saved", "eval", "ab_work", args.name, os.path.splitext(os.path.basename(a))[0])
        v = run(work, text)
        row = {"A": 0, "B": 0, "tie": 0, "A_false": 0, "B_false": 0}
        for m in moments:
            r = v.get(m["k"])
            if not r:
                continue
            xb = m["x_is"]
            yb = "A" if xb == "B" else "B"
            better = r.get("better", "tie")
            row[{"X": xb, "Y": yb}.get(better, "tie")] += 1
            row[xb + "_false"] += bool(r.get("x_false"))
            row[yb + "_false"] += bool(r.get("y_false"))
        print("%-34s differ %3d  A %3d  B %3d  tie %3d  false A %2d B %2d" % (os.path.basename(a), len(moments), row["A"], row["B"], row["tie"], row["A_false"], row["B_false"]))
        for k in row:
            tot[k] += row[k]
        tot["moments"] += len(moments)
    print("TOTAL  differing %d (same %d)  A wins %d  B wins %d  ties %d  false: A %d  B %d"
          % (tot["moments"], tot["same"], tot["A"], tot["B"], tot["tie"], tot["A_false"], tot["B_false"]))


if __name__ == "__main__":
    main()
