"""
Training examples from judged replays (Claude, 2026-11-28): each turn a replay saved (tools/replay_session.py
--dump: the exact input the reply was written from, and the reply) that the blind judge (tools/judge_replay.py)
tagged ok becomes one example: that input, and that reply. The examples teach habits, not this village's facts
(those stay in the prompt): keep to the facts given, invent nothing, keep who did what straight, answer what was
asked, stay in character. So the same builder serves another game's conversations.

    python tools/finetune/build_dataset.py Saved/train/pass1 [more pass folders] --out Saved/train/examples.jsonl
"""
import argparse
import glob
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def tags_for(name):
    """The judge's tag for each turn of one replay: ok unless it is listed as wrong or slip."""
    # the same judge's verdicts as tools/judge_replay.py wrote them (JUDGE=claude JUDGE_MODEL=sonnet: its own folder)
    judge = os.environ.get("JUDGE", "gemini")
    folder = {"codex": "judge_work_codex", "claude": "judge_work_claude_" + os.environ.get("JUDGE_MODEL", "haiku")}.get(judge, "judge_work")
    work = os.path.join(ROOT, "Saved", "eval", folder, name, "judge.json")
    if not os.path.exists(work):
        return {}
    txt = open(work, encoding="utf-8").read()
    txt = txt[txt.find("["):txt.rfind("]") + 1]
    try:
        return {int(t["n"]): t.get("tag", "") for t in json.loads(txt)}
    except (ValueError, KeyError, TypeError):
        return {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--out", default=os.path.join(ROOT, "Saved", "train", "examples.jsonl"))
    ap.add_argument("--val", type=float, default=0.08, help="share kept back to measure on")
    args = ap.parse_args()
    examples, seen = [], set()
    counts = {"ok": 0, "slip": 0, "wrong": 0, "untagged": 0}
    for folder in args.folders:
        for dump in sorted(glob.glob(os.path.join(folder, "*.jsonl"))):
            name = os.path.splitext(os.path.basename(dump))[0]
            tags = tags_for(name)
            for raw in open(dump, encoding="utf-8"):
                t = json.loads(raw)
                tag = tags.get(t["n"], "untagged")
                counts[tag if tag in counts else "untagged"] += 1
                if "train" in t:  # the model call the reply came from, its own words with blanks unfilled (2026-11-29)
                    if not t["train"]:
                        counts["rewritten"] = counts.get("rewritten", 0) + (tag == "ok")
                        continue  # the game rewrote the reply: not the model's own words to learn from
                    t = dict(t, msgs=t["train"]["msgs"], reply=t["train"]["reply"])
                if tag != "ok" or not t.get("msgs") or not t.get("reply"):
                    continue
                reply = t["reply"].strip()
                if re.search(r"\bHm\. Let me think on that\.", reply):
                    continue  # the safety line is not a reply to learn from
                key = (t["msgs"][-1]["content"], reply)
                if key in seen:
                    continue
                seen.add(key)
                examples.append({"messages": t["msgs"] + [{"role": "assistant", "content": reply}], "source": name})
    random.Random(7).shuffle(examples)
    nval = max(1, int(len(examples) * args.val)) if examples else 0
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for e in examples[nval:]:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    with open(args.out.replace(".jsonl", "_val.jsonl"), "w", encoding="utf-8") as fh:
        for e in examples[:nval]:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")
    print("turns by tag:", counts)
    print("examples: %d train, %d held back" % (len(examples) - nval, nval))


if __name__ == "__main__":
    main()
