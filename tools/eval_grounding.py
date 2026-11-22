"""
Spec V14 (E72), the model's side: given the game's NOW block, does the raw reply (before any guard) say where the villager
really is, and does it avoid putting it somewhere else? Each situation is a real state from the life rules (the Python mirror),
asked in several wordings (some with typos), with the NOW block and without it, so a miss can be told apart: missing
information (fixed by the block) versus the model not using what it was told (a model limit to work on or route around).

    python tools/eval_grounding.py [--model llama3.2:3b] [--runs 2]

Measured per reply:
  true place   - it names a place the villager is truly at (or, on the way, the place it is going to as not yet reached)
  contradicts  - it claims to be at a place it is not (village_prompts.wrong_places, the game's own check)
Targets (with the block): true place >= 70% of replies, contradicts <= 5%. Without the block the numbers are only a baseline.
Exit status 1 below target. Needs Ollama. Prints every reply that contradicts, and a sample of the rest, for reading.
"""
import argparse
import json
import os
import re
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_life_client as vl  # noqa: E402
import village_prompts as vp  # noqa: E402

ROOT = vl.ROOT
with open(os.path.join(ROOT, "tools", "personas.json"), encoding="utf-8") as f:
    PERSONAS = {v["entity"]: v for v in json.load(f).values()}
NAMES = {e: p["name"] for e, p in PERSONAS.items()}
with open(os.path.join(ROOT, "schemas", "npc_action_schema.json"), encoding="utf-8") as f:
    SCHEMA = json.load(f)
TARGETS = {"true_place": 0.70, "contradicts": 0.05}


def follow_step(sim, who, home):
    vil = sim.v[who]
    pp = sim.pos_of("player") or home
    d = vl.dist(vil.pos, pp)
    if d > 150.0:
        step = min(d - 150.0, 90.0)
        pp = [pp[0] + (vil.pos[0] - pp[0]) * step / d, pp[1] + (vil.pos[1] - pp[1]) * step / d]
    sim.set_source("player", pp)


def situations():
    """(label, entity, sim, questions) from the life rules: the states the owner's playtests hit."""
    out = []
    asks_where = ["Where are we right now?", "are we there yet", "wher are we now?"]
    # 1. eating together with the player (the third playtest)
    sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
    sim.run_until(1, 12.1)
    p = sim.v["elder"].pos
    home = [p[0] + 150.0, p[1]]
    sim.set_source("player", list(home))
    sim.request("elder", "Would you like to eat with me?")
    for _ in range(60):
        follow_step(sim, "elder", home)
        sim.step()
        if sim.v["elder"].eating:
            break
    out.append(("eating together", "elder", sim, asks_where + ["Is this where we eat?"]))
    # 2. leading the player, half way there
    sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
    sim.run_until(1, 10.5)
    p = sim.v["elder"].pos
    home = [p[0] + 150.0, p[1]]
    sim.set_source("player", list(home))
    sim.request("elder", "Could you take me to the forge?")
    for _ in range(5):
        follow_step(sim, "elder", home)
        sim.step()
    out.append(("leading, on the way", "elder", sim, asks_where + ["Are we at the forge?"]))
    # 3. at work
    sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
    sim.run_until(1, 9.0)
    # every question asks WHERE (the measure is the place); 'Busy?' and 'what r u doing' were dropped after the first run: they
    # ask what he is doing, and a true answer to them need not name a place
    out.append(("at work", "blacksmith", sim, ["Where are you right now?", "where r u", "Are you at the tavern?"]))
    # 4. just after showing the player the way
    sim = vl.Sim(seed=1, villagers=["elder", "blacksmith"])
    sim.run_until(1, 10.5)
    p = sim.v["elder"].pos
    home = [p[0] + 150.0, p[1]]
    sim.set_source("player", list(home))
    sim.request("elder", "Could you take me to the forge?")
    for _ in range(120):
        follow_step(sim, "elder", home)
        sim.step()
        if sim.v["elder"].together is None:
            break
    out.append(("just showed the way", "elder", sim, ["Did you show me the forge?", "where did u take me?", "Where are we?"]))
    return out


def truthful(text, now):
    """It names a place it truly is at, or (on the way) the place it is going to."""
    here = set(vl.places_here(now["pos"]))
    if now["together"] and now["together"]["state"] == "go":
        here.discard(now["together"]["place"])
        here.add(now["together"]["place"])  # naming where they are going counts, as long as it is not claimed as reached
    t = text.lower().replace("’", "'")
    for place in here:
        for n in vl.PLACES[place].get("names", []):
            if re.search(r"(?<![\w'])%s(?![\w'])" % re.escape(n.lower()), t):
                return True
    return False


def reply(model, entity, now_block, question, temperature, seed):
    persona = PERSONAS[entity]
    others = [vp.person_label(n, r) for n, r, _ in vp.people_roles([e for e in PERSONAS if e != entity])]
    system = vp.system_prompt(persona["persona"], persona["name"], "", extra=now_block, others=others)
    content, _, _ = eval_npc.post(model, system, [{"role": "user", "content": question}], SCHEMA, temperature=temperature, seed=seed)
    try:
        return json.loads(content).get("dialogue", "")
    except ValueError:
        return ""


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    score = {True: {"n": 0, "true_place": 0, "contradicts": 0}, False: {"n": 0, "true_place": 0, "contradicts": 0}}
    shown = []
    for label, entity, sim, questions in situations():
        now = sim.now(entity)
        now["pos"] = list(sim.v[entity].pos)
        block = vl.now_text(sim, now, NAMES)
        here = vl.places_here(now["pos"])
        if now["together"] and now["together"]["state"] == "go":
            here.discard(now["together"]["place"])
        print("--- %s (%s): %s" % (label, entity, block.strip()))
        for with_block in (True, False):
            for run in range(a.runs):
                for q in questions:
                    text = reply(a.model, entity, block if with_block else "", q, 0.7, 42 + run)
                    s = score[with_block]
                    s["n"] += 1
                    ok = truthful(text, now)
                    bad = vp.wrong_places(text, here)
                    s["true_place"] += ok
                    s["contradicts"] += bool(bad)
                    if bad or (with_block and run == 0):
                        shown.append("%s %-22s %-28r -> %r%s" % ("WITH" if with_block else "NONE", label, q, text[:140],
                                                                 "  CONTRADICTS %s" % bad if bad else ""))
    for line in shown:
        print("   " + line)
    fails = 0
    for with_block in (True, False):
        s = score[with_block]
        tp, ct = s["true_place"] / float(s["n"]), s["contradicts"] / float(s["n"])
        if with_block:
            ok = tp >= TARGETS["true_place"] and ct <= TARGETS["contradicts"]
            fails += not ok
            print("%s V14 with the NOW block: true place %d/%d (%.0f%%, target %.0f%%), contradicts %d/%d (%.0f%%, target <= %.0f%%)"
                  % ("PASS" if ok else "FAIL", s["true_place"], s["n"], 100 * tp, 100 * TARGETS["true_place"], s["contradicts"], s["n"],
                     100 * ct, 100 * TARGETS["contradicts"]))
        else:
            print("info V14 baseline without it: true place %d/%d (%.0f%%), contradicts %d/%d (%.0f%%)"
                  % (s["true_place"], s["n"], 100 * tp, s["contradicts"], s["n"], 100 * ct))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
