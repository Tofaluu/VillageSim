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
_DATA_DIR = os.path.join(ROOT, "data")


def _json(name):
    with open(os.path.join(_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def _data_json(name):
    with open(os.path.join(_DATA_DIR, name), encoding="utf-8") as f:
        return json.load(f)


with open(os.path.join(_DIR, "npc_rules.txt"), encoding="utf-8") as _f:
    _RULES = _f.read().rstrip()
_APPRAISAL = _json("appraisal.json")
_APPRAISAL_DATA = _data_json("appraisal.json")
_MEMORY = _json("memory_section.json")

_GUARD = _json("guard.json")
LEAK = re.compile("|".join("(?:%s)" % p for p in _GUARD["meta_patterns"]), re.I)
_PLAYER_ATTR_RE = re.compile(
    _GUARD.get(
        "player_attribution",
        r"\b(?:you(?:\s+(?:just|once|earlier|yourself|really|actually|even))?\s+(?:said|asked|called|wrote|spoke|mentioned|claimed|told|mean|meant)|you(?:'re|\s+are)\s+(?:calling|saying|asking|talking\s+about)|(?:what|why)\s+(?:do|did)\s+you\s+mean\s+by|what\s+you\s+call(?:ed)?|your\s+(?:own\s+)?words?)\b",
    ),
    re.I,
)
GUARD_RETRY_NOTE = _GUARD["retry_note"]
FALLBACK_LINES = _GUARD["fallback_lines"]


def _sentence_for_offset(text, start):
    cur = 0
    for m in re.finditer(r"[.!?](?:\s+|$)", text):
        if start < m.end():
            return text[cur:m.end()], start - cur
        cur = m.end()
    return text[cur:], start - cur


def _is_quoted_span(sent, rel_start):
    norm = sent.replace("‘", "'").replace("’", "'").replace("“", '"').replace("”", '"')
    in_s, in_d = False, False
    for i, ch in enumerate(norm):
        if i == rel_start and (in_s or in_d):
            return True
        if ch == '"':
            in_d = not in_d
        elif ch == "'":
            prev_a = i > 0 and norm[i - 1].isalpha()
            next_a = i + 1 < len(norm) and norm[i + 1].isalpha()
            if not (prev_a and next_a):
                in_s = not in_s
    return False


def leaks(dialogue, player_context=""):
    """Output guard: does the reply talk about AI / prompts / the game (outside a quote attributed to the player)?"""
    ps_low = (player_context or "").lower()
    for m in LEAK.finditer(dialogue or ""):
        sent, rel_s = _sentence_for_offset(dialogue, m.start())
        in_q = _is_quoted_span(sent, rel_s) and bool(re.search(r"\b(?:you|your|you're|you've)\b", sent, re.I))
        attr = in_q or bool(_PLAYER_ATTR_RE.search(sent[:rel_s]))
        if not attr:
            return True
        if player_context:
            words = [w for w in re.findall(r"[a-z]+", m.group(0).lower()) if len(w) >= 2]
            if not any(re.search(r"\b" + re.escape(w) + r"\b", ps_low) for w in words):
                return True
    return False


def fallback_line(seed):
    return FALLBACK_LINES[abs(seed) % len(FALLBACK_LINES)]


APPRAISAL_SCHEMA = _APPRAISAL["schema"]


def _with_requests(schema):
    """Spec A7: the judge's request field may only name an enabled capability (data/capabilities.json) or none."""
    import village_capabilities as vc
    s = json.loads(json.dumps(schema))
    if "request" in s.get("properties", {}):
        s["properties"]["request"] = {"type": "string", "enum": ["none"] + vc.enabled()}
    return s


APPRAISAL_SCHEMA = _with_requests(APPRAISAL_SCHEMA)
TRUST_DELTA = _APPRAISAL["trust_delta"]
WORD_TRUST_DAILY_CAP = _APPRAISAL["word_trust_daily_cap"]


def _fill(template, **values):
    for k, v in values.items():
        template = template.replace("{%s}" % k, str(v))
    return template


def rules(name):
    return _fill(_RULES, name=name)


def appraisal_prompt(name):
    import village_capabilities as vc
    return _fill(_APPRAISAL["prompt"], requests=vc.menu().replace("{name}", name), name=name)  # the menu of what the player may ask (spec A7)


def judge_counts(r):
    """Spec F7: what the game counts from the judge's reply (sentiment, judgement), consistent with the judge's own reading.
    Sarcasm (hostile and praising) stays hostile without the praise; hostility with nothing hostile in the reading is neutral.
    Mirrors VillagePrompts::JudgeCounts."""
    c = _APPRAISAL["consistency"]
    s, j = r.get("sentiment", "neutral"), r.get("judgement", "neither")
    if s in c["hostile"] and j == "praises":
        return s, "neither"
    if r.get("act") in c["benign_acts"] and (s == "rude" or (s in c["hostile"] and j == "neither")):
        return c["neutral"], "neither"  # rudeness lies in insulting, accusing, threatening or mocking; a threat needs blame
    return s, j


_APOLOGY = _APPRAISAL["apology"]
_APOLOGY_RE = re.compile(_APOLOGY["pattern"], re.I)
APOLOGY_BONUS = _APOLOGY["bonus"]
APPRAISAL_ACTS = [s.strip().lower() for s in _APPRAISAL_DATA["acts"]]
APPRAISAL_ADDRESSEES = [s.strip().lower() for s in _APPRAISAL_DATA["addressees"]]
APPRAISAL_DEFAULT = dict(_APPRAISAL_DATA["default"])
APPRAISAL_TABLE = {
    act.lower(): {addr.lower(): dict(val) for addr, val in addrs.items()}
    for act, addrs in _APPRAISAL_DATA["table"].items()
}


def has_apology_words(line):
    return bool(_APOLOGY_RE.search(line))


def resolve_appraisal(npc_name, player_line, raw):
    """T-052 single-reading resolution. Mirrors VillagePrompts::ResolveAppraisal."""
    trimmed = (player_line or "").strip()
    is_q = trimmed.endswith("?")
    lower_line = trimmed.lower()

    act = str((raw or {}).get("act", "")).strip().lower()
    if act not in APPRAISAL_ACTS:
        act = "question" if is_q else "smalltalk"
    addressee = str((raw or {}).get("addressee", "")).strip().lower()
    if addressee not in APPRAISAL_ADDRESSEES:
        addressee = "self"

    if is_q and act in ("smalltalk", "answer"):
        act = "question"
    elif is_q and act == "apology" and not any(w in lower_line for w in ("sorry", "forgive", "pardon")):
        act = "question"

    row = APPRAISAL_TABLE.get(act, {}).get(addressee) or APPRAISAL_TABLE.get(act, {}).get("self") or APPRAISAL_DEFAULT
    out = dict(APPRAISAL_DEFAULT)
    out.update(row)
    out["act"] = act
    out["addressee"] = addressee

    tells = (raw or {}).get("tells") or {}
    tf = str(tells.get("field", "none")).strip().lower() if isinstance(tells, dict) else "none"
    tv = str(tells.get("value", "")).strip() if isinstance(tells, dict) else ""
    tv_lower = tv.lower()
    bad_val = (
        not tv
        or "?" in tv
        or tv_lower in ("none", "unknown", "nothing", "traveller", "traveler")
        or (npc_name and tv_lower == npc_name.strip().lower())
    )
    def content_words(text):
        words = []
        word = ""
        for char in text.lower():
            if char.isalnum():
                word += char
            elif word:
                words.append(word)
                word = ""
        if word:
            words.append(word)
        return [w for w in words if w not in ("a", "an", "the", "of", "from")]

    line_words = set(content_words(player_line or ""))
    value_words = content_words(tv)
    grounded = bool(value_words) and all(w in line_words for w in value_words)
    if tf in ("name", "origin", "purpose") and not bad_val and act not in ("question", "request") and grounded:
        out["tells_field"] = tf
        out["tells_value"] = tv
    else:
        out["tells_field"] = "none"
        out["tells_value"] = ""
    return out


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


def _heard_template():
    with open(os.path.join(ROOT, "data", "gossip.json"), encoding="utf-8") as f:
        return json.load(f)["heard_template"]


_HEARD = _heard_template()


def heard_parts(fact):
    """Spec G7: (teller, what was told) if the fact was stored as told by another villager (data/gossip.json heard_template),
    else ('', fact). Mirrors VillagePrompts::HeardParts."""
    pre, rest = _HEARD.split("{speaker}", 1)
    mid = rest.split("{fact}", 1)[0]
    if fact.startswith(pre) and mid in fact[len(pre):]:
        teller, body = fact[len(pre):].split(mid, 1)
        return teller, body
    return "", fact


def _key_words(text):
    stop = set(_GUARD["told_stop"])
    return {w for w in re.findall(r"[a-z']+", text.lower().replace("’", "'")) if len(w) >= 4 and w not in stop}


def told_by_mismatches(text, facts):
    """Spec G7 (E74): ['the player telling you that (Elder Maren told you)'] for each sentence of the reply that says the player
    told it something it only heard from another villager. facts: the villager's memories [{fact}]. Mirrors
    VillagePrompts::ToldByMismatches."""
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", text):
        s = sentence.lower().replace("’", "'")
        if not any(re.search(p, s) for p in _GUARD["told_claims"]):
            continue
        words = _key_words(s)
        best, best_n = None, 0
        for f in facts:
            teller, body = heard_parts(f["fact"])
            n = len(words & _key_words(body))
            if n > best_n:
                best, best_n = (teller, body), n
        if best and best[0] and best_n >= _GUARD["told_min_shared"]:
            note = "the player telling you that (%s told you)" % best[0]
            if note not in out:
                out.append(note)
    return out


def where_mismatches(text, known):
    """Spec K1: ['forest (the village does not know that; ...)'] for each direction, journey, creature or piece of land in a reply to a
    where-question that `known` (the game's answer and the player's line) does not contain. Mirrors VillagePrompts::WhereMismatches."""
    t, k = text.lower().replace("\u2019", "'"), known.lower().replace("\u2019", "'")
    out = []
    for p in _GUARD["where_words"]:
        for m in re.finditer(p, t):
            word = m.group(0)
            note = _GUARD["where_note"].replace("{word}", word)
            if word not in k and note not in out:
                out.append(note)
    return out


def player_mentions(text):
    """Spec V15: [the note] if the reply calls the person it talks to 'the player'. Mirrors VillagePrompts::PlayerMentions."""
    t = text.lower().replace("’", "'")
    return [_GUARD["player_note"]] if any(re.search(p, t) for p in _GUARD["player_words"]) else []


def promise_mismatches(text, backed):
    """Spec V12: ['promising to bring (you cannot do that)', ...] for each promise in the reply the game does not back. backed: the
    capabilities committed now (agreed this turn or still running). A verb of a capability is backed only while that capability is
    enabled and committed; a verb in unbackable_verbs that no capability has is never backed; other verbs are not checked; a
    speech verb aimed at the player is talk. Mirrors VillagePrompts::PromiseMismatches."""
    import village_capabilities as vc
    caps = vc.CAPS["capabilities"]
    out = []
    t = text.lower().replace("’", "'")
    for lead in _GUARD["promise_leads"]:
        for m in re.finditer(lead, t):
            verb, obj = m.group(1), m.group(2) or ""
            if verb in _GUARD["speech_verbs"] and obj in _GUARD["speech_objects"]:
                continue
            of = [k for k, c in caps.items() if verb in c.get("promise_verbs", [])]
            if of:
                if any(caps[k].get("enabled", True) and k in backed for k in of):
                    continue
                key = "promise_note_uncommitted" if any(caps[k].get("enabled", True) for k in of) else "promise_note_cannot"
            elif verb in _GUARD["unbackable_verbs"]:
                key = "promise_note_cannot"
            else:
                continue
            note = _GUARD[key].replace("{verb}", verb)
            if note not in out:
                out.append(note)
    return out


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
            teller, body = heard_parts(f["fact"])
            if teller:  # spec G7: told by another villager, and it knows by whom
                out += _fill(_MEMORY["heard_line"], when=when(f["day"], day, now), teller=teller, fact=body)
            else:
                out += _fill(_MEMORY["fact_line"], when=when(f["day"], day, now), fact=f["fact"])
    return out


with open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8") as _f:
    _VILLAGERS = json.load(_f)["villagers"]
_NAMES = {entity: villager["name"] for entity, villager in _VILLAGERS.items() if villager.get("name")}


def people_roles(entities):
    """[(display name, role, role words)] for these villagers (spec V13). The game builds the same from its characters."""
    return [(_NAMES[e], _VILLAGERS[e]["role"], _VILLAGERS[e]["role_words"]) for e in entities if e in _NAMES and e in _VILLAGERS]


def person_label(name, role):
    """'Garrick (the blacksmith)': how the prompt names a neighbour (spec V13). Mirror of VillagePrompts::PersonLabel."""
    return "%s (%s)" % (name, role) if role else name


def _alt(words):
    return "|".join(re.escape(x).replace(r"\ ", r"\s+") for x in sorted(set(words), key=lambda x: -len(x)))


def wrong_roles(text, people, speaker=""):
    """Spec V13: [(name, role word)] where the text sets a known person beside a role that is not theirs ('Garrick, our innkeeper',
    'Garrick the innkeeper', 'our innkeeper Garrick', 'Garrick is the innkeeper') or the speaker gives itself another's role ("I'm
    the innkeeper"). people = [(name, role, role words)]; speaker = the display name of who says it. Mirror of VillagePrompts::WrongRoles."""
    roles = set(_GUARD["role_words"])
    forms = {}  # how a person may be named -> display name
    for name, _, words in people:
        roles.update(words)
        forms[name.lower()] = name
        for part in name.split():
            if part not in NAME_EXEMPT:
                forms[part.lower()] = name
    if not forms:
        return []
    own = {name: set(words) for name, _, words in people}
    t = text.lower().replace("’", "'")
    NAME, ROLE = "(%s)" % _alt(forms), "(%s)" % _alt(roles)
    ART = "(?:(?:%s)\\s+)?" % _alt(_GUARD["role_articles"])
    MOD = "(?:(?:%s)\\s+){0,2}" % _alt(_GUARD["role_modifiers"])
    END = "(?![\\w'])(?!\\s+(?:%s)\\b)" % _alt(forms)  # 'Garrick, Elder Maren and I': the role word begins another's name
    pats = [  # (pattern, group of the name, group of the role)
        (r"\b%s\s*,\s*%s%s%s%s" % (NAME, ART, MOD, ROLE, END), 1, 2),
        (r"\b%s(?:\s+(?:is|was|remains)\s+|'s\s+(?=(?:%s)\s))%s%s%s%s" % (NAME, _alt(_GUARD["role_articles"]), ART, MOD, ROLE, END), 1, 2),
        (r"\b%s\s+the\s+%s%s%s" % (NAME, MOD, ROLE, END), 1, 2),
        (r"\b(?:%s)\s+%s%s\s*,?\s+%s\b" % (_alt(_GUARD["role_articles"]), MOD, ROLE, NAME), 2, 1),
    ]
    out = []
    for pat, gn, gr in pats:
        for m in re.finditer(pat, t):
            name, role = forms[m.group(gn)], " ".join(m.group(gr).split())
            if role not in own.get(name, set()) and (name, role) not in out:
                out.append((name, role))
    if speaker in own:
        for m in re.finditer(r"\bi(?:'m|\s+am|\s+was)\s+%s%s%s%s" % (ART, MOD, ROLE, END), t):
            role = " ".join(m.group(1).split())
            if role not in own[speaker] and (speaker, role) not in out:
                out.append((speaker, role))
    return out


def role_mismatches(text, people, speaker=""):
    """Spec V13, as the fact-check reports it: ['Garrick as the innkeeper (Garrick is the blacksmith)']. Mirror of VillagePrompts::RoleMismatches."""
    role_of = {name: role for name, role, _ in people}
    return ["%s as the %s (%s is %s)" % (n, r, n, role_of.get(n, "someone else")) for n, r in wrong_roles(text, people, speaker)]


def _place_forms():
    with open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8") as f:
        places = json.load(f)["places"]
    forms = {}  # every name of a place -> the place (file order wins for a name two places share)
    for k, p in places.items():
        for n in p.get("names", []):
            forms.setdefault(n.lower().replace("’", "'"), k)
    return forms


def wrong_places(text, here):
    """Spec V14: the places the text says the villager (or the villager and the player) is at right now that are not in `here`
    (the places it may truly claim, village_life.places_here). Claims are prompts/guard.json place_claims followed by an optional
    'the' and a place name. Mirror of FVillageLife::WrongPlaces."""
    forms = _place_forms()
    t = text.lower().replace("’", "'")
    NAME = "(%s)(?![\\w'])" % _alt(forms)
    out = []
    for lead in _GUARD["place_claims"]:
        for m in re.finditer(lead + "(?:the\\s+)?" + NAME, t):
            place = forms[" ".join(m.group(1).split())]
            if place not in here and place not in out:
                out.append(place)
    return out


def place_mismatches(text, here, display):
    """Spec V14, as the fact-check reports it: ['being at the square (you are not there)']. display: place -> its shown name."""
    return ["being at %s (you are not there)" % display(p) for p in wrong_places(text, here)]


def neighbours(names):
    """Mirror of VillagePrompts::Neighbours: who else lives in the village (spec V8)."""
    return _MEMORY["neighbours"].replace("{names}", ", ".join(sorted(names))) if names else ""


def system_prompt(persona, name, memory, sentiment="", apologised=False, extra="", goods="", others=()):
    """Mirror of UVillageDialogueSubsystem::BuildSystemPrompt (with what it can do for the player, spec V12)."""
    import village_capabilities as vc
    return (persona + "\n\n" + neighbours(others) + memory + goods + vc.abilities_line() + just_now(sentiment, apologised) + extra + "\n"
            + rules(name))


NUMBER_WORDS = _GUARD["number_words"]
UNGROUNDED_NOTE = _GUARD["ungrounded_note"]
_NUM_TOKEN = re.compile(r"[a-z]+|\d+(?:,\d{3})*")


def numbers_in(text):
    """Numbers stated in a text: digits, or number words (not 'one'/'a', too common to mean a claim). Mirror of VillagePrompts::NumbersIn."""
    out = set()
    for t in _NUM_TOKEN.findall(text.lower()):
        if t[0].isdigit():
            out.add(int(t.replace(",", "")))
        elif t in NUMBER_WORDS:
            out.add(NUMBER_WORDS[t])
    return out


NAME_EXEMPT = set(_GUARD["name_exempt"])
_NAME = re.compile(r"(?<![.!?]\s)(?<!^)\b([A-Z][a-z]+)\b")


def names_in(text):
    """Capitalised words in the middle of a sentence (names of people, places, events). Mirror of VillagePrompts::NamesIn."""
    out = set()
    for sentence in re.findall(r"[^.!?]+[.!?]*", text):
        words = re.findall(r"[A-Za-z']+", sentence)
        for wd in words[1:]:
            if wd.startswith("I'"):
                continue  # I'll, I'm, I've: never a name
            wd = re.sub(r"'s$|'$", "", wd)  # Garrick's -> Garrick
            if len(wd) > 1 and wd[0].isupper() and wd[1:].islower() and wd not in NAME_EXEMPT:
                out.add(wd)
    return out


def ungrounded(reply, context):
    """Spec V8/V9: numbers and names in the reply that the NPC was never given (not in the prompt or the conversation)."""
    ctx_words = set(re.findall(r"[a-z']+", context.lower()))
    names = sorted(n for n in names_in(reply) if n.lower() not in ctx_words)
    return sorted(numbers_in(reply) - numbers_in(context)) + names


CURRENCY = set(_GUARD["currency_words"])


def price_claims(sentence):
    """Amounts of coins stated in a sentence: '<number> coins' (digits or number words, 'one'/'a' included here)."""
    out = []
    toks = re.findall(r"[a-z]+|\d+", sentence.lower())
    for i, t in enumerate(toks[:-1]):
        if toks[i + 1] in CURRENCY:
            n = int(t) if t.isdigit() else NUMBER_WORDS.get(t, {"one": 1}.get(t))  # not 'a'/'an': "not a penny less" is no price
            if n is not None:
                out.append(n)
    return out


UNSURE_LINES = _GUARD["unsure_lines"]


def unsure_line(seed):
    return UNSURE_LINES[seed % len(UNSURE_LINES)]


def drop_ungrounded(reply, context):
    """Remove the sentences carrying ungrounded numbers (what the game shows if the retry is still ungrounded)."""
    keep = [s for s in re.findall(r"[^.!?]+[.!?]*", reply) if not ungrounded(s, context)]
    return " ".join(k.strip() for k in keep).strip()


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


def _village_name():
    m = re.search(r"in\s+([A-Za-z][A-Za-z'-]+)\.", _MEMORY.get("neighbours", ""), re.I)
    if m:
        return m.group(1)
    brief = _json("brief.json")
    m = re.search(r"in\s+([A-Za-z][A-Za-z'-]+)\.", brief.get("nobody_else", ""), re.I)
    return m.group(1) if m else ""


def _data_place_words():
    places = _data_json("life.json").get("places", {})
    words = set()
    for p in places.values():
        for n in p.get("names", []):
            words.update(re.findall(r"[a-z']+", n.lower().replace("\u2019", "'")))
    return words


def _all_data_role_words():
    roles = list(_GUARD.get("role_words", []))
    for v in _data_json("life.json").get("villagers", {}).values():
        roles.extend(v.get("role_words", []))
        r = (v.get("role") or "").lower()
        for art in ("the ", "a ", "an "):
            if r.startswith(art):
                r = r[len(art):]
                break
        if r:
            roles.append(r)
    return list(dict.fromkeys(roles))


def _claim_negated_clause(sentence_low, match_start):
    before = sentence_low[:match_start]
    cut = 0
    for m in re.finditer(_GUARD.get("clause_break_pattern", r",|;|:|\bbut\b|\bthough\b|\bhowever\b"), before, re.I):
        cut = m.end()
    return bool(re.search(_GUARD.get("negation_pattern", r"\b(no|not|never|none)\b|n't\b"), before[cut:], re.I))


def first_meeting_mismatches(text):
    """Spec CV1: familiarity claims in a first meeting. Mirror of VillagePrompts::FirstMeetingMismatches."""
    out = []
    pat = re.compile(r"\b(again|back to|come back|came back|welcome back|good to see you|nice to see you|met (you )?(earlier|before|yesterday)|remember you|last time|as before)\b", re.I)
    for m in pat.finditer(text or ""):
        msg = "acting as if you have met them before ('%s') when this is your first conversation with them" % m.group(1)
        if msg not in out:
            out.append(msg)
    vname = _village_name().lower()
    vclause = ("|in\\s+" + re.escape(vname)) if vname else ""
    past_pat = re.compile(
        r"\b(?:saw|seen|spoken(?:\s+with)?)\s+you\s+(?:before|earlier|yesterday)\b"
        r"|\bback\s+(?:here|again" + vclause + r")\b"
        r"|\byou\s+(?:were|passed\s+through|stopped\s+by)\b[^.!?]{0,25}\b(?:yesterday|before|earlier)\b"
        r"|\byou\s+were\s+just\s+passing\s+through\b",
        re.I,
    )
    neg_re = re.compile(_GUARD.get("negation_pattern", r"\b(no|not|never|none)\b|n't\b"), re.I)
    clause_re = re.compile(_GUARD.get("clause_break_pattern", r",|;|:|\bbut\b|\bthough\b|\bhowever\b"), re.I)
    for sent in re.findall(r"[^.!?]+[.!?]*", text or ""):
        if sent.strip().endswith("?"):
            continue
        for pm in past_pat.finditer(sent.replace("\u2019", "'")):
            before = sent[:pm.start()]
            cut = 0
            for cm in clause_re.finditer(before):
                cut = cm.end()
            if not neg_re.search(before[cut:]):
                msg = "acting as if you have met them before ('%s') when this is your first conversation with them" % pm.group(0)
                if msg not in out:
                    out.append(msg)
    return out


def populate_brief_item_stats(brief, item_aliases):
    """Extract out-of-stock items (brief none-left or job-offer shortages) and paired <N> <item> counts.
    Mirror of VillagePrompts::PopulateBriefItemStats."""
    out_of_stock = set()
    item_numbers = {}
    if not item_aliases:
        return out_of_stock, item_numbers
    alias_to_id = {k: v for k, v in item_aliases if k and v}
    item_alt = "|".join(re.escape(k) for k, _ in item_aliases if k)
    num_alt = "|".join([r"\d+"] + [re.escape(k) for k in NUMBER_WORDS])
    pair_re = re.compile(r"\b(" + num_alt + r")\s+(" + item_alt + r")\b", re.I)
    offer_short_re = re.compile(r"\b(?:out\s+of|short\s+(?:on|of)|low\s+on)\s+(" + item_alt + r")\b", re.I)
    for raw_line in (brief or "").splitlines():
        l = raw_line.lower().replace("\u2019", "'")
        if "none left" in l:
            for al, iid in item_aliases:
                if re.search(r"(?<![a-z0-9])" + re.escape(al) + r"(?![a-z0-9])", l):
                    out_of_stock.add(iid)
                    break
        for sm in offer_short_re.finditer(l):
            iid = alias_to_id.get(sm.group(1))
            if iid:
                out_of_stock.add(iid)
        for pm in pair_re.finditer(l):
            ntok, al = pm.group(1), pm.group(2)
            iid = alias_to_id.get(al)
            n = int(ntok) if ntok.isdigit() else NUMBER_WORDS.get(ntok)
            if iid and n is not None:
                item_numbers.setdefault(iid, set()).add(n)
    return out_of_stock, item_numbers


def claim_mismatches(inp, text):
    """T-053: deterministic claim checks against brief, records, jobs, roles, and places.
    Mirror of VillagePrompts::ClaimMismatches."""
    out = []
    if not (text or "").strip():
        return out
    brief_low = (inp.get("brief") or "").lower().replace("\u2019", "'")
    player_all_low = (inp.get("all_player_said_text") or "").lower().replace("\u2019", "'")
    ctx_low = brief_low + " " + player_all_low
    player_known_low = (inp.get("player_known_name") or "").strip().lower()
    absent_people = inp.get("absent_people") or []
    people = inp.get("people") or []
    speaker_name = inp.get("speaker_name") or ""
    has_heard = bool(inp.get("has_heard"))
    cur_player_lines = inp.get("current_conv_player_lines") or []
    cur_player_joined = " ".join(cur_player_lines).lower().replace("\u2019", "'")
    item_aliases = inp.get("item_aliases") or []
    brief_out_of_stock = set(inp.get("brief_out_of_stock_items") or ())
    brief_item_nums = inp.get("brief_item_numbers") or {}

    data_roles = _all_data_role_words()
    for _, _, rws in people:
        data_roles.extend(rws)
    role_alt = _alt(data_roles) if data_roles else ""
    art_alt = _alt(_GUARD.get("role_articles", ["a", "an", "the", "our", "my", "your"]))
    mods = _GUARD.get("role_modifiers", [])
    mod_alt = ("(?:(?:" + _alt(mods) + r")\s+){0,2}") if mods else ""

    own_exclusive = []
    for pname, _, rws in people:
        if pname.lower() == speaker_name.lower():
            for rw in rws:
                if not any(on.lower() != speaker_name.lower() and rw in orws for on, _, orws in people):
                    if rw.lower() not in own_exclusive:
                        own_exclusive.append(rw.lower())

    life_place_words = _data_place_words()
    where_words = _GUARD.get("where_words", [])
    place_noun_pat = where_words[-1] if where_words else ""

    alias_to_id = {k: v for k, v in item_aliases if k and v}
    item_alt = "|".join(re.escape(k) for k, _ in item_aliases if k)
    num_alt = "|".join([r"\d+"] + [re.escape(k) for k in NUMBER_WORDS])
    quote_stop = {"that", "this", "what", "with", "from", "were", "have", "just", "about", "like", "your", "here", "time", "been"}
    neg_re = re.compile(_GUARD.get("negation_pattern", r"\b(no|not|never|none)\b|n't\b"), re.I)

    def add_out(msg):
        if msg not in out:
            out.append(msg)

    for raw_sent in re.findall(r"[^.!?]+[.!?]*", text):
        sent = raw_sent.strip()
        s_low = sent.lower().replace("\u2019", "'")

        # 1. Vocative direct address to an absent villager
        for abs_name in absent_people:
            if not abs_name or (player_known_low and abs_name.lower() == player_known_low):
                continue
            esc = re.escape(abs_name)
            lead_voc = r"(?:^|\b(?:tell|ask|oh)\s+)" + esc + r",\s+[^.!?]{0,30}\b(?:could you|would you|can you|will you|do you)\b"
            if re.search(lead_voc, sent, re.I):
                add_out("speaking to %s as if they were here" % abs_name)
            end_voc = r",\s*" + esc + r"\s*[.!?]?$"
            if re.search(end_voc, sent, re.I):
                role_appos = ("(?:" + role_alt + ")|") if role_alt else ""
                appos = r"(?:\b(?:" + role_appos + r"is|was|with|see|ask|tell|from|for|to|about|like|than|and)\b|\b(?:" + art_alt + r")\s+(?:[a-z']+\s+){0,2}[a-z']+)\s*,\s*" + esc
                if not re.search(appos, sent, re.I):
                    add_out("addressing %s as if they were in front of you" % abs_name)

        # 2. Villager roles from data + 3rd-person own exclusive role
        if role_alt:
            if re.search(r"\byou(?:'re|\s+are)\s+(?:" + art_alt + r")\s+" + mod_alt + r"(?:" + role_alt + r")\b", s_low):
                add_out("calling the traveller a villager role they do not hold")
        for rw in own_exclusive:
            if re.search(r"\b(?:to|from|with|by)\s+the\s+(?:village\s+)?" + re.escape(rw) + r"\b", s_low):
                add_out("referring to another %s when none else lives here" % rw)

        # 3. Shortages and paired item counts against the brief
        if item_alt:
            short_pat = r"\b(?:out\s+of|short\s+(?:on|of)|low\s+on)\s+(" + item_alt + r")\b|\b(" + item_alt + r")(?:'s|\s+is|\s+are)?\s+(?:low|gone|out|short|scarce|in\s+short\s+supply)\b"
            for sm in re.finditer(short_pat, s_low):
                al = sm.group(1) or sm.group(2)
                iid = alias_to_id.get(al)
                if iid and iid not in brief_out_of_stock:
                    add_out("claiming you are out or short of %s (not in your brief)" % al)
            for pm in re.finditer(r"\b(" + num_alt + r")\s+(" + item_alt + r")\b", s_low):
                ntok, al = pm.group(1), pm.group(2)
                iid = alias_to_id.get(al)
                n = int(ntok) if ntok.isdigit() else NUMBER_WORDS.get(ntok)
                if iid and n is not None and n not in brief_item_nums.get(iid, set()) and (ntok + " " + al) not in cur_player_joined:
                    add_out("stating %d %s (your brief does not state that amount)" % (n, al))
        if re.search(r"\bsold\s+out\b|\bsold\s+the\s+last\b", s_low) and "sold out" not in ctx_low and "sold the last" not in ctx_low:
            add_out("claiming stock was sold out (you only know you have none left)")
        if re.search(r"\b(?:i'm|i am|still|we're|we are)\s+(?:short|running\s+low)\b", s_low) and not brief_out_of_stock:
            add_out("claiming to be short on stock (not in your brief)")

        # 4. Denied gossip when nobody told you
        if not has_heard and absent_people:
            who_alt = "|".join(re.escape(a) for a in absent_people) + "|he|she"
            gossip_pat = r"\b(" + who_alt + r")\b[^.!?]{0,25}\b(?:said|told|asked|mentioned|was\s+asking|(?:has|'s)\s+been\s+(?:saying|asking))\b"
            for gm in re.finditer(gossip_pat, s_low):
                if not neg_re.search(gm.group(0)) and not _claim_negated_clause(s_low, gm.start()):
                    subj = gm.group(1)
                    if subj not in ("he", "she") or any(a.lower() in s_low or a.lower() in cur_player_joined for a in absent_people):
                        add_out("claiming another villager told or asked you something when nobody has")

        # 5. "told ... just now" vs told earlier
        if re.search(r"\byou(?:\s+\w+){0,2}\s+(?:told|said|gave|mentioned)\b[^.!?]{0,30}\b(?:just\s+now|in\s+this\s+conversation)\b", s_low):
            mentions_name = ("name" in s_low) or (player_known_low and re.search(r"(?<![a-z0-9])" + re.escape(player_known_low) + r"(?![a-z0-9])", s_low))
            in_cur = player_known_low and re.search(r"(?<![a-z0-9])" + re.escape(player_known_low) + r"(?![a-z0-9])", cur_player_joined)
            if mentions_name and "told you just now" not in brief_low and not in_cur:
                add_out("saying they told you just now when they told you earlier")

        # 6. Quoted player speech accuracy
        if re.search(r"\b(?:you(?:\s+\w+){0,2}\s+(?:said|asked|called|wrote|spoke|mentioned)|you\s+speak\s+of|was\s+what\s+you\s+said)\b", s_low):
            norm_q = sent.replace("\u2018", "'").replace("\u2019", "'").replace("\u201c", '"').replace("\u201d", '"')
            for qm in re.finditer(r"(?<![A-Za-z])'([^']{2,80})'|\"([^\"]{2,80})\"", norm_q):
                qtext = (qm.group(1) or qm.group(2) or "").lower()
                for w in re.findall(r"[a-z]+", qtext):
                    if len(w) >= 4 and w not in quote_stop and not re.search(r"(?<![a-z0-9])" + re.escape(w) + r"(?![a-z0-9])", player_all_low):
                        add_out("misquoting what the player said ('%s')" % w)

        # 7. Data-driven place nouns: grounded only if in data/life.json places or in the brief
        if place_noun_pat:
            cue_pat = r"\b(?:the|a|an|this|that|these|those|in|at|to|from|by|near|into|across|beyond|through|over)\s+(" + place_noun_pat.replace(r"\b", "") + r")\b"
            for plm in re.finditer(cue_pat, s_low):
                pword = plm.group(1).lower()
                if pword not in life_place_words and not re.search(r"(?<![a-z0-9])" + re.escape(pword) + r"(?![a-z0-9])", ctx_low):
                    add_out("mentioning '%s' (not in village places or your brief)" % pword)
    return out
