"""
Does a trained model fix what the plain one gets wrong? (Claude, 2026-11-28.) A focused test, far more sensitive than a
whole replay: take the moments of held-out replays the judge marked wrong, and as many it marked ok; have each model
answer those exact inputs (the same history, line and note: --dump of tools/replay_session.py); write each model's
answers as a transcript the blind judge can read (each moment with the three turns before it, numbered so only the
moment itself is counted); then judge it with tools/judge_replay.py and report per model: of the hard moments, how
many now ok; of the easy ones, how many still ok.

    python tools/finetune/hard_moments.py make --dumps Saved/eval/full/*_ho4.jsonl --models qwen3:4b-instruct-2507-q4_K_M village-4b-today
    python tools/judge_replay.py Saved/eval/moments/moments_*.txt --out Saved/eval/moments/judge.json
    python tools/finetune/hard_moments.py score
"""
import argparse
import glob
import json
import os
import random
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from judge_replay import turns  # noqa: E402

OUT = os.path.join(ROOT, "Saved", "eval", "moments")
OLLAMA = "http://localhost:11434/api/chat"


def tags_of(name):
    p = os.path.join(ROOT, "Saved", "eval", "judge_work", name, "judge.json")
    t = open(p, encoding="utf-8").read()
    return {x["n"]: x.get("tag", "") for x in json.loads(t[t.find("["):t.rfind("]") + 1])}


def reply(model, msgs):
    """One reply, asked the way the game asks (chat_proto.Villager.generate)."""
    body = {"model": model, "stream": False, "think": False, "keep_alive": "5m", "messages": msgs,
            "options": {"temperature": 0.7, "num_ctx": 4096, "num_predict": 90}}
    req = urllib.request.Request(OLLAMA, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["message"]["content"].strip()


def make(args):
    os.makedirs(OUT, exist_ok=True)
    picked = []
    for dump in args.dumps:
        name = os.path.splitext(os.path.basename(dump))[0]
        tags = tags_of(name)
        ts = {t["n"]: t for t in turns(os.path.join(os.path.dirname(dump), name + ".txt"))}
        rows = [json.loads(x) for x in open(dump, encoding="utf-8")]
        for r in rows:
            if r["n"] in ts and r.get("msgs") and tags.get(r["n"]) in ("wrong", "ok"):
                picked.append((name, r, ts, tags[r["n"]]))
    hard = [p for p in picked if p[3] == "wrong"]
    easy = [p for p in picked if p[3] == "ok"]
    random.Random(5).shuffle(easy)
    moments = hard + easy[:len(hard)]
    json.dump([{"src": n, "n": r["n"], "was": tag} for n, r, _, tag in moments], open(os.path.join(OUT, "moments.json"), "w"), indent=1)
    print("moments: %d hard, %d easy" % (len(hard), min(len(easy), len(hard))))
    for model in args.models:
        lines = []
        for k, (name, r, ts, tag) in enumerate(moments):
            base = (k + 1) * 10
            for j, prev in enumerate([ts.get(r["n"] - d) for d in (3, 2, 1)]):
                if prev and prev["reply"]:
                    lines.append("%d. you> %s" % (base + j + 1, prev["you"]))
                    lines.append("   %s" % prev["reply"])
                    lines += ["   [%s]" % g for g in prev["game"] if g.startswith(("decided", "inv"))]
            t = ts[r["n"]]
            who = t["reply"].split(">")[0] if t["reply"] else "Villager"
            lines.append("%d. you> %s" % (base + 5, t["you"]))
            lines.append("   %s> %s" % (who, reply(model, r["msgs"]).replace("\n", " ")))
            lines += ["   [%s]" % g for g in t["game"] if g.startswith(("decided", "inv"))]
            lines.append("")
        safe = re.sub(r"[^a-z0-9]+", "_", model.lower())
        open(os.path.join(OUT, "moments_%s.txt" % safe), "w", encoding="utf-8").write("\n".join(lines) + "\n")
        print("written:", model)


def score(args):
    moments = json.load(open(os.path.join(OUT, "moments.json")))
    for path in sorted(glob.glob(os.path.join(OUT, "moments_*.txt"))):
        name = os.path.splitext(os.path.basename(path))[0]
        tags = tags_of(name)
        res = {"wrong": [0, 0], "ok": [0, 0]}  # was -> [now ok, counted]
        for k, m in enumerate(moments):
            tag = tags.get((k + 1) * 10 + 5)
            if tag:
                res[m["was"]][1] += 1
                res[m["was"]][0] += tag == "ok"
                res[m["was"]].append(tag)
        fixed = [x for x in res["wrong"][2:]]
        kept = [x for x in res["ok"][2:]]
        print("%-40s hard moments: %d/%d now ok (%d still wrong) | easy moments: %d/%d still ok (%d now wrong)" % (
            name, res["wrong"][0], res["wrong"][1], fixed.count("wrong"), res["ok"][0], res["ok"][1], kept.count("wrong")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("make")
    m.add_argument("--dumps", nargs="+", required=True)
    m.add_argument("--models", nargs="+", required=True)
    sub.add_parser("score")
    a = ap.parse_args()
    make(a) if a.cmd == "make" else score(a)
