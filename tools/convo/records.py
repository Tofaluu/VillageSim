"""What the villager knows and remembers: its trade facts, the time and place, the records of what passed."""
from convo.common import *  # noqa: F401,F403


class RecordsMixin:
    # ------------------------------------------------------------ facts the prompt states plainly
    def price(self, item):
        return self.cat[item]["value"]

    def pay_price(self, item):
        return max(1, round(self.cat[item]["value"] * self.sell_pct))

    def wares_line(self):
        if not (self.sells or self.buys):
            return ""
        stock = self.st["stock"]
        s = ["%s for %d coins (%s)" % (self.cat[i]["name"], self.price(i), "you have %d" % stock[i] if stock.get(i) else "none left")
             for i in self.sells if i in self.cat]
        b = ["%s (you pay %d coins)" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        return "Money here is coins, nothing else. You sell: %s. You buy: %s." % ("; ".join(s) or "nothing", "; ".join(b) or "nothing")

    def items_text(self, req):
        out = []
        for i, n in req.items():
            nm = self.cat[i]["name"]
            if n > 1:
                last = nm.split()[-1]
                plural = [a for a in self.cat[i].get("aliases", []) if a != nm and a.endswith(last) and len(a.split()) == len(nm.split())
                          and a.split()[0] != nm.split()[0]] + [a for a in self.cat[i].get("aliases", []) if a == nm + "s"]
                nm = plural[0] if plural else nm
            out.append("%d %s" % (n, nm))
        return " and ".join(out)

    def task(self, tid):
        return next(t for t in self.jobs if t["id"] == tid)

    def job_line(self):
        j = self.st["job"]
        if not j:
            return ""
        t = self.task(j["id"])
        want, pay = self.items_text(t["requires"]), "%d coins" % t["reward"].get("coin", 0)
        if j["status"] == "accepted":
            got = {i: n for i, n in (j.get("delivered") or {}).items() if n}
            left = {i: n - got.get(i, 0) for i, n in t["requires"].items() if n - got.get(i, 0) > 0}
            so_far = ("Brought so far: %s; still to come: %s." % (self.items_text(got), self.items_text(left))) if got else "Not brought yet."
            return ("%s agreed %s to do a job for you: bring you %s; you will pay %s when all of it is brought. %s"
                    % (self.mem.display().capitalize(), self.mem.when(j["day"], self.v.day), want, pay, so_far))
        return ("%s did a job for you %s: brought you %s, and you paid them %s. Finished and paid."
                % (self.mem.display().capitalize(), self.mem.when(j["day"], self.v.day), want, pay))

    def at_work(self):
        h = PERIOD_HOUR[self.v.period]
        a, b = self.info.get("work_hours", [9, 17])
        return a <= h < b

    def curious(self):
        p = self.mem.person()
        known = {"name": bool(p["name"]), "origin": bool(p["slots"].get("from")),
                 "purpose": bool(p["slots"].get("looking_for") or p["slots"].get("plans") or self.st.get("job"))}
        asked = self.st.setdefault("asked", [])
        for key, what in self.voice.get("curious_about", {}).items():
            if not known.get(key, False) and key not in asked:
                self.asking = key
                return what
        self.asking = None
        return ""

    def place_now(self):
        """Where you are at this hour, from your daily routine: the place "here" means."""
        sched = self.v.schedules.get(self.vid, [])
        if not sched:
            return ""
        h = PERIOD_HOUR[self.v.period]
        cur = [e for e in sched if e["from_hour"] <= h]
        e = cur[-1] if cur else sched[-1]
        return self.v.life["places"].get(e["place"], {}).get("names", [e["place"]])[0]

    def now_line(self):
        """Where they are and what they're doing, from their daily routine (data/schedules.json)."""
        sched = self.v.schedules.get(self.vid, [])
        if not sched:
            return ""
        h = PERIOD_HOUR[self.v.period]
        cur = [e for e in sched if e["from_hour"] <= h]
        e = cur[-1] if cur else sched[-1]
        place = self.v.life["places"].get(e["place"], {}).get("names", [e["place"]])[0]
        return "You are at %s; at this hour you usually %s." % (place, e["what"].replace("greets the morning", "start the day")
                                                                       .replace("works", "work").replace("takes", "take")
                                                                       .replace("drinks", "drink").replace("turns", "turn"))

    def last_met(self):
        """When this villager last saw the others, as the game keeps it (Village.meet): "You saw Garrick this morning,
        when you met." or "You haven't seen Garrick since yesterday." With none yet, nothing is said."""
        met = self.v.state.get("met")
        others = " and ".join(o.name.split()[-1] for o in self.v.villagers.values() if o is not self)
        if not met or not others:
            return ""
        if met["day"] == self.v.day:
            when = "this morning" if met["period"] <= 1 else "earlier today" if met["period"] < self.v.period else "just now"
            return "You saw %s %s, when you met." % (others, when)
        return "You haven't seen %s since %s." % (others, self.mem.when(met["day"], self.v.day))

    def today_line(self):
        """The day so far (one of the game's everyday ups and downs, fixed per day) and one thing on their mind
        lately (one of their own goals): real things to talk about, so they don't fill the silence with weather."""
        evs = [e for e in self.v.life["small_events"]["list"] if e["during"] in ("work", "socialise", "eat", "idle")]
        e = evs[int((noise(self.vid, "day", self.v.day) + 0.5) * len(evs))]
        goals = self.info.get("goals", [])
        fresh = [x for x in goals if len(set(words(x)) & set(words(self.persona)) - {"the", "a", "of", "to", "and", "keep", "be"}) < 2]
        g = fresh[int((noise(self.vid, "goal", self.v.day) + 0.5) * len(fresh))] if fresh else ""
        out = "So far today: %s." % e["what"]
        # (not when you last saw the others: in this always-on context it reached the reader too, and the notes of 27 of
        # 95 good turns changed, 'they ask for work' among them; fixF replays. It goes in the notes that ask of them.)
        if g:
            out += " On your mind lately: %s (bring it up only if the talk goes there)." % g
        return out

    def offer_text(self):
        """The offer step 1 reads a yes or no against; once the talk has moved on to another ask, none."""
        o = self.st["offer"]
        return o["text"] if o and not o.get("eclipsed") else None

    @staticmethod
    def as_said(text):
        """One of this villager's records ("The traveller sold you 3 iron ore for 15 coins.") as said to the player
        ("you sold me 3 iron ore for 15 coins"): the traveller is 'you', the villager 'I/me'."""
        t = re.sub(r",? you, [A-Z][a-z]+,", " I", text.rstrip("."))
        t = re.sub(r"\byou (paid|gave|sold|bought|told|agreed|owe)\b", r"I \1", t)
        t = re.sub(r"\byour\b", "my", t)
        t = re.sub(r"\byou\b", "me", t)
        t = re.sub(r"\b[Tt]he traveller's\b", "your", t)
        t = re.sub(r"\b[Tt]he traveller\b", "you", t)
        return t[0].lower() + t[1:]

    def named(self, text):
        """A record in the frame the model reads: "you" is this villager, the player by name ("they" until named),
        everyone else by name; this villager's own name is never a stranger's ("hung Garrick's horseshoe" read by
        Garrick is "hung your horseshoe")."""
        t = Memory.to_you(self.mem.plain(text), self.name)
        return t if self.mem.person()["name"] else pronouns(t)

    def spoken(self, text):
        """A statement in the frame the model reads (see named) as said to the player: the player is "you", this
        villager "I/me" ("Tessa hung your horseshoe" -> "you hung my horseshoe"); for the plain fallback sentence."""
        p = self.mem.person()
        t, k = re.subn(r"\btheir name is [^;]+(?:;\s*|$)", "", text)
        if k and p["name"]:
            return "your name is %s" % p["name"]["value"] + ("; " + self.spoken(t) if t.strip() else "")
        if p["name"]:
            n = re.escape(p["name"]["value"])
            t = re.sub(r"\b%s's\b" % n, "the traveller's", t)
            t = re.sub(r"\b%s\b" % n, "the traveller", t)
        else:
            t = re.sub(r"\btheir\b", "the traveller's", re.sub(r"\bthey\b", "the traveller", t))
        return agree(self.as_said(t), "you")

    def about_facts(self, pick=None):
        """What you know of the player, each fact with its subject ("Tessa is from Thornfield"), in the frame the
        model reads (see named); pick(slot, value) chooses which; the latest few, not a recital."""
        p = self.mem.person()
        nm = self.mem.display()
        out = [] if pick else (["their name is %s" % p["name"]["value"]] if p["name"] else [])
        for slot, vals in p["slots"].items():
            for v in vals[-3:]:
                if re.search(r"\bunknown\b|\bsomewhere\b|^\W*$", v["value"], re.I) or (pick and not pick(slot, v["value"])) \
                        or self.carry_fact(v["value"]):
                    continue
                out.append(self.named(Memory.fact_of(nm, slot, v["value"])) +
                           ("" if v["source"] == "them" else " (so %s told you)" % v["source"].split()[-1]))
        return out

    def carry_fact(self, value):
        """A fact that is only what the player carries ("has two healing herbs on hand"): the game's inventory knows
        that, and kept as a memory it was told back after the herbs were handed over (the judge's wrong, s2 p17, p21)."""
        low = norm(value)
        if not re.search(r"\b(?:has|have|had|carr(?:y|ies|ying)|got|holds?|holding|on hand|on (?:him|her|them))\b", low):
            return False
        return any(re.search(r"\b" + re.escape(a) + r"(?:s|es)?\b", low) for i in self.cat for a in [self.cat[i]["name"]] + self.cat[i].get("aliases", []))

    def about_them(self):
        """What you know of the player, from the records (see about_facts), as one statement."""
        return "; ".join(self.about_facts()[:5])

    def about_them_note(self, line):
        """A question about the player themselves, answered from the records: about one thing ("my grandfather"),
        only that, or "I don't remember" when it isn't there; asked generally, the latest few things (round 11: a
        question about one thing got a recital of everything)."""
        stop = {"what", "remember", "recall", "told", "tell", "said", "about", "know", "knew", "does", "your", "you",
                "yours", "mine", "myself", "still", "again", "first", "yesterday", "today", "this", "that", "with",
                "from", "where", "when", "have", "were", "there", "here", "even", "really", "quick", "question", "life",
                "back", "before", "anything", "something", "things", "thing", "much", "well",
                "morning", "evening", "afternoon", "hello", "name", "think", "would", "could", "should", "also", "after"}
        stop |= set(self.v.world.people) | self.v.world.titles | self.v.world.here  # this game's own names
        p = self.mem.person()
        said = self.about_them()
        low = line.lower()
        # what kind of fact the question is after ("why I came" is what they're looking for), and any thing it names
        # ("my grandfather"): the facts that answer either; none, and it's "I don't remember", never a guess
        kinds = [k for k, rx in SLOT_ASK.items() if re.search(rx, low)]
        # the things it names, short words too ("my cat's name": cat), less the words of asking
        keys = {re.sub(r"'s$", "", w) for w in words(line) if len(w) >= 3} - stop - {
            "came", "come", "coming", "here", "brought", "brings", "village", "memory", "test", "quick", "moved",
            "move", "the", "and", "you", "did", "how", "who", "why", "was", "are", "can", "now", "for", "any", "all", "one", "got",
            "yet", "say", "ask", "old", "new", "too", "bit", "lot", "way", "day", "use", "her", "his", "him", "she", "our", "out"}
        # each fact with its subject, in the frame the model reads ("you" is you; the player by name): a note mixing
        # in the player's "you" ("you're from the millpond") had the model pin their facts on itself or others
        # asked where they are from and never told outright: the places they did name in other facts ("my uncle down
        # at Fenwick") are what a person would answer from, not "you never told me" (Sonnet blind round s1, 2026-11-29)
        own = {w.lower() for w in set(self.v.world.here) | set(self.v.world.people) | self.v.world.titles}
        placed = "from" in kinds and not p["slots"].get("from")
        names_place = lambda v: any(w.lower() not in own for w in re.findall(r"(?<!^)\b[A-Z][a-z]{2,}\b", v))
        hits = self.about_facts(lambda k, v: k in kinds or keys & set(words(v)) or (placed and names_place(v)))
        hits += [self.named(e["text"]) for e in p["episodes"] if e["type"] == "told" and keys & set(words(e["text"]))]
        who = self.mem.display() if p["name"] else "them"
        if hits:
            hit = "; ".join(dict.fromkeys(hits[:3]))
            self.say_fact("You told me %s." % self.spoken(hit), ABOUT=hit)
            return ("they ask what you remember of that. What they told you of it (about %s, not you): %s. Answer "
                    "their question from it, to their face (\"you ...\"), in your own words; add nothing" % (who, hit))
        it_ = self.v.world.item_in(line)[0]
        if it_ and re.search(r"\byou (?:said|told me|quoted|charged?|asked|wanted|offered)\b|\byour (?:price|own price)\b", low):
            # "Nails are 2 each, you said so yourself": what you said is your own price list, which you know (gha_p20:
            # "I don't remember saying that")
            nm_ = self.cat[it_]["name"]
            terms = []
            if it_ in self.sells:
                terms.append("you sell %s for %d coins each" % (nm_, self.price(it_)))
            if it_ in self.buys:
                terms.append("you pay %d coins each for %s" % (self.pay_price(it_), nm_))
            if not terms:
                terms.append("you neither sell nor buy %s" % nm_)
            return ("they remind you what you said about %s. Your prices: %s%s. If what they say matches, agree plainly; "
                    "if not, say the true price" % (nm_, "; ".join(terms), self.job_rate(it_)))
        # never "I don't remember" while what passed between you answers it: "what did i do for you yesterday" matched
        # the occupation ask ('what i did') and got "they never told you" beside the job's own record (tch_p18)
        shared = [e for e in p["episodes"] if e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job")]
        if shared and re.search(r"\b(?:for|to|from|with) (?:you|u|ya)\b|\b(?:yesterday|before|earlier|first day|day one|so far)\b|"
                                r"\b(?:did|have|had) i (?:do|did|done|bring|brought|give|gave|get|got|sell|sold|buy|bought|pay|paid)\b", low):
            return self.past_dealings(line)
        if kinds or keys:
            # "hey garrick, back. remember me?" asks after them, not after 'hey' (nsa_p18: "No, I don't remember")
            if not re.search(r"\babout me\b|\bwho i am\b|\bwhat do you know\b|\b(?:remember|recall|recogni[sz]e|know|forg[eo]t(?:ten)?) (?:me|us)\b", low) or kinds:
                return ("they ask what you remember of that: they never told you. Say plainly you don't remember it; "
                        "don't guess, and don't list other things you know")
        if said:
            self.say_fact("You told me %s." % self.spoken(said), ABOUT=said)
            return ("they ask what you know of them. All you know, from what they told you (about %s, not you): %s. "
                    "Tell it to them, to their face (\"you ...\"), in your own words; add nothing" % (who, said))
        return "they ask what you know of them: they have told you nothing of themselves yet; say so"

    def plans_said(self):
        """The plans agreed between you, from the records, as said to the player (and the ones they asked for that you
        turned down)."""
        mem, day = self.mem, self.v.day
        out = []
        for pr in mem.s["promises"]:
            if pr["kind"] != "plan" or day - pr["day"] > 4:
                continue
            due = "this" if pr["due_day"] == day else "tomorrow" if pr["due_day"] == day + 1 else mem.when(pr["due_day"], day)
            what = self.to_player(pr["what"]) if pr.get("what") and len(pr["what"].split()) <= 8 else ""
            # a meeting where you are is a meeting here ("we go to the forge", said at the forge, round 16)
            here = pr["where"] in ("here", "") or pr["where"] == self.place_now()
            where = ("meet here" + ("" if pr["where"] in ("here", "") else " at " + pr["where"])) if here else "go to " + pr["where"]
            if pr["state"] == "kept":
                # the place named even when it is here: asked what was planned, a person says where ("here at the well")
                at = ("here" + ("" if pr["where"] in ("here", "") else " at " + pr["where"])) if here else "at " + pr["where"]
                if pr.get("done_day") == day and pr.get("done_period") == self.v.period:  # kept this moment, not "earlier today"
                    out.append("you've come to meet me %s now, as we'd agreed" % at)
                else:
                    out.append("%s, you came to meet me %s as we'd agreed" % (mem.when(pr.get("done_day", pr["due_day"]), day), at))
            elif pr["state"] == "missed":
                out.append("we agreed %s to %s %s %s%s, and it didn't happen" % (mem.when(pr["day"], day), where, due, pr["due_period"], " (%s)" % what if what else ""))
            else:
                out.append("we agreed %s to %s %s %s%s" % (mem.when(pr["day"], day), where, due, pr["due_period"], " (%s)" % what if what else ""))
        for pr in mem.s["promises"]:
            if pr["kind"] != "their_plan" or pr["state"] == "replaced" or day - pr["day"] > 4:
                continue
            said_ = "%s you said: \"%s\"" % (mem.when(pr["day"], day), pr["what"])
            if pr["state"] == "kept":
                out.append("%s, and you came %s" % (said_, mem.when(pr.get("done_day", day), day)))
            elif pr.get("due_day") is not None and (pr["due_day"] < day or (pr["due_day"] == day and pr.get("due_period") in PERIODS
                                                                            and PERIODS.index(pr["due_period"]) < self.v.period - 1)):
                out.append("%s, and you didn't" % said_)
            else:
                out.append(said_ + (" (that is %s %s)" % ("today" if pr["due_day"] == day else "tomorrow" if pr["due_day"] == day + 1
                                                          else "later", pr.get("due_period") or "") if pr.get("due_day") is not None else ""))
        agreed = [(pr["day"], pr.get("where")) for pr in mem.s["promises"] if pr["kind"] == "plan"]
        for d in mem.s["decisions"]:
            if any(w == d["target"] and dd >= d["day"] for dd, w in agreed):
                continue  # turned down, then agreed: the plan stands
            if d["type"] == "plan" and d["outcome"] == "no" and day - d["day"] <= 3 and d["target"] not in ("", "somewhere", "here", "there"):
                out.append("%s you asked me to go to %s, and I said no" % (mem.when(d["day"], day), d["target"]))
        out = list(dict.fromkeys(out))  # the same plan once (it had been told twice in a row, round 16)
        said = "; ".join(out[-3:])
        for n in sorted({self.name, self.name.split()[-1]}, key=len, reverse=True):
            said = re.sub(r"\b%s'?s\b" % re.escape(n), "my", said)
        said = re.sub(r"\bthis night\b", "tonight", said)
        if not said:
            return "they ask about a plan between you: you agreed none; say so plainly (don't make one up now)"
        self.say_fact("%s." % (said[0].upper() + said[1:]), PLANS=said)
        return "they ask about plans between you. What was really agreed: %s. Say it as it is; add nothing" % said

    def past_dealings(self, line):
        """What really passed between you (trades, jobs, gifts), from the records, said as they happened."""
        day, mem = self.v.day, self.mem
        recs = [e for e in mem.person()["episodes"] if e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job")]
        if any(e["type"] == "job_done" for e in recs):
            recs = [e for e in recs if e["type"] != "agreed_job"]
        low = line.lower()
        first = min((e["day"] for e in recs), default=None)
        want = first if re.search(r"\b(?:first day|day one|when i (?:first )?(?:came|arrived|got here)|my first)\b", low) else \
            day - 1 if re.search(r"\byesterday\b", low) else day if re.search(r"\b(?:today|this morning|just now|earlier)\b", low) else None
        if want is not None and any(e["day"] == want for e in recs):
            recs = [e for e in recs if e["day"] == want]  # the day they ask about
        item = self.v.world.item_in(line)[0]
        if item:
            names = [self.cat[item]["name"]] + self.cat[item].get("aliases", [])
            recs = [e for e in recs if any(n in e["text"].lower() for n in names)] or recs
        # the kind of deal they ask after, as they ask it ("what did I buy from you?": what they bought, not the ore
        # brought for the job as well; blind batch F, the whole record read out for it): the records of that kind
        ask_ = (getattr(self, "asks_past_deal", lambda l: "")(line) or low).lower()
        kind_ = (r"\bbought\b" if re.search(r"\b(?:i|we)\s+(?:\w+\s+)?(?:buy|bought)\b|\bbought (?:off|from)\b", ask_) else
                 r"\bsold\b" if re.search(r"\b(?:i|we)\s+(?:\w+\s+)?(?:sell|sold)\b", ask_) else
                 r"\b(?:brought|gave|gift)\b" if re.search(r"\b(?:i|we)\s+(?:\w+\s+)?(?:bring|brought|give|gave)\b", ask_) else None)
        if kind_:
            recs = [e for e in recs if re.search(kind_, e["text"].lower())] or recs
        if not recs:
            self.say_fact("We've made no deals, you and I.", DEALS="no deals between us yet")
            return "they speak of deals between you, but there have been none: say so plainly; nothing changes hands"
        # in the frame the model reads ("Tessa sold you 3 iron ore": you are you, the player by name); the plain
        # fallback sentence is said to them ("you sold me ..."). Read in the said form inside a note where "you" is
        # the villager, the deal was told back the wrong way round (rounds 11-13, every model size)
        # the deals of one day said together, the day once ("yesterday you sold me a loaf for 1 coin and bought a herb
        # for 5"), not a list with the day before each
        def by_day(fmt):
            days, out = [], []
            for e in recs[-4:]:
                if not days or days[-1][0] != e["day"]:
                    days.append((e["day"], []))
                x_ = fmt(e["text"]).rstrip(".")
                days[-1][1].append(x_[0].lower() + x_[1:] if x_[:4] in ("They", "Thei") else x_)  # no "They" mid-sentence
            for d_, xs in days:
                joined = xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
                out.append("%s, %s" % (mem.when(d_, day), joined))
            return "; ".join(out)
        said = by_day(self.as_said)
        true = by_day(self.named)
        self.say_fact("%s." % (said[0].upper() + said[1:]), DEALS=true)
        who = mem.display() if mem.person()["name"] else "them"
        # (as what you remember, not "The record: ...": the writer read the record out whole, in its order, whatever was
        # asked, batch E cause B, 7 of 56)
        return ("they ask about what passed between you and %s. What you remember of it: %s (each settled at the time; "
                "nothing is owed). Tell only the part they asked about, briefly, as you'd remember it, to their face "
                "(\"you ...\"), who gave what as it was; if they say otherwise, say plainly what happened" % (who, true))

    # ------------------------------------------------------------ 3. remember
    def remember(self, u, line):
        mem, day, added = self.mem, self.v.day, []
        if u["name"]:
            old = mem.set_name(u["name"], day)
            if old and old.lower() != u["name"].lower():
                added.append("name %s -> %s" % (old, u["name"]))
            elif not old:
                added.append("name " + u["name"])
        for f in u["facts"]:
            if self.carry_fact(f["value"]):
                continue  # what they carry is the game's to know: kept as a fact, it outlived the hand-over (s2 p17, p21)
            if re.search(r"\b(?:states?|stated|says?|said|asks?|asked|calculates?|calculated|thinks?|notes?|mentions?|"
                         r"replies|replied|suggests?|wonders?|agrees?|argues?)\b(?: that)?", f["value"], re.I) \
                    or len(f["value"].split()) > 16:
                # a paraphrase of what they just said is no fact about who they are ("states that since you only has
                # five horseshoes a dozen is not possible and calculates..."): kept, it was told back in every reply
                # for two days (s3_p22n)
                continue
            mem.add_fact(f["slot"], f["value"], day)
            added.append("%s: %s" % (f["slot"], f["value"]))
        tw = {"insult": "insulted", "apology": "apologised", "compliment": "praised"}.get(u["toward"])
        if tw:
            mem.add_episode(tw, u["meaning"] or line, day)
            added.append("episode " + tw)
        return added

    def remember_after(self, u):
        """What only matters later (an episode of what they told you), written after the reply: off the wait."""
        decided_elsewhere = u["agrees"] != "none" or u["request"]["type"] != "none"
        if u["toward"] not in ("insult", "apology", "compliment") and u["kind"] in ("statement", "answer") and u["meaning"] \
                and not (u["name"] and not u["facts"]) and not decided_elsewhere \
                and (u["facts"] or self.matters(u["meaning"]) >= 5):
            told = self.as_told(u["meaning"])
            self.mem.add_episode("told", told, self.v.day, weight=6 if u["facts"] else 5)
            return ["told: " + told]
        return []

    @staticmethod
    def as_told(meaning):
        """What they told, without the reading's own framing of it: "The traveller says that the traveller is looking to
        settle ..., and asks about business at the forge" was kept so, and recalled as "you told me you say that you
        are looking to settle ... and asks about business" (blind batch G). The telling is what the episode is."""
        t = re.sub(r"^\s*the traveller\s+(?:says|said|tells you|told you|mentions|mentioned|explains|explained|adds|notes|"
                   r"shares|shared|reveals|revealed|states|stated)(?:\s+that)?\s+", "", meaning or "", flags=re.I)
        if t != meaning:  # its other clauses were said the same way ("..., and that the traveller used to be a tanner")
            t = re.sub(r",?\s+and that\s+", ", and ", t, flags=re.I)
        t = re.sub(r",?\s+and\s+(?:then\s+)?(?:asks|asked|wonders|wondered|wants to know|inquires)\b.*$", "", t, flags=re.I)
        t = t.strip().rstrip(",;")
        if not t:
            return meaning
        t = t[0].upper() + t[1:]
        return t if t[-1] in ".!?" else t + "."

    def matters(self, meaning):
        """How much a week from now they'd still remember this (one number; only for statements without facts)."""
        if len([w for w in words(meaning) if len(w) > 3]) < 4:
            return 0
        prompt = ("%s heard this:\n%s\n\nA week later, how much would %s still remember it? One number from 1 to 10: "
                  "1-3 small talk, 5 a fact about the traveller's life, 8-10 something personal, a loss, a promise or a "
                  "secret.") % (self.name, meaning, self.name)
        out = post("/api/chat", {"model": self.v.understand_model, "stream": False, "think": False, "keep_alive": "30m",
                                 "options": {"temperature": 0, "num_predict": 6}, "messages": [{"role": "user", "content": prompt}]})
        m = re.search(r"\d+", out["message"]["content"])
        return min(10, int(m.group())) if m else 0

    def deal_records(self):
        """Every hand-over between you: (thing, how many, coins, way), way 'theirs_to_me' (they gave it, I paid) or
        'mine_to_them'; what moved in this very line included."""
        out = []
        for e in self.mem.person()["episodes"]:
            t = e["text"]
            if e["type"] not in ("traded", "job_done", "job_part", "gave"):
                continue
            way = "mine_to_them" if re.search(r"\bbought .+ from you\b", t) else "theirs_to_me"
            nums = [int(n) for n in re.findall(r"\d+", t)]
            coins = int(re.search(r"(\d+) coins", t).group(1)) if re.search(r"(\d+) coins", t) else None
            for it in self.v.world.items_named(t):
                if it != "coin":
                    out.append((it, nums[0] if nums else None, coins, way))
        for it in self.received:
            if it != "coin":
                out.append((it, None, None, "theirs_to_me"))
        for it in self.gave:
            if it != "coin":
                out.append((it, None, None, "mine_to_them"))
        return out

    def moved_text(self):
        """What changed hands this line, as the game shows it under the reply."""
        if not self.moved:
            return ""
        name = lambda i: "coins" if i == "coin" else self.cat[i]["name"]
        got = ", ".join(name(i) for i in self.gave)  # what the villager gave, the player got
        gave = ", ".join(name(i) for i in self.received)
        return "you gave %s%s" % (gave or "nothing", "; you got %s" % got if got else "")
