"""Word carried between villagers, secrets, plans to meet or go somewhere together."""
from convo.common import *  # noqa: F401,F403


class MessagesMixin:
    def offer_note(self, target):
        """They offer to carry word from you: what you'd send is yours to say; the window for their suggestions opens."""
        if not target:
            who = self.v.world.person_in(getattr(self, "cur_line", ""), exclude=self.vid)
            target = self.v.world.name(who) if who else ""
        self.st["carry_offer"] = (target or "", len(self.history))
        return ("they offer to carry word from you to %s: say whether there is anything you'd send, in your own words; "
                "nothing is promised" % (target or "the one they named"))

    def carry_suggestion(self, line_, target=""):
        """Right after they offered to carry word, what they suggest ("maybe a thank you, and that she's welcome?") is
        a suggestion for their errand: you answer it; you promise to tell no one anything yourself (tch_p19)."""
        co = self.st.get("carry_offer")
        if re.search(r"\b(?:do|did|does|have|has|would|will|can|could|are|were|is)\s+(?:you|u|ya)\b(?!\s+(?:want|like|wanna)\b)|"
                     r"\bwhat do (?:you|u) think\b", self.asking_part(line_), re.I):
            # "do you sell anything at all? otherwise I'm off to Garrick", "did Maren mention me?": a question to you,
            # not what they'd carry (btb_p15, btb_p19: read as their suggestion and answered as an errand)
            return None
        if not (co and len(self.history) - co[1] <= 2 and (not target or not co[0] or co[0] == target)):
            return None
        # the suggestion is the sentence that suggests words to send, never the whole line (batch E cause C: "Alright, no
        # message then! What about meeting me at the well?" was quoted whole as what to send, and so was a farewell):
        # not a sentence that proposes something to you, nor one whose 'maybe' / 'what about' leads into their own plan
        # ("maybe I'll pass back through"), a doing with them ("what about meeting me...?") or back to you ("what about
        # you, Maren?")
        mark = re.compile(r"\b(?:maybe|perhaps|how about|what about|something like|anything (?:friendly|nice|kind|at all)|you could "
                          r"(?:say|tell|send|ask)|like that|or that|just that|that you(?:'re| are|'ll| will| could)?)\b"
                          r"(?!\s+(?:(?:i|i'?ll|i'?d|i'?m|we|we'?ll)\b|you\b(?!'| are| will| could)|\w+ing\s+(?:me|us|with me)\b|(?:later|not|another|next)\b))", re.I)
        sent = [s_ for s_ in self.sentences(line_) if mark.search(s_) and not self.proposes(s_)]
        if not sent:
            return None
        return ("they suggest what you might send to %s through them (they will carry it, not you): \"%s\". Say "
                "whether you'd send that, or what you would send instead, in your own words; you promise to tell no one "
                "anything yourself" % (co[0] or target or "the other villager", " ".join(sent)))

    def sent_word_note(self, line):
        """"What did you send her through me?": the word you sent, from your own record of it (keep_sent_word); none
        sent, and you say so ('Nothing.' while the record held the thanks, tcc_p19 probe)."""
        if not re.search(r"\b(?:what|did|have) (?:did |have )?(?:you|u) (?:send|sent|tell|told|say|said|give|gave)\b[^.?!]{0,40}"
                         r"\b(?:through me|with me|by me|to (?:her|him|them|\w+)|for (?:her|him|them|\w+))\b", line, re.I):
            return None
        sent = [e["text"] for e in self.mem.person()["episodes"] if e["text"].startswith("You sent word to")]
        if not sent:
            return "they ask what you sent through them: you sent nothing through them; say so plainly"
        return ("they ask what you sent through them. Your own record: %s. Tell them, in your own words, as it was"
                % sent[-1].replace("You sent word to", "you sent word to"))

    def keep_sent_word(self, note, reply):
        """What you send through the player when they offer to carry word: your own record of it (Garrick 'forgot'
        the thanks he had sent through them, tcc_p19). Kept as you said it; a no ("Nothing I'd send her") keeps none."""
        m = re.search(r"they (?:offer to carry word from you to|suggest what you might send to) (.+?)(?::| through)", note or "")
        if not m or re.search(r"\b(?:nothing|no (?:word|message)|not now|none)\b", reply, re.I):
            return
        self.mem.add_episode("told", "You sent word to %s through the traveller: \"%s\"" % (m.group(1), reply.strip()[:220]),
                             self.v.day, weight=6)

    def word_from(self, line):
        """Word brought from another villager ("Garrick says the road's rough... He sends good day too"): news for
        you, from them, whatever the reading made of the line; with no note it was turned round into a message for
        Garrick ("I'll pass on Garrick's good day to him", tcb_p19). Only once a villager is named in the line."""
        # only in the sentences that tell: a question about word ("u get my message from maren?", "did Maren say
        # anything?") asks after it, and had been taken as word brought (btd_p18, btd_p21: 4 replies)
        told_ = self.telling_part(line)
        who = self.v.world.person_in(told_, exclude=self.vid) if told_ else None
        if not who:
            return None
        nm = self.v.world.name(who)
        names = r"(?:%s|%s|he|she|they)" % (re.escape(nm), re.escape(nm.split()[-1]))
        line = told_
        if re.search(r"\b%s\s+(?:says|said|sends|sent|told me|wanted me to (?:tell|say|ask)|asked me to (?:tell|say|ask)|"
                     r"wants you to know|says to tell you)\b|\b(?:a |the )?(?:message|word|news|greetings?) from %s\b"
                     % (names, names), line, re.I):
            # kept on your record, so it is known later ("I haven't heard from him" after it was delivered, tcc_p19)
            said = "The traveller brought you word from %s: \"%s\"" % (nm, line.strip()[:220])
            if not any(e["text"] == said for e in self.mem.person()["episodes"][-6:]):
                self.mem.add_episode("told", said, self.v.day, weight=6)
            return ("they bring you word from %s (as the player put it: \"%s\"): it is news for you, from %s; there is "
                    "nothing to pass on. Take it the way you would, and answer them" % (nm, line.strip(), nm.split()[-1]))
        return None

    def will(self, kind, about, base):
        """Willing or not: through who they are and how they feel about you, plus the day's mood. (score, reason)"""
        rel = self.mem.person()["rel"]
        t = self.traits
        score = base + 0.4 * (t["sociability"] - 0.5) + 0.06 * rel["warmth"] + 0.04 * rel["trust"] + 0.4 * noise(self.vid, kind, about, self.v.day)
        guard = [g for g in self.info.get("guards", []) if g in about.lower()]
        if guard:
            score -= 0.8
        reason = ("it touches %s, which you keep to yourself" % guard[0] if guard else
                  "you don't feel kindly toward them after how they treated you" if rel["warmth"] <= -4 else
                  "you hardly know this traveller yet" if rel["familiarity"] < 2 and score < 0 else
                  "you don't feel like running other people's errands today")
        return score, reason

    def carry_offer(self, line_):
        """An offer to carry word from you ("anything you'd like me to carry to him?", "what would you tell him?", "is
        there a question you'd like me to ask him?", "shall I ask Garrick...?", "tell her yourself through me"): it asks
        what you want sent; it is no message of theirs (stored as one, the question itself was relayed back, nsd_p19)."""
        # a question anywhere in the line ("Good doing business. Is there anything...? I'll go back...": QUESTION
        # reads the whole line as one and missed it, tch_p19)
        # who does the telling decides, asked or said: "if you think of anything you want me to tell Maren, let me know"
        # is their offer to carry (ghw_p19: stored as their message, relayed overnight, then 'I passed your message')
        if re.search(r"\b(?:you )?(?:want|wanna|like|need) me to (?:tell|pass|carry|take|bring|ask)\b|"
                     r"\b(?:i can|i could|i'?ll|happy to) (?:tell|pass|carry|take|bring)\b[^.?!]{0,40}\b(?:for you|from you|your (?:word|message))\b", line_, re.I) \
                and not re.search(r"\b(?:did|have|had) (?:you|u) (?:send|sent|tell|told|say|said|pass|passed|give|gave)\b", line_, re.I):
            return True
        if re.search(r"\b(?:did|have|had) (?:you|u) (?:send|sent|tell|told|say|said|pass|passed|give|gave)\b", line_, re.I):
            return False  # a question about word already sent, not an offer
        # who would do the telling: asked what YOU want or need sent ("u need anything told to her?", btd_p18; "got
        # anything for Garrick?"), they are the carrier; asked to tell ("could you tell him...?") you are
        if self.asks(line_, r"\b(?:you|u|ya)\s+(?:want|wanna|need|like|got|have)\b[^.?!]{0,30}\b(?:told|passed|carried|sent|taken|said|"
                            r"(?:for|to) (?:him|her|them))\b"):
            return True
        return bool((QUESTION.search(line_) or "?" in line_) and re.search(
            r"\b(?:anything|something|what|a question)\b[^.?!]{0,30}\b(?:you(?:'d| would)? (?:like|want) me to|would you|do you want me to|"
            r"should i|shall i|i could)\s+(?:tell|carry|pass|bring|take|say|ask)\b|\b(?:want|like) me to (?:tell|carry|pass|take|ask)\b|"
            r"\b(?:shall|should|can|could) i (?:ask|tell)\b|\bthrough me\b|"
            r"\bwhat would you (?:tell|say to)\b|"
            # "any word for Garrick? I can carry a message" (tcc_p19: heard as 'I have no message', relayed overnight)
            r"\bany (?:word|message|news|greeting)s?\b[^.?!]{0,25}\b(?:for|to)\b|"
            r"\b(?:i|i'?ll|i can|i could) (?:carry|take|bring|pass)\b[^.?!]{0,15}\b(?:a |any |your )?(?:message|word|greeting)s?\b", line_, re.I))

    def pass_message(self, target, content):
        line_ = getattr(self, "cur_line", "")
        if target and (target == self.name or target.split()[-1] == self.name.split()[-1]):
            # the one to tell is never the one listening: "share any news with him too", said to Maren about Garrick,
            # was read as a message for Maren herself (btd_p21): the other person in the line, or ask whom
            other = self.v.world.person_in(line_, exclude=self.vid)
            target = self.v.world.name(other) if other else ""
        brought = self.word_from(line_)
        if brought:  # "I've a message from Garrick: he sends his thanks" is word for you, not one to send (tcc_p19)
            return brought
        if content and re.search(r"\b(?:no|any) (?:message|word|news)\b|\bnothing (?:to|for)\b|\bhas nothing\b", content, re.I):
            # "you have no message for him" is no message: stored, it was carried overnight and came back as news
            return ("they speak of a message for %s, but there is nothing in it to pass on: answer what they said; "
                    "you promise to pass nothing on" % target)
        # who carries it decides what it is (12-01, tch_p19): an offer to carry ("anything you want me to pass on?") is
        # theirs to carry, so it is read first, whoever it names; and what they suggest right after ("maybe that the
        # forge is warm?") is a suggestion for their own errand, which you answer: never your promise to tell it
        # yourself (it had been stored as Garrick's, and he 'told' Maren the player's words that night)
        if self.carry_offer(line_):
            return self.offer_note(target)
        sugg = self.carry_suggestion(line_, target)
        if sugg:
            return sugg
        if not target:
            return "they want you to pass something on, but it isn't clear to whom: ask"
        tw = r"(?:%s|%s)" % (re.escape(target), re.escape(target.split()[-1]))
        # word brought from them ("Garrick says hello, by the way") is news for you, not a message to them: it had been
        # stored to tell Garrick "Garrick says hello", three times over (s2 p19)
        if re.search(r"\b%s\s+(?:says|said|sends|sent|wanted me to (?:tell|say|ask)|asked me to (?:tell|say|ask))\b" % tw, line_, re.I) \
                or re.search(r"^\W*%s\s+(?:says|said|sends)\b" % tw, content or "", re.I):
            return ("they bring you word from %s (what they said, as the player put it: \"%s\"); nothing to pass on. "
                    "Take it the way you would" % (target, line_.strip()))
        if re.search(r"\bi(?:'ll| will|'m going to| am going to|'m gonna| can)\s+(?:ask|tell|let)\b", line_, re.I) \
                and not re.search(r"\b(?:can|could|would|will) (?:you|u) (?:tell|ask|let|pass)\b|\bplease (?:tell|ask|let|pass)\b|"
                                  r"(?:^|[.!?]\s+)\W*(?:tell|ask|let)\b", line_, re.I):
            # "I'll ask Garrick if he needs anything from you": they carry it themselves; no message for you (nsd_p19)
            return ("they say they will ask or tell %s themselves (they carry it, not you; it is their plan): take it the "
                    "way you would; if there is something you'd want them to take along, say so" % target)
        if content:  # cleaned as it is stored, whichever way it came (a correction on a later line had skipped it)
            content = resolve_message(content, target, getattr(self, "cur_line", ""), self.v.world.pron(target))
        if not content:  # "pls just tell her": the same ask again
            prev = self.mem.decided("pass_message", target, "", self.v.day)
            if prev:
                content = prev["content"]
            else:
                pr = [p for p in self.mem.s["promises"] if p["state"] == "open" and p["to_whom"] == target]
                if pr:
                    return 'they ask again; you already promised to tell %s: "%s": say you will' % (target, pr[-1]["what"])
                return "they want you to tell %s something, but haven't said what: ask what" % target
        before = self.mem.decided("pass_message", target, content, self.v.day)
        if before and before["outcome"] == "no":
            return "they ask again for you to tell %s something; you already said no today (%s): stay with it, kindly" % (target, before["reason"])
        # a correction of the message ("no, tell him my name") replaces it; a second thing to tell them is a second message
        # (s2_p21: "will you also ask..." had overwritten "I'm looking for my sister" with a sighting nobody made)
        correcting = re.search(r"^\W*(?:no|nope|nah|wait|sorry|actually)\b|\b(?:instead|rather than|i meant|i mean|not that|scratch that|"
                               r"change (?:it|that|the message)|tell (?:him|her|them) (?:this|that) instead)\b", getattr(self, "cur_line", "").lower())
        for pr in self.mem.s["promises"]:
            if correcting and pr["state"] == "open" and pr["kind"] == "pass_message" and pr["to_whom"] == target:
                pr["what"] = content
                return 'you\'ll tell %s: "%s" (they corrected what to pass on): say you will' % (target, content)
        score, reason = self.will("pass_message", content, 0.4)
        if score < 0:
            self.mem.decide("pass_message", target, content, "no", reason, self.v.day)
            return ("they ask you to tell %s: \"%s\". You won't (%s): say no plainly, and why, in your own words"
                    % (target, self.message_words(content), reason))
        self.mem.decide("pass_message", target, content, "yes", "", self.v.day)
        self.mem.promise("pass_message", target, content, self.v.day)
        # a short message said with it ("I'll tell Garrick your name is Thomas when I see him"): asked "tell him what?",
        # the bare promise had left it unsaid
        nm_m = re.match(r"(?:their|the traveller's) name is (\w+)\W*$", self.message_words(content), re.I)
        # their name told is said as theirs ("your name is Thomas"), not turned to "you" like other mentions of them
        msg_ = ("your name is %s" % nm_m.group(1).capitalize()) if nm_m else self.to_player(self.message_words(content)).rstrip(". ")
        if len(msg_.split()) <= 9 and not re.search(r"[\"?]", msg_):
            self.say_fact("I'll tell %s %s when I see %s." % (target.split()[-1], msg_, self.obj_pron(target)), WHO=target.split()[-1])
        else:
            self.say_fact("I'll tell %s when I see %s." % (target.split()[-1], self.obj_pron(target)), WHO=target.split()[-1])
        return ('they ask you to tell %s: "%s". You agree, and will tell %s when you next see them: say so'
                % (target, self.message_words(content), target.split()[-1]))

    def keep_secret(self, content):
        score, reason = self.will("keep_secret", content, 0.5 + 0.5 * (self.info.get("values", {}).get("secrets", 0.5) - 0.5))
        if score < 0:
            return "they ask you to keep a secret (%s); you won't promise that (%s): say so honestly" % (content, reason)
        self.mem.promise("keep_secret", "", content, self.v.day)
        self.mem.add_episode("told", "The traveller told you in confidence: %s." % content, self.v.day, weight=8)
        return "they told you a secret (%s) and asked you to keep it: you will; say so" % content

    def where_to_get(self, item, line):
        """"where can i get more ore", "who sells it at the gate?": where it is found and who sells it, from the game, or
        None when the line doesn't ask that (nsa_p18: read as a price ask, the reply sold it 'near the village gate
        for 3 coins each'; feel_cases: "where do i find them" of the job's herbs got the job's pay again)."""
        if not item or not WHERE_GET.search(line):
            return None
        spots = [g for g in self.v.gather_spots if g[0] == item]
        sells = item in self.sells and self.st["stock"].get(item, 0) > 0
        where = " and ".join("%s near %s" % (g[1], g[2]) for g in spots)
        return ("they ask where to get %s: %s%s; say so plainly, and name no other place or seller" % (
            self.cat[item]["name"], ("%s, free for anyone to pick up" % where) if where else "you don't know where it's found",
            "; you also sell it yourself" if sells else ""))

    def own_promise(self, line):
        """What the player says they'll do later on their own ("tomorrow I'll come back with some bread for you", "ill
        sleep, back tmrw"), with no ask to meet or go along and no place of the village named: their plan, not one of
        both, and nothing handed over yet. The note for it, or None. Kept as an episode, so it can be recalled."""
        low = line.lower()
        if not (OWN_LATER.search(line) and LATER_TIME.search(line)) or MEET_ASK.search(line) or self.meet_place(line) \
                or re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b", low):
            return None
        if getattr(self, "promised_line", None) != line:
            self.promised_line = line
            said = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line.strip()) if OWN_LATER.search(s_)] or [line.strip()]
            # a record with its due time, kept or missed like a plan and told with today's day words (12-01, gma_p19:
            # 'You told me you'd swing by tomorrow morning' quoted a day after they had come); a newer one of theirs
            # replaces an open older one (their latest word on it stands)
            when = self.when_said(" ".join(said))
            for pr_ in self.mem.s["promises"]:
                if pr_["kind"] == "their_plan" and pr_["state"] == "open":
                    pr_["state"] = "replaced"
            self.mem.promise("their_plan", "", " ".join(said)[:200], self.v.day,
                             due_day=when[0] if when else None, due_period=when[1] if when else None)
        return ("they tell you what THEY mean to do later (they will do it, not you: never say it as your own plan): not "
                "a meeting or an agreement of yours, and nothing has been handed over yet; take it the way you would; if "
                "they want something of you in return, answer that as yourself, but promise nothing")

    def accompany(self, target, content="", line="", meaning=""):
        if getattr(self, "met_note", None):
            return self.met_note  # this line's meeting is decided already
        n_ = self.accompany_once(target, content, line, meaning)
        if n_ and re.search(r"\b(?:go with them|walk with them|meet)\b", n_):
            self.met_note = n_
        return n_

    def accompany_once(self, target, content="", line="", meaning=""):
        if line:
            sent_ = self.meeting_sentence(line)
            if sent_:
                line, content = sent_, ""  # the asking sentence alone: no other sentence's place, no model paraphrase
        if line and not self.place_named(target or "") and self.own_promise(line):
            return self.own_promise(line)  # 'tomorrow I'll bring you bread' is no walk to 'Thornwick' (nsb_p20)
        if line and not MEET_ASK.search(line) and not self.meet_place(line):
            # no ask to meet or go along and no place in their words: the place was the reading's own (nsc_p20: a loan
            # asked 'until tomorrow' became a walk to the square)
            return ("they speak of later, but ask no meeting and no walk: answer what they said, as yourself; agree to no "
                    "meeting or trip")
        # the place is a place of the village: the one named, never a time the model put there ("tomorrow morning")
        named_ = self.place_named(target or "")
        if named_ and line and not set(words(named_)) & set(words(line)) - {"the", "a", "of"}:
            named_ = None  # the model's place, not in their words
        place = named_ or self.place_named(line) or self.place_named(content or "") or \
            (target if target and set(words(target)) & set(words(line)) - {"the", "a", "of", "to", "at"}
             and not re.search(r"\b(?:tomorrow|today|tonight|morning|afternoon|evening|midday|noon|later)\b", target, re.I) else "") or "here"
        if place == "here":
            place = self.place_now() or "here"  # "meet here" is where you are now (the forge, for Garrick at work)
        later = self.when_said(line + " " + content)
        if later:  # a plan: decided now, through who they are; kept as a record (what, where, when) and recalled when due
            due_day, per = later
            when = ("tomorrow " if due_day == self.v.day + 1 else "" if due_day == self.v.day else "in two days, ") + \
                   ("tonight" if per == "night" and due_day == self.v.day else ("this " if due_day == self.v.day else "") + per)
            a, b = self.info.get("work_hours", [9, 17])
            h = PERIOD_HOUR[PERIODS.index(per)]
            # what for: only a short purpose of their own words ("to look at the mushroom"), never the model's whole sentence
            what = content if content and len(content.split()) <= 8 and not re.search(r"\b(?:suggests?|asks?|wants?|the traveller)\b", content, re.I) else ""
            what = re.sub(r"\s*\b(?:(?:the )?day after tomorrow|tomorrow|tonight|later|this|in the)(?: (?:early )?(?:morning|midday|afternoon|evening|night))?\b", "", what)
            what = re.sub(r"\s+([,.])", r"\1", what).strip(" ,.")
            if re.fullmatch(r"(?:to )?(?:meet|meet up|go|come|see (?:you|each other)|talk|hang out)(?: (?:there|here|together|up))?", what, re.I):
                what = ""  # "to meet" says nothing the place and time don't
            work_names = self.v.life["places"].get(self.info.get("work", ""), {}).get("names", [])
            at_my_work = place in work_names or self.place_named(place) == (work_names[0] if work_names else None)
            if a <= h < b and at_my_work:
                # to meet where you work, while you work: you'll be there anyway (it had refused a meeting at the forge)
                self.mem.promise("plan", "", what, self.v.day, where=place, due_day=due_day, due_period=per)
                return ("they ask to meet you at %s %s%s; you'll be working there then, so yes: say so (they can find you "
                        "at work)" % (place, when, " (%s)" % self.mem.plain(what) if what else ""))
            if a <= h < b:
                self.mem.decide("plan", place, what, "no", "you will be working then", self.v.day)
                return "they ask you to go with them to %s %s, but you will be working then (until %s): say so" % (place, when, hour_words(b))
            score, reason = self.will("accompany", place, 0.2)
            if score < 0:
                self.mem.decide("plan", place, what, "no", reason, self.v.day)
                return "they ask you to go with them to %s %s; you won't (%s): say so plainly" % (place, when, reason)
            self.mem.promise("plan", "", what, self.v.day, where=place, due_day=due_day, due_period=per)
            return ("they ask you to go with them to %s %s (%s); you agree: say so, and say when you'll meet"
                    % (place, when, self.mem.plain(what)))
        if self.at_work():
            a, b = self.info.get("work_hours", [9, 17])
            return "they ask you to walk with them to %s, but you are working until %s: say so" % (place, hour_words(b))
        score, reason = self.will("accompany", place, 0.2)
        if score < 0:
            return "they ask you to walk with them to %s; you won't (%s): say so" % (place, reason)
        return "they ask you to walk with them to %s; you agree (you'll go together now)" % place

    # ---- the new requests messages own (act_note's a_new) ---------------------------------------------------------------
    def new_message(self, c):
        u, line, w = c.u, c.line, self.v.world
        if u["request"]["type"] != "pass_message" and not re.search(
                r"\b(?:tell|told|pass|let (?:him|her|them|\w+) know|message|word|say to|send|carry|relay|mention|ask (?:him|her))\b", c.low):
            return self.decide_talk(u, line, c.none_r, "none", c.item)  # no word to carry in it: no message
        r = u["request"] if u["request"]["type"] == "pass_message" else None
        if not r:
            who = w.person_in(line, exclude=self.vid)
            r = {"type": "pass_message", "target": w.name(who) if who else "", "content": ""}
        return self.decide_talk(u, line, r, "pass_message", c.item)

    def new_plan(self, c):
        u, line = c.u, c.line
        if not self.proposes(line) and not self.meet_place(line):
            # a meeting needs an ask to meet or go along, or a place: "Can I borrow 10 coins until tomorrow? I'll pay
            # you back 12" had become a walk to the square (nsc_p20); their own plan, or just talk
            return self.own_promise(line) or self.decide_talk(u, line, c.none_r, "none", c.item)
        place = next((p_["names"][0] for p_ in self.v.life["places"].values() if p_.get("names")
                      and any(n_ in line.lower() for n_ in p_["names"])), "here")
        r = u["request"] if u["request"]["type"] == "accompany" else {"type": "accompany", "target": place, "content": ""}
        return self.decide_talk(u, line, r, "accompany", c.item)
