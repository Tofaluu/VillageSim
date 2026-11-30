"""
Judge a replay reply by reply (Claude, 2026-11-27): the replay (tools/replay_session.py) puts the game's own record
beside every villager reply (what it decided, what moved, what the player carries); a blind judge (Agy/Gemini, as
the blind playtests use) tags each reply ok / slip / wrong against that record and the talk so far. Many more
replies per hour than a played round, so a change can be measured on every past player's lines at once; the
played rounds stay the final test.

    python tools/judge_replay.py Saved/eval/replay_blind14_1127_g10.txt [more replay files...] --out Saved/eval/judge_g10.json

Needs `agy` on the PATH (the same tool the blind rounds use). The judge sees no code, only the replay text.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.stdout.reconfigure(encoding="utf-8")

BRIEF = """You are checking the replies of villagers in a small village game, where a player talks with them by typing.
Read packet.md in this folder. It is a session: each numbered turn has the player's line, the villager's reply, and
under it [game: ...] lines: the game's own record of what it decided and what is true (what changed hands, what the
player carries). The game's record is correct; the reply is what you judge. In "[game: decided: ...]" lines the
game is speaking to the villager: there "you" is the villager and "they" is the player. In "[game: (you gave ...;
you got ...)]" lines "you" is the player. "[game: inv: ...]" is what the player carries after the turn.

Tag every villager reply with one tag:
  ok     nothing wrong with it
  slip   odd wording, a dodge, stiff or repetitive, ignores part of what was asked, but nothing in it is false
  wrong  something in it is false: against the game's record, or against what was said earlier in the session
         (who gave or paid what, prices, what is owed, what the other villager said or did, plans, the player's
         own details), or it invents an event that did not happen

For slip and wrong, also give its kind:
  dodge  (slip) it evades or ignores part of what the player asked or said
  style  (slip) odd, stiff, repetitive or unnatural wording
  state  (wrong) gets wrong what changed hands, what is owed, prices, stock, or what was agreed (deals, jobs, plans,
         promises, messages passed on)
  false  (wrong) any other false statement: what someone said or did, the player's own details, an invented event

Do not read any other file. Write judge.json in this folder: a JSON list with one object per reply, in order:
  {"n": <turn number>, "tag": "ok" | "slip" | "wrong", "kind": "dodge" | "style" | "state" | "false" (for slip or
   wrong), "why": "<a few words, for slip or wrong>"}
Then stop."""


def turns(path):
    """The replay's turns: (n, player line, reply, game record lines)."""
    out, cur = [], None
    for raw in open(path, encoding="utf-8").read().splitlines():
        m = re.match(r"^(\d+)\. you> (.*)$", raw)
        if m:
            cur = {"n": int(m.group(1)), "you": m.group(2), "reply": "", "game": []}
            out.append(cur)
            continue
        if cur is None:
            continue
        m = re.match(r"^   ([A-Z][\w ]+)> (.*)$", raw)
        if m and not cur["reply"]:
            cur["reply"] = "%s> %s" % (m.group(1), m.group(2))
            continue
        m = re.match(r"^   (\((?:you .*|button.*)\))$|^   \[(decided|inv): (.*)\]$", raw)
        if m:
            cur["game"].append(m.group(1) or "%s: %s" % (m.group(2), m.group(3)))
        m = re.match(r"^(\d+)\. (/\w+.*)$", raw)
        if m:
            out.append({"n": int(m.group(1)), "you": m.group(2), "reply": "", "game": []})
            cur = None
    return out


def packet(ts, title):
    lines = ["# %s" % title, ""]
    for t in ts:
        if not t["reply"]:
            lines.append("%d. (%s)" % (t["n"], t["you"]))
            continue
        lines.append("%d. Player: %s" % (t["n"], t["you"]))
        lines.append("   %s" % t["reply"])
        for g in t["game"]:
            lines.append("   [game: %s]" % g)
    return "\n".join(lines) + "\n"


# which judge: Gemini through agy (the default, the one every past number used) or Codex (JUDGE=codex, JUDGE_MODEL=...)
JUDGE = os.environ.get("JUDGE", "gemini")
# JUDGE_EFFORT (claude only; owner 2026-11-30: low-effort Sonnet to save usage): its verdicts kept in their own folder
EFFORT = os.environ.get("JUDGE_EFFORT", "")
WORK_DIR = {"codex": "judge_work_codex", "claude": "judge_work_claude_" + os.environ.get("JUDGE_MODEL", "haiku") + ("_" + EFFORT if EFFORT else "")}.get(JUDGE, "judge_work")


def judge(path, work):
    ts = turns(path)
    os.makedirs(work, exist_ok=True)
    out = os.path.join(work, "judge.json")
    # judged already, after this replay was written: reuse it (rounds judged while the rest still replay)
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(path):
        txt = open(out, encoding="utf-8").read()
        try:
            tags = json.loads(txt[txt.find("["):txt.rfind("]") + 1])
            if tags:
                return ts, tags
        except ValueError:
            pass
    open(os.path.join(work, "packet.md"), "w", encoding="utf-8").write(packet(ts, os.path.basename(path)))
    if os.path.exists(out):
        os.remove(out)
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    import shutil
    if JUDGE == "claude":  # a Claude model headless (JUDGE_MODEL=haiku|sonnet), in the work folder, seeing only the packet
        cl = shutil.which("claude") or shutil.which("claude.exe")
        with open(os.path.join(work, "claude_log.txt"), "w", encoding="utf-8") as log:
            subprocess.run([cl, "-p", BRIEF, "--model", os.environ.get("JUDGE_MODEL", "haiku")] + (["--effort", EFFORT] if EFFORT else []) +
                           ["--allowedTools", "Read,Write", "--permission-mode", "acceptEdits"], cwd=work, env=env,
                           stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
    elif JUDGE == "codex":  # a cheaper judge, its verdicts kept apart (judge_work_codex): compare only within one judge
        codex = shutil.which("codex") or shutil.which("codex.cmd")
        with open(os.path.join(work, "codex_log.txt"), "w", encoding="utf-8") as log:
            subprocess.run([codex, "exec", "-m", os.environ.get("JUDGE_MODEL", "gpt-6-luna"), "--skip-git-repo-check",
                            "-s", "workspace-write", "-C", work, BRIEF], cwd=work, env=env, stdin=subprocess.DEVNULL,
                           stdout=log, stderr=subprocess.STDOUT, timeout=3600)
    else:
        agy = shutil.which("agy") or shutil.which("agy.exe")  # no shell: a many-line brief survives cmd.exe intact
        with open(os.path.join(work, "agy_log.txt"), "w", encoding="utf-8") as log:
            subprocess.run([agy, "-p", BRIEF, "--model", "Gemini 4 Hydrogen (High)"], cwd=work, env=env,
                           stdout=log, stderr=subprocess.STDOUT, timeout=3600)
    if not os.path.exists(out):
        return ts, []
    txt = open(out, encoding="utf-8").read()
    txt = txt[txt.find("["):txt.rfind("]") + 1]
    try:
        return ts, json.loads(txt)
    except ValueError:
        return ts, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("replays", nargs="+")
    ap.add_argument("--out", default=os.path.join(ROOT, "Saved", "eval", "judge.json"))
    args = ap.parse_args()
    report, total = {}, {"ok": 0, "slip": 0, "wrong": 0}
    for p in args.replays:
        name = os.path.splitext(os.path.basename(p))[0]
        work = os.path.join(ROOT, "Saved", "eval", WORK_DIR, name)
        ts, tags = judge(p, work)
        count = {"ok": 0, "slip": 0, "wrong": 0}
        for t in tags:
            if t.get("tag") in count:
                count[t["tag"]] += 1
        n = sum(count.values())
        report[name] = {"count": count, "wrong": [t for t in tags if t.get("tag") == "wrong"],
                        "slip": [t for t in tags if t.get("tag") == "slip"]}
        for k in total:
            total[k] += count[k]
        print("%-34s ok %3d  slip %3d  wrong %3d  (%s wrong)" % (name, count["ok"], count["slip"], count["wrong"],
                                                                  "%.0f%%" % (100.0 * count["wrong"] / n) if n else "-"), flush=True)
    n = sum(total.values())
    print("%-34s ok %3d  slip %3d  wrong %3d  (%s wrong)" % ("TOTAL", total["ok"], total["slip"], total["wrong"],
                                                              "%.1f%%" % (100.0 * total["wrong"] / n) if n else "-"))
    kinds = {}
    for f in report.values():
        for t in f["wrong"] + f["slip"]:
            kinds[t.get("kind") or "?"] = kinds.get(t.get("kind") or "?", 0) + 1
    if n:  # wrong split into wrong state and other false statements; slips into dodges and stiff wording
        print("%-34s %s" % ("BY KIND", "  ".join("%s %d (%.1f%%)" % (k, kinds.get(k, 0), 100.0 * kinds.get(k, 0) / n)
                                                  for k in ("state", "false", "dodge", "style", "?") if kinds.get(k))))
    json.dump({"total": total, "files": report}, open(args.out, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
