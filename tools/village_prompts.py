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
WORD_TRUST_DAILY_CAP = _APPRAISAL["word_trust_daily_cap"]


def _fill(template, **values):
    for k, v in values.items():
        template = template.replace("{%s}" % k, str(v))
    return template


def rules(name):
    return _fill(_RULES, name=name)


def appraisal_prompt(name):
    return _fill(_APPRAISAL["prompt"], name=name)


_APOLOGY = _APPRAISAL["apology"]
_APOLOGY_RE = re.compile(_APOLOGY["pattern"], re.I)
APOLOGY_BONUS = _APOLOGY["bonus"]


def is_apology(line, trust):
    """Game rule: an apology only counts while the NPC has a grudge (trust < 0). Mirrors VillagePrompts::IsApology."""
    return trust < 0 and bool(_APOLOGY_RE.search(line))


def trust_delta(sentiment, line, trust):
    """Total trust change for one player line, given the NPC's current trust."""
    bonus = min(APOLOGY_BONUS, -trust) if is_apology(line, trust) else 0  # repairs a grudge, never creates goodwill
    return TRUST_DELTA.get(sentiment, 0) + bonus


def just_now(sentiment, apologised=False):
    return _APPRAISAL["just_now"].get(sentiment, "") + (_APOLOGY["just_now"] if apologised else "")


def period(hour):
    name = _MEMORY["periods"][-1]["name"]  # before the first entry wraps from the last
    for p in sorted(_MEMORY["periods"], key=lambda p: p["from_hour"]):
        if hour >= p["from_hour"]:
            name = p["name"]
    return name


def when(fact_day, day, this_conversation=False):
    """When something happened, relative to now (spec M7); this_conversation = stored since the open conversation began."""
    w = _MEMORY["when"]
    if this_conversation:
        return w["just_now"]
    ago = max(0, day - fact_day)
    if ago == 0:
        return w["today"]
    if ago == 1:
        return w["yesterday"]
    return _fill(w["days_ago"], n=ago)


def memory_section(day, hour, last_day, trust, disposition, facts, conversation_start=None):
    """last_day == 0 means never met. facts: [{day, hour, fact, imp}]; conversation_start = (day, hour) the open conversation began."""
    out = _fill(_MEMORY["today"], day=day, period=period(hour))
    if last_day == 0:
        out += _MEMORY["never_met"]
    else:
        out += _fill(_MEMORY["met_before"], last_when=when(last_day, day), trust=trust, disposition=disposition)
    if facts:
        out += _MEMORY["remember_header"]
        for f in sorted(facts, key=lambda f: (-f["imp"], -f["day"])):
            now = conversation_start is not None and f.get("hour") is not None and f["day"] * 24 + f["hour"] >= conversation_start[0] * 24 + conversation_start[1]
            out += _fill(_MEMORY["fact_line"], when=when(f["day"], day, now), fact=f["fact"])
    return out


def system_prompt(persona, name, memory, sentiment="", apologised=False, extra=""):
    """Mirror of UVillageDialogueSubsystem::BuildSystemPrompt."""
    return persona + "\n\n" + memory + just_now(sentiment, apologised) + extra + "\n" + rules(name)


def strip_stage_directions(text):
    """Remove *actions*, (asides) and [notes] from a reply: NPCs speak, they do not narrate. Mirror of ParseResponse."""
    out, depth, star = [], 0, False
    for ch in text:
        if ch == "*":
            star = not star
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        elif depth == 0 and not star:
            out.append(ch)
    return " ".join("".join(out).split())
