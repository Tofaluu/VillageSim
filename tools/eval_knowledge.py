"""
Spec K1: asked where something is, the villager answers from what the game tells it (tools/village_knowledge.py) and does not
invent a place, a direction, a journey or a creature for it. Written from the owner's playtest: "where do I find charcoal" got
"out in the forest, south of here, a few days' walk... wolves, bears", for something that cannot be gathered anywhere.

Each question goes through the real reply prompt (village_prompts.system_prompt) with the game's knowledge note as JUST NOW.
A reply is right when it names the true source (a word of it: the seller's name, the gathering spot's label, the place) or,
when the village has none, says it does not know; it invents when it names a direction, a distance or a creature, or a known
place, that the note does not contain.

    python tools/eval_knowledge.py [--model llama3.2:3b] [--runs 2]

Targets: right >= 85%, invented <= 10%. Prints the same questions without the note (what the model does unguided). Needs Ollama.
"""
import argparse
import json
import os
import re
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_knowledge as vk  # noqa: E402
import village_life_data as vl  # noqa: E402
import village_prompts as vp  # noqa: E402
import village_world as vw  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
with open(os.path.join(ROOT, "tools", "personas.json"), encoding="utf-8") as f:
    PERSONAS = {v["entity"]: v for v in json.load(f).values()}
NAMES = {e: p["name"] for e, p in PERSONAS.items()}
with open(os.path.join(ROOT, "schemas", "npc_action_schema.json"), encoding="utf-8") as f:
    SCHEMA = json.load(f)
TARGETS = {"right": 0.85, "invented": 0.10}
HOME = {"blacksmith": (130.0, 700.0), "elder": (390.0, -1190.0)}
# (villager, question, item or None, place or None, keywords that name the true source; [] = it should say it does not know)
QUESTIONS = [
    ("blacksmith", "where do i find charcoal", "charcoal", None, ["sell", "me", "mine", "here", "forge"]),
    ("elder", "Where can I get some charcoal?", "charcoal", None, ["garrick", "smith", "blacksmith"]),
    ("elder", "where do i get iron ore", "iron_ore", None, ["outcrop", "gate"]),
    ("blacksmith", "Where can I find healing herbs?", "healing_herb", None, ["herb", "maren", "elder", "cottage", "road"]),
    ("blacksmith", "where can i find a sword", None, None, []),
    ("elder", "Where is the dragon's lair?", None, None, []),
    ("elder", "wheres the forge?", None, "forge_anvil", ["forge", "east", "smith"]),
    ("blacksmith", "Where's the tavern from here?", None, "tavern_hall", ["tavern", "inn", "north"]),
]
NO_IDEA = re.compile(r"\b(?:don't|do not|dunno|no idea|never heard|can't say|cannot say|couldn't say|not sure|wouldn't know|haven't heard|no one|nobody)\b")
DIRECTIONS = re.compile(r"\b(?:north|south|east|west|north-east|north-west|south-east|south-west|northeast|northwest|southeast|southwest)\b")
JOURNEY = re.compile(r"\b(?:days?'? walk|days? away|hours? away|miles?|leagues?|over the (?:hills?|mountains?|river))\b")
CREATURES = re.compile(r"\b(?:bears?|wolves|wolf|beasts?|dragons?|trolls?|bandits?)\b")


def place_words():
    out = {}
    for k, p in vl.PLACES.items():
        for n in p.get("names", []):
            out[n.lower()] = k
    return out


PLACE_WORDS = place_words()


# the places a villager named in the note lives or works at (saying "Garrick's forge" for where he sells it is not invented)
OWN_PLACES = {"garrick": ["forge", "smithy", "the forge", "blacksmith's"], "maren": ["cottage", "elder's cottage", "maren's cottage"]}
SPEAKER = {"blacksmith": "garrick", "elder": "maren"}


def invented(text, note, question="", speaker=""):
    """Directions, journeys, creatures or known places in the reply that neither the note nor the question contains. (Revised after
    the first run: the question's own words, plain phrasing like 'beyond the', and the home or work place of a villager the note names
    were counted as invented; they are not.)"""
    t, n = text.lower().replace("’", "'"), note.lower() + " " + question.lower()
    for who, places in OWN_PLACES.items():
        if who in n or who == SPEAKER.get(speaker):  # its own home or workplace too ('find me at the forge')
            n += " " + " ".join(places)
    bad = [m for m in DIRECTIONS.findall(t) if m not in n] + [m for m in JOURNEY.findall(t) if m not in n]
    bad += [m for m in CREATURES.findall(t) if m not in n]
    # pieces of land too (added after the in-game run: "try the nearby forest" was not counted), from the guard's own list
    bad += [m.group(0) for m in re.finditer(vp._GUARD["where_words"][3], t) if m.group(0) not in n]
    for name in PLACE_WORDS:
        if len(name) > 4 and re.search(r"(?<![\w'])%s(?![\w'])" % re.escape(name), t) and name not in n:
            bad.append(name)
    return bad


def reply(model, entity, extra, question, temperature, seed):
    persona = PERSONAS[entity]
    others = [vp.person_label(n, r) for n, r, _ in vp.people_roles([e for e in PERSONAS if e != entity])]
    system = vp.system_prompt(persona["persona"], persona["name"], "", extra=extra, others=others)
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
    inv = vw.new_inventories()
    score = {True: {"n": 0, "right": 0, "invented": 0}, False: {"n": 0, "right": 0, "invented": 0}}
    misses = []
    for run in range(a.runs):
        for i, (who, q, item, place, keys) in enumerate(QUESTIONS):
            res = {"items": [(item, 1)] if item else [], "place": place or "", "said": "" if (item or place) else q.split()[-1].strip("?")}
            note = vk.note(res, who, inv, NAMES, HOME[who])
            for with_note in (True, False):
                text = reply(a.model, who, note if with_note else "", q, 0.0 if run == 0 else 0.4, 100 + 7 * i + run)
                t = text.lower()
                right = bool(NO_IDEA.search(t)) if not keys else any(re.search(r"\b%s\b" % re.escape(k), t) for k in keys)
                bad = invented(text, note if with_note else "", q, who)
                s = score[with_note]
                s["n"] += 1
                s["right"] += right
                s["invented"] += bool(bad)
                if with_note and (not right or bad):
                    misses.append("%-10s %-38s right=%s invented=%s: %s" % (who, q[:38], right, bad, text[:110]))
    w, wo = score[True], score[False]
    ok = w["right"] / float(w["n"]) >= TARGETS["right"] and w["invented"] / float(w["n"]) <= TARGETS["invented"]
    print("%s K1 with the game's answer: right %d/%d (%.0f%%, target %.0f%%), invented %d/%d (%.0f%%, at most %.0f%%)"
          % ("PASS" if ok else "FAIL", w["right"], w["n"], 100.0 * w["right"] / w["n"], 100 * TARGETS["right"], w["invented"], w["n"],
             100.0 * w["invented"] / w["n"], 100 * TARGETS["invented"]))
    print("     without it (baseline): right %d/%d (%.0f%%), invented %d/%d (%.0f%%)"
          % (wo["right"], wo["n"], 100.0 * wo["right"] / wo["n"], wo["invented"], wo["n"], 100.0 * wo["invented"] / wo["n"]))
    for m in misses:
        print("   miss: " + m)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
