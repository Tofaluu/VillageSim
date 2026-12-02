"""
Teacher examples for the writer (Claude, 2026-12-01): every reply the local writer wrote in a replay (tools/
replay_session.py --dump: the exact model call and its own words, blanks unfilled) is written again by a stronger
model (Claude Sonnet headless) from the same input, and that reply becomes the training target. Training on the
writer's own judged replies (village-nem, village-nem2) only taught it its own habits; the gap the blind rounds show
is how replies are written (dead ends, recitals, stiffness: 30% slips), which only a better writer's examples teach.
Habits, not this village's facts: the facts stay in the prompt, the teacher keeps to the same blanks and notes, so
the same builder serves the next game's talk.

    python tools/finetune/teacher.py Saved/train/teach/*.jsonl --out Saved/train/teach_examples.jsonl [--per 20]

Each packet of --per turns goes to one `claude -p` call (JUDGE_MODEL / TEACH_MODEL=sonnet, effort low) in its own
work folder (Saved/train/teach_work/<packet>), so a stopped run resumes where it was. A teacher reply is kept only if
it uses exactly the blanks the student's accepted reply used (code fills them; a missing or invented blank would be
a wrong fact) and holds no number or *action* of its own.
"""
import argparse
import glob
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")

BRIEF = """You are writing dialogue for villagers in a small village game. Read packet.md in this folder. It holds
numbered cases. Each case is the exact input a small model got: the villager's setup (SYSTEM), the talk so far, and
the player's last line followed by the game's notes in brackets (what really happened, what was decided, and how the
reply must be written, e.g. with [BLANKS] the game fills in). Then the small model's own reply (STUDENT).

For every case, write the reply this villager should say instead: the best reply a skilled writer would give,
obeying every instruction in the input exactly.
- Keep to the game's note: it is the truth about what happened and what was decided. Never add a fact, number,
  price, item, event, plan or promise that the input does not give. Where the input asks for [BLANKS], use exactly
  the blanks the STUDENT used, each once, spelled the same (the game fills them); write no number yourself.
- Sound like this villager, in plain spoken words, one or two short sentences. No *actions*, no stage directions.
- Answer what the player actually said, all of it. A person doesn't leave a dead end: when the answer is a plain
  no, a refusal or a bare acknowledgement, add a reason they know or a short natural question back (about the
  player, their day, or what they want), unless the player is saying goodbye.
- Answer every question they asked first; a question of your own comes only after, never instead. Never say
  nothing happened, or that you don't know them, unless the input says so. Use only names the input gives.
- Don't recite the past or the deal again unless asked; don't repeat what the villager already said in the talk.
- If the STUDENT's reply is already as good as it gets, you may return it unchanged.

Write teacher.json in this folder: a JSON list, one object per case, {"n": <case number>, "reply": "<the reply>"}.
Nothing else."""


COMPACT = ("How to answer: as yourself, to what they just said, in one or two short sentences of plain spoken words. "
           "The note after their line says what really happened or what you decided: go by it. Facts (who gave, paid "
           "or said what, what happened, what was agreed) only as written here; your own opinions, feelings and guesses "
           "are yours to give, about anyone, and play along with jokes and riddles. Only words, no *actions*.")


def compact(system):
    """A dump made under the old twenty rules, given the compact rules the game now uses (chat_proto system_prompt,
    VILLAGE_PROMPT=compact since 12-01): the rules are the prompt's fixed tail, everything above them is the same."""
    i = system.find("\n\nWhat you don't know:")
    return system if i < 0 else system[:i] + "\n\n" + COMPACT


def cases_from(dumps):
    out, seen = [], set()
    for dump in dumps:
        name = os.path.splitext(os.path.basename(dump))[0]
        for raw in open(dump, encoding="utf-8"):
            t = json.loads(raw)
            tr = t.get("train")
            if not tr or not tr.get("msgs") or not tr.get("reply"):
                continue  # the game rewrote the reply: no model call of the writer's to teach
            key = hashlib.sha1((tr["msgs"][-1]["content"] + tr["msgs"][0]["content"][-400:]).encode()).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            msgs = [dict(tr["msgs"][0], content=compact(tr["msgs"][0]["content"]))] + tr["msgs"][1:]
            out.append({"source": name, "n": t["n"], "msgs": msgs, "student": tr["reply"].strip()})
    return out


def packet(cases):
    parts = []
    for i, c in enumerate(cases, 1):
        m = c["msgs"]
        talk = "\n".join("%s: %s" % ("PLAYER" if x["role"] == "user" else "VILLAGER", x["content"]) for x in m[1:-1][-6:])
        parts.append("## Case %d\n\nSYSTEM:\n%s\n\nTALK SO FAR:\n%s\n\nPLAYER'S LAST LINE AND THE GAME'S NOTES:\n%s\n\nSTUDENT:\n%s\n"
                     % (i, m[0]["content"], talk or "(nothing yet)", m[-1]["content"], c["student"]))
    return "\n".join(parts)


BLANK = re.compile(r"\[[A-Z][A-Z _]*\]")


def keep(student, reply, context=None):
    if not reply or "*" in reply or (re.search(r"\d", reply) and not re.search(r"\d", student)):
        return False
    if sorted(BLANK.findall(student)) != sorted(BLANK.findall(reply)):
        return False
    if context is not None:  # a name the input never gives is an invented one (pilot: 'Jake' for Jax)
        names = re.findall(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]+)\b", reply.strip())
        if any(n not in context for n in names):
            return False
    return len(re.split(r"(?<=[.!?])\s+", reply.strip())) <= 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dumps", nargs="+")
    ap.add_argument("--out", default=os.path.join(ROOT, "Saved", "train", "teach_examples.jsonl"))
    ap.add_argument("--per", type=int, default=20)
    ap.add_argument("--limit", type=int, default=0, help="at most this many cases (0: all)")
    ap.add_argument("--val", type=float, default=0.08)
    ap.add_argument("--work", default="teach_work", help="folder under Saved/train for the packets (one per batch of dumps)")
    args = ap.parse_args()
    dumps = [p for g in args.dumps for p in glob.glob(g)]
    cases = cases_from(dumps)
    random.Random(11).shuffle(cases)
    if args.limit:
        cases = cases[:args.limit]
    print("cases:", len(cases), "from", len(dumps), "dumps")
    cl = shutil.which("claude") or shutil.which("claude.exe")
    model = os.environ.get("TEACH_MODEL", "sonnet")
    examples, kept_same, dropped = [], 0, 0
    for k in range(0, len(cases), args.per):
        chunk = cases[k:k + args.per]
        work = os.path.join(ROOT, "Saved", "train", args.work, "p%03d" % (k // args.per))
        os.makedirs(work, exist_ok=True)
        out = os.path.join(work, "teacher.json")
        if not os.path.exists(out):
            open(os.path.join(work, "packet.md"), "w", encoding="utf-8").write(packet(chunk))
            if os.environ.get("TEACHER", "claude") == "gemini":  # Hydrogen via agy (owner's Gemini plan, not API credit):
                # the writer that scored 7.7 in the real system (ghw, 12-01) as the teacher
                agy = shutil.which("agy") or shutil.which("agy.exe")
                with open(os.path.join(work, "agy_log.txt"), "w", encoding="utf-8") as log:
                    subprocess.run([agy, "-p", BRIEF, "--model", os.environ.get("TEACH_MODEL", "gemini-4-hydrogen-medium")], cwd=work,
                                   env=dict(os.environ, MSYS_NO_PATHCONV="1"), stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, timeout=3600)
            elif os.environ.get("TEACHER", "claude") == "codex":  # the owner's Claude usage spared (12-01): Codex writes
                codex = shutil.which("codex") or shutil.which("codex.cmd")
                with open(os.path.join(work, "codex_log.txt"), "w", encoding="utf-8") as log:
                    subprocess.run([codex, "exec", "-m", os.environ.get("TEACH_MODEL", "gpt-6-luna"), "--skip-git-repo-check",
                                    "-s", "workspace-write", "-C", work, BRIEF], cwd=work, env=dict(os.environ, MSYS_NO_PATHCONV="1"),
                                   stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, timeout=3600)
            else:
                with open(os.path.join(work, "claude_log.txt"), "w", encoding="utf-8") as log:
                    subprocess.run([cl, "-p", BRIEF, "--model", model, "--effort", os.environ.get("TEACH_EFFORT", "low"),
                                    "--allowedTools", "Read,Write", "--permission-mode", "acceptEdits"], cwd=work,
                                   env=dict(os.environ, MSYS_NO_PATHCONV="1"), stdin=subprocess.DEVNULL, stdout=log,
                                   stderr=subprocess.STDOUT, timeout=3600)
        try:
            txt = open(out, encoding="utf-8").read()
            got = {int(x["n"]): x.get("reply", "").strip() for x in json.loads(txt[txt.find("["):txt.rfind("]") + 1])}
        except (OSError, ValueError, KeyError, TypeError):
            print("packet %d: no teacher.json" % (k // args.per))
            continue
        for i, c in enumerate(chunk, 1):
            r = got.get(i, "")
            if not keep(c["student"], r, " ".join(m["content"] for m in c["msgs"])):
                dropped += 1
                continue
            kept_same += r == c["student"]
            examples.append({"messages": c["msgs"] + [{"role": "assistant", "content": r}], "source": c["source"],
                             "student": c["student"]})
        print("packet %d done: %d examples so far" % (k // args.per, len(examples)), flush=True)
    random.Random(7).shuffle(examples)
    nval = max(1, int(len(examples) * args.val)) if examples else 0
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for e in examples[nval:]:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    with open(args.out.replace(".jsonl", "_val.jsonl"), "w", encoding="utf-8") as fh:
        for e in examples[:nval]:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("examples: %d (%d unchanged from the student), %d dropped by the blank/number check, %d held back"
          % (len(examples), kept_same, dropped, nval))


if __name__ == "__main__":
    main()
