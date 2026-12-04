"""Writing the reply: the prompt, the model call, the checks on what it wrote, blanks, plans, other parts."""
from convo.common import *  # noqa: F401,F403


class WritingMixin:
    # ------------------------------------------------------------ 4-5. recall and reply
    def system_prompt(self, meaning, past):
        v, mem = self.v, self.mem
        lines = [self.persona, ""]
        if self.info.get("history"):
            # your own life, yours to tell when asked (data/life.json villagers.<id>.history): without it the
            # writer's only honest answer was a refusal ('I'm not sure of my family', tcc_p17)
            lines[1:1] = ["Your own life (yours to tell when asked, in your own words): " + self.info["history"]]
        if self.voice.get("greeting"):
            lines += ["Your manner: %s." % self.voice["greeting"], ""]
        where = "You are at work." if self.at_work() else "You are not working right now."
        lines.append("Right now: it is %s, day %d. %s" % (PERIODS[v.period], v.day, self.now_line() or where))
        today = self.today_line()
        if today:
            lines.append(today)
        p = mem.person()
        if p["met_day"] is None:
            lines.append("A traveller you have never met is talking to you.")
        if p["name"]:
            lines.append("You are talking with %s, who is right here: speak to them as \"you\", never of %s by name "
                         "as if they were somewhere else." % (p["name"]["value"], p["name"]["value"]))
        lines.append(self.village_line)
        # the context this line needs, no more (2026-11-28): what sits in the prompt becomes a topic, and the model
        # wove in records the talk wasn't about ("I tasted the spiced bread" from a note about bread given to another).
        # Places and directions: only when the talk is about where something is or going somewhere
        about = (meaning or "") + " " + getattr(self, "cur_line", "")
        if not v.diet or re.search(r"\b(?:where|way|which way|direction|road|path|find|found|go|going|head|walk|meet|place|places|near|far|"
                     r"north|south|east|west|left|right|lost)\b", about, re.I) or set(words(about)) & self.place_words:
            lines.append(self.places_line)
        if self.wares_line() and self.trade_talk:  # only when the talk is about trade: otherwise it becomes a tic
            lines.append(self.wares_line())
        # only when the talk is about finding or trading things: a standing line becomes a topic on its own
        # ("if you find iron ore by the gate, bring it back" as a goodbye; eval_recall case 7, 4/10 -> 7/10 without it)
        if v.gathering and (self.trade_talk or re.search(r"\b(?:where|find|found|get|gather|pick|look(?:ing)? for|forage|collect)\b", (meaning or "").lower())):
            # free to pick, nobody's to sell: 'near the village gate' alone became 'for 3 coins each' there, and then
            # 'I don't know who sells it there' (nsa_p18)
            lines.append("Where things are found, free for anyone to pick up (nobody sells them there): %s." % v.gathering)
        if self.job_line():
            lines.append(self.job_line())
        elif not (self.st["offer"] and self.st["offer"]["type"] == "job"):
            lines.append("There is no job between you and them, and they owe you nothing.")
        want = self.curious()
        if want:
            lines.append("Something you'd like to know about them, if the talk allows (ask once, simply): %s." % want)
        if self.st.get("told_name"):
            lines.append("They already know your name.")
        for pr in mem.s["promises"]:
            if pr["kind"] == "their_plan" and pr["state"] == "open" and pr.get("due_day") is not None and pr["due_day"] >= v.day:
                lines.append("What they said they would do (their plan, not yours): %s they said \"%s\" (that is %s %s)." % (
                    mem.when(pr["day"], v.day), pr["what"], "today" if pr["due_day"] == v.day else "tomorrow" if pr["due_day"] == v.day + 1
                    else "later", pr.get("due_period") or ""))
        if self.st["offer"]:
            if self.st["offer"]["type"] == "gift":
                lines.append("They have offered you %s as a gift; they haven't handed it over yet." % self.items_text({self.st["offer"]["item"]: self.st["offer"]["qty"]}))
            else:
                lines.append("You have just offered %s %s; they haven't said yes or no yet." % (mem.display(), self.st["offer"]["text"]))
        # their facts: all of them when the line asks what you know of them or looks back; otherwise those it touches
        line_ = getattr(self, "cur_line", "")
        asks_all = ABOUT_ME.search(line_) or any(re.search(rx, line_.lower()) for rx in SLOT_ASK.values()) or \
            re.search(r"\b(?:remember|recall|forget|forgot|know about me|told you)\b", line_, re.I)
        mlines, eps = mem.render(meaning, v.day, self.name, past=past,
                                 focus=None if asks_all or not v.diet or v.full_memory else (meaning or "") + " " + line_, full=v.full_memory)
        # the memories this turn may not speak of stay out of the prompt (what's in the prompt becomes a topic; the
        # scope check would only reject it): past deals, news from the other villager, plans
        allowed = self.scope_allows()
        others = [o.name.split()[-1] for o in v.villagers.values() if o is not self]
        mlines = [x for x in mlines if v.full_memory or not (
            ("deal" not in allowed and "past" not in allowed and re.search(r"\b(?:sold|bought|paid|gave|brought|traded|job|agreed to bring|turned down)\b", x, re.I)) or
            ("other" not in allowed and any(re.search(r"\b%s\b" % re.escape(o), x) for o in others) and re.search(r"\b(?:told you|gave you a message|message)\b", x)) or
            ("plan" not in allowed and re.search(r"\bplan\b|\byou were to go\b|\basked you to go\b", x, re.I)))]
        if mlines:
            head_ = ("Everything that has passed between you and them (answer from it when they ask or it plainly fits; "
                     "never recite it unasked, and never say it differently from how it is written here):") if v.full_memory \
                else "What you remember (bring it up only when it fits the talk):"
            lines += ["", head_] + ["- " + x for x in mlines]
        elif p["met_day"] is not None:
            lines.append("You remember nothing in particular about them; never make up a shared past.")
        if os.environ.get("VILLAGE_PROMPT", "compact") == "compact":  # the default since 12-01 (paired replays: wrong 18 -> 10 of 332, ok 218 -> 226; VILLAGE_PROMPT=full for the old rules)
            # four rules, not twenty (12-01, off by default until measured): small models drop instructions past ~5-6
            # at once (arXiv 2608.12426, WildIFEval); the rest is held by code after the reply (truth, prices, claims,
            # arrangements, voice). "If asked, say plainly you don't know" is gone: it was the 8% "I don't know" fillers
            lines += ["", "How to answer: as yourself, to what they just said, in one or two short sentences of plain "
                      "spoken words. The note after their line says what really happened or what you decided: go by it. "
                      "Facts (who gave, paid or said what, what happened, what was agreed) only as written here; your own "
                      "opinions, feelings and guesses are yours to give, about anyone, and play along with jokes and riddles. "
                      "Only words, no *actions*."]
            # facts vs opinions (12-01): "of deals, people and the past, say only what is written here" became "I can't
            # tell you what I think of her" and "I can't say why eggs don't tell jokes" (tch_p19/p20, empty notes)
            return "\n".join(lines), eps
        lines += ["", "What you don't know: anything about them beyond the above; any person, place or event not named "
                  "here. If asked, say plainly you don't know; never make one up, and never say a name or face seems familiar.",
                  "", "Talk like a real person: answer what they just said (all of it: if they ask two things, answer both), in one or two short sentences, in plain everyday "
                  "words (no poetic images, no weather talk unless they bring it up). Answer questions, return a greeting, "
                  "give your name when they give theirs. Don't push your wares unless they ask. Never ask for or mention "
                  "money they don't owe you. Only words: no *actions* or stage directions. You can't do big sums in "
                  "your head. Use plain old village words, never modern ones or slang, even if they do. Don't invent "
                  "arrangements of your own (meetings, setting things aside); if they suggest one, the note beside "
                  "their line says what you decided, so answer as yourself. You can offer only what is said here to be yours to offer (your "
                  "wares, your one job): no rooms, meals or favours of your own, and never say you did something "
                  "elsewhere that isn't written here."]
        return "\n".join(lines), eps

    def reread(self, reply, msgs, said):
        """The reply read back against everything the villager was given (who they are, memories, this turn's
        facts, the talk so far): anything in it false or unsupported? (ok, the false part). Checking a reply against
        its context is easier than writing one that keeps to it (the draft check, 2026-11-28)."""
        talk = "\n".join("%s: %s" % ("Traveller" if m["role"] == "user" else self.name, m["content"]) for m in msgs[1:-1][-8:])
        who = ("The speaker is %s, talking to the traveller; a reply that speaks as anyone else, or of %s as someone else, "
               "is false. " % (self.name, self.name.split()[-1]))
        ask = (who + "Below is everything the villager knows right now, then the reply they are about to say. Judge only "
               "the reply. Is anything in it false, or not supported by what the villager knows: who gave or paid what, "
               "prices, what they sell or have, what someone else said or did, plans, the traveller's own details, an "
               "event that never happened, or speaking as someone else? Small talk, feelings and opinions are fine.\n\n"
               "WHAT THE VILLAGER KNOWS:\n%s\n\nTHE TALK SO FAR:\n%s\n\nTHE TRAVELLER JUST SAID (with the game's note, which is true: it says what really happened and what is owed):\n%s\n\n"
               "THE REPLY:\n%s\n\nAnswer with JSON only: {\"ok\": true} or {\"ok\": false, \"bad\": \"<the false words>\", "
               "\"why\": \"<what is true instead>\"}" % (msgs[0]["content"], talk or "(nothing yet)", said, reply))
        try:
            out = post("/api/chat", {"model": self.v.understand_model, "stream": False, "think": False, "keep_alive": "30m",
                                     "format": {"type": "object", "properties": {"ok": {"type": "boolean"}, "bad": {"type": "string"},
                                                                                 "why": {"type": "string"}}, "required": ["ok"]},
                                     "options": {"temperature": 0, "num_ctx": 6144, "num_predict": 120},
                                     "messages": [{"role": "user", "content": ask}]})
            j = json.loads(out["message"]["content"])
        except Exception:
            return True, ""
        if j.get("ok", True):
            return True, ""
        return False, ("%s (%s)" % (j.get("bad", ""), j.get("why", ""))).strip()

    def touches_state(self, reply):
        """Does the reply speak of game state at all: things, coins, people, plans, the past, the traveller's own
        details, or someone speaking as someone?"""
        low = reply.lower()
        every = "|".join(re.escape(a) for i, it in self.cat.items() for a in set(it.get("aliases", []) + [it["name"]]))
        names = "|".join(re.escape(o.name.split()[-1].lower()) for o in self.v.villagers.values())
        return bool(re.search(r"\b(?:%s|%s|coins?|\d+|sell|sold|buy|bought|pay|paid|owe|job|work|plan|meet|tomorrow|tonight|"
                              r"yesterday|earlier|ago|before|told|said|you'?re from|your \w+|you (?:were|used|came|have|had|got|gave|brought)|"
                              # word carried for someone is state too ('I have a word to pass along when you're done at the
                              # tavern', held by no record; owner's UE5 playtest 12-04)
                              r"words?|message|news|pass (?:it )?(?:along|on)|errand)\b"
                              % (every, names), low))

    def draft_until_clean(self, reply, msgs, said):
        """Draft until clean: a reply the reread finds false is written again with the false part named, twice at
        most; then the sentences holding the false words go. Most replies pass the first time."""
        self.draft_log = []
        for _ in range(2):
            ok, bad = self.reread(reply, msgs, said)
            if ok:
                return reply
            self.draft_log.append((reply, bad))
            again = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(Not that: %s is not true. Say it again, keeping only to what you know.)" % bad}])
            if again and not self.check(again):
                reply = again
        ok, bad = self.reread(reply, msgs, said)
        if ok:
            return reply
        self.draft_log.append((reply, bad))
        badw = bad.split(" (")[0].strip().lower()[:40]
        kept = [x for x in re.split(r"(?<=[.!?])\s+", reply) if not (badw and badw in x.lower())]
        return " ".join(kept) if kept and kept != [reply] else self.safe_line(msgs, said)

    def generate(self, msgs):
        # thinking (Village think=): hybrid models (Qwen3.5 9B) work through it first; its tokens need room of their own
        think = bool(self.v.think)
        out = post("/api/chat", {"model": self.v.model, "stream": False, "think": think, "keep_alive": "30m",
                                 "options": {"temperature": 0.7, "num_ctx": 6144 if think or self.v.full_memory else 4096, "num_predict": 1200 if think else 90},
                                 "messages": msgs})
        text = tidy(out["message"]["content"], out.get("done_reason") == "length")
        self.gens = getattr(self, "gens", []) + [([dict(x) for x in msgs], text)]  # each call this turn (training records)
        return text

    def check_truth(self, reply):
        if FAMILIAR.search(reply):
            return "you were never told of this: don't say it sounds familiar or that you've heard of it"
        # a villager by a role nobody has spoken of ("like the village gatekeeper's", "the miller says"): the people of
        # the village are the ones the game names; one who came up in the talk or the game's own words is fine
        said = (" ".join([getattr(self, "system", "") or "", getattr(self, "cur_line", "")] + [t for _, t in self.history])).lower()
        for m in re.finditer(r"\b(?:the|our|your|that|old)\s+(?:village\s+|old\s+)?(%s)\b" % VILLAGE_ROLES, reply, re.I):
            role = m.group(1).lower()
            if role not in self.v.world.role_phrases and not re.search(r"\b%s\b" % re.escape(role), said):
                return ("there is no %s in the village that you know of: speak only of the people you know (%s)"
                        % (role, ", ".join(o.name for o in self.v.villagers.values() if o is not self)))
        known = set(self.v.world.people) | self.v.world.here
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        for who in re.findall(r"\b(?:heard (?:of|about)|know|knew|seen|met|remember|recall|recognise|recognize)\s+([A-Z][a-z]+)\b", reply):
            if who.lower() not in known and not re.search(r"\b(?:not|never|n't)\b[^.!?]{0,20}$", reply[:reply.find(who)].lower()):
                return "you don't know anyone called %s: say so plainly" % who
        return None

    def check_state(self, reply):
        """What the reply says happened or stands between you must be what the game did and holds."""
        w = self.check_ways(reply) or self.check_scope(reply)
        if w:
            return w
        # word held for them, or to send with them, that the game gave none of this turn ('I have a word to pass along
        # when you're done at the tavern', owner's UE5 playtest 12-04; the reread took it for small talk): news the
        # villager holds or sends always comes in the note
        if re.search(r"\b(?:i(?:'ve| have)(?: got)?|there'?s|got)\b(?:(?!\bno\b|n't|\bnothing\b|\bnot\b)[^.?!]){0,25}"
                     r"\b(?:word|message|news|something to tell)\b"
                     r"[^.?!]{0,40}\b(?:for you|to pass|pass (?:it )?(?:along|on)|to send|to give|to tell you|when you)\b", reply, re.I) \
                and not re.search(r"\b(?:word|message|news|told|passed|carry|pass on|tell)\b", getattr(self, "last_note", "") or "", re.I):
            return "you have no word or message for them, and none to send: say nothing of one"
        # a past with them from before you met: the game knows the day you met (the traveller is new here), so "we've
        # known each other since you were a boy at the forge" (the elder's knowledge of Garrick, turned to the
        # traveller; blind batch G) is false by the records, unless they said it themselves; the reader passed it in
        # one context of two (golden bte_p17), so it is held by code
        p_ = self.mem.person()
        if True:  # the traveller is always new here
            long_ = re.search(r"\b(?:we'?ve|we have|i'?ve|i have) known (?:each other|you)\b(?!'| (?:a|for a|only|just|since (?:yesterday|this|today|"
                              r"you (?:came|arrived|got)))\b)|\bknown you (?:for (?:years|ages|a long time|long)|since you were|all your life)\b|"
                              r"\b(?:since|when) you were (?:a |just a |only a )?(?:boy|girl|lad|lass|child|kid|little|young|small|baby|youngster|babe)\b|"
                              r"\bwe go (?:way )?back\b|\bas (?:a|when) (?:boy|girl|child) you\b", reply, re.I)
            theirs = " ".join(t for w_, t in self.history if w_ == "player") + " " + (getattr(self, "cur_line", "") or "")
            if long_ and not re.search(re.escape(long_.group(0).split()[-1]), theirs, re.I):
                return ("you met them only %s, and they are new to the village: there is no past between you from before that, "
                        "and you never knew them as a child; don't say there is" % (
                            self.mem.when(p_["met_day"], self.v.day) if p_["met_day"] is not None else "today"))
        # who turned a plan down: the records say it was me; "you said no" flips it
        mine_no = [d for d in self.mem.s["decisions"] if d["type"] == "plan" and d["outcome"] == "no" and self.v.day - d["day"] <= 3]
        if mine_no and re.search(r"\byou (?:said no|refused|turned (?:me|it|that) down|wouldn'?t come|didn'?t want to)\b", reply, re.I):
            return "it was you who said no to their plan (%s), not them: say it the right way round" % mine_no[-1]["reason"]
        # a meeting promised is a plan, and plans are the game's: only one agreed now or still open ("See you at the
        # forge this afternoon" in a goodbye, "I'll come by later" to an invitation nobody decided)
        promise = re.search(r"\b(?:i'?ll|i will|we'?ll|we will|let'?s|we can)\s+(?:meet|come by|come over|come round|stop by|drop by|"
                            r"swing by|join you|be there|go with you|walk with you|see you (?:there|at))\b|\bsee you at (?:the |your |my )?[a-z]+|"
                            r"\bmeet (?:you |me )?(?:here|there|at)\b", reply, re.I)
        agreed_now = re.search(r"\byou agree\b|\bso yes\b", getattr(self, "last_note", "") or "") and \
            re.search(r"\b(?:go with them|walk with them|meet you)\b", getattr(self, "last_note", "") or "")
        open_plan = any(pr["kind"] == "plan" and pr["state"] == "open" for pr in self.mem.s["promises"])
        # a deal turned down: each keeps their own ("I'll keep the bread" of the bread they wouldn't sell you)
        d = getattr(self, "declined", None)
        if d and d.get("item") in self.cat:
            alt = "|".join(re.escape(a) for a in sorted(set([self.cat[d["item"]]["name"]] + self.cat[d["item"]].get("aliases", [])), key=len, reverse=True))
            mine_kept = re.search(r"\bi(?:'ll| will)? keep (?:the |my |your |those |that )?(?:\w+ ){0,2}(?:%s)\b" % alt, reply, re.I)
            you_kept = re.search(r"\byou(?:'ll| will| can)? keep (?:the |my |those |that )?(?:\w+ ){0,2}(?:%s)\b" % alt, reply, re.I) \
                and not re.search(r"\byou(?:'ll| will| can)? keep your\b", reply, re.I)
            if (d["type"] == "sell" and mine_kept) or (d["type"] == "buy" and you_kept):
                return ("the deal is off and each keeps their own: the %s stays with %s; say it that way round"
                        % (self.cat[d["item"]]["name"], "them" if d["type"] == "sell" else "you"))
        if promise and not agreed_now and not open_plan:
            return ("you have agreed to no meeting with them: don't promise to meet, come by or see them anywhere; if "
                    "they asked, the answer is in what just happened")
        if not self.moved and CLAIMS.search(reply):
            return "nothing has changed hands just now: don't say anything was paid, handed over or settled"
        for it in self.received:
            names = ["coins", "coin"] if it == "coin" else [a for a in self.cat[it].get("aliases", []) + [self.cat[it]["name"]]]
            alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
            if re.search(r"\b(?:take|here(?:'s| is| are)|keep) (?:your |the |back )?(?:[a-z]+ ){0,5}(?:%s)\b|\b(?:%s)\b[^.!?;,]{0,30}\b(?:are|is) yours\b" % (alt, alt), reply, re.I) \
                    or re.search(r"\byou took (?:my|the)\b(?:(?!\bfor\b)[^.!?]){0,30}\b(?:%s)\b" % alt, reply, re.I):
                return ("you just received the %s: it is yours now, not theirs; say who has what the right way round"
                        % ("coins" if it == "coin" else self.cat[it]["name"]))
        if self.moved and re.search(r"\byou don'?t owe me\b|\bkeep your (?:things|ore|goods|stuff)\b|\bno deal\b|\bi (?:didn'?t|did not) (?:take|get|ask)\b|\bhanded me nothing\b", reply, re.I):
            return "the exchange just happened (you have their things and they have yours): confirm it, don't deny it"
        for it in self.gave:  # what you just handed over is not yours any more ("six coins in my bag" after paying)
            names = ["coins", "coin"] if it == "coin" else self.cat[it].get("aliases", []) + [self.cat[it]["name"]]
            alt = "|".join(re.escape(n) for n in sorted(set(names), key=len, reverse=True))
            if re.search(r"\b(?:%s)\b[^.!?]{0,20}\b(?:in my|into my|are mine|is mine)\b|\b(?:i(?:'ve)? got|i have|i'll keep|in my (?:bag|purse|pocket|hand)) (?:your |the |my )?[^.!?]{0,12}\b(?:%s)\b" % (alt, alt), reply, re.I):
                return ("you just handed over the %s: it is theirs now, not yours; say who has what the right way round"
                        % ("coins" if it == "coin" else self.cat[it]["name"]))
        for k, vil in self.v.villagers.items():
            if vil is self:
                continue
            short = vil.name.split()[-1]
            # what the other villager said or did, reported: only with a fresh record of it (today or yesterday);
            # "Garrick sends his regards for those nails" when they haven't met since is made up
            report = (r"\b(?:%s|she|he)\b[^.!?]{0,15}\b(?:already knows|knows|told|tells|mentioned|said|says|sends?|sent|"
                      r"promised|agreed|answered|asked|wants|wanted|thinks|thought|heard|passed|gave|bought|sold|came by|"
                      r"stopped by|was (?:here|by)|visited|spoke|talked)\b|\b(?:%s's|his|her) (?:regards|greetings|thanks|word|news)\b"
                      % (re.escape(short), re.escape(short)))
            fresh = [h for h in self.mem.s.get("heard", []) if h["from"] == vil.name and self.v.day - h["day"] <= 1]
            for sent in re.split(r"(?<=[.!?])\s+", reply):
                if re.search(r"\b%s\b" % re.escape(short), sent, re.I) and re.search(report, sent, re.I) \
                        and not fresh and (self.mem.person()["name"] or {}).get("source") != vil.name \
                        and not re.search(r"\b(?:i|we) (?:told|asked|passed|gave)\b|\bif\b|\bwill\b|\bwould\b|\?", sent, re.I):
                    return "%s has told you nothing new about them: don't say what %s said, sent or did" % (short, short)
        low = reply.lower()
        w_ = self.wares_said(low)
        if w_:
            return w_
        for i in self.sells:
            if i not in self.cat or self.st["stock"].get(i, 0) <= 0:
                continue
            alts = "|".join(re.escape(a) for a in sorted(set(self.cat[i].get("aliases", []) + [self.cat[i]["name"]]), key=len, reverse=True))
            if re.search(r"\b(?:no|none of the|out of)\b[^.!?]{0,15}\b(?:%s)\b|\b(?:%s)\b[^.!?]{0,25}\b(?:none left|all gone|sold out)\b|"
                         r"\bi (?:have|got) (?:none|nothing) to sell\b|\bmy stock is low\b|\bnothing (?:left )?to sell\b" % (alts, alts), low):
                return "you have %d %s to sell: don't say you have none" % (self.st["stock"][i], self.cat[i]["name"])
        if not self.moved:
            every = "|".join(re.escape(a) for i, it in self.cat.items() if i != "coin" for a in set(it.get("aliases", []) + [it["name"]]))
            if re.search(r"\byou(?:'ve| have| got)(?: got)? (?:the|your|my|that)(?: [a-z]+)? (?:%s)\b(?! (?:for|at)\b)" % every, low) \
                    and not re.search(r"\b(?:if|when|once|do|will)\b[^.!?]{0,12}\byou(?:'ve| have| got)", low):
                return "nothing changed hands just now: don't say they have it"
        m = OFFSTAGE.search(reply)
        if m and not re.match(r"\s*(?:you|me)\b", reply[m.end():]):  # "as I told you" is about this talk
            # the ones told a message: a plan kept has no one it went to ("to_whom" empty), and says nothing done offstage
            done = [pr["to_whom"].split()[-1].lower() for pr in self.mem.s["promises"]
                    if pr["kind"] == "pass_message" and pr["to_whom"].strip() and pr["state"] in ("kept", "moot")]
            after = reply[m.end():m.end() + 40].lower()
            if not any(d in after for d in done) and not (done and re.match(r"\s*(?:him|her|them)\b", after)):
                return "you have not done that: don't say you did or arranged anything you didn't do"
        j, o = self.st["job"], self.st["offer"]
        if re.search(r"\bdebts?\b", reply, re.I):
            return "there are no debts between you (a job is a job, paid when it's done): don't speak of a debt"
        if not (j and j["status"] == "accepted") and (re.search(r"\byou (?:still )?owe me\b", reply, re.I) or
                                                     not (o and o["type"] == "job") and JOB_CLAIM.search(reply)):
            return "there is no job or debt between you: don't speak as if they owe you work, goods or money"
        return None

    def wares_said(self, low):
        """What the villager says it sells or doesn't, clause by clause, against what it does sell ('I can only sell
        bread, healing herbs, or ale' from the elder, who keeps no ale; 'I don't sell bread right now either' with four
        loaves on the shelf; blind batch G). The wares are the game's: said either way, they must be the true ones."""
        mine = [i for i in self.sells if i in self.cat]
        listed = ", ".join(self.cat[i]["name"] for i in mine) or "nothing"
        for clause in re.split(r"[.!?;]|\bbut\b|\bthough\b", low):
            m = re.search(r"\bi (?:can |could |do |also |only |just |mostly |usually )*(sell|have for sale|keep for sale)\b(.*)", clause)
            n = re.search(r"\bi (?:don'?t|do not|never|can'?t|cannot) (?:\w+ )?sell\b(.*)|\bi'?m not selling\b(.*)", clause)
            if m and not n and not re.search(r"\b(?:if|would|whether|could you|do you)\b[^.]{0,10}$", clause[:m.start()]):
                sold_ = re.split(r"\b(?:buy|buying|pay|take|need|want|for|at|if)\b|—|\s-\s|,\s*(?:and|but|so)?\s*(?:i|the|you|my|it|that|we|there)\b|"
                                 r"\band (?:i|the|you|my|it|that|we|there)\b", m.group(2))[0]  # not "... and buy iron ore"
                for i in self.v.world.items_named(sold_):
                    if i != "coin" and i not in self.sells:
                        return "you don't sell %s; what you sell is %s: say only those" % (self.cat[i]["name"] if i in self.cat else i, listed)
            # a denial with its exception ("not selling anything besides bread and herbs") or of a price ("I can't sell
            # you bread for 1 coin", "not selling it at five coins") says nothing false of the wares (log scan, 12-04)
            if n and re.search(r"\b(?:besides|except|other than|else than|apart from|but)\b|\b(?:for|at|by)\s+(?:the\s+)?(?:\d+|a|one|two|three|"
                               r"four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty)\b[^.!?]{0,20}\bcoins?\b|\bprice\b", n.group(0) + clause[n.end():]):
                n = None
            if n:
                # the goods denied are the ones the verb takes, up to where a new clause starts ("i don't sell bread, nor
                # do i buy it—i only trade in charcoal"; "i'm not selling ore, and the deal on the table is nails")
                rest = re.split(r"—|\s-\s|\bnor\b|\bonly\b|\bjust\b|\bif\b|,\s*(?:and|but|so|or)?\s*(?:i|the|you|my|it|that|we|there)\b|"
                                r"\band (?:i|the|you|my|it|that|we|there)\b", n.group(1) or n.group(2) or "")[0]
                stocked = [i for i in mine if self.st["stock"].get(i, 0) > 0]
                if stocked and re.match(r"\s*(?:a thing|anything)(?:\s+(?:myself|at all|now|today|right now|here))?\s*(?:[,.]|$)", rest):
                    return "you do sell %s: don't say you sell nothing" % ", ".join(self.cat[i]["name"] for i in stocked)
                for i in self.v.world.items_named(rest):
                    if i in self.sells and self.st["stock"].get(i, 0) > 0:
                        return "you do sell %s, and you have %d: don't say you don't" % (self.cat[i]["name"], self.st["stock"][i])
        return None

    # sentences that tell a life: the traveller's (who they are, what they did), a past the two share, or the speaker's
    # own (kin, who taught them, where they grew up). These are facts the game holds (life.json history and knows,
    # what the traveller told, the talk), and the writer slipped from them while holding them in its prompt: Garrick
    # "taught himself" the trade his father taught him, the elder told Kyle "we've known each other since you were a
    # boy at the forge" (her knowledge of Garrick, turned to the traveller), a newcomer was "the smith's apprentice"
    # (blind batch G). The general reread (every reply against everything, 11-28) was too noisy and slow; this asks
    # one narrow question of the few sentences that tell a life, against only the facts of lives.
    LIFE_TRAV = re.compile(r"\byou(?:'re| are)\s+(?:the|a|an|my|our)\s+\w+|\byou (?:were|used to|grew up|came from|worked|lived|"
                           r"was|once)\b|\bsince you\b|\bwhen you were\b|\byou'?ve (?:always|been (?:here|coming|around))\b", re.I)
    LIFE_SHARED = re.compile(r"\b(?:we'?ve|we have|i'?ve|i have) (?:known|been friends)\b|\bknown (?:you|each other)\b|"
                             r"\bwe go (?:way )?back\b|\blike old times\b|\bas you always\b", re.I)
    LIFE_OWN = re.compile(r"\bi (?:only |just |always |first |really |once |mostly )?(?:taught myself|learned|learnt|was taught|grew up|was born|was raised|built|apprenticed|"
                          r"trained|never (?:knew|met|had)|have no (?:family|kin|children|wife|husband)|lost my)\b|"
                          r"\b(?:taught|trained|raised) me\b|\bmy (?:own )?(?:father|mother|da|dad|pa|ma|mum|mom|husband|wife|"
                          r"daughter|son|brother|sister|family|kin|master|teacher|parents|folks)\b", re.I)

    def life_sentences(self, reply):
        out = []
        for s_ in re.split(r"(?<=[.!?])\s+", reply):
            if self.LIFE_TRAV.search(s_) or self.LIFE_SHARED.search(s_) or self.LIFE_OWN.search(s_):
                out.append(s_)
        return out

    def check_life(self, reply):
        """A sentence telling a life that the facts of lives contradict, or, of the traveller or a shared past, don't
        hold: a correction for a retry, else None. One reader call for the reply's life sentences (none most turns)."""
        sents = self.life_sentences(reply)
        if not sents or not getattr(self.v, "life_check", True):
            return None
        cache = getattr(self, "_life_cache", None)
        if cache is None or cache[0] != getattr(self, "cur_line", None):
            cache = self._life_cache = (getattr(self, "cur_line", None), {})
        key = " ".join(sents)
        if key in cache[1]:
            return cache[1][key]
        p = self.mem.person()
        who = (p["name"] or {}).get("value") or "the traveller"
        # the facts of lives said of the speaker by name: written to the villager as "you", and read in a question about
        # the speaker they muddled the reader ("Old Harl, my father": 'your father was Harl, not your father', probe)
        me_ = self.name.split()[-1]
        def third(t):
            for a, b in ((r"\byou were\b", me_ + " was"), (r"\byou are\b|\byou'?re\b", me_ + " is"), (r"\byou have\b|\byou'?ve\b", me_ + " has"),
                         (r"\byour own\b", me_ + "'s own"), (r"\byours\b", me_ + "'s"), (r"\byour\b", me_ + "'s"), (r"\byou\b", me_)):
                t = re.sub(a, b, t, flags=re.I)
            return t
        own = third(self.info.get("history", "")) or "(nothing written)"
        knows = "; ".join("%s: %s" % (self.v.world.name(k) if k in self.v.world.villagers else k, third(t))
                          for k, t in self.info.get("knows", {}).items())
        told = [self.mem.plain(v_["value"]) for vals in p["slots"].values() for v_ in vals] + \
               [self.mem.plain(e["text"]) for e in p["episodes"][-25:]]
        met = "you met them for the first time %s" % self.mem.when(p["met_day"], self.v.day) if p["met_day"] is not None else "you have just met them"
        talk = "\n".join("%s: %s" % (who if w_ == "player" else self.name, t) for w_, t in self.history[-12:])
        ask = ("%s is talking with %s, a traveller who came to the village recently (%s). Below are the true facts of lives, "
               "then sentences %s is about to say.\n\n%s'S OWN LIFE: %s\nWHAT %s KNOWS OF THE OTHERS: %s\nWHAT %s HAS TOLD OR "
               "DONE (the only things known about them): %s\nTHE TALK SO FAR:\n%s\n%s: %s\n\nSENTENCES (said by %s: \"I\", \"me\" and \"my\" in them are %s):\n%s\n\n"
               "Is any sentence false? A sentence is false if it (a) says something of %s's own life that the facts above "
               "contradict, (b) says something about %s (who they are, their work, their past, where they come from) that "
               "they never told or did, or (c) speaks of a past between %s and %s from before they met. Feelings, opinions, "
               "guesses asked as questions, and the speaker's own life where nothing above speaks of it are fine.\n"
               "Answer with JSON only: {\"false\": false} or {\"false\": true, \"bad\": \"<the false words>\", \"why\": "
               "\"<what is true instead>\"}" % (
                   self.name, who, met, self.name, self.name.upper(), own, self.name.upper(), knows or "(nothing)",
                   who.upper(), "; ".join(told) or "(nothing yet)", talk or "(nothing yet)", who,
                   getattr(self, "cur_line", "") or "", self.name, self.name, "\n".join("- " + s_ for s_ in sents),
                   self.name, who, self.name, who))
        res = None
        try:
            out = post("/api/chat", {"model": self.v.understand_model, "stream": False, "think": False, "keep_alive": "30m",
                                     "format": {"type": "object", "properties": {"false": {"type": "boolean"}, "bad": {"type": "string"},
                                                                                 "why": {"type": "string"}}, "required": ["false"]},
                                     "options": {"temperature": 0, "num_ctx": 6144, "num_predict": 120},
                                     "messages": [{"role": "user", "content": ask}]})
            j = json.loads(out["message"]["content"])
            bad_ = (j.get("bad") or "").strip()
            # a flag on words the facts themselves say is the reader's slip ('son to old Harl' flagged against "the son
            # of old Harl", abD replay): the speaker's own life is held to its written life, the traveller and a past
            # shared to what the traveller said and did (so "since you were a boy at the forge", true of Garrick in
            # what the elder knows, still counts against the traveller)
            stop_ = {"the", "and", "you", "your", "was", "were", "are", "his", "her", "him", "she", "they", "their", "for",
                     "with", "from", "that", "this", "have", "has", "had", "not", "but", "old", "been", "into", "who", "since"}
            cw = {w_ for w_ in words(bad_) if len(w_) > 2 and w_ not in stop_}
            own_kind = any(self.LIFE_OWN.search(s_) and not (self.LIFE_TRAV.search(s_) or self.LIFE_SHARED.search(s_)) for s_ in sents
                           if not bad_ or bad_.lower()[:30] in s_.lower() or s_.lower()[:30] in bad_.lower())
            backing = set(words(own + " " + knows)) if own_kind else \
                set(words(" ".join(told) + " " + " ".join(t for w_, t in self.history if w_ == "player") + " " + (getattr(self, "cur_line", "") or "")))
            # (a word the facts deny backs nothing: "no wife or children" does not back "my wife")
            src_ = (own + " " + knows) if own_kind else " ".join(told)
            denied = {w_ for m_ in re.finditer(r"\b(?:no|not|never|without|nobody|none)\b((?:\s+[a-z]+){1,4})", src_, re.I)
                      for w_ in words(m_.group(1))}
            backed = bool(cw) and not (cw & denied) and cw <= {re.sub(r"s$", "", w_) for w_ in backing} | backing
            # and of the speaker's own life, a flag on a person the life names, said with one word of one's own about
            # them ("my master, old Harl" of the man who taught him; golden record), is a way of saying, not a fact;
            # "Harl, my father-in-law" keeps its flag (no name in the flagged words), and so does a denied word
            names_ = {n_.lower() for n_ in re.findall(r"\b[A-Z][a-z]{2,}\b", own + " " + knows)}
            if own_kind and not backed and not (cw & denied) and (cw & names_) and len(cw - backing - names_) <= 1:
                backed = True
            if j.get("false") and not backed:
                res = "not true: \"%s\" (%s). Keep to what is true of lives, or leave it out" % (
                    bad_[:120], (j.get("why") or "").strip()[:160])
        except (OSError, ValueError, KeyError, TypeError):  # the reader down or its answer not JSON: the reply stands
            res = None
        cache[1][key] = res
        self.life_log = getattr(self, "life_log", []) + [(sents, res)]
        return res

    def check_ways(self, reply):
        """A thing said to have gone the other way from the records (who gave it, who paid), clause by clause: the
        deal a clause speaks of is the one its numbers fit, or the thing's only way when it went one way."""
        recs = self.deal_records()
        if not recs:
            return None
        for clause in re.split(r"[.!?;]|,\s*(?:and|but|while|so)\b|\band then\b|\bwhile\b", reply):
            low = digits(clause.lower())
            said = {int(n) for n in re.findall(r"\d+", low)}
            for it in {r_[0] for r_ in recs}:
                alts = "|".join(re.escape(a) for a in sorted(set([self.cat[it]["name"]] + self.cat[it].get("aliases", [])), key=len, reverse=True))
                if not re.search(r"\b(?:%s)\b" % alts, low):
                    continue
                mine = [r_ for r_ in recs if r_[0] == it]
                fit = [r_ for r_ in mine if said & {r_[1], r_[2]} - {None}]
                ways = {r_[3] for r_ in (fit or mine)}
                if len(ways) != 1:
                    continue  # it went both ways and the clause doesn't say which deal: any account may be right
                way = ways.pop()
                if way == "theirs_to_me":  # they gave it to me, and I paid
                    # the coins said to go the same way as the goods: "you gave nine coins for three iron ore" (they sold it, 12-02)
                    wrong = (r"\bi (?:gave|sold|handed|brought) (?:you|ye)\b|\byou (?:bought|took)\b|\byou paid me\b|\bpa(?:id|ying|y|ys) me\b|"
                             r"\byou (?:gave|paid|handed)(?: me)? (?:the |\d+ )?coins?\b|"
                             + (r"\byou(?:'ve| have| got)(?: got)? (?:the |your |my |those |that )?(?:\w+ ){0,2}(?:%s)\b|" % alts if it in self.received else "") +
                             r"\b(?:here(?:'s| is| are)|there (?:is|are)) (?:the |your |some )?[^.?!]{0,20}\bfor you\b|\b(?:%s)\b[^.?!]{0,6}\bfor you\b|\bbought [^.?!]{0,25}from me\b|"
                             # handing it to them ("here's your 3 iron ore") when it came from them ("I'll take your ore" is right)
                             r"\bhere(?:'s| is| are) (?:your|the|these|those) (?:\d+ )?(?:\w+ ){0,2}(?:%s)\b" % (alts, alts))
                else:  # I gave it to them, and they paid
                    wrong = (r"\byou (?:gave|sold|handed|brought) me\b|\bi (?:bought|took)\b|\bi paid (?:you|ye)\b|\bbought [^.?!]{0,25}from you\b|"
                             r"\bi (?:gave|paid|handed)(?: you)? (?:the |\d+ )?coins?\b|"
                             r"\b(?:that|the|this) (?:%s) is mine\b|"
                             # coins going back to them ("take that horseshoe and the 8 coins you paid")
                             r"\btake\b[^.?!]{0,40}\bcoins\b|\bhere(?:'s| are) (?:your |the )?(?:\d+ )?coins\b|\b(?:give|hand)(?:ing)? you (?:back )?(?:the |your )?(?:\d+ )?coins\b" % alts)
                if re.search(wrong, low):
                    return ("the %s went %s: say it the right way round (who gave it, who paid)" %
                            (self.cat[it]["name"], "from them to you, and you paid them" if way == "theirs_to_me" else "from you to them, and they paid you"))
        # theirs now and never mine: "that iron ore is mine to sell" while they carry it and I have none
        for i in self.v.world.items_named(reply):
            alts = "|".join(re.escape(a) for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
            if self.v.inv.get(i, 0) > 0 and self.st["stock"].get(i, 0) <= 0 and re.search(r"\b(?:that|the|this|those) (?:%s) (?:is|are) mine\b|\bmy (?:%s)\b" % (alts, alts), reply.lower()):
                return "the %s is theirs (they carry it; you have none): don't call it yours" % self.cat[i]["name"]
        return None

    def scope_allows(self):
        """The kinds of game state this turn may speak of: those its facts or its decision cover (deny by default)."""
        keys = {k for _, b in self.facts for k in b}
        note = (getattr(self, "last_note", "") or "").lower()
        ok = set()
        if self.moved or keys & {"DEALS", "THING", "PRICE", "PAY", "GOT", "LEFT", "WARES", "WANTS", "STOCK"} or \
                re.search(r"\b(?:deal|job|trade|sell|buy|pay|paid|price|coins?|wares|gift|hand|swap|owe)\b", note):
            ok.add("deal")
        if keys & {"NEWS", "DONE", "WHO"} or any(o.name.split()[-1].lower() in note for o in self.v.villagers.values() if o is not self):
            ok.add("other")
        due_now = any(pr["kind"] == "plan" and pr["state"] == "open" and pr.get("due_day") in (self.v.day, self.v.day + 1)
                      for pr in self.mem.s["promises"])  # a plan due today or tomorrow is live, not the past
        if "PLANS" in keys or due_now or re.search(r"\b(?:plan|plans|meet|go with them|walk with them|agreed to go)\b", note):
            ok.add("plan")
        if "ABOUT" in keys or re.search(r"\b(?:remember about them|know of them|their name|what you remember)\b", note):
            ok.add("them")
        if keys & TOLD_KINDS or re.search(r"\b(?:what really happened|they speak of|remember|past dealings)\b", note):
            ok.add("past")
        return ok

    def check_scope(self, reply):
        """Deny by default: a sentence that speaks of game state (a deal or payment, what the other villager said or
        did, a plan, the player's own details, a past event) only where this turn's facts or decision cover it; the
        model's own account of state had been the largest source of false replies (rounds 11-14). Returns a note on
        the first sentence out of scope, or None."""
        ok = self.scope_allows()
        every = "|".join(re.escape(a) for i, it in self.cat.items() if i != "coin" for a in set(it.get("aliases", []) + [it["name"]]))
        others = [o.name.split()[-1] for o in self.v.villagers.values() if o is not self]
        p = self.mem.person()
        known = " ".join([v["value"] for vals in p["slots"].values() for v in vals] + [e["text"] for e in p["episodes"]] +
                         [getattr(self, "cur_line", "")]).lower()
        for sent in re.split(r"(?<=[.!?])\s+", reply):
            low = sent.lower()
            deal = re.search(r"\b(?:%s|coins?)\b" % every, low) and re.search(
                r"\b(?:sold|bought|paid|gave|given|took|taken|traded|owed?|handed|brought|is yours|are yours|yours now|mine now|settled)\b", low)
            if deal and "deal" not in ok and "past" not in ok:
                return "you can't speak here of anything being sold, bought, paid or handed over: leave it out"
            for o in others:
                if re.search(r"\b%s\b" % re.escape(o.lower()), low) and re.search(
                        r"\b(?:said|says|told|tells|mentioned|asked|passed|sent|sends|gave|wants|wanted|thinks|knows|agreed|promised|regards|word)\b", low) \
                        and "other" not in ok and not re.search(r"\b(?:i'?ll|i will|i shall|i can|i could)\s+(?:tell|ask|pass|give)\b", low):
                    return "you have no news from %s here: don't say what %s said, knows or did" % (o, o)
            if re.search(r"\b(?:we|you and i)\s+(?:agreed|planned|said we'?d|are meeting|will meet|were to meet|meet)\b|\bour plan\b|\bas (?:we )?(?:planned|agreed)\b", low) \
                    and "plan" not in ok:
                return "there is no plan between you to speak of here: leave plans out"
            m = re.search(r"\byou told me\b|\byou said you\b|\byou(?:'re| are) from\b|\byou come from\b|\byou used to\b|\byour (?:brother|sister|mother|father|family|work|trade|home|cat|dog|wife|husband|son|daughter|cousin|aunt|uncle)\b", low)
            if m and "them" not in ok and "past" not in ok:
                rest = set(words(low[m.end():])) - {"the", "a", "an", "and", "to", "of", "in", "is", "was", "you", "your", "me", "my", "i", "that", "it"}
                if not rest & set(words(known)):
                    return "you know nothing of that about them: don't say it"
            if re.search(r"\b(?:yesterday|earlier today|last time|the other day|(?:two|three|\d+) days ago|before you left)\b", low) and \
                    re.search(r"\b(?:you|we)\s+(?:\w+\s+)?(?:sold|bought|paid|gave|took|brought|asked|told|said|agreed|came|went|met|traded)\b", low) \
                    and not ok & {"past", "deal", "plan", "them", "other"}:
                return "don't tell of what happened before here: answer what they just said"
        return None

    def check_price(self, reply):
        """A price said in the reply must be the game's: each, or a total the game quoted, or the job's pay; said
        beside a thing, it must be that thing's (or the deal on the table); and you buy only what you buy."""
        o = self.st["offer"]
        for sent in re.split(r"(?<=[.!?;])\s+", reply):
            item = self.v.world.item_in(sent)[0]
            if not item:
                continue
            if re.search(r"\bi(?:'ll| will|'d| would)? (?:buy|pay you|take) \b", sent, re.I) and item not in self.buys:
                return "you don't buy %s: say so, and offer nothing for it" % self.cat[item]["name"]
            sellv = re.search(r"\b(?:cost|costs|charge|charged|take|took|sell|sold|selling|price|asking|yours for|for sale|from me)\b", sent, re.I)
            buyv = re.search(r"\b(?:pay|paid|give you|buy|bought|buying|from you)\b", sent, re.I)
            if not sellv and not buyv and o and o.get("item") == item:  # the deal on the table says which way
                sellv, buyv = (o["type"] == "buy"), (o["type"] == "sell")
            units = ([self.price(item)] if item in self.sells and (sellv or not buyv) else []) + \
                    ([self.pay_price(item)] if item in self.buys and (buyv or not sellv) else [])
            ok = {n * p for n in range(1, 7) for p in (units or [self.price(item), self.pay_price(item)])}
            if o and o["type"] in ("buy", "sell"):
                ok.add(o["cost"])
            ok |= {t["reward"].get("coin", 0) for t in self.jobs if item in t["requires"]}
            ok |= {int(n) for n in re.findall(r"\d+", self.last_note or "")}
            nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                    "ten": 10, "twelve": 12, "fifteen": 15, "twenty": 20}
            for m in re.finditer(r"\b(\d+|%s)\s+(?:gold\s+)?coins\b|\b(?:a|one|single) coin\b" % "|".join(nums), sent.lower()):
                v = 1 if not m.group(1) else int(m.group(1)) if m.group(1).isdigit() else nums[m.group(1)]
                if v not in ok:
                    nm = self.cat[item]["name"]
                    have = ("you sell it for %d each" % self.price(item)) if item in self.sells else \
                           ("you pay %d each for it" % self.pay_price(item)) if item in self.buys else "you don't trade in it"
                    return "%d coins is not your price for %s (%s): say only the real price" % (v, nm, have)
        ok = {self.price(i) for i in self.sells if i in self.cat} | {self.pay_price(i) for i in self.buys if i in self.cat}
        o, j = self.st["offer"], self.st["job"]
        if o and o["type"] in ("buy", "sell"):
            ok.add(o["cost"])
        for t in self.jobs:
            ok.add(t["reward"].get("coin", 0))
        ok |= {int(n) for n in re.findall(r"\d+", self.last_note or "")}
        ok.add(self.v.inv.get("coin", 0))  # "you have 36 coins" is their purse, not a price
        nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "fifteen": 15, "sixteen": 16, "eighteen": 18, "twenty": 20, "thirty": 30}
        for m in re.finditer(r"\b(\d+|%s)(?:-[a-z]+)?\s+(?:gold\s+)?coins\b|\b(a|one) coin\b" % "|".join(nums), reply.lower()):
            n = m.group(1) or m.group(2)
            v = int(n) if n.isdigit() else nums.get(n, 1)
            if v not in ok:
                quote = "; ".join("%s %d" % (self.cat[i]["name"], self.price(i)) for i in self.sells if i in self.cat)
                return ("%d coins is not a price of yours: say only the real prices (you sell: %s each)%s"
                        % (v, quote or "nothing", "; the deal on the table is %d coins" % o["cost"] if o and o["type"] in ("buy", "sell") else ""))
        return None

    def name_rx(self, full):
        """A villager's name as said, with any title of theirs before it ("Maren", "Elder Maren"): from the data."""
        parts = full.split()
        return (r"(?:%s\s+)?" % "|".join(map(re.escape, parts[:-1])) if len(parts) > 1 else "") + re.escape(parts[-1])

    def check_who(self, reply):
        """The person in front of you is 'you', and what is theirs (their sore knee) is not yours."""
        pn = (self.mem.person()["name"] or {}).get("value")
        if pn:
            for m in re.finditer(r"\b%s\b('s)?(\s+[a-z]+)?" % re.escape(pn), reply):
                before = reply[:m.start()].rstrip().lower()
                vocative = re.search(r"(?:^|[.!?,;:—-]|\b(?:hello|hi|hey|thanks|thank you|morning|mornin'?|evening|well|ah|"
                                     r"oh|now|look|listen|dear|yes|no|aye|so|right|sorry|welcome|goodbye|bye|night))$", before)
                # spoken to only when a comma or the end follows the name ("Clara, ..." / "..., Clara."): "Clara paid me"
                # at the start of a sentence speaks of them
                addressed = vocative and re.match(r"\s*(?:[,.!?;:—-]|$)", reply[m.start() + len(pn):])
                if m.group(1) or (m.group(2) and not addressed):
                    return ("you are talking to %s right now: say \"you\" to them, never \"%s ...\" as if they were "
                            "somewhere else" % (pn, pn))
        # one's own name is not said to the other ("Garrick, that's a hard job" said by Garrick to Toby)
        own = self.name_rx(self.name)
        if re.search(r"(?:^|[.!?]\s+)%s,\s|,\s*%s\s*[.!?]" % (own, own), reply, re.I):
            return "%s is your own name: say theirs (%s) or none" % (self.name.split()[-1], pn or "you don't know it yet")
        # word is passed to someone else, never to yourself ("I'll pass word to Garrick", said by Garrick)
        if re.search(r"\b(?:tell|telling|pass(?:ing)? (?:it |that |this |the word |word |your (?:message|word|news) )?(?:on |along )?to|"
                     r"let|give (?:it|this|that|the message) to|send (?:word|it) to)\s+%s\b" % own, reply, re.I):
            others_ = [o.name for o in self.v.villagers.values() if o is not self]
            return "you are %s: the word goes to %s, not to yourself" % (self.name, " or ".join(others_) or "someone else")
        # the other villager isn't here: never spoken to by name ("Sleep well now, Maren." said to Sam)
        for k, vil in self.v.villagers.items():
            if vil is self:
                continue
            short = self.name_rx(vil.name)
            if re.search(r",\s*%s\s*[.!?]|(?:^|[.!?]\s+)%s,\s" % (short, short), reply, re.I):
                return "you are talking to %s, not %s: don't call them by %s's name" % (pn or "the traveller", vil.name, vil.name.split()[-1])
        # what is theirs stays theirs ("my left knee" in their line, "my damp knee" in yours): the words after "my",
        # whatever the adjectives, in this line and earlier ones
        mine = lambda t: {w for m in re.finditer(r"\bmy\s+((?:[a-z']+\s+){0,2}[a-z']+)", t.lower()) for w in m.group(1).split()} - MY_COMMON
        theirs = set()
        for who, t in self.history + [("player", getattr(self, "cur_line", ""))]:
            if who == "player":
                theirs |= mine(t)
        for e in self.mem.person()["episodes"]:
            theirs |= set(re.findall(r"\b(?:their|the traveller's)\s+" + THEIR_THINGS, e["text"].lower()))
        # and what they told you of themselves ("hung Garrick's horseshoe over their cottage door": the door is theirs)
        for vals in self.mem.person()["slots"].values():
            for v_ in vals:
                for m_ in re.finditer(r"\b(?:their|the traveller's|my)\s+((?:[a-z']+\s+){0,2}[a-z']+)", v_["value"].lower()):
                    theirs |= set(m_.group(1).split()) - MY_COMMON
        theirs -= NOT_THINGS | set(words(self.persona))
        for m in re.finditer(r"\bmy\s+((?:[a-z']+\s+){0,2}[a-z']+)", reply.lower()):
            x = next((w for w in m.group(1).split() if w in theirs), None)
            if x:
                return "the %s is theirs (they told you about their %s), not yours: don't speak of it as your own" % (x, x)
        # nor the other villager's ("Maren's door", "her cottage door" of Tessa's door), unless that one has such a
        # thing of their own (a village place, their own trade)
        theirs_too = set()
        for o in self.v.villagers.values():
            if o is not self:
                theirs_too |= set(words(o.persona))
        for pl in self.v.life.get("places", {}).values():
            for n in pl.get("names", []):
                theirs_too |= set(words(n))
        others = "|".join(re.escape(n.lower()) for o in self.v.villagers.values() if o is not self for n in {o.name, o.name.split()[-1]})
        for m in re.finditer(r"\b(?:his|her|(?:%s)'s)\s+((?:[a-z']+\s+){0,2}[a-z']+)" % others, reply.lower()):
            x = next((w for w in m.group(1).split() if w in theirs and w not in theirs_too), None)
            if x:
                return ("the %s is theirs (the one you're talking to told you about their %s), not anyone else's: say "
                        "\"your %s\"" % (x, x, x))
        # where they're from is theirs: not yours, nor another's ("Garrick is from Thornfield" of Tessa's Thornfield)
        home = {w for v in self.mem.person()["slots"].get("from", []) for w in words(v["value"])
                if len(w) > 3 and w not in {"from", "here", "there", "near", "with", "village", "town", "home", "somewhere",
                                            "unknown", "moved", "came", "back", "they", "their", "away", "road", "parts"}}
        if home:
            others = "|".join(re.escape(n) for o in self.v.villagers.values() if o is not self
                              for n in {o.name, o.name.split()[-1]})
            low = reply.lower()
            for m in re.finditer(r"\b(i(?:'m| am| was)|i (?:come|came|grew up)|my (?:home|people|kin|family)(?: is| are| was| were)?|"
                                 r"(?:he|she)(?:'s| is| was)|(?:he|she) (?:comes|came|grew up)|(?:%s)(?:'s| is| was| comes| came)?)"
                                 r"\s+(?:(?!you\b|your\b|ye\b|u\b)\w+\s+){0,3}?from\s+((?:\w+\s+){0,3}\w+)" % others.lower(), low):
                if set(words(m.group(2))) & home:
                    return ("%s is where THEY (the one you're talking to) are from, not you or anyone else: say it of them "
                            "(\"you're from ...\") or not at all" % m.group(2).split()[-1].capitalize())
        return None

    def check_voice(self, reply, system=""):
        if not reply.strip():
            return "answer them in words"
        own = self.name_rx(self.name)
        if re.search(r"(?:^|[.!?]\s+)%s\s+[a-z]+s\b(?!\s+(?:is|was))|\b(?:he|she) (?:wipes|grunts|nods|sighs|turns|looks|smiles|shrugs)\b|^\s*[\"“]|[\"”]\s*(?:he|she) (?:says|said)" % own, reply, re.I) \
                and not re.search(r"(?:^|[.!?]\s+)%s\s+(?:is|was|has|says)\s+(?:my|the) name\b" % own, reply, re.I):
            # "Garrick grunts, wiping soot from his forehead... 'Toby.'": the villager tells of himself; he only speaks
            return "speak only as yourself, in your own words: no telling of what you do, no quotes"
        big = [n for n in re.findall(r"\d[\d,]*", reply) if int(n.replace(",", "") or 0) >= 100 and n not in system]
        if big or re.search(r"\b(?:hundred|thousand)\b", reply, re.I) and not re.search(r"\b(?:hundred|thousand)\b", system, re.I):
            return "you can't work out sums like that in your head: say so plainly, don't give a number"
        for w in words(reply):
            if w in MODERN and not re.search(r"[\"'“‘]%s[\"'”’]" % re.escape(w), reply, re.I):
                return "\"%s\" is not a word from your world: say it the way an old villager would" % w
        m = MODERN_PHRASES.search(reply)
        if m:
            return "\"%s\" is not how anyone in your world talks: say it the old way" % m.group(0)
        return None

    def check(self, reply):
        truth = self.check_truth(reply)
        if truth:
            return truth
        gap = self.uncovered(reply) if getattr(self, "_cover_free", True) else None
        if gap:  # the reply leaves a part of their line unanswered (a reply plan's part with no answer of the game's)
            return 'you left this part of what they said unanswered: "%s"; answer it too, as yourself, briefly' % gap
        for c in (self.check_state(reply), self.check_price(reply), self.check_who(reply), self.check_voice(reply, getattr(self, "system", ""))):
            if c:
                return c
        life = self.check_life(reply)  # last of the truth checks: the only one that asks a model
        if life:
            return life
        # a blank of the model's own making ("nice to meet you, [their name]", the owner's UE5 playtest 12-04, to "my
        # name" said with no name): the writer learnt blanks the game fills, and the game's are upper case ([PRICE])
        if self.own_blank(reply):
            return "a blank in brackets: say it in your own words, and ask for what you don't know"
        echo = self.echoes_line(reply)
        if echo:
            return 'those are their words about what THEY will do ("%s"): it is their plan, not yours; answer it as yourself' % echo
        own = self.name_rx(self.name)
        if self.st.get("told_name") and re.search(r"\b(?:name'?s|i'?m|i am|call me)\s+%s\b" % own, reply, re.I):
            return "they already know your name: don't introduce yourself again"
        p = self.mem.person()
        if p["name"] and p["met_day"] is not None and re.search(r"\b(?:stranger|traveller|traveler|newcomer)\b", reply, re.I):
            return "you know them: they are %s, not a stranger" % p["name"]["value"]
        said = [t for who, t in self.history if who == "npc"] + self.st["recent"]
        ws = words(reply)
        grams = {tuple(ws[i:i + 5]) for i in range(len(ws) - 4)}
        for old in said:
            o = words(old)
            if grams & {tuple(o[i:i + 5]) for i in range(len(o) - 4)}:
                return "you said that already: say something new, in different words"
        if simile(reply):
            return "say it plainly, without comparisons"
        opener = lambda t: tuple(words(re.split(r"[.!?,;:—-]", t, maxsplit=1)[0])[:3])
        recent = ([t for who, t in self.history if who == "npc"] or self.st["recent"])[-3:]
        pn = (self.mem.person()["name"] or {}).get("value", "").lower()
        mo = opener(reply)
        if mo and pn not in mo and any(opener(t) == mo for t in recent):
            return "you started a recent reply the same way: begin differently"
        return None

    FIRST_P = re.compile(r"^(?:i|i'?ll|i'?m|i'?d|i'?ve|me|my|mine|myself|we|we'?ll|we'?re|we'?d|we'?ve|us|our)$")
    SUBJ_P = re.compile(r"^(?:i|i'?ll|i'?m|i'?d|i'?ve|we|we'?ll|we'?re|we'?d|we'?ve|you|you'?ll|you'?re|you'?d|you'?ve|u|he|she|"
                        r"they|he'?s|she'?s|they'?re|they'?ll|it|it'?s)$")

    def echoes_line(self, reply):
        """Five words of their line said back of the villager itself: the player's "I'll leave you to it and see you
        tomorrow" answered "I'll leave you to it and see you tomorrow", their plan to look at the bridge answered "I'll
        take a look at the south bridge" (batch E 9 and 18). Both sides said of "I" (the nearest pronoun before the
        words): passing it on with the person turned ("tell him you're heading out on the road") is not an echo, nor
        are words in quotes. Tagged replies: flags 0 of 589 good, both echoes, 1 other faulty."""
        line = getattr(self, "cur_line", "") or ""
        if not line:
            return None
        def first(ws, i):
            for j in range(i, -1, -1):
                if self.SUBJ_P.match(ws[j]):
                    return bool(self.FIRST_P.match(ws[j]))
            return False
        split = lambda t: [x for x in re.split(r"(?<=[.!?;—])\s+", t) if x.strip()]
        lgs = []
        for ls in split(line):
            lw = words(ls)
            lgs.append((lw, {tuple(lw[i:i + 5]): i for i in range(len(lw) - 4)}))
        for rs in split(re.sub(r'"[^"]*"', "", reply)):
            rw = words(rs)
            for i in range(len(rw) - 4):
                g = tuple(rw[i:i + 5])
                for lw, lg in lgs:
                    if g in lg and first(rw, i) and first(lw, lg[g]):
                        return " ".join(g)
        return None

    def to_player(self, text):
        """A record as this villager says it to the player: the player is 'you', the villager 'me'
        ("Pip owes Garrick a loaf", said by Garrick to Pip: "you owe me a loaf")."""
        from memory import agree
        t = self.mem.plain(text)
        pn = (self.mem.person()["name"] or {}).get("value")
        if pn:
            # their own "his/her" where they are the one the clause is about ("Toby needs timber for his shed", told to
            # Toby: "your shed", not "his shed" as if someone else's); a possessive, not "her" as the one spoken to
            t = re.sub(r"((?:^|[;,.]\s*)%s\b[^;,.]*?)\b(?:his|her)\b(?=\s+(?!(?:the|a|an|to|and|about|that|this|some|for|with|in|on|at|"
                       r"if|so|now|then|again|back|yet)\b)[a-z])" % re.escape(pn), r"\1your", t)
            t = re.sub(r"\b%s's\b" % re.escape(pn), "your", t)
            t = re.sub(r"\b%s\b" % re.escape(pn), "you", t)
        t = re.sub(r"\bthey\b", "you", re.sub(r"\btheir\b", "your", t))
        for n in sorted({self.name, self.name.split()[-1]}, key=len, reverse=True):
            t = re.sub(r"\b%s's\b" % re.escape(n), "my", t)
            # the one doing it is "I", the one it's done to "me" ("Maren saw you" -> "I saw you", "told Maren" -> "told me")
            t = re.sub(r"(^|[;,.]\s*|\band\s+)%s\b" % re.escape(n), lambda m: m.group(1) + "I", t)
            # and wherever else the name does something ("...save one if Garrick tells a good story": "if me tells",
            # blind batch F; "Clara thinks Garrick works too hard": "me works"): I, and the verb agreeing with it
            def _i(m):
                v_ = m.group(1)
                irr = {"is": "am", "has": "have", "does": "do", "goes": "go", "was": "was"}
                if v_.lower() in irr:
                    return "I " + irr[v_.lower()]
                if v_.lower() in ("will", "would", "can", "could", "should", "may", "might", "must", "shall", "had", "did"):
                    return "I " + v_
                return "I " + (v_[:-2] if re.search(r"(?:ch|sh|ss|x|o)es$", v_) else v_[:-1])
            # (not after a preposition: "the beard of Garrick looks like a hedgehog" is the beard's verb; that "me" below)
            t = re.sub(r"(?<!\bof )(?<!\bto )(?<!\bfor )(?<!\bwith )(?<!\bfrom )(?<!\bby )(?<!\bat )(?<!\babout )(?<!\blike )"
                       r"\b%s\s+(is|was|has|does|goes|will|would|can|could|should|may|might|must|shall|had|did|[a-z]{2,}[^s\W]s)\b"
                       % re.escape(n), _i, t)
            t = re.sub(r"\b%s\b" % re.escape(n), "me", t)
        pr = getattr(self.mem, "listener_pron", None)
        if pr in ("he", "she"):  # "one of his horseshoes ... meet him", said by him: "one of my horseshoes ... meet me"
            not_noun = r"(?=\s*(?:[;,.!?]|$|(?:the|a|an|to|and|about|that|this|some|for|with|in|on|at|if|so|now|then|again|back|yet|know)\b))"
            if pr == "he":
                t = re.sub(r"\bhis\b", "my", t)
                t = re.sub(r"\bhim\b", "me", t)
            else:  # "her" is "my" before a thing of hers, "me" where she is the one told or given to
                t = re.sub(r"\bher\b" + not_noun, "me", t)
                t = re.sub(r"\bher\b", "my", t)
        return agree(t, "you")

    def say_fact(self, text, **blanks):
        """A fact the game holds for this reply (with --facts): its plain sentence (the fallback) and its values as
        named blanks ([PRICE], [THING], ...). The model writes the reply its own way with the blanks; code fills them."""
        one = lambda t: re.sub(r"\b(1|one) coins\b", r"\1 coin", t)
        text = one(text)
        self.facts.append((text[0].upper() + text[1:], {k: one(v) for k, v in blanks.items() if v}))
        self.fact = self.facts[0][0]

    def pick(self, n):
        return int((noise(self.vid, self.v.day, len(self.history)) + 0.5) * n) % n

    def obj_pron(self, name):
        p = (self.v.world.pron(name) or "")
        return {"she": "her", "he": "him"}.get(p, "them")

    def safe_line(self, msgs, said):
        """When every try said something untrue: one short line of their own that states no fact at all."""
        ask = said + "\n(Say one short, plain sentence in your own manner that answers without any number, price, thing, or what anyone else said or did; if you don't know, say so.)"
        for _ in range(2):
            t = re.split(r"(?<=[.!?])\s+", self.generate(msgs[:-1] + [{"role": "user", "content": ask}]).strip())[0]
            if t and not re.search(r"\d|\bcoins?\b", t) and not self.v.world.item_in(t)[0] and not self.check(t):
                return t
        if self.facts:  # a true thing to say beats a dodge ("Hm. Let me think on that." to "what did you want me to bring?")
            return " ".join(self.vary(t) for t, b in self.facts if not set(b) & RAW_UNSAYABLE) or "Hm. Let me think on that."
        return "Hm. Let me think on that."

    ASK = re.compile(r"\?|\b(?:can|could|would|will|do|did|does|have|has|got|are|is) (?:you|u|ya)\b|\b(?:tell me|let me|i'?d (?:like|love)|"
                     r"i want|i wanna|please|pls|how (?:much|many|about|long)|what about|wanna)\b", re.I)

    def reply_plan(self, line, note):
        """The parts of what they said, each with the game's answer to it where there is one: matched by the words they
        share; a part with none is theirs to answer as themselves. None when the line asks one thing or none."""
        asks = self.line_parts(line)
        if len(asks) < 2:
            return None
        notes = [n_ for n_ in re.split(r";\s*and also:\s*", note or "") if n_.strip()]
        stop = {"they", "them", "their", "what", "with", "that", "this", "have", "your", "about", "from", "would", "could",
                "there", "here", "just", "also", "like", "want", "know", "said", "tell", "ask", "asks", "you", "say"}
        content = lambda t: {re.sub(r"(?:es|s)$", "", w) for w in words(t) if len(w) > 3} - stop
        plan = [[a, None] for a in asks]
        leftover = []
        for n_ in notes:
            scores = [len(content(n_) & content(a)) for a in asks]
            best = max(range(len(asks)), key=lambda i: scores[i])
            if scores[best] > 0 and plan[best][1] is None:
                plan[best][1] = n_
            else:
                leftover.append(n_)
        if leftover and any(p[1] is None for p in plan):  # the main decision with no shared word: the first open part
            i = next(i for i, p in enumerate(plan) if p[1] is None)
            plan[i][1] = leftover.pop(0)
        self.plan_parts = plan
        lines = ["they said %d things; answer each in turn, a short sentence for each:" % len(plan)]
        for i, (a, n_) in enumerate(plan, 1):
            lines.append('%d. "%s": %s' % (i, a, n_ or "answer it as yourself; if it needs something you don't know, say so plainly"))
        if leftover:
            lines.append("also: " + "; ".join(leftover))
        return "\n".join(lines)

    @staticmethod
    def own_blank(text):
        """A blank of the model's own making ('[their name]', '[name]'): the game's blanks are upper case ([PRICE])."""
        return bool(re.search(r"\[(?![A-Z_ ]+\])[^\]]{1,40}\]", text or ""))

    Q_STOP = {"you", "are", "or", "just", "the", "a", "to", "do", "is", "any", "your", "what", "how", "have", "been",
              "anything", "here", "there", "today", "now", "this", "that", "it", "of", "in", "for", "be", "will", "would"}

    def asked_before(self, q):
        """A question this villager already asked them, in other words or not ('are you here to work, or just passing
        through?' four times in one playtest, 12-04): its words that carry the meaning mostly the same as an earlier one's."""
        key = lambda x: set(words(x)) - self.Q_STOP
        k = key(q)
        if not k:
            return False
        for t_ in [t for w_, t in self.history if w_ == "npc"] + self.st.get("recent", []):
            for s_ in re.split(r"(?<=[.!?])\s+", t_):
                b_ = key(s_) if s_.rstrip().endswith("?") else None
                if b_ and len(k & b_) >= max(1, 0.6 * min(len(k), len(b_))):
                    return True
        return False

    def own_question_cut(self, reply, note, button=None):
        """The writer's own question at the end of a reply, when the game asked for none: the game decides what a
        villager wants to know (talk_on, from their data and state, each thing once), the writer only phrases it. Left
        to itself the writer ended 22 of 26 talk replies with one, mostly the same few ('just passing through?',
        'staying long?'; owner's UE5 playtest 12-04). Kept when the note asks for a question (an offer's 'ask if they'll
        do it', a greeting's 'maybe ask them something', 'ask what they mean') or when the question is all there is.
        VILLAGE_OWN_Q=0 off."""
        if os.environ.get("VILLAGE_OWN_Q", "1") != "1" or button:
            return reply
        if self.st.get("offer") and self.st.get("offer") is not getattr(self, "offer_before", None):
            return reply  # an offer made this turn asks its yes or no
        ss = re.split(r"(?<=[.!?])\s+", (reply or "").strip())
        asked_for = re.search(r"\bask\b|\bquestion|\?", note or "", re.I)
        again = self.asked_before
        cut = 0
        while len(ss) - cut > 1 and ss[len(ss) - cut - 1].rstrip().endswith("?") \
                and (not asked_for or again(ss[len(ss) - cut - 1])):
            cut += 1
        return " ".join(ss[:len(ss) - cut]) if cut else reply

    def talk_on(self, reply, line, note, u, msgs):
        """A reply that closes the talk ("No work now.", "Fine.", "Near the village gate.") gets one more sentence of
        the villager's own that carries it on, on a thread the game picks from the villager's own state: what they
        want to know of the player (voices.json curious_about), how the player's errand for them is going, their day,
        what's on their mind. A dead end was the blind rounds' commonest slip (26% of 854 logged replies were six words
        or fewer with no question); a small model told twenty rules writes the note's bare minimum, but asked for one
        sentence on one named thing it writes it well (the same reason uncovered() asks one part at a time). Holds for
        any villager in any game: the threads are the character's data and state, not phrasings. On by default since 12-01 (paired replays: no harm, wrong 18 -> 10 of 332, within noise); VILLAGE_FOLLOW=0 off."""
        if os.environ.get("VILLAGE_FOLLOW", "1") != "1" or "?" in reply or len(words(reply)) > 12:
            return reply
        if self.st.get("followed_at") == len(self.history) - 2:  # not every turn: the last reply carried it on already
            return reply
        if u.get("kind") == "farewell" or re.match(r"they are saying goodbye", note or ""):
            return reply
        st = self.st
        used = st.setdefault("threads", [])
        threads = []
        p = self.mem.person()
        known = {"name": bool(p["name"]), "origin": bool(p["slots"].get("from")),
                 "purpose": bool(p["slots"].get("looking_for") or p["slots"].get("plans") or st.get("job"))}
        for key, what in self.voice.get("curious_about", {}).items():
            if not known.get(key, False) and key not in st.setdefault("asked", []):
                threads.append(("ask:" + key, "ask them, simply and in your own way, %s" % what))
        j = st.get("job")
        if j and j.get("status") == "accepted" and j.get("day", self.v.day) < self.v.day:  # taken on another day
            threads.append(("job%d" % self.v.day, "ask how they are getting on with the errand they took on for you (don't name what or how much)"))
        goals = self.info.get("goals", [])
        if goals:
            g = goals[int((noise(self.vid, "goal", self.v.day) + 0.5) * len(goals))]
            threads.append(("goal:" + g[:20], "something that's been on your mind lately (%s): ask what they think, or whether "
                                              "they could know about it" % g))
        threads.append(("them%d" % self.v.day, "ask them one simple question about themselves, their day or how they find the village"))
        fresh = [t for t in threads if t[0] not in used]
        if not fresh:
            return reply
        key, how = fresh[0]
        ask = (line + "\n(You have already said: \"%s\". Now add ONE short sentence of your own, in your own manner, that "
               "carries the talk on with a question back to them: %s. No numbers, prices, things for sale or deals, and nothing about the past.)" % (reply, how))
        self._cover_free = False
        one = re.split(r"(?<=[.!?])\s+", (self.generate(msgs[:-1] + [{"role": "user", "content": ask}]) or "").strip())[0]
        self._cover_free = True
        ow = set(words(one))
        bad = (not one or "?" not in one or self.check(one) or re.search(r"\d|\bcoins?\b|\b(?:sold|bought|paid|deal|price|owe|buy|sell|trade)\b", one, re.I)
               or self.v.world.item_in(one)[0] or len(words(one)) < 4 or one.strip().lower() in reply.lower()
               or any(len(ow & set(words(s))) >= max(3, int(0.7 * len(ow))) for s in st.get("recent", [])[-6:])
               or self.asked_before(one))
        if os.environ.get("VILLAGE_FOLLOW_DEBUG"):
            print("   [follow %s: %r%s]" % (key, one, " REJECTED" if bad else ""))
        if bad:
            return reply
        used.append(key)
        if key.startswith("ask:") and "?" in one:
            st["asked"].append(key[4:])
        self.followed = one
        st["followed_at"] = len(self.history)
        return closed(reply) + " " + one

    def uncovered(self, reply):
        """A part of their line the reply leaves out: one without the game's answer that shares no word with the reply
        (a part the game answered is held to its facts already)."""
        plan = getattr(self, "plan_parts", None)
        if not plan:
            return None
        rw = {re.sub(r"(?:es|s)$", "", w) for w in words(reply)}
        stop = {"what", "with", "that", "this", "have", "your", "about", "would", "could", "there", "just", "also", "like", "want",
                "think", "know", "seem", "seems"}
        # a name said back is not an answer about them ("what do u think of garrick?" -> "Garrick?")
        names = {w for n_ in self.v.world.people for w in words(n_)} | set(words((self.mem.person()["name"] or {}).get("value", "")))
        for a, n_ in plan:
            # every part, the ones the game answered too ("how was Maren?" had its note and went unsaid); a part whose
            # answer is a fact of the game's is held to it by the blanks
            if n_ and re.search(r"\b(?:that's|coins?|price|for \d+|\d+ coins)\b", n_) and not re.search(r"\bthey ask (?:how|what you think)\b", n_):
                continue
            who = set(words(a)) & names
            if who:  # about someone ("what do u think of garrick? seems gruff"): a sentence of the reply about them
                about = [x for x in re.split(r"(?<=[.!?])\s+", reply) if set(words(x)) & who and len(words(x)) >= 4]
                if not about:
                    return a
                continue
            aw = {re.sub(r"(?:es|s)$", "", w) for w in words(a) if len(w) > 3} - stop - names
            if aw and not aw & rw:
                return a
        return None

    def invitation(self, u, line, note):
        """A plan asked for in a line whose main ask is something else, decided as any plan is (accompany): a sentence
        inviting them to meet, come by or join at a time, or a new time offered right after a plan was turned down
        ("how about tomorrow afternoon then?")."""
        if u["request"]["type"] == "accompany" or re.search(r"\b(?:go with them|walk with them|meet you|to meet)\b", note):
            return None
        times = r"\b(?:tomorrow|tonight|later|this (?:morning|afternoon|evening)|in the (?:morning|afternoon|evening)|at (?:midday|noon|dusk|dawn))\b"
        ask = r"\b(?:wanna|want to|would you|will you|could you|can you|care to|fancy|shall we|let'?s|how about|what about|why don'?t (?:you|we))\b"
        go = r"\b(?:meet(?: up)?|come (?:by|over|round|along|with me|see)|join me|stop by|drop by|swing by|visit me|walk with me|go with me)\b"
        last = getattr(self, "last_note", "") or ""
        turned_down = re.search(r"\bthey ask you to go with them to (.+?) .*\byou (?:won't|will be working)", last)
        for sent in re.split(r"(?<=[.!?])\s+|\s+(?:also|and|oh|btw)\s+(?=(?:wanna|want|how|what|would|will|could|can|let'?s|shall))", line, flags=re.I):
            low = sent.lower()
            # a question about a plan already made is not a new one ("did you remember we planned to meet here today?"
            # had become a plan for tonight, round 16)
            if re.search(r"\b(?:remember|recall|forgot|forget|planned|agreed|we said|supposed to|did we|didn'?t we|like we|as we)\b", low):
                continue
            if re.search(go, low) and (re.search(ask, low) or "?" in sent) and re.search(times, low):
                return self.accompany(self.place_named(sent) or "", "", sent)
            if turned_down and re.search(r"\b(?:how about|what about|or)\b", low) and re.search(times, low):
                return self.accompany(self.place_named(sent) or turned_down.group(1), "", sent)
        return None

    def other_parts(self, u, line, note, button):
        """A line can ask two things ("did Garrick get my message? also got any work?"): each part gets its own
        decision. Beside the main one: a question about the other villager, and whether you still have a thing to sell."""
        if button:
            return []
        out = []
        note = note or ""
        recall = list(u.get("recall") or [])
        low = line.lower()
        ask_line = self.asking_part(line)  # the sentences that ask: the record notes answer these, never a mention (12-02)
        ask_low = ask_line.lower()
        # the model's 'deals' mark stands only on a line that speaks of an exchange: on 'did anything happen
        # overnight?', 'I saw him yesterday', 'anything for Garrick?' it had the deals recited in full (tcb_p19: six
        # replies, read as 'ignores my question, recites the ledger'); the code's own marks below need such words too
        # (in the asking sentence when there is one: "Maren gave me 20 coins for herbs. Do you remember where I said I
        # came from?" asks no deal of yours, feel_sonnet1)
        asking_ = self.about_us(ask_line) if ask_line else ""
        if "deals" in recall and not self.asks_past_deal(line):
            recall.remove("deals")
        # sure signs beside the model's reading: a remember-question in deal words is about the deals; "traveller"
        # only when it asks about them themselves ("what we traded when I first came" is not about who they are)
        if self.asks_past_deal(line) and re.search(r"\b(?:remember|recall|forget|forgot)\b|\bwhat (?:did )?we\b|\bdidn'?t (?:we|i|you)\b",
                                                   self.asks_past_deal(line)) and "deals" not in recall:  # a gift is in the records too (s2_p17, p19: "what I gave you yesterday?" -> "I don't remember")
            recall.append("deals")
        # both marked: the deals give way to a question about them only when that question names nothing of theirs;
        # "do you remember my dog's name? also, need any charcoal?" lost the dog to the deals (bta_p15)
        if "traveller" in recall and "deals" in recall and not (ABOUT_ME.search(ask_line) or self.asks_about_them(line)
                                                                or any(re.search(rx, ask_low) for rx in SLOT_ASK.values())):
            recall.remove("traveller")
        # "do you remember what I said my dog's name was?", "remember my sister's name?": what they told you of
        # themselves, wherever it sits in the line (round 15: unrouted beside another ask, and the name made up)
        if "traveller" not in recall and re.search(r"\b(?:remember|recall|forget|forgot|know)\b[^?.!]{0,30}\b(?:what|where|who|how|which)?\s*"
                                                   r"(?:i|i'?d|i've)\s+(?:said|told|mentioned|named|called)\b|\b(?:remember|recall|forgot|forget)\b"
                                                   r"[^?.!]{0,12}\bmy\b", ask_low) \
                and not re.search(r"\b(?:sold|bought|paid|deal|trade|coins?)\b", ask_low):
            recall.append("traveller")
        looks_back = re.search(r"\b(?:remember|recall|forget|forgot|agreed|planned|we said|you said|i said|told you|as we|like we|"
                               r"supposed to|yesterday|earlier|before|already|last time|the other day|ago|first day|day one|"
                               r"owe|still|again|did (?:you|we|i|he|she)|didn'?t (?:you|we|i)|who (?:paid|gave|owes?|owed|bought|sold|brought))\b", ask_low)
        # a question about what passed between you, asked in the past ("what did I buy from you yesterday?", "did we
        # trade before?", "how much did you pay me?") is about the deals, whatever the model read (s2_p16: unread, so
        # "You did not buy anything from me yesterday" after a herb and a loaf the day before)
        if "deals" not in recall and self.asks_past_deal(line) and re.search(
                r"\b(?:what|which|how many|how much)\s+(?:did|have|had)\s+(?:i|we|you)\b[^?.!]{0,20}\b(?:buy|sell|trade|pay|give|get)\b|"
                r"\b(?:did|have|had)\s+(?:i|we|you)\s+(?:\w+\s+){0,2}(?:buy|bought|sell|sold|trade|traded|pay|paid|give|gave|bring|brought)\b|"
                r"\bwhat (?:i|we) (?:gave|brought|sold|bought|paid)\b", ask_low):
            recall.append("deals")
        # "who paid whom?", "what did we agree yesterday?", "what did we settle?": the shared past, answered from the
        # records (both had gone without a decision, and the villager denied a past it held: bake-off attribution 11-30)
        if re.search(r"\bwho (?:paid|gave|owes?|owed|bought|sold|brought)\b", ask_low) and "deals" not in recall:
            recall.append("deals")
        if re.search(r"\bwhat (?:did|have|had) (?:we|you and i|i and you) (?:agree|agreed|settle|settled|arrange|arranged|decide|decided|say|said)\b", ask_low):
            for k_ in ("deals", "plan", "job"):
                if k_ not in recall:
                    recall.append(k_)
        asks_me = self.asks_about_them(line)
        # a remember-question about themselves is a sure sign, beside other asks in the line (Sonnet round s1: "she
        # gave me 20 coins for herbs. Do you remember where I said I came from?" got "I don't know where you came from")
        if asks_me and looks_back and "traveller" not in recall:
            recall.append("traveller")
        # someone they told you about, named again ("any news of Elsie today?", the sister they are searching for):
        # what they told you of them is what you answer from (s2_p21, day 4: "I do not know anything about Elsie")
        own_names = {w.lower() for w in set(self.v.world.here) | set(self.v.world.people) | self.v.world.titles}
        pn_ = ((self.mem.person()["name"] or {}).get("value") or "").lower()
        told = {w.lower() for w in re.findall(r"\b[A-Z][a-z]{2,}\b", ask_line)} - own_names - {pn_} - set(COMMON_CAPS)
        # the people they told you of (not their home town or trade's place), asked after ("any news of Elsie?", "seen
        # her?"): "have you ever been to Thornwick?" asks your own past, and "Master says he has enough" tells; both had
        # recited their background ("You are apprentice to Master Odric the cooper", bake-off round bk_nemotron_p22)
        slots_text = " ".join(v["value"] for s_, vals in self.mem.person()["slots"].items() if s_ != "from" for v in vals).lower()
        asks_after = re.search(r"\b(?:news|word|heard?|seen|see|sign|found|find|how(?:'s| is| are)|where(?:'s| is)|any luck|"
                               r"look(?:ing)? for|search)\b", ask_low)
        named_known = bool(told & set(words(slots_text))) and bool(asks_after)
        if named_known and "traveller" not in recall:
            recall.append("traveller")
        recall = [r_ for r_ in recall if (r_ == "traveller" and (asks_me or looks_back or named_known)) or (r_ != "traveller" and looks_back)]
        q_other = " ".join(x for x in re.split(r"(?<=[.!?])\s+", line) if ("?" in x or QUESTION.search(x))
                           and self.v.world.person_in(x, exclude=self.vid))
        if q_other and not note.startswith(("they ask about ", "they ask you to tell", "you'll tell", "they told you something private")):
            # (widening this to every question naming them gave 'Maren hasn't told me anything about you' to 12 good
            # replies in the 12-02 replays; only word heard is let through, in about_other)
            n = self.about_other(q_other, asked=True)
            # once a conversation, unless asked again outright (round 12: "I passed your message to Garrick" on every line)
            if n and (n not in self.st.setdefault("recalled", []) or re.search(r"\b(?:message|pass(?:ed)?|did (?:you|he|she) (?:tell|say|mention))\b", low)):
                self.st["recalled"].append(n)
                out.append(n)
        # what the line asks you to recall or settle about the shared past: answered from the records, never from
        # the model's own idea of it; a live action in the same line (a trade, a handover, a new plan) comes first
        # only talk about the deal in hand (a haggle, a yes, a handover) is not about the past
        o = self.st["offer"]
        open_deal = bool(o and o["type"] in ("buy", "sell") and not o.get("eclipsed"))
        past_said = re.search(r"\b(?:yesterday|before|last time|already|earlier|day one|first day|the other day|ago|we traded|you (?:paid|bought|sold|took|gave))\b", line.lower())
        in_hand = u["request"]["type"] == "give" or self.moved or "deal on the table" in note or "deal is done" in note \
            or (open_deal and not past_said and not COMPLAINT.search(line))
        # each recall answer once a conversation, unless asked again outright (round 12, control: the same past-deal
        # sentence on two lines running)
        again = re.search(r"\b(?:remember|recall|who paid|again|what did we|did we|do you know)\b", low)

        def once(kind, make):
            # the same answer once a conversation, not the same kind: a second question about the past that the
            # records answer differently ("what did I do for you yesterday?" the job, then "and what did I buy from
            # you yesterday?" a herb and a loaf) is a new question (s2_p16: the kind's one answer was spent, and the
            # second got nothing, so "You did not buy anything from me yesterday")
            facts_before = len(self.facts)
            n = make()
            key = "recall:%s:%s" % (kind, n)
            if n and key in self.st.setdefault("recalled", []) and not again:
                del self.facts[facts_before:]
                return
            if n:
                self.st["recalled"].append(key)
                out.append(n)
            else:
                del self.facts[facts_before:]
        # what you said yourself, asked back ("how many candles did you say you'd want this winter?"): your own answer
        # as it was (the "answered" episodes, kept in say), not a denial
        if re.search(r"\b(?:did|have) (?:you|u) (?:say|said|tell me|told me|mention)\b|\byou (?:said|told me|mentioned)\b|\bwhat (?:did|was) (?:you|u) (?:say|said|answer)\b", ask_low):
            topic_ = {re.sub(r"(?:es|s)$", "", w) for w in words(ask_line) if len(w) > 3} - {
                "what", "said", "tell", "told", "would", "could", "about", "that", "this", "your", "you'd", "mention", "mentioned", "want", "need", "many", "much"}
            ans = [e for e in self.mem.person()["episodes"] if e["type"] == "answered"
                   and topic_ & {re.sub(r"(?:es|s)$", "", w) for w in words(e["text"])}]
            if ans:
                e_ = ans[-1]
                out.append("they ask what you said before: %s (%s). Tell them what you said, as you said it; don't deny "
                           "it, and add nothing new" % (e_["text"], self.mem.when(e_["day"], self.v.day)))
        if "deals" in recall and not in_hand and "deals between you" not in note and "past dealings" not in note:
            once("deals", lambda: self.past_dealings(ask_line or line))
        if "traveller" in recall and not self.asks_about_them(line) and not named_known:
            # the model's mark on a line that tells their story ("I left Saltmere after the cannery shut... What's your
            # family like, Garrick?") had their own life recited back to them (tcc_p17: five replies)
            recall.remove("traveller")
        if "traveller" in recall and "remember about them" not in note and "know of them" not in note and "know their name" not in note:
            once("traveller", lambda: self.about_them_note(ask_line or line))
        if "plan" in recall and u["request"]["type"] != "accompany" and not re.search(r"\b(?:let'?s|shall we|how about|make it|instead|why don'?t we|could we|can we)\b", low) \
                and ask_line and re.search(r"\b(?:plan|plans|planned|meet|meeting|agreed|agree|settle|settled|supposed to|we said|like we said|as we said|arranged|here as|turn(?:ed)? up|showed? up|going to|were to|meant to|what we were)\b", self.about_us(ask_line)):
            once("plan", self.plans_said)
        if "job" in recall and "job" not in note:
            out.append(self.job_line() or "they ask about a job between you: there is none, and nobody owes anything for one")
        # an invitation beside the main ask ("tell Maren the herb helped! wanna meet here tomorrow morning?") is the
        # game's to decide like any plan: left to the model, it said yes to plans the game never made (rounds 11-13)
        # what they think of the other villager, and their own life: questions of opinion and self the game has no record
        # for, which had gone unanswered ("ignores what do u think of maren", "how long have you been smithing")
        low_ = line.lower()
        for o_ in self.v.villagers.values():
            if o_ is self:
                continue
            nn = "|".join(re.escape(x) for x in {o_.name.lower(), o_.name.split()[-1].lower()})
            if re.search(r"\bwhat (?:do|d'?you) (?:you|u|ya) (?:think|make) of (?:%s)\b|\b(?:how|what)(?:'s| is) (?:%s) like\b|"
                         r"\bdo (?:you|u) (?:like|get along with) (?:%s)\b|\b(?:is|was) (?:%s) (?:always|nice|kind|grumpy|serious)\b"
                         % (nn, nn, nn, nn), low_):
                out.append("they ask what you think of %s: say your own honest view of %s, as yourself; nothing %s said "
                           "or did that you don't know" % (o_.name, self.obj_pron(o_.name), o_.name.split()[-1]))
                break
        if re.search(r"\b(?:how long have you|have you always|do you have (?:any )?(?:family|kids|children|a wife|a husband)|"
                     r"are you married|where (?:are|did) you (?:from|grow up|learn)|who taught you|what do you do for fun|"
                     r"do you (?:ever|like|enjoy)|tell me about (?:yourself|you)|what(?:'s| is) your (?:story|life))\b", low_) \
                and not re.search(r"\bthey ask about your (?:own )?life\b", note):
            out.append("they ask about your own life: answer it as yourself, plainly and briefly, in keeping with who you "
                       "are; what you say of yourself is yours to say")
        n = self.invitation(u, line, note)
        if n:
            out.append(n)
        for i in self.v.world.items_named(line):
            if i in self.sells and re.search(r"\b(?:still )?(?:have|got|any)\b[^.?!]{0,30}\b(?:left|to sell|for sale|still)\b|\bstill have any\b", line.lower()) \
                    and i not in (note or ""):
                n_ = self.st["stock"].get(i, 0)
                nm = self.cat[i]["name"]
                self.say_fact(("I've %s left." % self.items_text({i: n_})) if n_ else "I've no %s left." % nm,
                              STOCK=self.items_text({i: n_}) if n_ else "none left", THING=nm if not n_ else "")
                out.append("they ask if you still have %s to sell: you have %s" % (nm, n_ or "none"))
        return out

    AGREE_Q = re.compile(r"\b(?:will you (?:take|sell|do)|do you agree|you agree|agree\?|is that a deal|deal\?|"
                         r"do we have a deal|if you agree|or not\?)", re.I)

    def tidy(self, r):
        """A sentence said twice, one restating an earlier one ("So the deal is for your 1 iron ore I'd give you 3
        coins"), or a second ask for a yes after one already ("Will you sell it? ... Agree?"): once (s2 replays, stiff)."""
        ss, kept_ = re.split(r"(?<=[.!?])\s+", (r or "").strip()), []
        for x_ in ss:
            xw = set(words(x_))
            if kept_ and self.AGREE_Q.search(x_) and any(self.AGREE_Q.search(k_) for k_ in kept_) and len(xw) <= 6:
                continue
            # a bare "I don't know." / "No." after an answer (judged "stray 'I don't know' after full answer")
            if kept_ and re.fullmatch(r"\W*(?:no|nope|i (?:don'?t|do not) know|not sure|maybe)\W*", x_, re.I):
                continue
            if any(len(set(words(k_))) >= 4 and len(set(words(k_)) & xw) >= 0.8 * len(set(words(k_))) for k_ in kept_):
                continue
            # the same sentence again, however short ("Will you? Will you? Will you?": the game's question and the
            # writer's own after it, short of the 4 words above; in the replays since menuA2 and the bridge, 12-03)
            if words(x_) and any(words(k_) == words(x_) for k_ in kept_):
                continue
            kept_.append(x_)
        # every sentence starts with a capital ("hey. you just got here.", "bring the 3 iron ore": the writer copies
        # the player's lower case, and the blanks' game sentences were lowered to fit mid-sentence)
        if os.environ.get("VILLAGE_CAPS", "1") == "1":  # on since 12-01; VILLAGE_CAPS=0 off
            kept_ = [x_[:1].upper() + x_[1:] for x_ in kept_]
            # a game sentence's own mark next to the writer's ("Shall we??", "yours now..": 6 of 945 replayed replies)
            kept_ = [re.sub(r"([?!])[?!.]+$", r"\1", re.sub(r"(?<!\.)\.\.$", ".", x_)) for x_ in kept_]
        return " ".join(kept_) if kept_ else r

    def train_record(self, reply):
        if self.blank_pair and self.blank_pair[2] == reply:
            return {"msgs": self.blank_pair[0], "reply": self.blank_pair[1]}
        for m, text in reversed(getattr(self, "gens", [])):
            if text.strip() == reply.strip():
                return {"msgs": m, "reply": text}
        return None

    def with_blanks(self, msgs, said):
        """The reply in the villager's own words, with the game's facts as blanks the model places and code fills:
        the wording is free, the values can't be wrong. Missing blanks or a number of its own: one retry, then the
        model's own sentence plus the game's plain fact sentences."""
        blanks = {}
        for _, b in self.facts:
            blanks.update(b)
        # the shared past told back (past deals, what the other villager passed on, a message delivered, the plans):
        # the game's own sentence, placed whole, as a deal's terms are. Said in the model's own words, who did what
        # came out turned round about 40% of the wrong replies left (all 15 rounds, 2026-11-28), whatever the model.
        # Measured on all 15 rounds: 9.8% -> 10.3% wrong, ok 44% -> 43% (no gain): off by default (Village records=)
        records = [t for t, b in self.facts if set(b) & RECORD_KINDS] if self.v.records else []
        if records:
            for k in RECORD_KINDS | {"WHO"}:
                blanks.pop(k, None)
            blanks["RECORD"] = " ".join(records)
        meaning = {"WARES": "what you sell, with prices", "WANTS": "what you buy, with what you pay", "PRICE": "the price", "PAY": "the pay for the job", "THING": "the goods", "WHO": "the other villager's name",
                   "NEWS": "what that villager passed on", "GOT": "what they just brought", "LEFT": "what is still to come",
                   "STOCK": "how many you have left", "DONE": "that you passed their message on",
                   "DEALS": "what really passed between you, who gave what, said as it is",
                   "ABOUT": "what you know about them, from what they told you",
                   "PLANS": "the plans agreed between you",
                   "TERMS": "the deal, already said the right way round (who gives what, and the coins): put it in whole, "
                            "and don't say the deal again in your own words",
                   "RECORD": "what really happened, already said the right way round (who did what, and when): put it in "
                             "whole, and don't tell it again in your own words"}
        # told facts (what you know of them, the past deals, plans, news) are records: a blank filled with one reads
        # as a ledger ("your family: older brother, runs the boatyard"), so these are given as what is true, to say in
        # its own words; values (prices, counts, goods) stay blanks the game fills
        told = {k: v for k, v in blanks.items() if k in TOLD_KINDS}
        listing = "; ".join("[%s] (%s)" % (k, meaning.get(k, k.lower())) for k in blanks if k not in told)
        ask = (said + "\n(Answer in your own words and your own manner, one or two sentences, answering everything they "
               "asked.%s%s)" % (
                   (" The game's facts go in as blanks it fills in: %s. Put each blank where it fits your sentence; never "
                    "write a number, price or count yourself." % listing) if listing else "",
                   (" What is true, to say in your own plain words (keep every number and who did what exactly as it "
                    "is, add nothing, and don't recite it like a list): %s." % "; ".join(told.values())) if told else ""))
        need = [k for k in blanks if k in ("PRICE", "PAY", "NEWS", "GOT", "LEFT", "STOCK", "DONE", "WARES", "WANTS", "DEALS", "ABOUT", "PLANS", "TERMS", "RECORD")]  # the goods may go unsaid
        names = [o.name.split()[-1].lower() for o in self.v.villagers.values() if o is not self]

        allowed = set(re.findall(r"\d+", digits(" ".join(blanks.values()))))
        texts = " ".join(t for t, _ in self.facts).lower()
        # the way round the game has it: a reply saying the other way is false whatever its numbers
        player_sold = re.search(r"\byou sold me\b|\bhere'?s your \d+ coins\b|\bi'?d give you\b|\bfor me, and here|\bi paid you\b|\byou brought me\b", texts)
        player_bought = re.search(r"\byou bought\b|\bit'?s yours\b|\bwill you take it\b|\byou paid me\b", texts)
        way = None
        if player_sold and not player_bought:
            # and, whatever the words, coins reaching me ("I took your nine coins") is the wrong way round
            way = r"\byou bought\b|\bi sold (?:you|ye)\b|\byou paid me\b|\bi'?ll sell (?:you|ye)\b|\bbought [^.?!]{0,30}from me\b|\band paid\b(?! you)|" \
                  r"\b(?:i took|i got|i received|i had|you gave me|you handed me|you paid)\b[^.?!]{0,20}\bcoins?\b|" \
                  r"\bi (?:brought|gave|handed|sold) (?:you|ye)\b(?![^.?!]{0,20}\bcoins?\b)|\b(?:brought|gave) [^.?!]{0,30}\bto you\b|" \
                  r"\byou (?:got|took|received) (?![^.?!]{0,15}\bcoins?\b)[^.?!]{0,40}\b(?:from me|for)\b"  # the goods reaching them ('You got three iron ore (from me) for nine coins', feel_deals)
        elif player_bought and not player_sold:
            # and coins reaching them is the wrong way round
            way = r"\byou sold me\b|\bi bought\b|\bi paid (?:you|ye)\b|\bi'?d (?:give|pay) (?:you|ye)\b|\bhere(?:'s| are) your (?:\d+ )?coins\b|" \
                  r"\b(?:i gave you|i handed you|you got|you took|you received)\b[^.?!]{0,20}\bcoins?\b"

        def present(k, r):
            v = blanks[k]
            if "[%s]" % k in r or v.lower() in r.lower():
                return True
            if k in ("TERMS", "RECORD"):  # the deal in its own words is the thing this blank exists to prevent
                return False
            if k == "DEALS":  # one of the deals said whole is an answer; check_ways holds the rest to the records
                return any(all(re.search(r"\b%s\b" % n, digits(r.lower())) for n in re.findall(r"\d+", part)) and re.findall(r"\d+", part)
                           for part in v.split("; "))
            nums = re.findall(r"\d+", digits((v.split(",")[0] if k == "PRICE" else v).lower()))  # "two loaves for two coins" for "2 loaves of bread", "2 coins in all, 1 each"
            if not nums:  # a fact in words ("you're from Oakhaven; your work: ledgers"): most of its words said
                pn = ((self.mem.person()["name"] or {}).get("value") or "").lower()
                ws = [w for w in words(v) if len(w) > 3 and w not in ("your", "you're", "from", "work", "name", "family", "plans",
                                                                     "they", "their", "them", "told", "likes", pn)]
                return bool(ws) and sum(w in words(r) for w in ws) >= 0.6 * len(ws)
            return all(re.search(r"\b%s\b" % n, digits(r.lower())) for n in nums)

        def fill(r):
            if any(not present(k, r) for k in need):
                return None
            if any("[%s]" % k in r for k in told) or re.search(r"\byour (?:work|family|plans|home):|\bas i have it:|\bof you, i know:", r, re.I):
                return None  # a record pasted, not said
            said_before = {x.strip().lower() for t in self.st.get("recent", [])[-6:] for x in re.split(r"(?<=[.!?])\s+", t) if len(x) > 25}
            if any(x.strip().lower() in said_before for x in re.split(r"(?<=[.!?])\s+", r) if len(x) > 25):
                return None  # a sentence said word for word before (the blanks path had no repetition check)
            if "in all" in blanks.get("PRICE", "") and re.search(r"\[PRICE\]\s*(?:each|apiece|a piece|per\b|for each|a (?:loaf|chunk|lump|bundle|bunch|herb|one))", r, re.I):
                return None  # a total placed as the price of one
            each = re.search(r"in all, (\d+) each", blanks.get("PRICE", ""))
            if each and any(n != each.group(1) for n in re.findall(
                    r"\b(\d+) coins? (?:each|apiece|a piece|per\b|for each|a (?:loaf|chunk|lump|bundle|bunch|herb))", digits(r.lower()))):
                return None  # "two coins each" for 2 coins in all
            if "RECORD" in blanks:
                r = re.sub(r"\[RECORD\]\s*[.!?]?", lambda m: blanks["RECORD"], r)  # the record ends its own sentences
                rec = blanks["RECORD"]
                parts = re.split(r"(?<=[.!?])\s+", r.strip())
                rec_parts = {x.strip().lower() for x in re.split(r"(?<=[.!?])\s+", rec.strip())}
                rec_words = {w for w in words(rec) if len(w) > 3}
                # the record told once, by the game: the model's own sentence telling the same thing again goes (most
                # of its words are the record's); an answer to another part of the line stays (dropping every
                # sentence that named the other villager left their other questions unanswered)
                restates = lambda x: (lambda ws: bool(ws) and len(ws & rec_words) >= 0.5 * len(ws))({w for w in words(x) if len(w) > 3})
                r = " ".join(x for x in parts if any(rp[:30] in x.lower() for rp in rec_parts if rp) or not restates(x))
            if "TERMS" in blanks and os.environ.get("VILLAGE_CAPS", "1") == "1":
                # the terms are the game's whole sentence: the sentence the writer put them in becomes the terms alone,
                # keeping at most a short lead-in set off by a comma ("Aye, [TERMS]"). Whatever the writer wrapped round
                # them ("and I offer you [TERMS] would be ... Would you like them?") is where the stitched, doubled
                # deal sentences came from (replays 12-01); one rule for the sentence, not a fix per wrapping
                m_ = re.search(r"\[TERMS\]", r)
                if m_:
                    s0 = max(r.rfind(c_, 0, m_.start()) for c_ in ".!?") + 1
                    e_ = re.search(r"[.!?]", r[m_.end():])
                    e0 = m_.end() + e_.end() if e_ else len(r)
                    lead = r[s0:m_.start()].strip()
                    lead = lead if re.fullmatch(r"\w+(?:\s\w+)?\s*[,—–-]", lead) else ""
                    r = (r[:s0] + (" " if s0 else "") + (lead + " " if lead else "") + "[TERMS]" + r[e0:]).strip()
            if "TERMS" in blanks:
                # the terms are a whole sentence, so they start one: a lead-in running into them without a pause goes
                # ("The charcoal is for [TERMS]" -> "The charcoal is for I'll sell you...", all three models, Sonnet
                # round s1); one set off by a comma or dash stays ("Aye, [TERMS]")
                r = re.sub(r"(^|[.!?]\s+)[^.!?\[]*[^\s,;:—–\-\[.!?]\s+\[TERMS\]", r"\1[TERMS]", r)
            if "TERMS" in blanks:  # the terms are a sentence: ended, if the model ran on ("[TERMS] deal done")
                r = re.sub(r"\[TERMS\](?=\s+(?!(?:and|but|so|if|then|for|to|with|or|now|today|here|there|then|yet)\b)[A-Za-z]|\s*$)",
                           lambda m: blanks["TERMS"] + ("" if blanks["TERMS"][-1] in ".!?" else "."), r)
            # the blank's own gloss copied from the listing ("[THING] (the goods) for [PAY] (the pay for the job)":
            # 1-2 replies a replay, owner's replayed playtest 12-04): the game's explanation, never the villager's words
            r = re.sub(r"\s*\((?:%s)\)" % "|".join(re.escape(m_) for m_ in meaning.values()), "", r, flags=re.I)
            for k, v in blanks.items():
                r = r.replace("[%s]" % k, v)
            # a filled price and the writer's own unit after it ("1 coin each coins", fixF2 replays)
            r = re.sub(r"\b(each|apiece|a piece|for the lot|in all)\s+coins?\b", r"\1", r)
            r = re.sub(r"(^\s*|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), r)  # "[TERMS]." opening a sentence
            if "TERMS" in blanks:
                # the deal is said once, by the game: another sentence of its own on the deal is where it slipped
                # ("I've sold you the nails for 2 coins. Got your nails, and the coins.")
                t_ = blanks["TERMS"].lower()
                deal_words = r"\b(?:coins?|buy|bought|sell|sold|pay|paid|deal|take it|take them|yours|mine|%s)\b" % "|".join(
                    re.escape(a) for i in self.v.world.items_named(blanks["TERMS"]) for a in set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])))
                kept = [x for x in re.split(r"(?<=[.!?])\s+", r.strip())
                        if t_.split(".")[0][:25] in x.lower() or t_.split(". ")[-1].lower() in x.lower() or not re.search(deal_words, x, re.I)]
                r = " ".join(kept)
                # nor a tail of its own on the terms' sentence ("... and it's yours now - yes, here's your herb, and the
                # 5 coins", round 7): what follows the terms in their sentence goes when it speaks of the deal
                full = blanks["TERMS"]
                i = r.lower().find(full.lower())
                if i >= 0:
                    j = i + len(full)
                    end = re.search(r"[.!?](?:\s|$)", r[j:])
                    tail = r[j:j + end.start()] if end else r[j:]
                    if tail.strip(" ,;:-—–") and re.search(deal_words, tail, re.I):
                        r = (r[:j].rstrip(" ,;:-—–") + ("" if full[-1] in ".!?" else ".") + r[j + len(tail):].lstrip(".")).strip()
            r = re.sub(r"([?!])\.", r"\1", r)  # "Will you take it?." (a blank's own end, then the model's)
            r = re.sub(r"(coins?) coins?", r"\1", r)  # "[PAY] coins" with PAY = "20 coins"
            r = re.sub(r"(each) each", r"\1", r)
            r = re.sub(r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten|\d+)\s+(\d+\s)", r"\1", r)
            r = re.sub(r"(coins each) coins?", r"\1", r)
            # a quantity word of its own before the game's number ("some [THINGS]" -> "some 2 healing herbs", "a few 3
            # iron ore", "a certain 2 herbs", "for a 5 coins each": judged stiff in s2): the number alone
            r = re.sub(r"\b(?:some|a few|a certain|a couple of|several|a|an)\s+(?=\d)", "", r, flags=re.I)
            # a sentence said twice running (the terms' own "Will you sell it?" and the model's after it): once
            r = self.tidy(r)
            if "[" in r:
                return None
            if re.search(r"\b(?:%s)\b" % "|".join(map(re.escape, blanks)), r):  # a blank's name written as a word ("GOT one herb")
                return None
            rest = digits(r.lower())
            for v in blanks.values():
                rest = rest.replace(digits(v.lower()), " ")
            # its own words for a fact are fine when every number is the game's and the way round is the game's
            if set(re.findall(r"\d+", rest)) - allowed or (way and re.search(way, rest)) \
                    or (self.v.world.item_in(rest)[0] and not any(self.v.world.item_in(v)[0] for v in blanks.values())) \
                    or ("NEWS" not in blanks and any(n in rest for n in names) and not "WHO" in blanks):
                return None
            # every check, the price check too: the replies with the most numbers had been getting the fewest checks
            if self.check_truth(r) or self.check_voice(r, self.system) or self.check_who(r) or self.check_state(r) or self.check_price(r):
                return None
            if getattr(self, "_cover", False) and self.uncovered(r):  # a part of their line left unanswered: try again
                return None
            return r

        m = msgs[:-1] + [{"role": "user", "content": ask}]
        for k in range(2):
            self._cover = k == 0  # the first try must answer every part; the second needn't, rather than fall back
            raw = self.generate(m)
            r = fill(raw)
            if r:
                self._cover = False
                self.blank_pair = (self.gens[-1][0], raw, r)  # the model's own words, blanks unfilled: what it wrote
                return r
        self._cover = False
        # once more, with the facts as plain sentences to say in its own words (checked the same way), before the
        # game's own plain sentences: those read as a ledger (round 11: "As I have it: ...", "Of you, I know: ...")
        plain = " ".join(t for t, _ in self.facts)
        raw = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(Say this to them in your own words and "
                                          "manner, one or two sentences, keeping every fact exactly and adding nothing: \"%s\")" % plain}])
        r = fill(raw)
        if r:
            self.blank_pair = (self.gens[-1][0], raw, r)  # its own words for the facts, before the game's small fixes
        return r or None  # the ordinary reply instead: facts in the note, every check

    def vary(self, t):
        """The plain fact sentence, said one of a few ways (so a fallback doesn't come out the same every time)."""
        k = self.pick(3)
        m = re.match(r"That's (\d+ coins) for (.+)\. Will you take it\?$", t)
        if m:
            return ["That's %s for %s. Will you take it?", "%s for %s, then.", "It comes to %s for %s."][k] % (
                (m.group(1), m.group(2)) if k != 1 else (m.group(1).capitalize(), m.group(2)))
        m = re.match(r"I'd give you (\d+ coins) for (.+)\.$", t)
        if m:
            return ["I'd give you %s for %s.", "%s for %s is what I'd pay.", "I can do %s for %s."][k] % (
                (m.group(1), m.group(2)) if k != 1 else (m.group(1).capitalize(), m.group(2)))
        return t

    def flavour(self, msgs, said):
        """One short sentence of the villager's own around a fact the game states: no numbers, things or reports."""
        ask = (said + "\n(The game says this part for you, word for word: \"%s\". Write ONLY one short sentence of your "
               "own to go before it: a reaction, a feeling or a question back, in your manner. No numbers, prices, coins, "
               "things handed over, or what anyone else said.)" % self.fact)
        f = self.generate(msgs[:-1] + [{"role": "user", "content": ask}])
        f = re.split(r"(?<=[.!?])\s+", f.strip())[0] if f.strip() else ""
        names = [o.name.split()[-1].lower() for o in self.v.villagers.values() if o is not self]
        if (re.search(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifteen|coins?|price)\b", f, re.I)
                or self.v.world.item_in(f)[0] or any(n in f.lower() for n in names)
                or self.check_truth(f) or self.check_voice(f, "") or self.check_who(f)
                or words(f)[:3] == words(self.fact)[:3]):
            return ""
        return f

    def check_claims(self, reply, msgs, said):
        """Read the reply back into its claims (tools/claims.py) and check them against the records: one retry with the
        corrections, then any sentence still false is dropped. Returns (reply, what was wrong)."""
        # what changed hands and prices, read back in any wording (the full set only with claims=True: on the 9B
        # its other kinds raised false alarms that made replies stiff, replays 2026-11-27)
        kinds = claims_mod.KINDS if self.v.claims else ("moved", "prices")
        every = "|".join(re.escape(a) for i, it in self.cat.items() for a in set(it.get("aliases", []) + [it["name"]]))
        if not re.search(r"\b(?:%s)\b|\b(?:here|take|yours|hand|handed|have it|got it|paid|pay)\b" % every, reply.lower()):
            return reply, []
        others = [o.name for k, o in self.v.villagers.items() if k != self.vid]
        read = lambda r: claims_mod.check(claims_mod.read(r, self.name, others, post, self.v.model), self, kinds)
        bad = read(reply)
        if not bad:
            return reply, []
        fix = "; ".join('"%s": %s' % (q, c) for q, c in bad)
        retry = self.generate(msgs[:-1] + [{"role": "user", "content": said + "\n(that is not true: %s. Say it again, true to this)" % fix}])
        bad2 = read(retry) if not self.check(retry) else [("", "")]
        if not bad2:
            return retry, bad
        best, faults = (retry, bad2) if bad2 != [("", "")] else (reply, bad)
        quotes = [q.lower() for q, _ in faults if q]
        kept = [x for x in re.split(r"(?<=[.!?])\s+", best) if not any(q[:40] in x.lower() for q in quotes)]
        return (" ".join(kept) if kept else best), bad
