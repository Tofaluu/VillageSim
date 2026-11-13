"""
Loads prompts/ - the same files Source/VillageSimHD2D/Private/VillagePrompts.cpp reads - so the offline harnesses
(eval_npc.py, eval_reflect.py, sim_npc.py) always use the game's real wording, trust table and templates.
Nothing about the NPC prompt text should be written anywhere else.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DIR = os.path.join(ROOT, "prompts")


def _json(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as f:
        return json.load(f)


with open(os.path.join(_DIR, "npc_rules.txt"), encoding="utf-8") as _f:
    _RULES = _f.read().rstrip()
_APPRAISAL = _json("appraisal.json")
_MEMORY = _json("memory_section.json")

_GUARD = _json("guard.json")
LEAK = re.compile("|".join("(?:%s)" % p for p in _GUARD["meta_patterns"]), re.I)
GUARD_RETRY_NOTE = _GUARD["retry_note"]
FALLBACK_LINES = _GUARD["fallback_lines"]


def leaks(dialogue):
    """Output guard: does the reply talk about AI / prompts / the game?"""
    return bool(LEAK.search(dialogue))


def fallback_line(seed):
    return FALLBACK_LINES[abs(seed) % len(FALLBACK_LINES)]


APPRAISAL_SCHEMA = _APPRAISAL["schema"]
TRUST_DELTA = _APPRAISAL["trust_delta"]


def _fill(template, **values):
    for k, v in values.items():
        template = template.replace("{%s}" % k, str(v))
    return template


def rules(name):
    return _fill(_RULES, name=name)


def appraisal_prompt(name):
    return _fill(_APPRAISAL["prompt"], name=name)


def just_now(sentiment):
    return _APPRAISAL["just_now"].get(sentiment, "")


def period(hour):
    name = _MEMORY["periods"][-1]["name"]  # before the first entry wraps from the last
    for p in sorted(_MEMORY["periods"], key=lambda p: p["from_hour"]):
        if hour >= p["from_hour"]:
            name = p["name"]
    return name


def memory_section(day, hour, last_day, trust, disposition, facts):
    """last_day == 0 means never met. facts: [{day, fact, imp}]"""
    out = _fill(_MEMORY["today"], day=day, period=period(hour))
    if last_day == 0:
        out += _MEMORY["never_met"]
    else:
        out += _fill(_MEMORY["met_before"], last_day=last_day, trust=trust, disposition=disposition)
    if facts:
        out += _MEMORY["remember_header"]
        for f in sorted(facts, key=lambda f: (-f["imp"], -f["day"])):
            out += _fill(_MEMORY["fact_line"], day=f["day"], fact=f["fact"])
    return out


def system_prompt(persona, name, memory, sentiment=""):
    """Mirror of UVillageDialogueSubsystem::BuildSystemPrompt."""
    return persona + "\n\n" + memory + just_now(sentiment) + "\n" + rules(name)
