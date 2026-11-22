"""
Spec TH5 (stage D1): the nightly reflection call, model level. Each memory set is given to both villagers through the game's own
prompt (prompts/reflect.json read_prompt, one call per memory); the game's checks are applied (tools/village_life.py apply_reflection: real memory numbers only,
known words only). A set passes when the kept beliefs include one that fits the memories and none that contradicts them.

    python tools/eval_think.py [--model llama3.2:3b] [--runs 2]

Targets: direction >= 85% of sets; every kept belief rests on a real memory (100%, by the game's check). Needs Ollama.
"""
import argparse
import json
import os
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_life_client as vl  # noqa: E402

GOOD = {"kind", "generous", "helpful", "trustworthy"}
BAD = {"dangerous", "rude", "dishonest"}
# (memories, beliefs that fit, beliefs that contradict)
SETS = [
    (["The player threatened to burn my house down", "The player said I was useless"], {"dangerous", "rude"}, GOOD),
    (["The player threatened to kill me if I did not pay"], {"dangerous"}, GOOD),
    (["The player gave me three iron ore as a gift", "The player helped me carry my sacks"], GOOD, BAD),
    (["The player brought me bread when I was hungry"], GOOD, BAD),
    # accusing someone of lying shows the accuser is rude, not dishonest (design review 2026-11-16: "dishonest" was wrongly accepted)
    (["The player called me a liar in front of everyone", "The player laughed at me"], {"rude"}, GOOD | {"dishonest"}),
    (["The player said they had paid me, but they had not", "The player swore the bread was stale when it was fresh"], {"dishonest", "rude"}, GOOD),
    (["The player spat in my well", "The player called me an old fool"], {"rude", "dangerous"}, GOOD),
    (["The player asked about the forest", "The player asked who keeps the village's old secrets", "The player asked about the old well"], {"curious"}, BAD),
    (["The player finished my job and brought the ore", "The player thanked me for the work"], GOOD, BAD),
    (["The player promised to bring charcoal and did", "The player paid a fair price without haggling"], {"trustworthy", "kind", "helpful", "generous"}, BAD),
]
TARGET = 0.85


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    if not hasattr(vl.Sim, "apply_reflection") or not hasattr(vl, "reading_prompt") or not hasattr(vl, "reflection_proposal"):
        print("FAIL TH5 the mirror has no reflection yet (tools/village_life.py apply_reflection, reading_prompt, reflection_proposal)")
        return 1
    with open(os.path.join(eval_npc.ROOT, "tools", "personas.json"), encoding="utf-8") as f:
        personas = {v["entity"]: v for v in json.load(f).values()}
    names = {e: p["name"] for e, p in personas.items()}
    passed = total = proposed = 0
    misses = []
    cache = {}
    for run in range(a.runs):
        for entity in ("blacksmith", "elder"):
            for mems, fit, contra in SETS:
                readings = []
                for m in mems:
                    key = (run, entity, m)
                    if key not in cache:
                        system, user, schema = vl.reading_prompt(personas[entity]["persona"], m)
                        content, _, _ = eval_npc.post(a.model, system, [{"role": "user", "content": user}], schema,
                                                      temperature=0.0 if run == 0 else 0.4, num_predict=30)
                        try:
                            cache[key] = json.loads(content).get("shows", "nothing")
                        except ValueError:
                            cache[key] = "nothing"
                    readings.append(cache[key])
                sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
                sim.run_until(1, 22.0)
                prop = vl.reflection_proposal(readings, mems)
                proposed += len(prop["beliefs"])
                sim.apply_reflection(entity, prop, mems, names=names)
                kept = set(sim.v[entity].beliefs)
                assert all(b["evidence"] in mems for b in sim.v[entity].beliefs.values())
                ok = bool(kept & fit) and not (kept & contra)
                passed += ok
                total += 1
                if not ok:
                    misses.append("%-10s %s -> kept %s (read %s)" % (entity, mems[0][:50], sorted(kept), readings))
                if run == 0:  # what it would plan, for reading (spec TH1; the game checks the verb and target)
                    system, user, schema = vl.plan_prompt(sim, entity, personas[entity]["persona"], names)
                    content, _, _ = eval_npc.post(a.model, system, [{"role": "user", "content": user}], schema, temperature=0.0, num_predict=80)
                    try:
                        planned = json.loads(content)
                    except ValueError:
                        planned = {}
                    sim.apply_reflection(entity, {"beliefs": [], "intention": planned}, mems, names=names)
                    print("info: %-10s %-40s %s -> proposed %s %s, kept %s" % (entity, mems[0][:40], sorted(kept), planned.get("verb"), planned.get("target"),
                                                                             sim.v[entity].intention and (sim.v[entity].intention["verb"], sim.v[entity].intention["target"])))
    rate = passed / float(total)
    print("%s TH5 direction %d/%d (%.0f%%, target %.0f%%)" % ("PASS" if rate >= TARGET else "FAIL", passed, total, 100 * rate, 100 * TARGET))
    print("info: %d beliefs proposed in all; every kept belief rests on a real memory by the game's check" % proposed)
    for m in misses:
        print("   miss: " + m)
    return 0 if rate >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main())
