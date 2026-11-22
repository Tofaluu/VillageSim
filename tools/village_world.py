"""
Python mirror of the game's world rules: items, inventories and verified gifts (VillageInventorySubsystem.cpp).
Data comes from data/items.json, shared with the game. Keep the algorithm in step with the C++.
"""
import copy
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "items.json"), encoding="utf-8") as _f:
    ITEMS = json.load(_f)

CATALOGUE = ITEMS["items"]
GIFT = ITEMS["gift"]
NUMBER_WORDS = ITEMS["number_words"]
_TOKEN = re.compile(r"[a-z0-9']+")

# aliases as token tuples, longest first, so "iron dagger" wins over "iron"
_ALIASES = sorted(((tuple(a.split()), item) for item, d in CATALOGUE.items() for a in d["aliases"]), key=lambda t: -len(t[0]))


def tokens(line):
    return _TOKEN.findall(line.lower())


def new_inventories():
    return copy.deepcopy(ITEMS["start_inventory"])


def count(inv, owner, item):
    return inv.get(owner, {}).get(item, 0)


def name_of(item, qty=1):
    n = CATALOGUE[item]["name"]
    if qty == 1:
        return n
    return "%d %s" % (qty, {"loaf of bread": "loaves of bread", "mug of ale": "mugs of ale", "sack of grain": "sacks of grain",
                            "bundle of nails": "bundles of nails"}.get(n, n if n.endswith(("ore", "charcoal", "coin")) and n != "coin" else n + "s"))


def _quantity(toks, start):
    """Number written just before an item mention (allowing one adjective in between), default 1."""
    for back in (1, 2):
        i = start - back
        if i < 0:
            break
        t = toks[i]
        if t.isdigit():
            return int(t)
        if t in NUMBER_WORDS:
            return NUMBER_WORDS[t]
    return 1


def mentioned_items(line):
    """[(item, qty)] for every item named in the line."""
    toks = tokens(line)
    used = [False] * len(toks)
    found = []
    for alias, item in _ALIASES:
        n = len(alias)
        for i in range(len(toks) - n + 1):
            if tuple(toks[i:i + n]) == alias and not any(used[i:i + n]):
                for k in range(i, i + n):
                    used[k] = True
                found.append((i, item, _quantity(toks, i)))
    found.sort()
    merged = {}
    for _, item, qty in found:
        merged[item] = merged.get(item, 0) + qty
    return list(merged.items())


def is_gift_line(line):
    toks = tokens(line)
    text = " ".join(toks)
    padded = " " + text + " "
    if line.strip().endswith("?") or (toks and toks[0] in GIFT["question_words"]):
        return False  # a question or an offer, never a handover (spec S10)
    if any((" " + p + " ") in padded for p in GIFT["request_phrases"]):
        return False  # asking the NPC for something
    if any(w in toks for w in GIFT["promise_words"]):
        return False  # a promise or plan, not a handover: nothing changes hands until the player actually gives it
    return any(v in toks for v in GIFT["verbs"]) or any((" " + p + " ") in padded for p in GIFT["phrases"])


def parse_gift(line, inv, giver="player"):
    """
    -> dict(items=[(item, qty)], verified=bool, value=int). items empty = not a gift line / no item named.
    verified means the giver really holds everything named; only then should the transfer happen.
    """
    if not is_gift_line(line):
        return {"items": [], "verified": False, "value": 0}
    return make_gift(mentioned_items(line), inv, giver)


def make_gift(items, inv, giver="player"):
    """A handover of exactly these items (the buttons use this; typed lines go through parse_gift)."""
    if not items:
        return {"items": [], "verified": False, "value": 0}
    verified = all(count(inv, giver, it) >= q for it, q in items)
    value = sum(CATALOGUE[it]["value"] * q for it, q in items)
    return {"items": items, "verified": verified, "value": value}


def transfer(inv, src, dst, item, qty):
    if count(inv, src, item) < qty:
        return False
    inv[src][item] -= qty
    if inv[src][item] == 0:
        del inv[src][item]
    inv.setdefault(dst, {})
    inv[dst][item] = inv[dst].get(item, 0) + qty
    return True


def gift_trust(value):
    return max(1, min(GIFT["max_trust"], value // GIFT["value_divisor"]))


def describe(items):
    return ", ".join(name_of(i, q) for i, q in items)


def gift_note(verified, items):
    key = "just_now_verified" if verified else "just_now_unverified"
    return GIFT[key].replace("{items}", describe(items))


def gift_fact(items):
    return GIFT["fact_verified"].replace("{items}", describe(items))
