"""
Training examples for a small reader (Claude, 2026-11-30): each labelled line (villager, open items, earlier talk, the
line, the acts a person means) laid out exactly as tools/dialogue_state.read_acts asks the model, so the trained
reader sees at play what it saw in training. Labels written by a Sonnet reader from real player lines; the held-out
probe lines (acts_cases*.json) are never among them.

    python tools/finetune/build_reader.py <labelled.jsonl> [...] --out Saved/train/reader.jsonl
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import dialogue_state as ds  # noqa: E402

FIELDS = ["says", "past", "does", "item", "kind", "thing", "qty", "coins", "about"]


def user_message(talk, line, villager):
    t = "\n".join('%s: "%s"' % (villager if who != "Traveller" else "Traveller", txt) for who, txt in talk[-4:])
    return (("Earlier talk, for context only (already handled; do not read it again):\n%s\n\n" % t) if t else "") + \
        'The one line to read now:\nTraveller: "%s"\n->' % line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    held = {c["line"].strip().lower() for f in ("acts_cases.json", "acts_cases_heldout.json", "acts_cases_heldout2.json", "acts_cases_heldout3.json")
            for c in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", f), encoding="utf-8"))["cases"]}
    rows, skipped = [], {"held": 0, "bad": 0}
    for path in args.inputs:
        for raw in open(path, encoding="utf-8"):
            if not raw.strip():
                continue
            try:
                ex = json.loads(raw)
                acts = [{k: a.get(k, None if k in ("item", "qty", "coins") else ("none" if k == "kind" else ("" if k != "past" else False)))
                         for k in FIELDS} for a in ex["acts"]]
                assert all(a["does"] in ds.DOES for a in acts)
                assert all(a["item"] is None or 1 <= a["item"] <= len(ex["items"]) for a in acts)
            except Exception:
                skipped["bad"] += 1
                continue
            if ex["line"].strip().lower() in held:
                skipped["held"] += 1
                continue
            items = "\n".join("%d. %s" % (n + 1, t) for n, t in enumerate(ex["items"])) or "(nothing)"
            system = ds.GUIDE.format(villager=ex["villager"], items=items)
            rows.append({"messages": [{"role": "system", "content": system},
                                      {"role": "user", "content": user_message(ex.get("talk", []), ex["line"], ex["villager"])},
                                      {"role": "assistant", "content": json.dumps({"acts": acts}, ensure_ascii=False)}]})
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("%d examples (skipped %s) -> %s" % (len(rows), skipped, args.out))


if __name__ == "__main__":
    main()
