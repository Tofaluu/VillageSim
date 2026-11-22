"""
Spec K1: what the village knows about where things are, from the game's own data, told to a villager before it answers 'where
is X' (the where_is capability). The game decides the answer; the model only phrases it. Mirrors VillageKnowledge.cpp.

    sources(item, npc, inv, names, trade=None)   ['wild herbs west of ...', 'Elder Maren sells it (3 left)', ...]
    where_item_note(item, npc, inv, names)       the JUST NOW note for an item (or that nobody here has it)
    where_place_note(place, pos)                 the JUST NOW note for a place, from where the villager stands
    where_unknown_note(said)                     never heard of it
    note(resolved, npc, inv, names, pos)         the note for a resolved where_is request
"""
import json
import math
import os

import village_life_client as vlc
import village_life_data as vld
import village_world as vw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
with open(os.path.join(ROOT, "prompts", "knowledge.json"), encoding="utf-8") as _f:
    K = json.load(_f)
with open(os.path.join(ROOT, "data", "gather.json"), encoding="utf-8") as _f:
    GATHER = json.load(_f)
with open(os.path.join(ROOT, "data", "tasks.json"), encoding="utf-8") as _f:
    TRADE = json.load(_f)["trade"]


def direction(dx, dy):
    """8-way direction of the vector (dx north, dy east)."""
    a = math.degrees(math.atan2(dy, dx)) % 360.0  # 0 = north, 90 = east
    return K["directions"][int((a + 22.5) // 45) % 8]


def _nearest_named(x, y):
    best, bd = "", None
    for k, p in vld.PLACES.items():
        if not p.get("names"):
            continue
        d = math.hypot(p["x"] - x, p["y"] - y)
        if bd is None or d < bd:
            best, bd = k, d
    return best, bd


def sources(item, npc, inv, names, trade=None):
    """Where the village can get item, as the villager npc would say it. names: {villager id: display name}."""
    trade = TRADE if trade is None else trade
    out = []
    for s in GATHER["spots"]:
        if s["item"] != item:
            continue
        place, d = _nearest_named(s["x"], s["y"])
        shown = vlc.place_display(place)
        if d <= K["at_cm"]:
            out.append(K["source_gather"].replace("{label}", s["label"]).replace("{place}", shown))
        else:
            p = vld.PLACES[place]
            out.append(K["source_gather_dir"].replace("{label}", s["label"]).replace("{place}", shown)
                       .replace("{direction}", direction(s["x"] - p["x"], s["y"] - p["y"])))
    for who, t in trade.items():
        if item not in t.get("sells", []):
            continue
        stock = vw.count(inv, who, item)
        if who == npc:
            key = "source_sells_self" if stock > 0 else "source_sells_self_out"
        else:
            key = "source_sells" if stock > 0 else "source_sells_out"
        out.append(K[key].replace("{name}", names.get(who, who)).replace("{stock}", str(stock)))
    return out


def where_item_note(item, npc, inv, names, trade=None):
    src = sources(item, npc, inv, names, trade)
    shown = vw.CATALOGUE[item]["name"]
    if not src:
        return K["where_item_none"].replace("{item}", shown)
    return K["where_item"].replace("{item}", shown).replace("{sources}", "; ".join(src))


def where_place_note(place, pos):
    p = vld.PLACES[place]
    d = math.hypot(p["x"] - pos[0], p["y"] - pos[1])
    shown = vlc.place_display(place)
    if d <= K["distance"][0][0]:
        return K["where_place_here"].replace("{place}", shown)
    words = next(w for cm, w in K["distance"] if d <= cm)
    return K["where_place"].replace("{place}", shown).replace("{direction}", direction(p["x"] - pos[0], p["y"] - pos[1])).replace("{distance}", words)


def where_unknown_note(said):
    return K["where_unknown"].replace("{said}", said or "that")


def note(resolved, npc, inv, names, pos):
    """The note for a resolved where_is request (items first, then a place, else unknown)."""
    if resolved["items"]:
        return where_item_note(resolved["items"][0][0], npc, inv, names)
    if resolved["place"]:
        return where_place_note(resolved["place"], pos)
    return where_unknown_note(resolved["said"])
