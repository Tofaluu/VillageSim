"""
What a villager remembers, as records the game owns (step 3c of docs/CONVERSATION_FEEL.md; Claude, 2026-11-26).

The model never reads raw old lines and never writes a memory. Code writes records from what step 1 understood and
from what the game did, and recall turns the few that matter now into short plain sentences:

  What you know about Thomas: from the coast; looking for his brother Elric.
  Between you: you met 3 days ago and have talked 4 times. 2 days ago: Thomas brought you 3 loaves of bread.
  Yesterday: Thomas called you useless (it hurt, and he hasn't made it right).
  How you feel about Thomas: warm, a little wary.
  You promised: to tell Garrick that Thomas's name is Thomas (not done yet).

Records, per person the villager knows (the player is "player"):
  name      {value, day, source}            told by them, or heard from someone (source = who)
  slots     {from|family|looking_for|occupation|plans|likes|other: [{value, day, source}]}   replaced or added, never guessed
  episodes  [{day, type, text, feeling, weight, open, emb, base}]   what happened between you; details fade, feelings last
  rel       {trust, warmth, familiarity}   moved by episodes through the villager's own traits
plus, per villager: promises [{to_whom, what, kind, state, day}] and decisions [{type, target, content, outcome, day}]
(a refusal stands for the day: asking again does not re-roll it).
Messages are stored with nobody's pronouns in them ("the traveller owes Garrick a loaf"); the listener hears them as
"Pip owes you a loaf", and the sender remembers passing them on. Plans (kind "plan" promises) keep what, where and when,
and are recalled until the day is past (then as missed).
"""
import math
import re

# how an episode moves the relationship and how it feels, through the villager's traits (data/life.json):
# temper makes slights sting and anger last, stability softens them, sociability warms to kindness
FEELINGS = {
    "insulted": lambda t: ("angry" if t["temper"] >= 0.6 else "hurt", -(2 + 3 * t["temper"] + 2 * (1 - t["stability"]))),
    "apologised": lambda t: ("softened", 1 + 2 * t["stability"]),
    "praised": lambda t: ("pleased", 0.5 + 1.5 * t["sociability"]),
    "thanked": lambda t: ("pleased", 0.5),
    "gave": lambda t: ("grateful", 1.5 + t["sociability"]),
    "job_done": lambda t: ("grateful", 1.5 + t["diligence"]),
    "agreed_job": lambda t: ("hopeful", 0.5),
    "declined_job": lambda t: ("", -0.3 * t["temper"]),
    "lied": lambda t: ("annoyed", -(1 + 2 * t["temper"])),
}
WEIGHT = {"insulted": 8, "apologised": 6, "praised": 4, "thanked": 3, "gave": 7, "job_done": 8, "agreed_job": 5,
          "declined_job": 3, "lied": 6, "told": 5, "asked": 4, "traded": 5}


def pronouns(text):
    """'the traveller' as a person says it of someone whose name they don't know: they, them, their (never 'the
    traveller', which small models repeat to the player's face)."""
    t = re.sub(r"\bThe traveller's\b", "Their", text)
    t = re.sub(r"\bthe traveller's\b", "their", t)
    t = re.sub(r"\b(for|to|with|about|from|of|met|know|knew|tell|told|ask|asked|thank|thanked|paid|gave|give|like|see|saw)"
               r" the traveller\b", r"\1 them", t, flags=re.I)
    t = re.sub(r"\bThe traveller\b", "They", t)
    t = re.sub(r"\bthe traveller\b", "they", t)
    return agree(t, "they")


def agree(text, who):
    """'they has nails if you needs them' -> 'they have nails if you need them' (after a name became they/you)."""
    irregular = {"has": "have", "is": "are", "was": "were", "does": "do"}
    def fix(m):
        v = m.group(2)
        return m.group(1) + " " + irregular.get(v, v[:-1] if v.endswith("s") and not v.endswith("ss") else v)
    t = re.sub(r"\b(%s) (has|is|was|does|owes|needs|wants|likes|knows|says|brought|found)\b" % who, fix, text, flags=re.I)
    # any other present-tense verb ("they loves baking"), not words that only end in s ("they always", "you this")
    keep = {"always", "perhaps", "sometimes", "towards", "afterwards", "besides", "unless", "nevertheless"}
    return re.sub(r"\b(%s) ([a-z]{2,}(?:[^suio]s|ies|oes|shes|ches|xes|sses))\b" % who,
                  lambda m: m.group(0) if m.group(2) in keep else m.group(1) + " " + (
                      m.group(2)[:-3] + "y" if m.group(2).endswith("ies") else m.group(2)[:-2] if re.search(r"(?:sh|ch|x|ss|o)es$", m.group(2)) else m.group(2)[:-1]),
                  t, flags=re.I)


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1.0)


def new_person():
    return {"name": None, "slots": {}, "episodes": [], "rel": {"trust": 0.0, "warmth": 0.0, "familiarity": 0.0},
            "met_day": None, "talks": 0, "last_day": None}


class Memory:
    """One villager's records. `state` is a plain dict (saved as JSON by the caller)."""

    village_people = set()  # every way to name someone of the village, set by the game

    def __init__(self, state, traits, embed, chatter):
        self.s = state
        self.s.setdefault("people", {})
        self.s.setdefault("promises", [])
        self.s.setdefault("decisions", [])
        self.t = traits
        self.embed, self.chatter = embed, chatter

    def person(self, who="player"):
        return self.s["people"].setdefault(who, new_person())

    def display(self, who="player"):
        p = self.person(who)
        return p["name"]["value"] if p["name"] else "the traveller"

    # ------------------------------------------------------------ writing (code only)
    def set_name(self, name, day, source="them", who="player"):
        p = self.person(who)
        old = p["name"]["value"] if p["name"] else None
        p["name"] = {"value": name, "day": day, "source": source}
        return old

    def add_fact(self, slot, value, day, source="them", who="player"):
        """A slot keeps what they said; a new value for a single-valued slot replaces the old ("I found my brother")."""
        p = self.person(who)
        vals = p["slots"].setdefault(slot, [])
        low = value.lower()
        for v in vals:
            if v["value"].lower() == low or low in v["value"].lower():
                return
        if slot in ("from", "occupation"):
            vals.clear()
        vals.append({"value": value, "day": day, "source": source})
        p["slots"][slot] = vals[-8:]

    def add_episode(self, type_, text, day, who="player", weight=None, feeling=None, open_=None):
        """An episode: what happened between you. Its feeling and the change to the relationship come from traits."""
        p = self.person(who)
        f, delta = FEELINGS.get(type_, lambda t: ("", 0.0))(self.t)
        ep = {"day": day, "type": type_, "text": text, "feeling": feeling if feeling is not None else f,
              "weight": weight if weight is not None else WEIGHT.get(type_, 4),
              "open": open_ if open_ is not None else (type_ in ("insulted", "lied"))}
        emb = self.embed(text)
        ep["emb"], ep["base"] = emb, sum(cosine(emb, c) for c in self.chatter()) / len(self.chatter())
        p["episodes"].append(ep)
        p["rel"]["warmth"] = max(-10.0, min(10.0, p["rel"]["warmth"] + delta))
        if type_ in ("gave", "job_done"):
            p["rel"]["trust"] = min(10.0, p["rel"]["trust"] + 2)
        if type_ == "lied":
            p["rel"]["trust"] = max(-10.0, p["rel"]["trust"] - 2)
        if type_ == "apologised":  # an apology closes what it is about: the open slights
            for e in p["episodes"]:
                if e["type"] == "insulted" and e["open"]:
                    e["open"] = False
                    e["feeling"] = "forgiven" if self.t["temper"] < 0.6 else "still sore, but let it go"
        return ep

    def promise(self, kind, to_whom, what, day, **extra):
        """kind: pass_message (to_whom, what), keep_secret (what), plan (what, where, due_day, due_period)."""
        pr = {"kind": kind, "to_whom": to_whom, "what": what, "state": "open", "day": day}
        pr.update(extra)
        if kind == "plan":
            # one meeting with them at a time: a plan for the same day and time replaces the open one (the same plan
            # agreed again, or moved to another place), never stands beside it (12-02: the same 'go with Pippa to the
            # forge tomorrow morning' listed twice, and the morning and afternoon plans both kept as agreed)
            for o in self.s["promises"]:
                if o["kind"] == "plan" and o["state"] == "open" and o.get("due_day") == pr.get("due_day") \
                        and o.get("due_period") == pr.get("due_period"):
                    o["state"] = "replaced"
        self.s["promises"].append(pr)
        return pr

    def decided(self, type_, target, content, day):
        """A decision already made today on the same request (a refusal stands; asking again doesn't re-roll)."""
        for d in reversed(self.s["decisions"]):
            if d["day"] == day and d["type"] == type_ and d["target"].lower() == target.lower():
                return d
        return None

    def decide(self, type_, target, content, outcome, reason, day):
        d = {"type": type_, "target": target, "content": content, "outcome": outcome, "reason": reason, "day": day}
        self.s["decisions"] = (self.s["decisions"] + [d])[-30:]
        return d

    def talked(self, day, who="player"):
        p = self.person(who)
        if p["met_day"] is None:
            p["met_day"] = day
        if p["last_day"] != day or p["talks"] == 0:
            p["talks"] += 1
            p["rel"]["familiarity"] = min(10.0, p["rel"]["familiarity"] + 1)
        p["last_day"] = day

    def overnight(self, day):
        """Tidy, in code: details fade (small episodes are forgotten after a few days), feelings stay in the
        relationship, repeated gifts fold into one line. No model rewrites anything, so who-did-what can't flip."""
        for pr in self.s["promises"]:
            if pr["kind"] == "plan" and pr["state"] == "open" and pr["due_day"] < day:
                pr["state"] = "missed"  # the day came and went: they remember they were meant to go
        for p in self.s["people"].values():
            keep = []
            for e in p["episodes"]:
                age = day - e["day"]
                if e["open"] or e["weight"] >= 7 or age <= 3 or (e["weight"] >= 5 and age <= 7):
                    keep.append(e)
            p["episodes"] = keep[-25:]

    # ------------------------------------------------------------ reading: a few plain sentences
    def when(self, d, day):
        n = day - d
        return "earlier today" if n == 0 else "yesterday" if n == 1 else "%d days ago" % n

    def feeling_label(self, who="player"):
        r = self.person(who)["rel"]
        w, tr = r["warmth"], r["trust"]
        if w <= -5:
            label = "you are angry with them" if self.t["temper"] >= 0.6 else "you are hurt and keep your distance"
        elif w <= -2:
            label = "cool toward them"
        elif w < 2:
            label = "neutral; you don't know them well" if r["familiarity"] < 3 else "easy with them"
        elif w < 5:
            label = "warm toward them"
        else:
            label = "fond of them"
        if tr >= 4:
            label += "; you trust them"
        elif tr <= -3:
            label += "; you don't trust them"
        return label

    def outsiders(self, who="player"):
        """Names in what they told you that belong to no one in the village (their brother Elric), with what was said."""
        p = self.person(who)
        texts = [v["value"] for vals in p["slots"].values() for v in vals] + [e["text"] for e in p["episodes"]]
        own = (p["name"] or {}).get("value", "").lower()
        out = {}
        for t in texts:
            # a capital that only starts a sentence or a quote is no name: kept episodes quote the player's own words
            # ('Morning, Garrick!', 'Take care') and those words were listed as people never met (12-02)
            for n in [m.group(1) for m in re.finditer(r"\b([A-Z][a-z]{2,})\b", t)
                      if not re.search(r"(?:^|[.!?:;]\s*|[\"'“‘(]\s*)$", t[:m.start()])] + [w.capitalize() for w in re.findall(r"\b(?:brother|sister|mother|father|mom|dad|son|daughter|wife|husband|friend|uncle|aunt|cousin)\s+([a-z]{3,})\b", t.lower())]:
                if n.lower() in self.village_people or n.lower() == own or n in ("The", "They", "Their", "Traveller"):
                    continue
                rel = re.search(r"\b(brother|sister|mother|father|mom|dad|son|daughter|wife|husband|friend|uncle|aunt|cousin)\b[^.]*?\b%s\b|\b%s\b[^.]*?\b(brother|sister|mother|father|son|daughter|wife|husband|friend)\b" % (n.lower(), n.lower()), t.lower())
                out.setdefault(n, (rel.group(1) or rel.group(2)) if rel else "")
        return ["%s%s" % (n, " (their %s)" % r if r else "") for n, r in out.items()]

    def recall(self, meaning, day, who="player", past=False, k=3, lift=0.10):
        """The episodes that matter now: those the talk came near (meaning closer than everyday chatter is), any open
        strong feeling (an insult not made right is on their mind whatever is said), the last talk's if asked about."""
        p = self.person(who)
        eps = p["episodes"]
        if not eps:
            return []
        q = self.embed(meaning) if meaning else None
        scored = []
        for e in eps:
            gain = cosine(q, e["emb"]) - e["base"] if q else 0
            if gain >= lift:
                scored.append((gain + 0.01 * e["weight"] - 0.01 * (day - e["day"]), e))
        out = [e for _, e in sorted(scored, key=lambda s: -s[0])[:k]]
        for e in eps:
            if e["open"] and e["weight"] >= 7 and e not in out:
                out.append(e)
        if past:
            last = max(e["day"] for e in eps)
            out += [e for e in eps if e["day"] == last and e not in out][:2]
        return out[:k + 1]

    def render(self, meaning, day, villager, who="player", past=False, focus=None, full=False):
        """The memory part of the reply prompt: short, plain, true. With focus (the words of the line being answered),
        only the facts about them that line touches: a fact in the prompt becomes a topic, and with every fact there
        the model wove unasked ones in and pinned them on the wrong person (2026-11-28)."""
        p = self.person(who)
        nm = self.display(who)
        Nm = nm[0].upper() + nm[1:]
        lines = []
        if p["name"]:
            src = p["name"]["source"]
            if src == "them":
                lines.append("Their name is %s; they told you themselves." % p["name"]["value"])
            else:
                others = [h for h in self.s.get("heard", []) if h.get("about") == who]
                lines.append("Their name is %s. You know it because %s came to you %s and told you their name, as they "
                             "had asked %s to do%s." % (p["name"]["value"], src, self.when(p["name"]["day"], day),
                                                       src.split()[-1], "" if others else "; that is all %s said about them" % src.split()[-1]))
        # one frame for all the model reads: "you" is always the villager, the player and everyone else by name. A
        # bare fact ("has a cottage") or the villager named as a stranger ("hung Garrick's horseshoe") leaves it to
        # guess whose it is, and every model size guessed wrong (rounds 11-13: "Garrick is from Thornfield")
        own = lambda t: self.to_you(t, villager)
        facts = []
        stem = lambda w: re.sub(r"(?:ing|ed|es|s)$", "", w)
        topic = None if focus is None else {stem(w) for w in re.findall(r"[a-z]+", focus.lower()) if len(w) > 3} - {
            "what", "that", "this", "with", "have", "your", "they", "them", "their", "from", "about", "know", "remember",
            "tell", "told", "just", "like", "well", "here", "there", "today", "yesterday", "tomorrow", "would", "could"}
        for slot, vals in p["slots"].items():
            for v in vals:
                if topic is not None and not ({stem(w) for w in re.findall(r"[a-z]+", v["value"].lower()) if len(w) > 3} & topic):
                    continue
                facts.append(own(self.fact_of(nm, slot, v["value"])) + ("" if v["source"] == "them" else " (heard from %s)" % v["source"]))
        if facts:
            lines.append("What you know about %s (all of it about %s, not you): %s." % (nm, nm, "; ".join(facts)))
        if p["met_day"] is not None and p["met_day"] < day:
            lines.append("You met %s %s; you have talked %d time%s." % (nm, self.when(p["met_day"], day), p["talks"], "" if p["talks"] == 1 else "s"))
        # full: every episode, oldest first (the last 25), not the few the line comes near (owner, 2026-11-29, to measure)
        eps = p["episodes"][-25:] if full else self.recall(meaning, day, who, past)
        # each record says whether it is over: a past sale or a turned-down job read bare reads as still open
        # ("make sure you bring those nails" after selling them)
        later_done = any(e["type"] == "job_done" for e in p["episodes"])
        status = {"traded": " (settled then; nothing is owed either way)", "job_done": " (done and paid; nothing is owed)",
                  "gave": " (a gift; nothing is owed)", "declined_job": " (over: there is no job between you now)",
                  "agreed_job": " (done and paid since)" if later_done else ""}
        for e in eps:
            feel = status.get(e["type"], "")
            if e["feeling"]:
                feel += " (you felt %s%s)" % (e["feeling"], "; they haven't made it right" if e["open"] else "")
            lines.append("%s: %s%s" % (self.when(e["day"], day).capitalize(), own(e["text"].replace("The traveller", Nm).replace("the traveller", nm)), feel))
        if p["talks"] or p["episodes"]:
            lines.append("How you feel about %s: %s." % (nm, self.feeling_label(who)))
        outsiders = self.outsiders(who)
        if topic is not None:  # the people they told you of, only when this line speaks of one
            outsiders = [o for o in outsiders if {stem(w) for w in re.findall(r"[a-z]+", o.lower()) if len(w) > 3} & topic]
        if outsiders:
            lines.append("People you have never met or seen, and know only from what %s told you: %s." % (nm, "; ".join(outsiders)))
        named = lambda t: self.plain(t, who)
        for pr in self.s["promises"]:
            what = named(pr["what"])
            recent = day - pr.get("done_day", pr["day"]) <= 3
            if pr["kind"] == "pass_message":
                if pr["state"] == "open":
                    lines.append("You promised %s you would tell %s: %s (not done yet)." % (nm, pr["to_whom"], what))
                elif pr["state"] == "kept" and recent:
                    lines.append("%s you passed on %s's message to %s, as you promised: %s. It is done."
                                 % (self.when(pr.get("done_day", pr["day"]), day).capitalize(), nm, pr["to_whom"], what))
                elif pr["state"] == "moot" and recent:
                    lines.append("%s you went to tell %s %s's name, but %s already knew it." % (
                        self.when(pr.get("done_day", pr["day"]), day).capitalize(), pr["to_whom"], nm, pr["to_whom"].split()[-1]))
            elif pr["kind"] == "keep_secret" and pr["state"] == "open":
                lines.append("You promised %s to keep this to yourself: %s." % (nm, what))
            elif pr["kind"] == "plan" and (pr["state"] == "open" or (pr["state"] == "missed" and day - pr["due_day"] <= 2)):
                due = "today" if pr["due_day"] == day else self.when(pr["due_day"], day) if pr["due_day"] < day else \
                    "tomorrow" if pr["due_day"] == day + 1 else "in %d days" % (pr["due_day"] - day)
                agreed = self.when(pr["day"], day)
                if pr["state"] == "missed":
                    lines.append("%s %s you were to go with %s to %s, as you had agreed %s%s. You did not go." % (
                        due.capitalize(), pr["due_period"], nm, pr["where"], agreed, " (%s)" % what if what else ""))
                else:
                    at = ("tonight" if pr["due_period"] == "night" else "this " + pr["due_period"]) if due == "today" \
                        else "%s %s" % (due, pr["due_period"])
                    lines.append("A plan you agreed to %s: go with %s to %s %s%s." % (agreed, nm, pr["where"], at, " (%s)" % what if what else ""))
        for d in self.s["decisions"]:
            if d["type"] == "plan" and d["outcome"] == "no" and day - d["day"] <= 2:
                lines.append("%s %s asked you to go with them to %s (%s); you said no (%s)." % (
                    self.when(d["day"], day).capitalize(), nm, d["target"], named(d["content"]), d["reason"]))
        heard = self.s.get("heard", [])
        for h in heard[-3:]:
            if h.get("about") == who and day - h["day"] <= 1:
                text = self.to_you(named(self.anchored(h, day)), villager, getattr(self, "listener_pron", None))
                if h.get("kind") == "message":  # who asked whom to tell whom, spelled out: small models flip it otherwise
                    lines.append("%s, %s gave you a message from %s: %s." % (self.when(h["day"], day).capitalize(), h["from"], nm, text))
                else:
                    lines.append("%s, %s told you about %s: %s" % (self.when(h["day"], day).capitalize(), h["from"], nm, text))
        if not p["name"]:
            lines = [pronouns(x) for x in lines]
        return lines, eps

    @staticmethod
    def fact_of(nm, slot, value):
        """A fact about someone said with them as its subject ("Tessa is from Thornfield", "Tessa loves baking"), not
        a fragment ("Thornfield"; "loves baking") that reads as anyone's."""
        v = value.strip().rstrip(".")
        v = re.sub(r"^(?:they|she|he)\s+(?:are|is)\b", "is", v, flags=re.I)
        v = re.sub(r"^(?:they|she|he)\s+", "", v, flags=re.I)
        lead = {"from": "%s is from %s", "family": "%s's family: %s", "looking_for": "%s is looking for %s",
                "occupation": "%s's work: %s", "plans": "%s's plans: %s", "likes": "%s likes %s"}
        if slot == "from" and re.match(r"(?:is |are |was |comes? |came |moved |grew )", v, re.I):
            return "%s %s" % (nm, v)
        if slot in lead and not re.match(r"(?:is|are|was|has|had|have|loves?|likes?|needs?|wants?|works?|lives?|gave|hung|moved|came)\b", v, re.I):
            return lead[slot] % (nm, re.sub(r"^from\s+", "", v, flags=re.I) if slot == "from" else v)
        if re.match(r"[a-z]+s\b|(?:is|are|was|has|had|have|gave|hung|moved|came|lost|left|made|grew|sold|bought|fixed)\b", v):
            return "%s %s" % (nm, re.sub(r"^are\b", "is", re.sub(r"^have\b", "has", v)))
        # anything else in their own words, said as said: "Pip: not really banished, but owes the mayor money" reached
        # the player as "You told me you: not really banished..." (tch_p20, a note fragment read out)
        return "%s said \"%s\"" % (nm, v)

    def plain(self, text, who="player"):
        """A record in the words a reply needs: the traveller by the name you know them by, or 'they'."""
        p = self.person(who)
        if p["name"]:
            n = p["name"]["value"]
            return re.sub(r"\b[Tt]he traveller\b", n, text)
        return pronouns(text)

    def anchored(self, h, day):
        """A passed-on message with its days said from today: "I'll come by tomorrow", said the day before, is
        "today" now (round 11: a relayed "tomorrow" was repeated on the day itself)."""
        text, said = h["text"], h.get("said_day", h["day"])
        d = day - said
        if d <= 0:
            return text
        then = "today" if d == 1 else self.when(said + 1, day)
        was = "yesterday" if d == 1 else self.when(said, day)

        def shift(m):
            w, part = m.group(1).lower(), m.group(2)
            base = then if w == "tomorrow" else was
            if part:
                return ("this " + part) if base == "today" else ("%s %s" % (base, part) if base == "yesterday" else "%s, in the %s" % (base, part))
            return base
        text = re.sub(r"\b(tomorrow|today|tonight|this)(?:\s+(morning|afternoon|evening|night))?\b",
                      lambda m: m.group(0) if m.group(1).lower() == "this" and not m.group(2) else shift(m), text, flags=re.I)
        return text

    @staticmethod
    def to_you(text, villager, pron=None):
        """A message as its listener hears it: 'Pip owes Garrick a loaf' to Garrick is 'Pip owes you a loaf'; with the
        listener's pronouns known, 'one of his horseshoes ... meet him' to Garrick is 'one of your horseshoes ... meet
        you' (round 14: delivered with his own pronouns left in)."""
        for n in sorted({villager, villager.split()[-1]}, key=len, reverse=True):
            text = re.sub(r"\b%s's\b" % re.escape(n), "your", text)
            text = re.sub(r"\b%s\b" % re.escape(n), "you", text)
        if pron in ("he", "she"):
            poss, obj = ("his", "him") if pron == "he" else ("her", "her")
            text = re.sub(r"\b%s\b" % poss, "your", text)
            if obj != poss:
                text = re.sub(r"\b%s\b" % obj, "you", text)
        return agree(text, "you")
