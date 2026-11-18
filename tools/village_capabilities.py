"""
The capability contract, phase 1 (spec A7, A8; docs/NPC_CAPABILITIES.md): what a player can ask a villager to do, read by the
judge from a menu the game supplies, resolved by the game against real places and items. Mirrors VillageCapabilities.cpp.

    menu()                         the judge's menu of enabled capabilities (prompts/appraisal.json {requests})
    resolve(request, target, line, pending=False)
        -> {"cap", "handler", "kind", "place", "items", "said", "source"}
           source "judge": the judge's reading, resolved; "phrases": the phrase lists in data (A5); "" asks nothing (the trade
           and job phrase rules in Quests.handle still look at the line, as before).

Rules: the life together requests in the words decide first; then, if the trade and job rules read the line (or the line
with typos of known words corrected), the line goes to them as before; otherwise the judge's reading of an enabled capability
does. The target is resolved against place names and item aliases
(whole names in the target, then in the line; then the same after correcting typos of known words: one edit, two for long words). Unknown
or disabled capabilities are ignored. While a trade or job offer of this villager waits for an answer (pending), trade and job
requests stay with the trade rules, so "ill take 4" still refers to the offer (spec T15).
"""
import json
import os
import re

import village_life as vl
import village_world as vw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
with open(os.path.join(ROOT, "data", "capabilities.json"), encoding="utf-8") as _f:
    CAPS = json.load(_f)
_TOKEN = re.compile(r"[a-z0-9']+")


def enabled():
    """Ids of the enabled capabilities, in file order."""
    return [k for k, c in CAPS["capabilities"].items() if c.get("enabled", True)]


def menu():
    """'lead (take the player to a place in the village); eat_with (...)' for the judge."""
    return "; ".join(CAPS["menu_line"].replace("{id}", k).replace("{menu}", CAPS["capabilities"][k]["menu"]) for k in enabled())


def abilities_line():
    """Spec V12: what the reply prompt says the villager can do with or for the player (the enabled capabilities' 'can')."""
    return CAPS["abilities_line"].replace("{abilities}", "; ".join(CAPS["capabilities"][k]["can"] for k in enabled()))


def _person_in(text, people):
    """The villager a text names (by a word of its name, or a role word), or ''. people: [(id, display name, role words)]."""
    toks = _TOKEN.findall(text.lower())
    for pid, name, roles in people:
        words = [w for w in _TOKEN.findall(name.lower()) if w not in vl.TOGETHER["skip_words"]] + [r.lower() for r in roles]
        if any(w in toks for w in words):
            return pid
    return ""


def _person_words(people):
    return sorted({w for _, name, roles in people for w in _TOKEN.findall(name.lower()) + [r.lower() for r in roles]
                   if len(w) >= CAPS["typo"]["min_len"]})


def _correct_people(text, people):
    """Typos of villagers' names or roles corrected, as correct() does for places and items."""
    words = _person_words(people)
    out = []
    for t in _TOKEN.findall(text.lower()):
        if len(t) >= CAPS["typo"]["min_len"] and t not in words:
            t = min((w for w in words if near(t, w)), key=lambda w: (edits(t, w), w), default=t)
        out.append(t)
    return " ".join(out)


def _phrase_person(line, cap, people):
    """Spec A6: the villager a capability's phrases name in the line, or ''. A phrase is whole words, with {person}: skip words,
    then a word of a villager's name or role (a typo of one counts); or {pronoun} (him/her/them) with a villager named anywhere."""
    c = CAPS["capabilities"][cap]
    toks = _TOKEN.findall(correct_people_line(line, people))
    skip = vl.TOGETHER["skip_words"]
    for phrase in c.get("phrases", []):
        p = phrase.split()
        for i in range(len(toks)):
            j, ok, who = i, True, ""
            for w in p:
                if w == "{person}":
                    while j < len(toks) and toks[j] in skip:
                        j += 1
                    who = _person_in(toks[j], people) if j < len(toks) else ""
                    ok = bool(who)
                elif w == "{pronoun}":
                    ok = j < len(toks) and toks[j] in c.get("pronouns", [])
                    who = _person_in(" ".join(toks), people) if ok else ""
                    ok = ok and bool(who)
                else:
                    ok = j < len(toks) and toks[j] == w
                if not ok:
                    break
                j += 1
            if ok and who:
                return who
    return ""


def _phrase_thing(line, cap):
    """Spec K1: (item, place) a capability's {thing} phrases name: the phrase's words, then the rest of the line names a known
    item (first) or place, typos corrected; (None, '') when no phrase matches or what follows names nothing known."""
    c = CAPS["capabilities"][cap]
    toks = _TOKEN.findall(correct(line))
    for phrase in c.get("phrases", []):
        p = phrase.split()
        if p[-1] != "{thing}":
            continue
        head = p[:-1]
        for i in range(len(toks) - len(head) + 1):
            if toks[i:i + len(head)] != head:
                continue
            rest = " ".join(toks[i + len(head):])
            items = vw.mentioned_items(rest)
            if items:
                return items, ""
            place = _place_in(rest)
            if place:
                return None, place
    return None, ""


def correct_people_line(line, people):
    return _correct_people(line, people) if people else line.lower()


def _vocab():
    words = set()
    for name, _ in vl.PLACE_NAMES:
        words.update(name)
    for alias, _ in vw._ALIASES:
        words.update(alias)
    return sorted(w for w in words if len(w) >= CAPS["typo"]["min_len"])


VOCAB = _vocab()


def edits(a, b):
    """Edits from a to b: insertions, deletions, changes, and swaps of two neighbouring letters (optimal string alignment)."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            c = 0 if a[i - 1] == b[j - 1] else 1
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + c)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                d[i][j] = min(d[i][j], d[i - 2][j - 2] + 1)
    return d[len(a)][len(b)]


def near(word, known):
    """A typo of a known word: 1 edit away, or up to 2 when the known word has typo.two_from letters or more (not if equal)."""
    limit = 2 if len(known) >= CAPS["typo"]["two_from"] else 1
    return word != known and abs(len(word) - len(known)) <= limit and edits(word, known) <= limit


def correct(text):
    """The text in lower-case tokens, each word of at least typo.min_len letters that is not a known word replaced by the nearest
    known word it is a typo of (fewest edits, then alphabetical)."""
    out = []
    for t in _TOKEN.findall(text.lower()):
        if len(t) >= CAPS["typo"]["min_len"] and t not in VOCAB:
            t = min((w for w in VOCAB if near(t, w)), key=lambda w: (edits(t, w), w), default=t)
        out.append(t)
    return " ".join(out)


def _place_in(text, food=False):
    toks = _TOKEN.findall(text.lower())
    for i in range(len(toks)):
        p = vl._place_at(toks, i)
        if p and (not food or "food" in vl.PLACES[p]["kinds"]):
            return p
    return ""


def _said(target):
    """The word a target names when it names nothing known: its last word that is not a skip word ('the old mill' -> 'mill')."""
    toks = [t for t in _TOKEN.findall(target.lower()) if t not in vl.TOGETHER["skip_words"]]
    return toks[-1] if toks else ""


def _target(out, ttype, target, line, people=()):
    """Resolves the capability's target into out (place, items, person, said)."""
    if ttype == "thing":  # an item first, then a place (spec K1)
        out["items"] = (vw.mentioned_items(target) or vw.mentioned_items(line) or vw.mentioned_items(correct(target))
                        or vw.mentioned_items(correct(line)))
        if not out["items"]:
            out["place"] = _place_in(target) or _place_in(correct(target)) or _place_in(line) or _place_in(correct(line))
        if not out["items"] and not out["place"]:
            out["said"] = _said(target)
    elif ttype == "person":
        out["person"] = (_person_in(target, people) or _person_in(line, people) or _person_in(_correct_people(target, people), people)
                         or _person_in(_correct_people(line, people), people))
        if not out["person"]:
            out["said"] = _said(target)
    elif ttype in ("place", "food_place"):
        food = ttype == "food_place"
        out["place"] = (_place_in(target, food) or _place_in(line, food) or _place_in(correct(target), food)
                        or _place_in(correct(line), food))
        if not out["place"] and ttype == "place":
            out["said"] = _said(target)
    elif ttype == "item":
        out["items"] = (vw.mentioned_items(line) or vw.mentioned_items(target) or vw.mentioned_items(correct(line))
                        or vw.mentioned_items(correct(target)))
        if not out["items"]:
            out["said"] = _said(target)


def resolve(request, target, line, pending=False, people=()):
    """What the game does with the judge's reading and the line. -> {cap, handler, kind, place, items, said, source, trade_line}.
    source: "phrases" (the life together requests named it), "trade" (the trade and job rules read the line, or its typo-corrected
    form in trade_line: they decide, exactly as before), "judge" (the judge's reading of an enabled capability), or "" (nothing)."""
    import village_quests as vq
    out = {"cap": "", "handler": "", "kind": "", "place": "", "items": [], "person": "", "said": "", "source": "", "trade_line": ""}
    caps = CAPS["capabilities"]
    target = target or ""
    # 1. the life together requests in the words ('take me to the old well')
    kind, place, said = vl.recognise_request(line)
    cap = next((k for k in enabled() if caps[k]["handler"] == "life." + kind), "") if kind else ""
    if cap:
        out.update(cap=cap, handler="life." + kind, kind=kind, place=place, said=said, source="phrases")
        if not place and caps[cap]["target"] == "food_place":
            _target(out, "food_place", target, line)
        elif not place and caps[cap]["target"] == "place":
            _target(out, "place", target, line)  # no place after the phrase, or a word that may be a typo of one
            out["said"] = "" if out["place"] else (said or out["said"])
        return out
    # 1b. a capability's own phrases naming a villager ('tell Garrick', 'let the smith know'; spec A6)
    for k in enabled():
        if not caps[k].get("phrases"):
            continue
        kind = caps[k]["handler"].split(".", 1)[1]
        if caps[k]["target"] == "thing":  # 'where do i find charcoal', 'wheres teh tavren' (spec K1)
            items, place = _phrase_thing(line, k)
            if items or place:
                out.update(cap=k, handler=caps[k]["handler"], kind=kind, items=items or [], place=place, source="phrases")
                return out
            continue
        who = _phrase_person(line, k, people)
        if who:
            out.update(cap=k, handler=caps[k]["handler"], kind=kind, person=who, source="phrases")
            return out
    # 2. the trade and job rules read the line as written, or with typos of items corrected: they decide, as before
    if vq.reads(line):
        out["source"] = "trade"
        return out
    fixed = correct(line)
    if vq.reads(fixed):
        out.update(source="trade", trade_line=fixed)
        return out
    # 3. the judge's reading of an enabled capability (a waiting offer keeps its follow-ups with the trade rules, spec T15)
    req = (request or "").strip().lower()
    if req not in enabled():
        return out
    handler = caps[req]["handler"]
    system, kind = handler.split(".", 1)
    if pending and system == "quests":
        return out
    out.update(cap=req, handler=handler, kind=kind, source="judge")
    _target(out, caps[req]["target"], target, line, people)
    return out


def effective(res, line):
    """(capability, items) the line ends up as: for source 'trade', what the trade rules read (for the eval)."""
    import village_quests as vq
    if res["source"] != "trade":
        return res["cap"], res["items"]
    r = vq.read_intent(res["trade_line"] or line)
    for flag, cap in (("ask_work", "give_work"), ("sell", "player_sells"), ("buy", "player_buys"), ("ask_price", "price")):
        if r[flag]:
            return cap, r["items"]
    return "", []
