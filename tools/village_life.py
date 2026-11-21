"""
Living world, stage L1 (ROADMAP 8b): a deterministic, headless simulation of the villagers' days.

Nothing here knows about specific situations. Villagers have needs that run down, emotions that fade, a relationship
with everyone they meet, and a small set of general activities scored by utility. Anything that happens is an *event*
with general features (how good or bad it is for whom, how threatening, who caused it); appraisal turns those features
into emotions and relationship changes, and the utility scores turn emotions into behaviour. So "the player threatened
the elder", "a wolf came through the gate" and "the blacksmith shouted at the farmer" all run through the same lines.

Rules and numbers live in data/life.json, which the game will read too. Randomness is a pure function of (seed, keys),
not a shared stream, so one change (say, an extra event) does not reshuffle every later roll: that keeps A/B runs
comparable (spec L5) and logs reproducible (L8).

    python tools/village_life.py --days 3 --seed 1      print a readable log of three days
Tests: tools/test_life.py (spec L1-L8 in docs/NPC_BEHAVIOR_SPEC.md).
"""
import argparse
import json
import math
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8") as _f:
    LIFE = json.load(_f)

PLACES = {k: v for k, v in LIFE["places"].items()}
with open(os.path.join(ROOT, "prompts", "reflect.json"), encoding="utf-8") as _f:
    REFLECT = json.load(_f)  # stage D1: the nightly reflection call (spec TH1)
with open(os.path.join(ROOT, "prompts", "life.json"), encoding="utf-8") as _f:
    LIFE_PROMPTS = json.load(_f)
NOW = LIFE["now"]
with open(os.path.join(ROOT, "data", "gossip.json"), encoding="utf-8") as _f:
    GOSSIP = json.load(_f)  # spec G6: whether a villager passes news on
NEEDS = ("energy", "satiety", "social")
EMOTIONS = ("joy", "sadness", "anger", "fear", "pride", "gratitude", "worry", "hurt")
WALK_CM_PER_MIN = 120.0
ARRIVE_CM = 25.0
NEAR_PLACE_CM = 300.0


def clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


def dist(a, b):
    # sqrt of the sum of squares, not math.hypot: the game's port (VillageLife.cpp) must give the same bits (spec LG1)
    dx, dy = a[0] - b[0], a[1] - b[1]
    return math.sqrt(dx * dx + dy * dy)


def in_window(h, a, b):
    """True if hour h lies in [a, b), where the window may wrap past midnight (b may exceed 24)."""
    a %= 24.0
    b %= 24.0
    return a <= h < b if a <= b else (h >= a or h < b)


TOGETHER = LIFE["together"]
_TOKEN = re.compile(r"[a-z0-9']+")


def _place_names():
    """[(name tokens, place)], longest first, in file order otherwise (spec A5)."""
    out = [(tuple(_TOKEN.findall(n.lower())), k) for k, p in PLACES.items() for n in p.get("names", [])]
    return sorted(out, key=lambda t: -len(t[0]))


PLACE_NAMES = _place_names()


def place_display(place):
    """How the villager is told a place: its first name ('the tavern')."""
    names = PLACES.get(place, {}).get("names", [])
    return names[0] if names else place


def _nearest_place(pos, within, skip=""):
    """The named place nearest pos within `within` cm (file order breaks ties), or ''."""
    best, bd = "", within
    for k, p in PLACES.items():
        if k == skip or not p.get("names"):
            continue
        d = math.hypot(pos[0] - p["x"], pos[1] - p["y"])
        if d <= bd and (not best or d < bd):
            best, bd = k, d
    return best


def places_here(pos):
    """Spec V14: every named place a villager at pos may truly say it is at (within now.claim_ok_cm)."""
    return {k for k, p in PLACES.items() if p.get("names") and math.hypot(pos[0] - p["x"], pos[1] - p["y"]) <= NOW["claim_ok_cm"]}


def now_text(sim, now, names):
    """Spec V14: the NOW block of the reply prompt, from the game's facts (Sim.now) and prompts/life.json now.
    names: entity -> display name. Mirrors UVillageLifeSubsystem::NowLine."""
    w = LIFE_PROMPTS["now"]
    who = lambda e: "the player" if e == "player" else names.get(e, e)  # noqa: E731
    if now["here"]:
        where = w["where"]["here"].replace("{here}", place_display(now["here"]))
    elif now["heading"] and now["near"]:
        where = w["where"]["heading_near"].replace("{near}", place_display(now["near"])).replace("{heading}", place_display(now["heading"]))
    elif now["heading"]:
        where = w["where"]["heading"].replace("{heading}", place_display(now["heading"]))
    elif now["near"]:
        where = w["where"]["near"].replace("{near}", place_display(now["near"]))
    else:
        where = w["where"]["out"]
    t = now["together"]
    doing, together, last = "", "", ""
    if t:
        tw = w["together"]
        if t["state"] == "go":
            together = tw["go"].replace("{place}", place_display(t["place"])) + (tw["waiting"] if t["waiting"] else "")
        elif t["eating"]:
            together = tw["eating"].replace("{place}", place_display(t["place"]))
        elif TOGETHER["activities"][t["kind"]]["target"] == "here":
            together = tw["wait"]
        else:
            together = tw["there"].replace("{place}", place_display(t["place"]))
    elif not now["heading"] or now["doing"] in ("visit", "confront", "flee", "approach", "talk"):
        # on the way somewhere, 'where' already says so; what it will do there is not yet what it is doing
        doing = w["doing"].get(now["doing"], "").replace("{other}", who(now["other"]))
    if now["last"]:
        lt = now["last"]
        what = TOGETHER["activities"][lt["kind"]]["what"].replace("{place}", place_display(lt["place"]))
        last = w["last"]["done" if lt["done"] else "cancelled"].replace("{what}", what).replace("{why}", lt["why"])
    return w["line"].replace("{where}", where).replace("{doing}", doing).replace("{together}", together).replace("{last}", last)


def _place_at(toks, i):
    for name, place in PLACE_NAMES:
        if tuple(toks[i:i + len(name)]) == name:
            return place
    return ""


def recognise_request(line):
    """Spec A5: (kind, place, said) if the line asks the villager to do something with the player, else ('', '', '').
    A place is the one named right after the request ('take me to the old well'); said = the word there when it names no known
    place ('the mill'). Eating together takes a known place named anywhere in the line. Mirrors FVillageLife::RecogniseRequest."""
    toks = _TOKEN.findall(line.lower())
    for kind, spec in TOGETHER["activities"].items():
        for phrase in spec["requests"]:
            p = phrase.split()
            for i in range(len(toks) - len(p) + 1):
                if toks[i:i + len(p)] != p:
                    continue
                j = i + len(p)
                if spec["target"] == "place":
                    while j < len(toks) and toks[j] in TOGETHER["skip_words"] and not _place_at(toks, j):
                        j += 1
                    place = _place_at(toks, j) if j < len(toks) else ""
                    return kind, place, ("" if place or j >= len(toks) else toks[j])
                if spec["target"] == "food":
                    for k in range(len(toks)):
                        place = _place_at(toks, k)
                        if place and "food" in PLACES[place]["kinds"]:
                            return kind, place, ""
                return kind, "", ""
    return "", "", ""


def memory_importance(judged, moved):
    """Spec M10 (E71): how memorable a line is for this villager: never less than the judge said, at least importance_per_stir
    times how much it moved the villager, at most 10. Mirrors FVillageLife::MemoryImportance."""
    per = LIFE["appraisal_rules"]["importance_per_stir"]
    return int(min(10, max(judged, int(per * moved + 0.5))))


def hash01(text):
    """FNV-1a 64 over the UTF-8 bytes, then the SplitMix64 finaliser; top 53 bits as [0, 1). Simple to port to C++ bit for bit.
    (CRC32 was used first: its outputs for keys that differ only in a day number were correlated, giving moods an 8-day cycle.)"""
    m = 0xFFFFFFFFFFFFFFFF
    h = 0xCBF29CE484222325
    for byte in text.encode("utf-8"):
        h = ((h ^ byte) * 0x100000001B3) & m
    h = (h + 0x9E3779B97F4A7C15) & m
    h = ((h ^ (h >> 30)) * 0xBF58476D1CE4E5B9) & m
    h = ((h ^ (h >> 27)) * 0x94D049BB133111EB) & m
    h ^= h >> 31
    return (h >> 11) / 9007199254740992.0


class Villager:
    def __init__(self, name, d):
        self.name = name
        self.d = d
        self.traits = d["traits"]
        self.home = d["home"]
        self.work = d["work"]
        p = PLACES[self.home]
        self.pos = [float(p["x"]), float(p["y"])]
        self.needs = {n: float(LIFE["needs"][n]["start"]) for n in NEEDS}
        self.emo = {e: 0.0 for e in EMOTIONS}
        self.emo_source = {e: "" for e in EMOTIONS}  # who or what last caused it
        self.emo_cause = {e: "" for e in EMOTIONS}   # what it was about, in words, when a line caused it (spec F3)
        self.emo_about = {e: "" for e in EMOTIONS}   # structured topic (GB1, GB3)
        self.rel = {}  # other -> {"affection", "familiarity", "fear"}
        self.activity = "sleep"
        self.reason = "night"
        self.place = self.home
        self.target_agent = ""
        self.busy_until = 0  # minute until which the current activity cannot be dropped (eating, talking)
        self.asleep = True
        self.wake_today = d["wake"]
        self.bed_today = d["bed"]
        self.day_mood = 0.0
        self.day_base = 0.0
        self.sleep_adj = 0.0
        self.day_cause = ""
        self.mood = 0.0
        self.mood_label = "content"
        self.force_decide = False
        self.eating = False
        self.indoors = True  # inside one's home (asleep, or taken refuge): hidden in the game, out of reach
        self.mood_cause = ""
        self.topic = 0.0          # something to tell the player (0..1), set by the game from memory (spec C1)
        self.topic_text = ""
        self.approach_until = 0   # no approaching the player again before this minute
        self.beliefs = {}         # stage D1: claim about the player -> {"strength", "evidence", "day"} (spec TH2)
        self.intention = None     # {"verb", "target", "reason", "until"}: tomorrow's plan, for one day
        self.together = None      # spec A5: what it promised to do with the player {"kind", "place", "pos", "state", ...}
        self.together_last = None # spec V14: the last one, ended {"kind", "place", "done", "why", "minute"}
        self.talking_with = ""    # spec C7: who it is in a conversation with (set by the game; "" = nobody)
        self.waiting = False      # leading the player, it stands still until they catch up (the game keeps it in place)

    def r(self, other):
        if other not in self.rel:
            self.rel[other] = {"affection": 0.0, "familiarity": 0.0, "fear": 0.0}
        return self.rel[other]


class Sim:
    def __init__(self, seed=1, villagers=None, start_day=1):
        self.seed = seed
        names = villagers or list(LIFE["villagers"].keys())
        self.v = {n: Villager(n, LIFE["villagers"][n]) for n in names}
        self.sources = {}  # non-villagers that can be near: "player", "wolf", ... -> [x, y]
        self.minute = (start_day - 1) * 1440 + 4 * 60  # days start at 04:00
        self.log = []
        self.pair_cooldown = {}
        self.stats = {}  # filled by the observer callbacks in tests; the sim itself only logs
        for vil in self.v.values():
            self._start_day(vil)

    # ---------- time and randomness ----------
    @property
    def day(self):
        return self.minute // 1440 + 1

    @property
    def hour(self):
        return (self.minute % 1440) / 60.0

    def rnd(self, *keys):
        """Uniform [0, 1) from (seed, keys): reproducible and independent of what else happened."""
        return hash01("|".join(str(k) for k in (self.seed,) + keys))

    def emit(self, who, kind, **kw):
        self.log.append((self.minute, who, kind, kw))

    # ---------- positions ----------
    def pos_of(self, name):
        if name in self.v:
            return self.v[name].pos
        return self.sources.get(name)

    def set_source(self, name, pos):
        if pos is None:
            self.sources.pop(name, None)
        else:
            self.sources[name] = [float(pos[0]), float(pos[1])]

    def set_talking(self, name, other):
        """Spec C7: the game says who a villager is in a conversation with ("" when it ends)."""
        self.v[name].talking_with = other or ""

    def talking_with_other(self, agent, me):
        """Spec C8: is `agent` (a villager or "player") in a conversation with someone other than `me`?"""
        if agent in self.v:
            return self.v[agent].talking_with not in ("", me)
        return any(o.talking_with == agent for n, o in self.v.items() if n != me)

    def approach_topic(self, vil):
        """What a villager walking up to the player will bring up (spec C1, C5; the game prepares its line from it, spec RS1)."""
        it = self._intention(vil)
        return vil.topic_text or (it["reason"] if it is not None and it["verb"] == "seek_player" else "")

    # ---------- thoughts (stage D1, spec TH1-TH3) ----------
    def apply_reflection(self, name, raw, memories, names=None, at=None):
        """What a night's reflection (the model's proposal) changes, decided by the game: a belief only with a real memory
        number as evidence and a known word, moving at most max_move of the way to the proposed strength; an intention only
        with a known verb that fits the beliefs (and, to warn, another villager), for the next day. `at` is the minute the
        villager fell asleep (in the game the answer comes later): the night it belongs to dates the beliefs and the plan."""
        vil = self.v[name]
        th = LIFE["thoughts"]
        night = ((self.minute if at is None else at) - 4 * 60) // 1440 + 1  # days start at 04:00
        for b in (raw.get("beliefs") or [])[:4]:
            c, ev = b.get("claim"), b.get("evidence")
            if c not in REFLECT["claims"] or isinstance(ev, bool) or not isinstance(ev, int) or not 1 <= ev <= len(memories):
                continue
            try:
                want = clamp(float(b.get("strength", 0.0)), 0.0, 1.0)
            except (TypeError, ValueError):
                continue
            cur = vil.beliefs[c]["strength"] if c in vil.beliefs else 0.0
            new = cur + th["max_move"] * (want - cur)
            if new < th["min_strength"]:  # argued down to nothing (spec TH8)
                if c in vil.beliefs:
                    del vil.beliefs[c]
                    self.emit(name, "belief_dropped", claim=c)
                continue
            vil.beliefs[c] = {"strength": new, "evidence": memories[ev - 1], "day": night}
            self.emit(name, "belief", claim=c, strength=new, evidence=memories[ev - 1])
        it = raw.get("intention") or {}
        verb, target = it.get("verb"), self._villager_named(it.get("target") or "", names or {})
        if verb in th["intentions"] and self._plan_fits(vil, th["intentions"][verb].get("requires", "any")) \
                and (verb != "warn" or (target in self.v and target != name)):
            vil.intention = {"verb": verb, "target": target if verb == "warn" else "", "reason": (it.get("reason") or "")[:120],
                             "until": night * 1440 + 4 * 60 + 1440}  # through the next day, to 04:00 after it
            self.emit(name, "intention", verb=verb, target=vil.intention["target"], reason=vil.intention["reason"])
        else:
            vil.intention = None

    def _villager_named(self, said, names):
        """A villager the model named, by id or by name (case and a leading 'the' ignored); '' if none."""
        k = said.strip().lower()
        k = k[4:] if k.startswith("the ") else k
        if not k:
            return ""
        for vid in self.v:
            if k == vid or k == names.get(vid, "").lower():
                return vid
        return ""

    def _plan_fits(self, vil, requires):
        """Spec TH2: an intention must fit what the villager believes about the player."""
        eff = LIFE["thoughts"]["effects"]
        if requires == "against":
            return any("fear_floor" in eff.get(c, {}) or "affection_ceiling" in eff.get(c, {}) for c in vil.beliefs)
        if requires == "unafraid":
            return not any("fear_floor" in eff.get(c, {}) for c in vil.beliefs)
        return bool(vil.beliefs)

    def _intention(self, vil):
        return vil.intention if vil.intention and self.minute < vil.intention["until"] else None

    def _belief_effects(self, vil):
        """Beliefs and the day's intention keep the villager's feelings for the player within bounds (data/life.json thoughts)."""
        if not vil.beliefs:
            return
        th = LIFE["thoughts"]
        fear_floor, aff_floor, aff_ceil = 0.0, None, None
        for c, b in vil.beliefs.items():
            e = th["effects"].get(c, {})
            if "fear_floor" in e:
                fear_floor = max(fear_floor, e["fear_floor"] * b["strength"])
            if "affection_floor" in e:
                aff_floor = e["affection_floor"] * b["strength"] if aff_floor is None else max(aff_floor, e["affection_floor"] * b["strength"])
            if "affection_ceiling" in e:
                aff_ceil = e["affection_ceiling"] * b["strength"] if aff_ceil is None else min(aff_ceil, e["affection_ceiling"] * b["strength"])
        if fear_floor <= 0.0 and aff_floor is None and aff_ceil is None:
            return
        r = vil.r("player")
        if r["fear"] < fear_floor:
            r["fear"] = fear_floor
        if aff_floor is not None and r["affection"] < aff_floor:
            r["affection"] = aff_floor
        if aff_ceil is not None and r["affection"] > aff_ceil:
            r["affection"] = aff_ceil

    def _plan_fear(self, vil, other):
        """Spec TH3/TH7: a plan to keep away from the player counts as fear of them, but only while the villager's shyness
        (timidity, fear felt now) outweighs its resolve (bravery, temper times anger felt now): personality and mood decide."""
        it = self._intention(vil) if other == "player" else None
        spec = LIFE["thoughts"]["intentions"][it["verb"]] if it is not None else {}
        if "keep_away_fear" not in spec:
            return 0.0
        th, t, e = LIFE["thoughts"], vil.traits, vil.emo
        resolve = th["resolve"]["bravery"] * t["bravery"] + th["resolve"]["temper_anger"] * t["temper"] * e["anger"]
        shy = th["shyness"]["timidity"] * (1.0 - t["bravery"]) + th["shyness"]["fear"] * e["fear"]
        return spec["keep_away_fear"] if shy > resolve else 0.0

    def _warn(self, teller, listener, it):
        """Telling someone what one believes about the player: the listener takes it on at warn_strength (hearsay)."""
        self.emit(teller.name, "warns", target=listener.name, reason=it["reason"])
        k = LIFE["thoughts"]["warn_strength"]
        for c, b in teller.beliefs.items():
            s = b["strength"] * k
            if s > (listener.beliefs[c]["strength"] if c in listener.beliefs else 0.0):
                ev = teller.name + " told me: " + b["evidence"]
                listener.beliefs[c] = {"strength": s, "evidence": ev, "day": self.day}
                self.emit(listener.name, "belief", claim=c, strength=s, evidence=ev)

    def spoke_with_player(self, name):
        """A conversation with the player just ended: no walking up to them again before the approach cooldown (spec C1, C6)."""
        vil = self.v[name]
        vil.approach_until = max(vil.approach_until, self.minute + LIFE["utility"]["approach"]["cooldown_minutes"])

    def set_topic(self, name, weight, text=""):
        """The game tells a villager it has something to say to the player (spec C1); 0 clears it."""
        vil = self.v[name]
        vil.topic, vil.topic_text = float(weight), text

    # ---------- doing things with the player (spec A5) ----------
    def _eat_score(self, vil):
        """What a meal is worth to it now (the eat option's own score), or None when it is full."""
        u = LIFE["utility"]
        if vil.needs["satiety"] >= u["eat"]["full"]:
            return None
        hungry = (1.0 - vil.needs["satiety"] / 100.0) ** 1.5
        mealtime = 1.0 if any(a <= self.hour < b for a, b in u["eat"]["meal_hours"]) else 0.0
        return u["eat"]["hungry"] * hungry + u["eat"]["mealtime"] * mealtime

    def _food_place(self, vil):
        """Where it would eat with the player: a place with food (not its home), the nearest it does not mind."""
        best = None
        for name, p in PLACES.items():
            if "food" not in p["kinds"]:
                continue
            score = -LIFE["utility"]["distance_cost_per_m"] * dist(vil.pos, (p["x"], p["y"])) / 100.0 - self._place_penalty(vil, name)
            if best is None or score > best[0]:
                best = (score, name)
        return best[1] if best else ""

    def _help(self, vil, kind, goal):
        """How much doing `kind` with the player is worth to it now (data/life.json together), and the strongest reason against
        it when that is its feelings for the player."""
        tg = TOGETHER
        r = vil.rel.get("player")
        aff = r["affection"] if r else 0.0
        lonely = 1.0 - vil.needs["social"] / 100.0
        fear = max(r["fear"] if r else 0.0, vil.emo["fear"] if vil.emo_source["fear"] == "player" else 0.0, self._plan_fear(vil, "player"))
        anger = vil.emo["anger"] if vil.emo_source["anger"] == "player" else 0.0
        h = tg["base"] + tg["affection"] * aff + tg["sociability"] * (vil.traits["sociability"] - 0.5) + tg["lonely"] * lonely \
            - tg["fear"] * fear - tg["anger"] * anger - LIFE["utility"]["distance_cost_per_m"] * dist(vil.pos, goal) / 100.0
        if tg["activities"][kind].get("satisfies") == "eat":
            e = self._eat_score(vil)
            h += e if e is not None else 0.0
        against, why = 0.0, "not worth it"  # the strongest of its feelings against the player, if any (the first on a tie)
        for amount, reason in ((tg["fear"] * fear, "afraid of player"), (tg["anger"] * anger, "angry at player"), (-tg["affection"] * aff, "dislikes player")):
            if amount > against:
                against, why = amount, reason
        return h, why

    def request(self, name, line):
        """Spec A5: the player asks the villager to do something with them. The game decides: {kind, place, accepted, why,
        unknown} (kind '' when the line asks nothing). Agreeing makes the promise at once; the villager starts on it."""
        kind, place, said = recognise_request(line)
        return self.request_known(name, kind, place, said)

    def request_known(self, name, kind, place, said=""):
        """Spec A5/A7: as request, when the game already knows what is asked (the judge's reading, resolved by
        village_capabilities.resolve). kind '' asks nothing. Mirrors FVillageLife::RequestKnown."""
        vil = self.v[name]
        if not kind:
            return {"kind": ""}
        spec = TOGETHER["activities"][kind]
        out = {"kind": kind, "place": place, "accepted": False, "why": "", "unknown": ""}
        if spec["target"] == "place" and not place:
            out["why"], out["unknown"] = ("unknown place" if said else "no place"), said
        elif vil.together is not None:
            out["why"] = "already promised"
        if out["why"]:
            self.emit(name, "together", activity=kind, place=place, accepted="no", why=out["why"])
            return out
        if spec["target"] == "food" and not place:
            place = self._food_place(vil)
        goal = list(vil.pos) if spec["target"] == "here" else list(self.place_pos(place))
        out["place"] = place
        h, against = self._help(vil, kind, goal)
        best = None
        for o in self._options(vil):
            if o[1] not in ("socialise", "idle", "visit", "approach") and (best is None or o[0] > best[0]):
                best = o
        if h > 0.0 and (best is None or h > best[0]):
            out["accepted"], out["why"] = True, "agreed"
            vil.together = {"kind": kind, "place": place, "pos": goal, "state": "go", "since": self.minute, "lost": -1,
                            "until": 0, "away": False, "waited": False}
            vil.force_decide = True
        else:
            out["why"] = against if h <= 0.0 or best is None else best[4]
        self.emit(name, "together", activity=kind, place=place, accepted="yes" if out["accepted"] else "no", why=out["why"])
        return out

    def _end_together(self, vil, done, why):
        t = vil.together
        self.emit(vil.name, "together_done" if done else "together_cancelled", activity=t["kind"], place=t["place"], why=why)
        vil.together_last = {"kind": t["kind"], "place": t["place"], "done": done, "why": why, "minute": self.minute}
        vil.together = None
        vil.waiting = False
        vil.eating = False

    def now(self, name):
        """Spec V14 (E72): the game's truth about the villager's present, for the reply prompt: here (the named place within
        now.here_cm; never a shared activity's place before it has arrived), near, heading (the place it is walking to), doing,
        other (who the activity is with), together (its state) and last (a shared activity ended within recent_minutes).
        Mirrors FVillageLife::Now."""
        vil = self.v[name]
        t = vil.together
        skip = t["place"] if t and t["state"] == "go" else ""
        here = _nearest_place(vil.pos, NOW["here_cm"], skip)
        near = "" if here else _nearest_place(vil.pos, NOW["near_cm"], skip)
        heading = ""
        if t and t["state"] == "go" and t["place"]:
            heading = t["place"]
        elif vil.place in PLACES and vil.activity not in ("visit", "confront", "approach") and dist(vil.pos, self.place_pos(vil.place)) > ARRIVE_CM:
            heading = vil.place
        if heading == here:
            heading = ""
        together = None
        if t:
            together = {"kind": t["kind"], "place": t["place"], "state": t["state"], "waiting": vil.waiting, "eating": vil.eating}
        last = None
        lt = vil.together_last
        if lt and not t and self.minute - lt["minute"] <= TOGETHER["recent_minutes"]:
            last = dict(lt)
        return {"here": here, "near": near, "heading": heading, "doing": vil.activity, "other": vil.target_agent,
                "together": together, "last": last}

    def share_choice(self, teller, listener, fact, asked=False):
        """Spec G6: does `teller` want to tell `listener` this fact about the player? fact: {importance, valence, about, hops,
        origin}. Returns {score, share, why}. Its own personality and feelings decide (data/gossip.json share); a fixed draw
        from teller, listener and day (how much it feels like talking to them today) adds variety. Mirrors FVillageLife::ShareChoice."""
        sh = GOSSIP["share"]
        t = self.v[teller]
        bad = clamp(-fact["valence"] / float(sh["valence_scale"]), 0.0, 1.0)
        aff_l = t.rel.get(listener, {}).get("affection", 0.0)
        aff_p = t.rel.get("player", {}).get("affection", 0.0)
        about = fact.get("about") or "nothing"
        care = LIFE["villagers"].get(listener, {}).get("values", {}).get(about, 0.0) if listener in LIFE["villagers"] else 0.0
        terms = [
            ("newsworthy", sh["news"] * fact["importance"] / 10.0),
            ("chatty", sh["chatty"] * (t.traits["sociability"] - 0.5)),
            ("close to " + listener, sh["friend"] * aff_l),
            ("it matters to " + listener, sh["relevant"] * care),
            ("keeps " + about + " to itself", -sh["guard"] if about in t.d.get("guards", []) else 0.0),
            ("fond of the player", -sh["protect"] * bad * max(0.0, aff_p)),
            ("dislikes the player", sh["spite"] * bad * max(0.0, -aff_p)),
            ("second-hand", -sh["hops"] * fact.get("hops", 0)),
            ("the player asked", (sh["asked"] + sh["asked_affection"] * aff_p) if asked else 0.0),  # spec A6: pass_message
        ]
        noise = (self.rnd("share", teller, listener, self.minute // 1440) - 0.5) * sh["noise"]
        score = sh["base"] + sum(v for _, v in terms) + noise
        share = score > 0.0
        if share:
            why = max(terms, key=lambda kv: kv[1])[0]
        else:
            low = min(terms, key=lambda kv: kv[1])
            why = low[0] if low[1] < 0.0 else "not worth telling"
        return {"score": score, "share": share, "why": why}

    def sit_score(self, who, activity):
        """Spec PO2: does `who`, arrived for `activity`, want to sit? Its own tiredness, calm and mood decide (data/life.json poses).
        Returns {score, sit, why}; why is the largest term. Mirrors FVillageLife::SitScore."""
        P = LIFE["poses"]
        vil = self.v[who]
        if activity not in P["activities"]:
            return {"score": 0.0, "sit": False, "why": "not a time to sit"}
        terms = [
            ("tired", P["tired"] * (1.0 - vil.needs["energy"] / 100.0)),
            ("calm", P["calm"] * (vil.traits["stability"] - 0.5)),
            ("a meal", P["meal"] if activity in P["meals"] else 0.0),
            ("restless", -P["restless"] if vil.mood_label in P["restless_moods"] else 0.0),
        ]
        score = P["base"] + sum(v for _, v in terms)
        sit = score > 0.0
        low = min(terms, key=lambda kv: kv[1])
        why = max(terms, key=lambda kv: kv[1])[0] if sit else (low[0] if low[1] < 0.0 else "rested")
        return {"score": score, "sit": sit, "why": why}

    def pick_news(self, teller, listener, facts):
        """Spec G6: of the facts the listener does not know, the one the teller most wants to tell (first wins a tie), if it wants
        to tell it; else (None, why it keeps the best one to itself). Mirrors FVillageLife::PickNews."""
        best, bc = None, None
        for f in facts:
            c = self.share_choice(teller, listener, f)
            if bc is None or c["score"] > bc["score"]:
                best, bc = f, c
        if best is None:
            return None, "nothing new"
        return (best, bc["why"]) if bc["share"] else (None, bc["why"])

    def emit_now(self, name):
        """The facts of Sim.now as a log entry (parity with the game, scenario=together)."""
        n = self.now(name)
        t, lt = n["together"] or {}, n["last"] or {}
        self.emit(name, "now", here=n["here"], near=n["near"], heading=n["heading"], doing=n["doing"], other=n["other"],
                  with_player=t.get("kind", ""), state=t.get("state", ""), place=t.get("place", ""),
                  waiting="yes" if t.get("waiting") else "no", eating="yes" if t.get("eating") else "no",
                  last=lt.get("kind", ""), last_done=("yes" if lt.get("done") else "no") if lt else "")

    def _act_together(self, vil):
        """Carry out the promise: walk there (with the player, at their pace), then stay, eat or wait."""
        t = vil.together
        spec = TOGETHER["activities"][t["kind"]]
        pp = self.pos_of("player")
        if t["state"] == "go":
            d = dist(vil.pos, t["pos"])
            if d > ARRIVE_CM:
                speed = WALK_CM_PER_MIN * LIFE["mood_effects"]["speed"].get(vil.mood_label, 1.0)
                if spec["with_player"] and (pp is None or dist(vil.pos, pp) > TOGETHER["follow_cm"] - speed):
                    vil.waiting = True  # the player has fallen behind: wait for them
                    if t["lost"] < 0:
                        t["lost"] = self.minute
                        if not t["waited"]:  # once per promise: the log says it happened, not every pause
                            t["waited"] = True
                            self.emit(vil.name, "waits_for_player", activity=t["kind"])
                    elif self.minute - t["lost"] >= TOGETHER["give_up_minutes"]:
                        self._end_together(vil, False, "the player did not follow")
                        vil.activity, vil.force_decide = "gave up", True
                    return
                vil.waiting = False
                t["lost"] = -1
                vil.indoors = False
                k = min(1.0, speed / d)
                vil.pos[0] += (t["pos"][0] - vil.pos[0]) * k
                vil.pos[1] += (t["pos"][1] - vil.pos[1]) * k
                return
            vil.waiting = False
            t["state"] = "there"
            self.emit(vil.name, "arrives", activity=t["kind"], place=t["place"])
            if spec["then"] == "eat":
                vil.eating = True
                vil.busy_until = self.minute + LIFE["activities"]["eat"]["minutes"]
                self.emit(vil.name, "meal", place=t["place"], **{"with": "player"})
            else:
                t["until"] = self.minute + (spec["then_minutes"] if spec["then"] == "stay" else spec["minutes"])
            return
        if spec["then"] == "eat":
            vil.needs["satiety"] += LIFE["activities"]["eat"]["satiety"] / LIFE["activities"]["eat"]["minutes"]
            if self.minute >= vil.busy_until:
                self._end_together(vil, True, "ate together")
                vil.activity, vil.force_decide = "done eating", True
            return
        if spec["then"] == "wait":
            near = pp is not None and dist(vil.pos, pp) <= spec["back_cm"]
            if pp is None or dist(vil.pos, pp) > spec["away_cm"]:
                t["away"] = True
            if t["away"] and near:
                self._end_together(vil, True, "the player came back")
                vil.activity, vil.force_decide = "done waiting", True
            elif self.minute >= t["until"]:
                self._end_together(vil, False, "waited long enough")
                vil.activity, vil.force_decide = "gave up", True
            return
        if self.minute >= t["until"]:
            self._end_together(vil, True, "arrived")
            vil.activity, vil.force_decide = "done", True

    def teleport(self, name, pos):
        vil = self.v[name]
        vil.pos = [float(pos[0]), float(pos[1])]

    def place_pos(self, place):
        p = PLACES[place]
        return (p["x"], p["y"])

    # ---------- the day ----------
    def _start_day(self, vil):
        cfg = LIFE["day"]
        d = self.day
        vil.wake_today = vil.d["wake"] + cfg["wake_jitter_minutes"] / 60.0 * (self.rnd("wake", vil.name, d) * 2 - 1)
        vil.bed_today = vil.d["bed"] + cfg["bed_jitter_minutes"] / 60.0 * (self.rnd("bed", vil.name, d) * 2 - 1)
        roll = (self.rnd("mood", vil.name, d) * 2 - 1) * cfg["mood_roll"] * (1.3 - vil.traits["stability"])
        vil.day_base = cfg["mood_carry"] * vil.day_base + roll  # carries over; tonight's sleep and the weather do not
        vil.sleep_adj = 0.0
        for c in list(vil.beliefs):  # a belief not supported again last night fades (spec TH2)
            b = vil.beliefs[c]
            if b["day"] < self.day - 1:
                b["strength"] = max(0.0, b["strength"] - LIFE["thoughts"]["fade"])
                if b["strength"] <= 0.0:
                    del vil.beliefs[c]
        w = self.weather()
        wmood = LIFE["weather"]["kinds"][w]["mood"] * (1.3 - vil.traits["stability"])
        vil.day_mood = vil.day_base + wmood
        if abs(wmood) >= abs(roll) and abs(wmood) > 0.08:
            vil.day_cause = ("enjoying the " if wmood > 0 else "dreary ") + LIFE["weather"]["kinds"][w]["noun"]
        else:
            vil.day_cause = "a good start to the day" if roll > 0.12 else "a bad start to the day" if roll < -0.12 else ""

    def weather(self, day=None):
        """The day's weather, the same for everyone: drawn from data/life.json weather odds."""
        d = self.day if day is None else day
        x = self.rnd("weather", d)
        for name, k in LIFE["weather"]["kinds"].items():
            x -= k["odds"]
            if x < 0:
                return name
        return name

    def _on_wake(self, vil):
        cfg = LIFE["day"]
        if vil.needs["energy"] < cfg["poor_sleep_energy"]:
            vil.sleep_adj = -0.25
            vil.day_mood += vil.sleep_adj
            vil.day_cause = "a poor night's sleep"
        self.emit(vil.name, "wake", hour=round(self.hour, 2))

    # ---------- events and appraisal ----------
    def event(self, source, target, desirability=0.0, threat=0.0, what="", about=""):
        """Something happened to target, caused by source ("" = nobody). Target and nearby villagers appraise it."""
        a = LIFE["appraisal"]
        tpos = self.pos_of(target)
        self.emit(target, "event", source=source, what=what, desirability=desirability, threat=threat)
        for vil in self.v.values():
            if vil.name == source:
                continue
            if vil.name == target:
                k = 1.0
            elif tpos is not None and not vil.asleep and dist(vil.pos, tpos) <= a["witness_radius"]:
                k = a["witness_scale"]
            else:
                continue
            self._appraise(vil, source, desirability * k, threat * k, about=about)

    def _appraise(self, vil, source, desirability, threat, cause="", about=""):
        a = LIFE["appraisal"]
        t = vil.traits
        if desirability > 0:
            self._feel(vil, "joy", desirability * a["joy_per_desirability"], source or cause or "something good", about=about)
            if source:
                self._affect(vil, source, desirability * a["affection_per_desirability"])
                relief = desirability * a["relief_per_desirability"]  # spec TH8: kindness from someone reassures
                if vil.emo_source["fear"] == source:
                    vil.emo["fear"] = max(0.0, vil.emo["fear"] - relief)
                if source in vil.rel:
                    vil.rel[source]["fear"] = max(0.0, vil.rel[source]["fear"] - relief)
        elif desirability < 0:
            loss = -desirability
            if source:
                self._feel(vil, "anger", loss * (a["anger_base"] + a["anger_per_temper"] * t["temper"]), source, about=about)
                self._affect(vil, source, -loss * a["affection_per_desirability"])
            else:
                self._feel(vil, "sadness", loss * a["sadness_per_loss"], cause or "something bad", about=about)
        if threat > 0:
            timid = 1.2 - t["bravery"]
            self._feel(vil, "fear", threat * a["fear_per_threat"] * timid, source or "danger", about=about)
            if source:  # fight or flight: the brave are angered by whoever threatens them
                self._feel(vil, "anger", threat * a["anger_per_threat_bravery"] * t["bravery"], source, about=about)
                r = vil.r(source)
                r["fear"] = clamp(r["fear"] + threat * a["relationship_fear_per_threat"] * timid, 0.0, 1.0)
        vil.force_decide = True

    def _feel(self, vil, emo, amount, source, cause="", about=""):
        vil.emo[emo] = clamp(vil.emo[emo] + amount, 0.0, 1.0)
        vil.emo_source[emo] = source
        vil.emo_cause[emo] = cause
        if amount > 0.0:
            vil.emo_about[emo] = about

    def line_event(self, source, target, sentiment, act, about, judgement, messenger_share=0.0):
        """Spec F2/F3: a line said to target, as the judge read it. The sentiment gives the general event (judge_to_event, with
        witnesses); then data/life.json appraisal_rules turn act x about x judgement x how much the villager cares into feelings.
        Nothing here names a villager, a line or a topic. Returns how much the line moved the villager: the sum of the feelings
        it raised (spec M10)."""
        before = list(self.v[target].emo.values())
        villager_line = source in self.v
        before_affection = self.v[target].rel.get(source, {}).get("affection", 0.0)
        self.emit(target, "line", source=source, act=act, about=about, judgement=judgement)
        f = LIFE["judge_to_event"].get(sentiment, {"desirability": 0.0, "threat": 0.0})
        if f["desirability"] != 0.0 or f["threat"] != 0.0:
            self.event(source, target, desirability=f["desirability"], threat=f["threat"], what=act + " " + about, about=about)
        vil = self.v[target]
        ar = LIFE["appraisal_rules"]
        care = vil.d.get("values", {}).get(about, 0.0)
        who = "the " + source if source == "player" else source
        cause = "%s %s %s" % (who, ar["act_words"].get(act, act), ar["about_words"].get(about, about))
        for r in ar["rules"]:
            if act not in r["acts"] or ("judgement" in r and judgement != r["judgement"]) or care < r.get("min_care", 0.0):
                continue
            if "sentiments" in r and sentiment not in r["sentiments"]:
                continue
            if r.get("guarded") and about not in vil.d.get("guards", []):
                continue
            amount = r["base"] + r["per_care"] * care
            if "trait" in r:
                amount *= vil.traits[r["trait"]]
            if "trait_inverse" in r:
                amount *= 1.0 - vil.traits[r["trait_inverse"]]
            if amount > 0.0:
                self._feel(vil, r["feel"], amount, source, cause, about)
            affection = r.get("affection", 0.0)
            if villager_line:
                affection += r.get("villager_affection_per_care", 0.0) * care
            if affection != 0.0:
                self._affect(vil, source, affection)
        if villager_line and messenger_share > 0.0:
            change = vil.rel.get(source, {}).get("affection", 0.0) - before_affection
            if change != 0.0:
                messenger = vil.r("player")
                messenger["affection"] = clamp(messenger["affection"] + messenger_share * change, -1.0, 1.0)
        vil.force_decide = True
        return sum(max(0.0, a - b) for a, b in zip(vil.emo.values(), before))

    def _affect(self, vil, other, amount):
        r = vil.r(other)
        r["affection"] = clamp(r["affection"] + amount * (1.0 - abs(r["affection"])), -1.0, 1.0)

    # ---------- mood ----------
    def _update_mood(self, vil):
        m = LIFE["moods"]
        e = vil.emo
        floors = {"energy": 40.0, "satiety": 40.0, "social": 20.0}  # loneliness only weighs on the mood when it is real
        stress = max(clamp(1.0 - vil.needs[n] / floors[n], 0.0, 1.0) for n in NEEDS)
        vil.mood = clamp(vil.day_mood + 0.6 * (e["joy"] - e["sadness"]) - 0.4 * e["anger"] - 0.4 * e["fear"] - 0.3 * stress
                         + 0.3 * (e["pride"] + e["gratitude"]) - 0.3 * (e["worry"] + e["hurt"]), -1.0, 1.0)

        def why(emo, default):
            return default + (" (" + vil.emo_cause[emo] + ")" if vil.emo_cause[emo] else "")
        if e["fear"] >= m["scared_fear"]:
            label, cause = "scared", why("fear", "afraid of " + vil.emo_source["fear"])
        elif e["anger"] >= m["irritable_anger"]:
            label, cause = "irritable", why("anger", "angry at " + vil.emo_source["anger"])
        elif e["hurt"] >= m["hurt_hurt"]:
            label, cause = "hurt", vil.emo_cause["hurt"] or ("hurt by " + vil.emo_source["hurt"])
        elif e["worry"] >= m["uneasy_worry"]:
            label, cause = "uneasy", vil.emo_cause["worry"] or "uneasy"
        elif vil.needs["energy"] <= m["tired_energy"]:
            label, cause = "tired", "low on energy"
        elif e["sadness"] >= m["sad_sadness"] or vil.mood <= m["sad_mood"]:
            label = "sad"
            cause = ("sad about " + vil.emo_source["sadness"]) if e["sadness"] >= m["sad_sadness"] else self._low_cause(vil, stress, floors)
        elif e["gratitude"] >= m["grateful_gratitude"]:
            label, cause = "grateful", vil.emo_cause["gratitude"] or ("grateful to " + vil.emo_source["gratitude"])
        elif e["pride"] >= m["proud_pride"]:
            label, cause = "proud", vil.emo_cause["pride"] or "proud"
        elif vil.mood >= m["cheerful_mood"]:
            label = "cheerful"
            cause = ("happy about " + vil.emo_source["joy"]) if e["joy"] > 0.15 else (vil.day_cause or "a good day")
        else:
            label, cause = "content", ""
        if label != vil.mood_label:
            self.emit(vil.name, "mood", mood=label, cause=cause)
        vil.mood_label = label
        vil.mood_cause = cause

    def _low_cause(self, vil, stress, floors):
        if stress > 0.3:
            worst = min(NEEDS, key=lambda n: vil.needs[n] / floors[n])
            return {"energy": "exhausted", "satiety": "hungry", "social": "lonely"}[worst]
        return vil.day_cause or "a bad day"

    # ---------- utility ----------
    def _night(self, vil):
        return in_window(self.hour, vil.bed_today, vil.wake_today)

    def _place_penalty(self, vil, place):
        """Dislike of the people (or things) near a place: fear of them, or plain dislike."""
        w = LIFE["utility"]["place_dislike_penalty"]
        tol = LIFE["utility"]["dislike_tolerance"]  # mild dislike does not make anyone change their plans
        pp = self.place_pos(place)
        pen = 0.0
        for other in list(self.v.keys()) + list(self.sources.keys()):
            if other == vil.name or other not in vil.rel:
                continue
            op = self.pos_of(other)
            if op is None or (other in self.v and self.v[other].asleep):
                continue
            if dist(op, pp) <= NEAR_PLACE_CM:
                r = vil.rel[other]
                pen += w * (max(r["fear"], self._plan_fear(vil, other)) + max(0.0, -r["affection"] - tol))
        return pen

    def _company_at(self, vil, place):
        """Social places are worth more where people are (more if I like them): gathering spots emerge, nobody is told where to go."""
        w = LIFE["utility"]["company_pull"]
        pp = self.place_pos(place)
        pull = 0.0
        for other in list(self.v.keys()) + list(self.sources.keys()):
            if other == vil.name:
                continue
            op = self.pos_of(other)
            if op is None or (other in self.v and self.v[other].asleep) or dist(op, pp) > NEAR_PLACE_CM:
                continue
            aff = vil.rel[other]["affection"] if other in vil.rel else 0.0
            pull += w * (1.0 + aff)
        return min(pull, 2.5 * w)

    def _best_place(self, vil, activity):
        spec = LIFE["activities"][activity]
        kinds = spec.get("kinds", [])
        own = spec.get("own", False)
        best = None
        for name, p in PLACES.items():
            ok = any(k in p["kinds"] for k in kinds)
            if activity == "eat" and name == vil.home:
                ok = True  # anyone can eat at home
            if own and name not in (vil.home, vil.work):
                ok = False
            if activity in ("sleep", "flee") and name != vil.home:
                ok = False
            if activity == "work" and name != vil.work:
                ok = False
            if not ok:
                continue
            score = -LIFE["utility"]["distance_cost_per_m"] * dist(vil.pos, (p["x"], p["y"])) / 100.0 - self._place_penalty(vil, name)
            if activity in ("socialise", "idle"):
                score += self._company_at(vil, name)
            if name == vil.place and activity == vil.activity:
                score += 0.05
            if best is None or score > best[0]:
                best = (score, name)
        return best  # (score, place) or None

    def _threat_nearby(self, vil, emo, radius):
        src = vil.emo_source[emo]
        p = self.pos_of(src) if src else None
        if p is None or dist(vil.pos, p) > radius:
            return ""
        return src

    def _options(self, vil):
        u = LIFE["utility"]
        n = vil.needs
        e = vil.emo
        t = vil.traits
        h = self.hour
        tired = (1.0 - n["energy"] / 100.0) ** 2
        hungry = (1.0 - n["satiety"] / 100.0) ** 1.5
        lonely = 1.0 - n["social"] / 100.0
        night = 1.0 if self._night(vil) else 0.0
        opts = []  # (score, activity, place, target_agent, reason)

        wh0 = vil.d.get("work_hours")
        duty = 1.0 - u["work"]["leisure_discount"] * t["diligence"] if wh0 and in_window(h, wh0[0], wh0[1]) else 1.0

        def add(activity, score, reason, target=""):
            if activity in ("socialise", "idle", "visit", "approach"):
                score *= duty  # on shift, leisure counts for less, the more so the more diligent
            if activity in ("visit", "confront", "approach"):
                opts.append((score, activity, "", target, reason))
                return
            bp = self._best_place(vil, activity)
            if bp is None:
                return
            opts.append((score + min(0.0, bp[0]), activity, bp[1], target, reason))

        # By day, sleep is only for real exhaustion, and a nap ends once rested; at night it is the plan.
        exhausted = n["energy"] < u["sleep"]["nap_below"]
        if night or exhausted or (vil.activity == "sleep" and n["energy"] < u["sleep"]["nap_until"]):
            s_t, s_n = u["sleep"]["tired"] * tired, u["sleep"]["night"] * night
            add("sleep", s_t + s_n + (u["sleep"]["exhausted"] if exhausted and not night else 0.0), "night" if s_n >= s_t else "exhausted")
        mealtime = 1.0 if any(a <= h < b for a, b in u["eat"]["meal_hours"]) else 0.0
        if n["satiety"] < u["eat"]["full"]:
            add("eat", u["eat"]["hungry"] * hungry + u["eat"]["mealtime"] * mealtime, "hungry" if mealtime == 0 else "mealtime")
        wh = vil.d.get("work_hours")
        if wh and in_window(h, wh[0], wh[1]):
            add("work", u["work"]["duty"] * t["diligence"] - u["work"]["sadness_penalty"] * e["sadness"] - u["work"]["tired_penalty"] * tired, "work hours")
        ev = u["socialise"]["evening_hours"]
        on_shift = bool(wh) and in_window(h, wh[0], wh[1])
        evening = 1.0 if ev[0] <= h < ev[1] and not on_shift else 0.0  # evening company is for free time
        add("socialise", u["socialise"]["lonely"] * lonely ** 1.5 * t["sociability"] + u["socialise"]["evening"] * evening * t["sociability"], "lonely" if evening == 0 else "evening company")
        # visit the closest friend who is up and about
        best_friend, best_aff = "", u["visit"]["min_affection"]
        for other, r in vil.rel.items():
            if other in self.v and not self.v[other].asleep and r["affection"] > best_aff:
                best_friend, best_aff = other, r["affection"]
        if best_friend:
            add("visit", u["visit"]["lonely_friend"] * lonely * best_aff, "misses " + best_friend, best_friend)
        src = self._threat_nearby(vil, "fear", u["flee"]["danger_radius"])
        if src and e["fear"] >= u["flee"]["min"]:  # real fear, as confronting needs real anger
            add("flee", u["flee"]["afraid"] * e["fear"], "afraid of " + src, src)
        src = self._threat_nearby(vil, "anger", u["confront"]["danger_radius"])
        if src and e["anger"] >= u["confront"]["min"]:
            opts.append((u["confront"]["angry"] * e["anger"] * (0.5 + t["temper"]), "confront", "", src, "angry at " + src))
        # speak first (spec C1): something to tell the player, or fondness for them, while they are near and not feared
        ap = u["approach"]
        pp = self.pos_of("player")
        it = self._intention(vil)
        if pp is not None and self.minute >= vil.approach_until and not vil.asleep:
            r = vil.rel.get("player")
            fond = r["affection"] if r else 0.0
            fear = max(r["fear"] if r else 0.0, self._plan_fear(vil, "player"))
            seek = it is not None and it["verb"] == "seek_player"
            if fear <= ap["max_fear"] and dist(vil.pos, pp) <= ap["radius"]:
                # fondness pulls like a friend's company does (as visiting a friend: the lonelier, the stronger)
                s = ap["topic"] * vil.topic + ((ap["fondness"] + u["visit"]["lonely_friend"] * lonely) * fond if fond >= ap["min_fondness"] else 0.0) \
                    + (LIFE["thoughts"]["intentions"]["seek_player"]["approach_bonus"] if seek else 0.0)
                if s > 0:
                    add("approach", s, "has something to tell the player" if vil.topic > 0 else ("wants to see the player" if seek else "fond of the player"), "player")
        # tomorrow's plan, decided last night (spec TH3): go and warn someone about the player
        if it is not None and it["verb"] == "warn" and it["target"] in self.v and not self.v[it["target"]].asleep:
            add("visit", LIFE["thoughts"]["intentions"]["warn"]["visit_bonus"], "means to warn " + it["target"] + " about the player", it["target"])
        add("idle", u["idle"]["base"], "nothing to do")
        # a promise to the player (spec A5): worth what helping is worth now, plus having given one's word
        if vil.together is not None:
            t = vil.together
            h, _ = self._help(vil, t["kind"], t["pos"])
            opts.append((h + TOGETHER["promise_bonus"], t["kind"], t["place"], "player", "promised the player"))
        return opts

    def social_pull(self, sender, receiver):
        pull = max((score for score, activity, _, target, _ in self._options(sender)
                    if activity == "visit" and target == receiver.name), default=0.0)
        rule = LIFE["utility"]["confront"]
        anger = sender.emo["anger"]
        if sender.emo_source["anger"] == receiver.name and anger >= rule["min"]:
            confront = rule["angry"] * anger * (0.5 + sender.traits["temper"]) * sender.traits["bravery"]
            pull = max(pull, confront)
        return pull

    def wants_to_leave(self, vil, turns):
        """Spec C3: (leave?, why) for a villager talking with the player after `turns` player lines."""
        c = LIFE["conversation"]
        opts = [o for o in self._options(vil) if o[1] not in ("socialise", "idle", "visit", "approach")]
        r = vil.rel.get("player")
        aff = r["affection"] if r else 0.0
        lonely = 1.0 - vil.needs["social"] / 100.0
        stay = c["stay_base"] + c["stay_affection"] * aff + c["stay_lonely"] * lonely - c["stay_per_turn"] * max(0, turns - c["free_turns"])
        best = None
        for o in opts:
            if best is None or o[0] > best[0]:
                best = o
        if best is not None and best[1] == "flee" and best[0] > stay:
            return True, best[4]  # fear does not wait for min_turns, but it must still outweigh staying
        if turns < c["min_turns"]:
            return False, ""
        if best is not None and best[0] > stay:
            return True, best[4]
        if stay < c["stay_floor"]:
            return True, "the talk has run its course"
        return False, ""

    def _decide(self, vil):
        opts = self._options(vil)
        keep = LIFE["utility"]["keep_bonus"]
        best = None
        for o in opts:
            s = o[0] + (keep if o[1] == vil.activity and o[2] == vil.place and o[3] == vil.target_agent else 0.0)
            if best is None or s > best[0]:
                best = (s,) + o[1:]
        _, activity, place, target, reason = best
        if vil.together is not None and activity != vil.together["kind"]:
            self._end_together(vil, False, reason)  # something outweighed the promise: never reported as done
        if activity != vil.activity or place != vil.place or target != vil.target_agent:
            vil.activity, vil.place, vil.target_agent, vil.reason = activity, place, target, reason
            vil.eating = False
            vil.busy_until = 0
            self.emit(vil.name, "start", activity=activity, place=place, target=target, reason=reason)

    # ---------- encounters ----------
    def _free(self, vil):
        return not vil.asleep and not vil.eating and vil.together is None and vil.activity not in ("flee", "confront", "talk", "sleep", "approach", "await")

    def _encounters(self):
        c = LIFE["encounters"]
        names = sorted(self.v.keys())
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                va, vb = self.v[a], self.v[b]
                if not (self._free(va) and self._free(vb)) or dist(va.pos, vb.pos) > c["radius"]:
                    continue
                key = (a, b)
                if self.minute < self.pair_cooldown.get(key, -1):
                    continue
                ra, rb = va.r(b), vb.r(a)
                lonely = (2.0 - va.needs["social"] / 100.0 - vb.needs["social"] / 100.0) / 2.0
                aff = (ra["affection"] + rb["affection"]) / 2.0
                fam = (ra["familiarity"] + rb["familiarity"]) / 2.0
                p = c["start_base"] + c["start_lonely"] * lonely + c["start_affection"] * aff + c["start_familiarity"] * fam
                p *= math.sqrt(va.traits["sociability"] * vb.traits["sociability"])
                if "work" in (va.activity, vb.activity):
                    p *= c["working_factor"]
                p -= 0.5 * (ra["fear"] + rb["fear"])
                if self.rnd("enc", a, b, self.minute) >= p:
                    continue
                self.pair_cooldown[key] = self.minute + c["cooldown_minutes"]
                self._talk(va, vb, aff)

    def _compat(self, va, vb):
        ia, ib = set(va.d["interests"]), set(vb.d["interests"])
        shared = len(ia & ib) / float(len(ia | ib))
        return 2.0 * shared - 0.2 - 0.5 * va.traits["temper"] * vb.traits["temper"]

    def _talk(self, va, vb, aff):
        c = LIFE["encounters"]
        noise = (self.rnd("talk", va.name, vb.name, self.minute) * 2 - 1) * c["outcome_noise"]
        outcome = (c["outcome_compat"] * self._compat(va, vb) + c["outcome_mood"] * (va.mood + vb.mood) / 2.0
                   + c["outcome_affection"] * aff + noise + c["outcome_bias"])
        outcome = clamp(outcome, -1.0, 1.0)
        shared = sorted(set(va.d["interests"]) & set(vb.d["interests"]))
        pool = shared + c["topics"]
        topic = pool[int(self.rnd("topic", va.name, vb.name, self.minute) * len(pool))]
        for me, other in ((va, vb), (vb, va)):
            r = me.r(other.name)
            lift = 0.2 + (1.0 - me.needs["social"] / 100.0)  # a chat means more after time alone than the fifth one today
            lift *= 1.0 - 0.6 * r["familiarity"]  # and people get used to the good things they have every day (hedonic adaptation)
            r["affection"] = clamp(r["affection"] + c["affection_step"] * outcome * (1.0 - abs(r["affection"])), -1.0, 1.0)
            r["familiarity"] = clamp(r["familiarity"] + c["familiarity_step"], 0.0, 1.0)
            me.needs["social"] = clamp(me.needs["social"] + c["social_gain"] * (0.5 + 0.5 * max(0.0, outcome)), 0.0, 100.0)
            if outcome > 0:
                self._feel(me, "joy", c["emotion_gain"] * outcome * lift, "a chat with " + other.name)
            else:
                self._feel(me, "anger", c["emotion_gain"] * -outcome, other.name)
            me.activity, me.target_agent, me.reason = "talk", other.name, "talking with " + other.name
            me.busy_until = self.minute + c["minutes"]
        self.emit(va.name, "talk", other=vb.name, topic=topic, outcome=round(outcome, 2))

    # ---------- everyday ups and downs ----------
    def _small_events(self):
        """Life's small events (data/life.json small_events): each is just features, appraised like any other event."""
        for name in sorted(self.v):
            vil = self.v[name]
            if vil.asleep:
                continue
            for i, ev in enumerate(LIFE["small_events"]["list"]):
                if ev["during"] != vil.activity:
                    continue
                chance = ev["chance_per_hour"] * (vil.traits.get(ev["scale_by"], 1.0) if ev.get("scale_by") else 1.0)
                if self.rnd("small", name, i, self.minute) < chance:
                    self.emit(name, "small_event", what=ev["what"])
                    self._appraise(vil, "", ev["desirability"], 0.0, cause=ev["what"])

    # ---------- the minute step ----------
    def step(self):
        self.minute += 1
        h = self.hour
        if self.minute % 1440 == 4 * 60:
            for vil in self.v.values():
                self._start_day(vil)
        hl = LIFE["emotions"]["half_life_hours"]
        rel_hl = LIFE["appraisal"]["relationship_fear_half_life_days"] * 1440.0
        decide_every = LIFE["utility"]["decide_minutes"]
        for name in sorted(self.v.keys()):
            vil = self.v[name]
            # needs and emotions
            for n in NEEDS:
                rate = LIFE["needs"][n]["decay"] * (0.4 if vil.asleep and n != "energy" else 1.0)
                if n == "social":  # introverts need less company
                    rate *= 0.4 + 0.8 * vil.traits["sociability"]
                if not (vil.asleep and n == "energy"):
                    vil.needs[n] -= rate / 60.0
            for e in EMOTIONS:
                vil.emo[e] *= 0.5 ** (1.0 / (hl[e] * 60.0))
            for r in vil.rel.values():
                r["fear"] *= 0.5 ** (1.0 / rel_hl)
            self._belief_effects(vil)
            self._act(vil)
            if not vil.asleep:
                company = sum(1 for o in list(self.v) + list(self.sources)
                              if o != name and self.pos_of(o) is not None and not (o in self.v and self.v[o].asleep)
                              and dist(vil.pos, self.pos_of(o)) <= NEAR_PLACE_CM)
                vil.needs["social"] += LIFE["needs"]["social"]["company_per_hour"] * min(2, company) / 60.0
            for n in NEEDS:
                vil.needs[n] = clamp(vil.needs[n], 0.0, 100.0)
            self._update_mood(vil)
            if vil.force_decide or (self.minute % decide_every == 0 and self.minute >= vil.busy_until):
                vil.force_decide = False
                self._decide(vil)
        if self.minute % decide_every == 0:
            self._encounters()
        if self.minute % 60 == 30:
            self._small_events()

    def _act(self, vil):
        """Move toward the activity's place or person, and apply its effect once there."""
        a = vil.activity
        spec = LIFE["activities"].get(a, {})
        if vil.together is not None and a == vil.together["kind"]:
            self._act_together(vil)
            return
        if a in ("talk", "await"):
            if self.minute >= vil.busy_until:
                vil.force_decide = True
            return
        if a in ("visit", "confront", "approach") and vil.target_agent and vil.target_agent == vil.talking_with:
            return  # spec C7: already with them in a conversation: held, no arrival effects; C3 decides whether it leaves
        if a in ("visit", "confront", "flee", "approach") and vil.target_agent:
            tp = self.pos_of(vil.target_agent)
            if a == "flee":
                goal = self.place_pos(vil.place) if vil.place else None
            else:
                goal = tp
        else:
            goal = self.place_pos(vil.place) if vil.place else None
        if goal is None:
            vil.force_decide = a in ("visit", "confront", "approach")
            return
        d = dist(vil.pos, goal)
        stop = LIFE["utility"]["approach"]["stop_cm"] if a == "approach" else (150.0 if a in ("visit", "confront") else ARRIVE_CM)
        if d > stop:
            vil.indoors = False
            if vil.asleep:
                vil.asleep = False
                self._on_wake(vil)
            speed = WALK_CM_PER_MIN * LIFE["mood_effects"]["speed"].get(vil.mood_label, 1.0)
            k = min(1.0, speed / d)
            vil.pos[0] += (goal[0] - vil.pos[0]) * k
            vil.pos[1] += (goal[1] - vil.pos[1]) * k
            return
        # arrived
        vil.indoors = a in ("sleep", "flee") and vil.place == vil.home
        if a == "sleep":
            if not vil.asleep:
                vil.asleep = True
                self.emit(vil.name, "asleep", place=vil.place)
            vil.needs["energy"] += spec["energy"] / 60.0
            return
        if vil.asleep:
            vil.asleep = False
            self._on_wake(vil)
        if a == "eat":
            if not vil.eating:
                vil.eating = True
                vil.busy_until = self.minute + spec["minutes"]
                self.emit(vil.name, "meal", place=vil.place)
            vil.needs["satiety"] += spec["satiety"] / spec["minutes"]
            if self.minute >= vil.busy_until:
                vil.eating = False
                vil.activity = "done eating"  # so the next decision starts something new, even another meal later
                vil.force_decide = True
            return
        if a == "work":
            vil.needs["energy"] += spec["energy"] / 60.0
            return
        if a == "visit":
            it = self._intention(vil)
            if it is not None and it["verb"] == "warn" and vil.target_agent == it["target"]:
                self._warn(vil, self.v[it["target"]], it)
                vil.intention = None
                vil.force_decide = True
            return
        if a == "approach":
            if self.talking_with_other(vil.target_agent, vil.name):
                return  # spec C8: it does not interrupt: it waits, topic kept, no cooldown; its life may take it elsewhere meanwhile
            it = self._intention(vil)
            seek = it is not None and it["verb"] == "seek_player"
            self.emit(vil.name, "approaches", target=vil.target_agent, topic=self.approach_topic(vil))
            if seek:
                vil.intention = None
            vil.topic, vil.topic_text = 0.0, ""
            vil.approach_until = self.minute + LIFE["utility"]["approach"]["cooldown_minutes"]
            vil.activity, vil.reason = "await", "waits for the player's answer"  # spec C2: stays a moment for an answer
            vil.busy_until = self.minute + LIFE["utility"]["approach"]["await_minutes"]
            return
        if a == "confront":
            self.emit(vil.name, "confronts", target=vil.target_agent)
            vil.emo["anger"] *= 0.4  # vented
            if vil.target_agent in self.v:
                self.event(vil.name, vil.target_agent, desirability=-0.3, threat=0.4 * vil.traits["bravery"], what="was confronted")
            vil.force_decide = True
            return

    def run(self, minutes, on_minute=None):
        for _ in range(int(minutes)):
            self.step()
            if on_minute:
                on_minute(self)

    def run_until(self, day, hour, on_minute=None):
        target = (day - 1) * 1440 + int(round(hour * 60))
        self.run(max(0, target - self.minute), on_minute)


def reading_prompt(persona, memory):
    """Spec TH1: the call that reads one memory about the player: (system prompt, user line, schema)."""
    words = [REFLECT["nothing"]] + REFLECT["claims"]
    listed = "; ".join("%s (%s)" % (w, REFLECT["meanings"][w]) for w in words)
    system = REFLECT["read_prompt"].replace("{persona}", persona).replace("{memory}", memory).replace("{words}", listed)
    schema = {"type": "object", "required": ["shows"], "properties": {"shows": {"type": "string", "enum": words}}}
    return system, REFLECT["read_user"], schema


def strength_word(s):
    return next(w for lim, w in REFLECT["strength_words"] if s >= lim)


def beliefs_text(vil):
    """What a villager thinks of the player, with what each belief rests on (prompts/reflect.json belief_item)."""
    return "; ".join(REFLECT["belief_item"].replace("{claim}", c).replace("{how}", strength_word(b["strength"])).replace("{evidence}", b["evidence"])
                     for c, b in sorted(vil.beliefs.items(), key=lambda kv: -kv[1]["strength"])) or REFLECT["no_beliefs"]


def plan_prompt(sim, entity, persona, names):
    """Spec TH1: the call that picks tomorrow's intention from the villager's goals and beliefs: (system, user line, schema)."""
    vil = sim.v[entity]
    others = ", ".join("%s (%s)" % (names.get(n, n), n) for n in sim.v if n != entity)
    system = (REFLECT["plan_prompt"].replace("{persona}", persona).replace("{goals}", "; ".join(vil.d.get("goals", [])))
              .replace("{beliefs}", beliefs_text(vil)).replace("{others}", others)
              .replace("{verbs}", ", ".join(REFLECT["verb_words"][v] for v in REFLECT["verbs"])))
    return system, REFLECT["plan_user"], REFLECT["plan_schema"]


def reflection_proposal(readings, memories, intention=None, mem_days=None, night=None):
    """The game forms beliefs from per-memory readings (spec TH1, TH8). Each reading counts with weight 0.5 ** (age in nights /
    memory_half_life_days) (1 when no days are given); a word is proposed at per_memory[0] * (its heaviest memory) +
    per_memory[1] * (its other memories), minus oppose * (the weight of readings on the other side), clamped 0..1, resting on
    its heaviest memory (the first on ties). Mirrors FVillageLife::ProposeFromReadings."""
    th = LIFE["thoughts"]
    first, more = th["per_memory"]
    side = {c: sd for sd, cs in th["sides"].items() for c in cs}
    seen = {}
    for i in range(min(len(readings), len(memories))):
        if readings[i] in REFLECT["claims"]:
            w = 1.0 if mem_days is None or night is None else 0.5 ** (max(0, night - mem_days[i]) / th["memory_half_life_days"])
            seen.setdefault(readings[i], []).append((i + 1, w))
    total = {"against": 0.0, "for": 0.0}
    for c, lst in seen.items():
        if c in side:
            for _, w in lst:
                total[side[c]] += w
    beliefs = []
    for c, lst in seen.items():
        bi = 0
        for j in range(1, len(lst)):
            if lst[j][1] > lst[bi][1]:
                bi = j
        rest = 0.0
        for j in range(len(lst)):
            if j != bi:
                rest += lst[j][1]
        s = first * lst[bi][1] + more * rest
        if c in side:
            s -= th["oppose"] * total["for" if side[c] == "against" else "against"]
        beliefs.append({"claim": c, "strength": min(1.0, max(0.0, s)), "evidence": lst[bi][0]})
    return {"beliefs": beliefs, "intention": intention or {}}


def social_scenario(seed, days):
    """Spec C1/C3 parity (with FVillageLife, console village.LifeSim scenario=social): the player stands at the well from 09:00
    with news for the elder, at the forge from 13:00 with news for the blacksmith, gone from 20:00; every hour each villager's
    'would it leave a conversation after n lines' is logged."""
    sim = Sim(seed=seed)
    for _ in range(days * 1440):
        t = sim.minute % 1440
        if t == 9 * 60:
            sim.set_source("player", sim.place_pos("well"))
            sim.set_topic("elder", 0.8, "news about the player")
        elif t == 13 * 60:
            sim.set_source("player", sim.place_pos("forge_anvil"))
            sim.set_topic("blacksmith", 0.6, "a deed of the player")
        elif t == 20 * 60:
            sim.set_source("player", None)
        sim.step()
        if sim.minute % 60 == 0:
            for name in sorted(sim.v):
                leave, why = sim.wants_to_leave(sim.v[name], (sim.minute // 60) % 8)
                sim.emit(name, "leave_check", leave="yes" if leave else "no", why=why)
    return sim


THOUGHT_MEMS = ["The player threatened to burn my house down", "The player gave me fresh bread", "The player asked about the forest",
                "The player called me a liar"]
THOUGHT_NAMES = {"elder": "Elder Maren", "blacksmith": "Garrick"}
THOUGHT_PLANS = [  # what a night's reflection proposes, taken in turn by villager and night; some must be refused (spec TH2)
    {"beliefs": [{"claim": "dangerous", "strength": 0.9, "evidence": 1}, {"claim": "rude", "strength": 0.7, "evidence": 4}],
     "intention": {"verb": "warn", "target": "Garrick", "reason": "he threatened me"}},
    {"beliefs": [{"claim": "generous", "strength": 0.8, "evidence": 2}, {"claim": "wizard", "strength": 1.0, "evidence": 1}],
     "intention": {"verb": "seek_player", "target": "", "reason": "to thank them for the bread"}},
    {"beliefs": [{"claim": "kind", "strength": 0.6, "evidence": 9}, {"claim": "curious", "strength": 0.5, "evidence": 3}],
     "intention": {"verb": "avoid_player", "target": "", "reason": "no reason"}},
    {"beliefs": [], "intention": {"verb": "none", "target": "", "reason": ""}},
    {"beliefs": [{"claim": "rude", "strength": 1.0, "evidence": 4}], "intention": {"verb": "avoid_player", "target": "", "reason": "he called me a liar"}},
    {"beliefs": [{"claim": "dangerous", "strength": 0.4, "evidence": 1}], "intention": {"verb": "warn", "target": "the elder", "reason": "to keep her safe"}},
]


def thoughts_scenario(seed, days):
    """Spec TH2/TH3 parity (with FVillageLife, console village.LifeSim scenario=thoughts): the player at the well from 09:00, at
    the forge from 13:00, gone from 20:00; at 22:30 each villager takes a scripted reflection (THOUGHT_PLANS, in turn)."""
    sim = Sim(seed=seed)
    for _ in range(days * 1440):
        t = sim.minute % 1440
        if t == 9 * 60:
            sim.set_source("player", sim.place_pos("well"))
        elif t == 13 * 60:
            sim.set_source("player", sim.place_pos("forge_anvil"))
        elif t == 20 * 60:
            sim.set_source("player", None)
        elif t == 22 * 60 + 30:
            for i, name in enumerate(sim.v):
                sim.apply_reflection(name, THOUGHT_PLANS[(sim.day + i) % len(THOUGHT_PLANS)], THOUGHT_MEMS, names=THOUGHT_NAMES)
        sim.step()
    return sim


def values_scenario(seed, days):
    """Spec F2 parity (with FVillageLife, console village.LifeSim scenario=values): each day the player says the same lines, as the
    judge would read them, to both villagers in turn."""
    sim = Sim(seed=seed)
    script = {10 * 60: ("elder", "rude", "insult", "village", "blames"), 10 * 60 + 30: ("blacksmith", "rude", "insult", "craft", "blames"),
              14 * 60: ("elder", "neutral", "question", "secrets", "neither"), 14 * 60 + 30: ("blacksmith", "neutral", "question", "secrets", "neither"),
              15 * 60: ("blacksmith", "kind", "compliment", "craft", "praises"), 16 * 60: ("elder", "kind", "thanks", "food", "praises"),
              17 * 60: ("blacksmith", "neutral", "small_talk", "nothing", "neither")}
    for _ in range(days * 1440):
        t = sim.minute % 1440
        if t in script:
            target, sentiment, act, about, judgement = script[t]
            sim.set_source("player", list(sim.v[target].pos))
            sim.line_event("player", target, sentiment, act, about, judgement)
        elif t == 20 * 60:
            sim.set_source("player", None)
        sim.step()
    return sim


TOGETHER_SCRIPT = [  # (minute of the day, villager, what the player asks), spec A5 parity
    (10 * 60 + 30, "elder", "Could you take me to the forge?"),
    (11 * 60 + 40, "blacksmith", "Can you show me the way to the well?"),
    (12 * 60 + 10, "elder", "Would you like to eat with me?"),
    (15 * 60, "elder", "Wait here for me, I'll be right back."),
    (16 * 60, "elder", "Can you take me to the mill?"),
    (18 * 60 + 30, "blacksmith", "Take me to the tavern"),
]


SHARE_FACTS = [(7, 0, "secrets", 0), (7, -12, "nothing", 0), (6, 4, "village", 1), (9, 8, "craft", 0)]


def together_scenario(seed, days):
    """Spec A5 parity (with FVillageLife, console village.LifeSim scenario=together): each day the player asks TOGETHER_SCRIPT,
    standing 150 cm beside the villager; it follows whoever agreed to lead it or eat with it (keeping 150 cm behind, at most
    90 cm a minute); after asking someone to wait it walks 2500 cm off from 2 to 20 minutes later, then comes back; gone at 20:00."""
    sim = Sim(seed=seed)
    follow, spot, asked_at = "", None, -1
    for _ in range(days * 1440):
        t = sim.minute % 1440
        for at, who, line in TOGETHER_SCRIPT:
            if t == at:
                p = sim.v[who].pos
                spot = [p[0] + 150.0, p[1]]
                sim.set_source("player", spot)
                d = sim.request(who, line)
                follow = who if d.get("accepted") and d["kind"] != "wait" else ""
                asked_at = t if d.get("accepted") and d["kind"] == "wait" else -1
        pp = sim.pos_of("player")
        if asked_at >= 0 and t == asked_at + 2:
            sim.set_source("player", [spot[0] + 2500.0, spot[1]])
        elif asked_at >= 0 and t == asked_at + 20:
            sim.set_source("player", spot)
            asked_at = -1
        elif follow and pp is not None:
            v = sim.v[follow].pos
            d = dist(v, pp)
            if d > 150.0:
                step = min(d - 150.0, 90.0)
                sim.set_source("player", [pp[0] + (v[0] - pp[0]) * step / d, pp[1] + (v[1] - pp[1]) * step / d])
        if t == 20 * 60:
            sim.set_source("player", None)
            follow, asked_at = "", -1
        for at, who, _ in TOGETHER_SCRIPT:  # spec V14: what the game would tell a reply, at points after each request
            if t in (at + 15, at + 45, at + 75):
                sim.emit_now(who)
            if t == at + 30:  # spec G6 parity: whether it would pass these on to the other villager, as it feels now
                other = "blacksmith" if who == "elder" else "elder"
                for k, (imp, val, about, hops) in enumerate(SHARE_FACTS):
                    c = sim.share_choice(who, other, {"importance": imp, "valence": val, "about": about, "hops": hops})
                    sim.emit(who, "share", listener=other, fact="f%d" % k, score=c["score"], share="yes" if c["share"] else "no", why=c["why"])
        sim.step()
        if follow and sim.v[follow].together is None:
            follow = ""
    return sim


def canonical(log):
    """One line per entry: 'minute who kind k=v ...', numbers as %.4f. The game's port writes the same text
    (FVillageLife::CanonicalLog, console village.LifeSim); tools/test_in_engine.py LG1 compares the two."""
    out = []
    for minute, who, kind, kw in log:
        parts = ["%d %s %s" % (minute, who, kind)]
        for k, v in kw.items():
            parts.append("%s=%s" % (k, ("%.4f" % v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v))
        out.append(" ".join(parts))
    return "\n".join(out) + ("\n" if out else "")


def fmt_time(minute):
    return "day %d %02d:%02d" % (minute // 1440 + 1, (minute % 1440) // 60, minute % 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=2)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--who", default="")
    args = ap.parse_args()
    sim = Sim(seed=args.seed)
    sim.run(args.days * 1440)
    for minute, who, kind, kw in sim.log:
        if args.who and who != args.who and kw.get("other") != args.who:
            continue
        print(fmt_time(minute), who.ljust(10), kind.ljust(9), " ".join("%s=%s" % (k, v) for k, v in kw.items()))
    for vil in sim.v.values():
        rel = ", ".join("%s aff %+.2f fam %.2f" % (o, r["affection"], r["familiarity"]) for o, r in sorted(vil.rel.items()))
        print(vil.name, "mood", vil.mood_label, "|", rel)


if __name__ == "__main__":
    main()
