"""
One adapter that reads and writes (Claude, 2026-12-01): the writer's teacher examples (tools/finetune/teacher.py) and the
reading model's own calls with their answers (VILLAGE_DUMP_CALLS: step 1, importance, read-back), in one training set,
so one Nemotron does both jobs. A writer trained on writing alone dropped stored facts when it also did step 1
(village-teach, 12-01); keeping the reading model's own answers as examples keeps that job as it is, and frees the
memory of a second model beside the game (~3 GB on the GPU).

    python tools/finetune/build_combined.py --write Saved/train/teach_gem.jsonl --read Saved/train/step1_calls.jsonl \
        --out Saved/train/combined.jsonl [--read-share 1.0]

--read-share: reading examples per writing example (default 1.0, the two jobs evenly); duplicates of the same call
are kept once. A tenth of each is held back for measuring.
"""
import argparse
import hashlib
import json
import random


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", nargs="+", required=True)
    ap.add_argument("--read", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--read-share", type=float, default=1.0)
    args = ap.parse_args()
    rnd = random.Random(5)
    write = [e for p in args.write for e in load(p)]
    seen, read = set(), []
    for c in load(args.read):
        if not c.get("messages") or not c.get("reply"):
            continue
        k = hashlib.sha1(json.dumps(c["messages"], ensure_ascii=False).encode()).hexdigest()
        if k in seen:
            continue
        seen.add(k)
        read.append({"messages": c["messages"] + [{"role": "assistant", "content": c["reply"]}], "source": "read"})
    rnd.shuffle(read)
    read = read[:int(len(write) * args.read_share)]
    for e in write:
        e.setdefault("source", "write")
    out = {"write": write, "read": read}
    train, val = [], []
    for k, rows in out.items():
        nval = max(1, len(rows) // 10)
        val += rows[:nval]
        train += rows[nval:]
    rnd.shuffle(train)
    with open(args.out, "w", encoding="utf-8") as fh:
        for e in train:
            fh.write(json.dumps({"messages": e["messages"], "source": e.get("source")}, ensure_ascii=False) + "\n")
    with open(args.out.replace(".jsonl", "_val.jsonl"), "w", encoding="utf-8") as fh:
        for e in val:
            fh.write(json.dumps({"messages": e["messages"], "source": e.get("source")}, ensure_ascii=False) + "\n")
    print("write %d, read %d (of %d distinct calls): train %d, held back %d" % (len(write), len(read), len(seen), len(train), len(val)))


if __name__ == "__main__":
    main()
