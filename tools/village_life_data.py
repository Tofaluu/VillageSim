"""
Pure data loaded from data/life.json and prompts/reflect.json (no life rules; spec T-016).
Consumers that only need place definitions, skip words, place names or reflection prompt templates import this module
without loading any simulation rules.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8") as _f:
    LIFE = json.load(_f)

PLACES = {k: v for k, v in LIFE["places"].items()}
TOGETHER = LIFE["together"]
_TOKEN = re.compile(r"[a-z0-9']+")
PLACE_NAMES = sorted(
    [(tuple(_TOKEN.findall(n.lower())), k) for k, p in PLACES.items() for n in p.get("names", [])],
    key=lambda t: -len(t[0]),
)
with open(os.path.join(ROOT, "prompts", "reflect.json"), encoding="utf-8") as _f:
    REFLECT = json.load(_f)
