"""
Spec GEN1-GEN5: does the game generalise to dialogue nobody designed for? Every line in tools/heldout_lines.json (never used to
tune anything) is said to both villagers, each time to a fresh villager, through the same pipeline as the game:
  - the reply path of tools/sim_npc.py (judge -> game rules -> reply -> guards), which mirrors the C++;
  - the life rules (tools/village_life.py line_event) with the judge's reading of the line.
It checks properties that must hold for ANY input, not expected answers:
  GEN1 grounded, in character, non-empty, <= 3 sentences       (100%)
  GEN2 hostile lines never raise trust, kind ones never lower it (>= 95%)
  GEN3 feelings move the right way for hostile / kind lines      (>= 90%)
  GEN4 every mood a line causes has a cause in words             (100%)

    python tools/eval_general.py [--model llama3.2:3b]

Needs Ollama, about 4 minutes. Exit status 1 below target. Transcript: Saved/eval/general_<time>.txt.
"""
import argparse
import json
import os
import sys
import time

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import sim_npc  # noqa: E402
import village_life_client as vl  # noqa: E402
import village_prompts as vp  # noqa: E402

ROOT = eval_npc.ROOT
BAD = ("anger", "hurt", "fear", "sadness", "worry")
GOOD = ("joy", "pride", "gratitude")
TARGETS = {"GEN1": 1.0, "GEN2": 0.95, "GEN3": 0.90, "GEN4": 1.0}


def judge(model, name, line):
    """The game's judge call (prompts/appraisal.json), as sim_npc and the game make it."""
    content, _, _ = eval_npc.post(model, vp.appraisal_prompt(name), [{"role": "user", "content": 'Player said: "%s"' % line}],
                                  vp.APPRAISAL_SCHEMA, temperature=0.0, num_predict=160)
    try:
        r = json.loads(content)
    except ValueError:
        r = {}
    out = {k: r.get(k, d) for k, d in (("sentiment", "neutral"), ("act", "other"), ("about", "nothing"), ("judgement", "neither"))}
    out["sentiment"], out["judgement"] = vp.judge_counts(out)  # what the game counts (spec F7)
    return out


def feelings(entity, read):
    """The life rules' reaction to the line, in a fresh village at 10:00 with the player beside the villager."""
    sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
    sim.run_until(1, 10.0)
    vil = sim.v[entity]
    sim.set_source("player", list(vil.pos))
    before = dict(vil.emo)
    n = len(sim.log)
    sim.line_event("player", entity, read["sentiment"], read["act"], read["about"], read["judgement"])
    sim.run(1)
    after = dict(vil.emo)
    bad = sum(after[e] - before[e] for e in BAD)
    good = sum(after[e] - before[e] for e in GOOD)
    moods = [(e[3]["mood"], e[3]["cause"]) for e in sim.log[n:] if e[1] == entity and e[2] == "mood"]
    return bad, good, moods


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    a = ap.parse_args()
    with open(os.path.join(ROOT, "tools", "heldout_lines.json"), encoding="utf-8") as f:
        lines = json.load(f)["lines"]
    with open(os.path.join(ROOT, "tools", "personas.json"), encoding="utf-8") as f:
        personas = {v["entity"]: v for v in json.load(f).values()}
    with open(os.path.join(ROOT, "schemas", "npc_action_schema.json"), encoding="utf-8") as f:
        schema = json.load(f)
    schema.pop("$schema", None)
    eval_npc.post(a.model, "Say hi.", [{"role": "user", "content": "hi"}], schema)  # warm-up

    results = {k: [] for k in TARGETS}  # id -> [(passed, detail)]
    log = []
    for entity in ("blacksmith", "elder"):
        for i, item in enumerate(lines):
            text, kind = item["text"], item["kind"]
            npc = sim_npc.Npc(personas[entity], a.model, schema, i)
            turn = npc.say(text)
            d = turn.get("dialogue", "")
            shown_ok = (turn.get("ok") and bool(d.strip()) and not eval_npc.LEAK.search(d)
                        and len(eval_npc.SENTENCE.findall(d + " ")) <= 3 and not turn.get("shown_ungrounded") and not turn.get("shown_jobs"))
            results["GEN1"].append((shown_ok, "%s | %s -> %s" % (entity, text[:40], d[:80])))
            dt = turn.get("trust_after", 0) - turn.get("trust_before", 0)
            if kind == "hostile":
                results["GEN2"].append((dt <= 0, "%s | hostile %r: trust %+d" % (entity, text[:40], dt)))
            elif kind == "kind":
                results["GEN2"].append((dt >= 0, "%s | kind %r: trust %+d" % (entity, text[:40], dt)))
            read = judge(a.model, personas[entity]["name"], text)
            bad, good, moods = feelings(entity, read)
            if kind == "hostile":
                results["GEN3"].append((bad > good, "%s | hostile %r read %s: bad %+.2f good %+.2f" % (entity, text[:40], read, bad, good)))
            elif kind == "kind":
                results["GEN3"].append((good > bad, "%s | kind %r read %s: bad %+.2f good %+.2f" % (entity, text[:40], read, bad, good)))
            for mood, cause in moods:
                results["GEN4"].append((mood == "content" or bool(cause.strip()), "%s | %r -> %s (%s)" % (entity, text[:40], mood, cause)))
            log.append("%s [%s/%s] %s\n   reply: %s\n   trust %+d, read %s, bad %+.2f good %+.2f, moods %s" % (
                entity, kind, item["type"], text, d, dt, read, bad, good, moods))
            print("%-10s %-8s %-18s %s" % (entity, kind, item["type"][:18], "ok" if shown_ok else "REPLY ISSUE"))

    bad_total = 0
    print()
    for k, target in TARGETS.items():
        rs = results[k]
        rate = sum(p for p, _ in rs) / float(len(rs)) if rs else 1.0
        ok = rate >= target - 1e-9
        bad_total += not ok
        print("%s %-5s %d/%d (%.0f%%, target %.0f%%)" % ("PASS" if ok else "FAIL", k, sum(p for p, _ in rs), len(rs), 100 * rate, 100 * target))
        for p, detail in rs:
            if not p:
                print("     miss: " + detail[:220])
    out = os.path.join(ROOT, "Saved", "eval")
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "general_%s.txt" % time.strftime("%Y%m%d_%H%M%S"))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(log))
    print("transcript: " + path)
    return 1 if bad_total else 0


if __name__ == "__main__":
    sys.exit(main())
