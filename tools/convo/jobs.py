"""Jobs and gifts: offering the work, things handed over, the buttons."""
from convo.common import *  # noqa: F401,F403


class JobsMixin:
    def offer_job(self):
        j, mem = self.st["job"], self.mem
        if j and j["status"] == "accepted":
            return "they ask for work, but they already have your job and haven't brought it: remind them"
        open_jobs = [t for t in self.jobs if not (j and j["status"] == "done" and j["id"] == t["id"])]
        if not open_jobs:
            return "they ask for work: you have none for them now; say so, and don't make one up"
        if mem.person()["rel"]["warmth"] <= -5:
            return "they ask for work, but you don't want to give them any after how they treated you: say so"
        t = open_jobs[0]
        want = self.items_text(t["requires"])
        pay = t["reward"].get("coin", 0)
        dec = self.st.get("declined_offer")
        if dec and dec.get("id") == t["id"] and dec.get("day") == self.v.day:
            # turned down today: a no stays a no for the day. The job had been offered again on every line that
            # sounded like work, right after the no and on the next ones (btb_p17: three times in a row)
            return ("they ask about work: they turned your job down earlier today (bring you %s), and you have no other "
                    "work for them; say so plainly; the job still stands if they change their mind, but don't press it" % want)
        self.st["offer"] = {"type": "job", "id": t["id"], "want": want, "asked_at": len(self.history), "day": self.v.day,
                            "text": "a job: bring %s %s for %d coins" % (self.name, want, pay)}
        self.st["job_offer"] = self.st["offer"]  # kept while a price is asked in between (see pending_job)
        why = t["offer"].split(";")[0].replace("the player", "them")
        self.say_fact("I need %s brought to me; %d coins when you do. Will you?" % (want, pay), THING=want, PAY="%d coins" % pay)
        # (no "offer that job, nothing else": it was read as 'say nothing else', and the rest of the line went
        # unanswered, 12-02 batches; it meant no other job, which is said as such)
        return ("they ask for work. You have one job for them, the only work you have: bring you %s, for %d coins (%s). "
                "Offer it and ask if they'll do it" % (want, pay, why))

    def pending_job(self):
        """The job on offer and not yet answered: the offer on the table, or one a price question since has taken its
        place ("bring me three ore for fifteen?" / "what do nails cost?" / "fifteen then, deal": the nails' quote had
        replaced the job, and the ore went as a sale at 3 each, s3_p22). Fresh only: the same day, a few lines back."""
        j, o = self.st["job"], self.st["offer"]
        if j and j["status"] == "accepted":
            return None
        if o and o["type"] == "job":
            return o
        jo = self.st.get("job_offer")
        if jo and jo.get("day") == self.v.day and len(self.history) - jo["asked_at"] <= 12                 and not (j and j["status"] == "done" and j["id"] == jo["id"]):
            return jo
        return None

    def job_items(self):
        """The things the job between you needs: the accepted one, or the one on offer (pending_job)."""
        j = self.st["job"]
        if j and j["status"] == "accepted":
            return self.task(j["id"])["requires"]
        o = self.pending_job()
        return self.task(o["id"])["requires"] if o else {}

    def give(self, item=None):
        """The Give button, or a thing handed over in words: it completes what is open between you, if what is handed
        is what that needs. Handing over what a quoted sale needs is the yes to it; handing over a job's things before
        saying yes takes the job. "take these 2 ore" while a dagger is quoted is the ore for the job, not the dagger."""
        o, inv = self.st["offer"], self.v.inv
        if item is not None and item in self.job_items():
            o = None if o and o["type"] in ("buy", "sell") else o  # "I brought those two herbs": the job, not a quote
            if self.st["offer"] and self.st["offer"]["type"] in ("buy", "sell"):
                self.st["offer"] = None
        if o and o["type"] in ("buy", "sell") and (item is None or item == o["item"]):
            self.st["offer"] = None
            return self.trade_done(o)
        if o and o["type"] == "gift" and (item is None or item == o["item"]):
            gives_now = re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b|\bmy gift\b|"
                                  r"^\W*(?:here\W+)?have (?:a|one|this|it|some)\b", (getattr(self, "cur_line", "") or "").lower())
            if not self.may_move() and not gives_now:  # a gift handed over in words goes: only the giver loses by it
                return self.held("the gift")
            self.st["offer"] = None
            if inv.get(o["item"], 0) < o["qty"]:
                return "they go to hand over the gift, but they don't have it on them any more: say so lightly"
            inv[o["item"]] -= o["qty"]
            self.st["stock"][o["item"]] = self.st["stock"].get(o["item"], 0) + o["qty"]
            what = self.items_text({o["item"]: o["qty"]})
            self.moved, self.received = True, [o["item"]]
            self.mem.add_episode("gave", "The traveller gave you %s as a gift." % what, self.v.day)
            return "they just gave you %s as a gift (you have it now): thank them in your own way" % what
        if item is not None and item in self.job_items() and not (o and o["type"] == "job"):
            o = self.pending_job() or o
        if o and o["type"] == "job" and not (self.st["job"] and self.st["job"]["status"] == "accepted"):
            if not self.may_move():
                line_ = getattr(self, "cur_line", "")
                if self.v.button_deals and line_ and (consents(line_) or HANDOVER.search(line_)):
                    # a yes to the job moves nothing, so words take it; the hand-over waits for Give
                    self.st["offer"] = None
                    self.st["job_offer"] = None
                    self.st["job"] = {"id": o["id"], "status": "accepted", "day": self.v.day}
                    self.mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], self.v.day)
                    return ("they take your job and have %s for you: you're glad; ask them to hand them over to you (you "
                            "don't have them yet; nothing has changed hands)" % o["want"])
                return self.held("your job's things")
            t = self.task(o["id"])
            if any(inv.get(i, 0) < n for i, n in t["requires"].items()):
                return ("they want to hand over what your job needs, but they don't have all of %s on them: say so "
                        "(the job is still theirs if they want it)" % self.items_text(t["requires"]))
            self.st["offer"] = None
            self.st["job"] = {"id": o["id"], "status": "accepted", "day": self.v.day}
        return self.give_job()

    def may_move(self):
        """Nothing changes hands without the player's say-so this line: a button, a plain yes, a hand-over or a
        payment in words. One gate for every move (a question, "why so much?", had handed over two herbs and been paid
        for them, s3_p22n): a move found here without it is held, and the terms asked about instead."""
        if getattr(self, "cur_button", None):
            return True
        line = getattr(self, "cur_line", "")
        if not line:
            return True  # driven by the game itself (tests, the Give button's own path)
        if self.v.button_deals:
            return False  # only the handshake moves things (see Village.button_deals)
        return bool(consents(line) or HANDOVER.search(line) or PAYMENT.search(line) or GIFT_SIGN.search(line))

    def held(self, what):
        line = getattr(self, "cur_line", "")
        if self.v.button_deals and line and (consents(line) or HANDOVER.search(line) or PAYMENT.search(line) or GIFT_SIGN.search(line)):
            # agreed in words: glad, and it's done when you shake on it (the Accept / Give button shows)
            return ("they agree to %s: you're glad; it is settled when you shake on it, so say so in your own way "
                    "(\"shake on it, then?\"); nothing has changed hands yet" % what)
        return ("they talk about %s, but haven't said yes or handed anything over: nothing changes hands. Answer what "
                "they said, and if it fits, say the terms and ask whether they want to" % what)

    def ui_hint(self):
        """The buttons the dialogue box shows after this line (the game's screen, not speech): Accept / Decline while
        terms are on the table, Give while what a job or gift needs can be handed over."""
        o, j, inv = self.st.get("offer"), self.st.get("job"), self.v.inv
        out = []
        if (o and o["type"] in ("buy", "sell", "job") and not o.get("eclipsed")) or (not o and self.pending_job()):
            out += ["Accept", "Decline"]
        if (o and o["type"] == "gift") or (j and j["status"] == "accepted" and any(inv.get(i, 0) for i in self.job_items())):
            out.append("Give")
        if not TYPED_TRADE and getattr(self, "trade_talk", False):
            out += ["Buy", "Sell"]  # trade talk: the trade menu's buttons, shown by the game (the villager never invites)
        return " ".join("[%s]" % b for b in out)

    def give_job(self):
        j, inv = self.st["job"], self.v.inv
        if not self.may_move():
            return self.held("your job's things")
        if not (j and j["status"] == "accepted"):
            return "they try to hand you something, but you haven't asked them for anything: say so kindly"
        t = self.task(j["id"])
        got = j.setdefault("delivered", {})
        need = {i: n - got.get(i, 0) for i, n in t["requires"].items() if n - got.get(i, 0) > 0}
        hand = {i: min(inv.get(i, 0), n) for i, n in need.items() if inv.get(i, 0) > 0}
        if not hand:
            return "they want to hand over your job's things, but have none of %s on them: tell them" % self.items_text(need)
        for i, n in hand.items():  # what they have of it, now: the rest can come later
            inv[i] -= n
            self.st["stock"][i] = self.st["stock"].get(i, 0) + n
            got[i] = got.get(i, 0) + n
        left = {i: t["requires"][i] - got.get(i, 0) for i in t["requires"] if t["requires"][i] - got.get(i, 0) > 0}
        if left:
            self.moved, self.received, self.gave = True, list(hand), []
            self.mem.add_episode("job_part", "The traveller brought you %s for your job (%s still to come)."
                                 % (self.items_text(hand), self.items_text(left)), self.v.day)
            self.say_fact("That's %s. I still need %s before I pay." % (self.items_text(hand), self.items_text(left)), GOT=self.items_text(hand), LEFT=self.items_text(left))
            return ("they just handed you %s for your job; you still need %s before it's done, and you pay the %d coins "
                    "when it is: thank them and say plainly what is left" % (self.items_text(hand), self.items_text(left),
                                                                            t["reward"].get("coin", 0)))
        pay = t["reward"].get("coin", 0)
        inv["coin"] = inv.get("coin", 0) + pay
        j.update(status="done", day=self.v.day)
        self.moved, self.received, self.gave = True, list(t["requires"]), ["coin"]
        # said plainly, as a person tells it ("you brought me two herbs for my job, and I paid you 20 coins"), not as a
        # ledger line ("you did a job for me: you brought me ...", round 15: "reciting logs")
        self.mem.add_episode("job_done", "The traveller brought you %s for your job, and you paid the traveller %d coins."
                             % (self.items_text(t["requires"]), pay), self.v.day)
        self.say_fact("That's all of it. Here's your %d coins." % pay, PAY="%d coins" % pay)
        # "just", this moment: "already paid" read as long past ("Here's your 15 coins. You did that earlier.", Sonnet
        # round s1)
        return ("they just handed you %s for your job, and you have just now paid them %d coins for it: it's done and "
                "paid, this moment; thank them, and don't ask for money" % (self.items_text(t["requires"]), pay))

    def job_rate(self, item):
        """A thing one of your jobs asks for, bought outright for less than the job pays (3 coins an ore, 15 for the
        job's 3): the true why, for the model to say if asked (s2_p16, p21: 'you said fifteen, now it's nine?')."""
        line = (getattr(self, "cur_line", "") or "").lower()
        for t in self.jobs:
            n = t["requires"].get(item)
            pay = t.get("reward", {}).get("coin")
            # only when the line is about the difference: given unasked beside a price, the model blended the two
            # ("for the job I pay 3 coins each for the lot", bake-off attribution 11-30; players flagged it on 11-29)
            asked_why = re.search(r"\b(?:why|how come|differ\w*|job|lot|but you said|you said|earlier|instead|before|"
                                  r"one at a time|singly|each|apiece)\b", line) \
                or str(pay) in re.findall(r"\d+", digits(line))
            # or a job for it is open between you: then the job's pay is part of any talk of that thing's price (left out,
            # "what do you pay for those 3 ore?" with the job agreed got "3 coins each": paired rounds rf_*, 11-30)
            if n and pay and pay > n * self.pay_price(item) and (asked_why or item in self.job_items()):
                # the reason only to a real why ("why is the job more?", "but you said 15"): given with every mention,
                # the writer recited it as a rule ('that pays more because it is work I need done, the whole lot',
                # tcc_p16/p19, tch_p18: a slip each time)
                why = re.search(r"\b(?:why|how come|differ\w*|but you said|you said|instead|cheaper|more than|less than|"
                                r"one at a time|singly|apiece)\b", line) \
                    or str(pay) in re.findall(r"\d+", digits(line))
                return ("; your job asks for %s and pays %d coins for the lot%s" % (
                    self.items_text({item: n}), pay,
                    ": that pays more because it is work you need done; one bought outright is your usual price. "
                    "Say that in your own words" if why else ""))
        return ""

    def typed_give(self, content, line):
        if self.own_promise(line):
            return self.own_promise(line)  # 'I'll be back tomorrow with a dozen cookies': nothing given today (nsa_p20)
        if OWN_LATER.search(line) and not re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b", line.lower()):
            # said for later, with no time named ("I'll remember to bring a whole basket of them!", btd_p22: thanked for a
            # basket nobody gave): nothing is handed over now
            return ("they say they'll bring or give you something later; nothing is handed over now: take it the way you "
                    "would, and promise nothing in return")
        item, qty = self.find_item(content, line)
        last_player = next((t for who, t in reversed(self.history) if who == "player"), "")
        m_ = re.search(r"\b(?:leave|give|gift|bring|brought|made|carved|offer)\b(?:\s+(?:you|u))?\s+(?:this|that|a|an|my|the|these|some)\s+((?:[a-z']+\s+){0,2}[a-z']+)", line.lower())
        named_thing = m_.group(1) if m_ and not re.fullmatch(r"(?:one|it|them|some|this|that)", m_.group(1)) else ""
        if item and named_thing and self.v.world.item_in(named_thing)[0] is None:
            item = None  # "leave this little oak fox with you": the line names its own thing; not the loaf said before
        if item and not (self.v.world.item_in(line)[0] == item or item in self.v.world.items_named(line + " " + last_player)):
            # "I'd love to leave this little oak fox with you": a thing the game doesn't carry, not one from their
            # pack the line never named (it had taken a loaf of bread)
            what = re.sub(r"^\W*(?:a|an|the|this|that|my|some)\s+", "", content or "", flags=re.I) or "something of their own"
            return ("they give you %s, a thing of their own (not anything from their pack): take it gladly and thank "
                    "them in your own way; nothing from the game changes hands" % what)
        if re.search(r"\bkeep (?:it|them|that|those|the rest)\b", line.lower()):
            # "keep it for supper anyway": what was handed already; nothing more moves
            return "they tell you to keep what they already gave you: thank them; nothing more changes hands"
        o = self.st["offer"]
        if o and o["type"] == "gift" and (item in (None, o["item"])) and not QUESTION.search(line):
            return self.give()  # "here you go": the gift they offered, as offered
        j = self.st["job"]
        if item and item in self.job_items() and j and j["status"] == "accepted" and not QUESTION.search(line):
            return self.give(item)  # a job's own things handed over are the job, not a gift
        if item and item in self.job_items() and j and j["status"] == "accepted":
            # "I picked up 2 healing herbs! Would you want them right now?" with the job taken: the job's things offered,
            # not a gift (feel_blind12: read as a gift, the herbs went unpaid)
            t = self.task(j["id"])
            return ("they offer you the things for your job (%s), the job they said yes to: yes; ask them to hand them "
                    "over, and you pay %d coins when they do (nothing has changed hands yet)"
                    % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        m = re.search(r"\b(?:like|want|have|take|give you|giving you|spare you|for you,?)\s+(one|two|three|a couple|\d+)\b(?!\s*coins?)", line.lower())
        if m:  # the count offered, not the count carried ("three loaves ... would you like one": one)
            qty = {"one": 1, "two": 2, "three": 3, "a couple": 2}.get(m.group(1)) or int(m.group(1))
        # handed in the words themselves ("here", "take this", "my gift to you", "have a loaf"); "I brought three
        # loaves" only tells, and "would you like one?" asks
        handed_now = bool(re.search(r"\bhere(?:'s| is| are| you go|,)|\btake (?:it|this|these|them|one)\b|\bmy gift\b|"
                                    r"^\W*(?:here\W+)?have (?:a|one|this|it|some)\b", line.lower()))
        # an offer, said as one or as what they mean to do ("I'd love to give you a loaf as a gift!"), waits for the
        # handover; it had moved the bread at once (round 16)
        # (a question beside a hand-over is about it, not an offer: "Here, one loaf, my gift to you. Did you get it?")
        offered = (QUESTION.search(line) and not handed_now) or (re.search(r"\b(?:you can have|for free|if you (?:want|like)|want one|want some|"
                                                      r"i'?d (?:love|like) to (?:give|leave)|i (?:want|wanna|mean) to give|let me give|"
                                                      r"i'?m (?:going|gonna) to give)\b", line, re.I)
                                            and not HANDOVER.search(line))
        if item and self.v.inv.get(item, 0) >= qty and offered:
            # "would you like one?": an offer, not yet a gift; yes or no is theirs to decide (no need if they have
            # plenty), and a yes waits for the handover ("here you go", or Give), as a deal does
            have = self.st["stock"].get(item, 0)
            score, reason = self.will("gift", item, 0.5 - 0.15 * have)
            nm = self.cat[item]["name"]
            if score < 0:
                return ("they offer you %d %s as a gift; you thank them but say no (%s): nothing changes hands"
                        % (qty, nm, "you have plenty of your own" if have >= 2 else reason))
            self.st["offer"] = {"type": "gift", "item": item, "qty": qty, "cost": 0, "asked_at": len(self.history),
                                "text": "their gift of %s" % self.items_text({item: qty})}
            return ("they offer you %s as a gift; you'd gladly take it: say yes and thank them (they haven't handed it "
                    "over yet)" % self.items_text({item: qty}))
        # a gift handed over in their own words goes now, buttons or not: only the giver loses by it, and waiting for
        # Give while the villager thanked them read as false ("Here, one loaf, my gift to you. Did you get it?" "Yes",
        # nothing moved: blind round nsb_p20, 11-30)
        if item and self.v.inv.get(item, 0) >= qty and self.v.button_deals and not getattr(self, "cur_button", None) and not handed_now:
            self.st["offer"] = {"type": "gift", "item": item, "qty": qty, "cost": 0, "asked_at": len(self.history),
                                "text": "their gift of %s" % self.items_text({item: qty})}
            return ("they want to give you %s as a gift: thank them and take it gladly when they hand it over (nothing "
                    "has changed hands yet)" % self.items_text({item: qty}))
        if item and self.v.inv.get(item, 0) >= qty:
            self.v.inv[item] -= qty
            self.st["stock"][item] = self.st["stock"].get(item, 0) + qty
            what = "%d %s" % (qty, self.cat[item]["name"])
            self.moved, self.received = True, [item]
            self.mem.add_episode("gave", "The traveller gave you %s as a gift." % what, self.v.day)
            return "they just gave you %s as a gift (you have it now): thank them in your own way" % what
        if item:
            return "they say they're giving you %s, but they hand you nothing: you can see they don't have it" % self.cat[item]["name"]
        m = re.search(r"\b(?:leave|give|gift|bring|brought|made|carved|offer)\b(?:\s+(?:you|u))?\s+(?:this|that|a|an|my|the|these|some)\s+((?:[a-z']+\s+){0,2}[a-z']+)", line.lower())
        thing = (m.group(1) if m else re.sub(r"^\W*(?:a|an|the|this|that|my|some)\s+", "", content or "", flags=re.I)).strip()
        thing = re.sub(r"\s+(?:with|for|to|as)$", "", thing)
        if thing and not re.fullmatch(r"(?:it|this|these|them|that|something|one)", thing):
            # "I'd love to leave this little oak fox with you": a thing of their own the game doesn't carry; taken as said
            return ("they give you %s, a thing of their own (not anything from their pack): take it gladly and thank "
                    "them in your own way; nothing from the game changes hands" % thing)
        return "they say they're giving you something, but you see nothing in their hands: say so lightly"

    def job_offer_act(self, does, obj, a, u, line, qty, item, nm, coins):
        """What was done to the job on offer: yes, no, or as for the job itself."""
        st, mem, day = self.st, self.mem, self.v.day
        if does == "yes":
            t = self.task(obj["id"])
            st["job"] = {"id": obj["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % obj["want"], day)
            st["job_offer"] = None
            if (st.get("offer") or {}).get("type") == "job":
                st["offer"] = None
            if all(self.v.inv.get(i, 0) >= n for i, n in t["requires"].items()):
                return ("they said yes to your job and have %s on them: thank them and ask them to hand them over; "
                        "you pay %d coins when they do (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
            return "they said yes to your job: thank them and say plainly what to bring you (%s)" % obj["want"]
        if does == "no":
            st["job_offer"] = None
            if (st.get("offer") or {}).get("type") == "job":
                st["offer"] = None
            mem.add_episode("declined_job", "The traveller turned down your job (%s)." % obj["want"], day)
            st["declined_offer"] = {"id": obj["id"], "want": obj["want"], "day": day, "at": len(self.history)}
            return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                    "to do it anyway)")
        return self.job_act(does, obj, a, u, line, qty, item, nm, coins, kind="job_offer")

    def job_act(self, does, obj, a, u, line, qty, item, nm, coins, kind="job"):
        """What was done to the job (agreed, or on offer): its things handed over, asked about, its pay countered."""
        st = self.st
        if does in ("ask", "talk") and HANDOVER.search(line) \
                and all(self.v.inv.get(i, 0) >= n for i, n in self.task(obj["id"])["requires"].items()):
            # "oh i already have 3 ore on me lol. here" with the job open: the job's things, handed over (ghb_p18: read
            # as a question about the job, and the reply paid out before anything moved)
            return self.give(item if item in self.job_items() else None)
        if does == "ask":
            t = self.task(obj["id"])
            pay = t["reward"].get("coin", 0)
            why = "".join(self.job_rate(i) for i in t["requires"])
            if why and re.search(r"\b(?:why|how come|differ\w*|but only|otherwise)\b", line.lower()):
                return "they ask why the prices differ" + why  # the true why, as the old routing answered it
            self.say_fact("It's %d coins when you've brought %s." % (pay, self.items_text(t["requires"])),
                          PAY="%d coins" % pay, THING=self.items_text(t["requires"]))
            if kind == "job_offer" and st.get("job_offer") and not (st.get("job") and st["job"].get("status") == "accepted"):
                st["offer"] = st["job_offer"]  # the buttons are the job's (gma_p18: Accept sold 1 ore at 3 coins)
            return ("they ask about the job: bring you %s, and you pay %d coins when they do; say it plainly%s%s" % (
                self.items_text(t["requires"]), pay, why, "" if kind == "job" else ", and ask if they'll do it"))
        if does == "counter":
            t = self.task(obj["id"])
            pay = t["reward"].get("coin", 0)
            return ("they want %s coins for your job's %s instead of the %d you pay. The pay is %d: say so plainly%s; "
                    "they can still do it. Nothing has changed hands" % (
                        coins if coins is not None else "other", self.items_text(t["requires"]), pay, pay,
                        "".join(self.job_rate(i) for i in t["requires"])))
        return None

    def gift_act(self, does, obj, a, u, line, qty, item, nm, coins):
        """A yes to the gift on offer takes it (the hand-over)."""
        return self.give() if does == "yes" else None

    # ---- the jobs' stages in decide (DECIDE_STAGES) --------------------------------------------------------------------
    def d_job_offer_pay(self, c):
        o = c.o
        if o and o["type"] == "job" and not o.get("eclipsed") and c.rt0 in ("price", "buy", "sell") and not c.item_said and not c.button:
            # "20 coins?" while a job is on offer: about the job's pay, not a trade
            return ("they ask about the job you offered: bring you %s, and you pay %s; say it plainly and ask if they'll do it"
                    % (o["want"], o["text"].rsplit(" for ", 1)[-1]))
        return None

    def d_job_pay(self, c):
        j, line = self.st["job"], c.line
        if j and j["status"] == "accepted" and not c.button and re.search(r"\b(?:the pay|pay again|my pay|reward|wages?|get paid|what do i get|how much (?:do|will) (?:i|you) (?:get|pay))\b", line.lower()) \
                and not self.v.world.item_in(line)[0]:
            # "what's the pay again?" with a job agreed: the job's pay, not a price
            t = self.task(j["id"])
            pay = t["reward"].get("coin", 0)
            self.say_fact("It's %d coins when you've brought %s." % (pay, self.items_text(t["requires"])), PAY="%d coins" % pay, THING=self.items_text(t["requires"]))
            return "they ask about the pay for the job they agreed to: %d coins, paid when they bring %s; say so" % (pay, self.items_text(t["requires"]))
        return None

    def d_give_button(self, c):
        # buttons, handovers and answers to an open offer come first
        return self.give() if c.button == "give" else None

    def d_hand_job(self, c):
        if c.handing and c.item_said and not c.button and c.item_said in self.job_items():
            return self.give(c.item_said)  # "I brought those two herbs": the job's things, handed over
        return None

    def d_job_things(self, c):
        st, mem, day, line, button, rt0, item_said = self.st, self.mem, self.v.day, c.line, c.button, c.rt0, c.item_said
        o = c.o
        j_ = st["job"]
        buy_ask = self.buy_ask(line)
        # the job's things offered while the job is only on offer: that is taking the job ("I've got the two herbs you
        # asked for, ready for those twenty coins?" had gone to trade, then paid at 2 a herb, round 16)
        pj = self.pending_job()
        if not button and pj and item_said and item_said in self.task(pj["id"])["requires"] \
                and self.v.inv.get(item_said, 0) > 0 and not buy_ask \
                and (rt0 in ("give", "none", "sell") or (consents(line) and not QUESTION.search(line))):
            # a yes to the job with its things in hand ("I have two healing herbs on me. Twenty coins, yes, I'll do
            # it") had been read as buying herbs, and quoted 10 coins for them (s2 p21)
            st["job"] = j_ = {"id": pj["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % pj["want"], day)
            st["job_offer"] = None
            if o and (o["type"] == "job" or o.get("item") == item_said):
                st["offer"] = c.o = o = None
            if not QUESTION.search(line) and not HANDOVER.search(line):
                # taken, with its things in hand: that's the answer, not a trade after it (it went on to quote the herbs)
                t = self.task(pj["id"])
                return ("they said yes to your job and have %s on them: thank them and ask them to hand them over; you "
                        "pay %d coins when they do (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        job_said = j_ and j_["status"] == "accepted" and (
            re.search(r"\b(?:you (?:asked|wanted|needed|need)(?: me)?(?: to bring)?(?: for)?|for (?:the|your) job|your job)\b", line.lower())
            or str(self.task(j_["id"])["reward"].get("coin", -1)) in re.findall(r"\d+", digits(line.lower())))
        if not button and QUESTION.search(line) and item_said in self.job_items() and j_ and j_["status"] == "accepted" \
                and self.v.inv.get(item_said, 0) > 0 and (rt0 in ("give", "none", "sell") or job_said) and not (buy_ask and not job_said):
            # "I've got the 2 herbs, want them now?": the job's things offered; yes, hand them over
            t = self.task(j_["id"])
            return ("they offer the things for your job (%s) now: say yes and ask them to hand them over; you pay %d "
                    "coins when they do, no more (nothing has changed hands yet)" % (self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        if c.handing and not item_said and not button and HANDOVER.search(line):
            # "sure, here they are" names nothing: it completes what is open between you, the sale on the table or the
            # job they agreed to (it had gone out as a gift of one herb)
            j_ = st["job"]
            if (o and o["type"] in ("sell", "gift")) or (j_ and j_["status"] == "accepted" and any(self.v.inv.get(i, 0) for i in self.job_items())):
                return self.give()
        return None

    def d_accept_after_decline(self, c):
        st, mem, day, o = self.st, self.mem, self.v.day, c.o
        dj = st.get("declined_offer")
        if c.button == "accept" and dj and dj["day"] == day and len(self.history) - dj["at"] <= 6 \
                and not (o and o["type"] in ("buy", "sell", "job")) and not (st["job"] and st["job"]["status"] == "accepted"):
            # Accept pressed just after their words were read as a no to the job ("twenty coins for two little leaves?
            # highway robbery, and I'm the one being robbed in my favour!": nsd_p20): the button is what they mean; the
            # job is theirs, and the no is forgotten (it had refused every hand-over after)
            st["declined_offer"] = None
            eps = mem.person()["episodes"]
            if eps and eps[-1]["type"] == "declined_job":
                eps.pop()
            st["job"] = {"id": dj["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % dj["want"], day)
            return ("they take your job after all (you had heard a no in their joke): you're glad; say plainly what to "
                    "bring you (%s)" % dj["want"])
        return None

    def job_answer(self, o, agrees):
        """A plain yes or no to the job on offer (d_offer_answer)."""
        st, mem, day = self.st, self.mem, self.v.day
        st["job_offer"] = None
        if agrees == "yes":
            st["job"] = {"id": o["id"], "status": "accepted", "day": day}
            mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], day)
            return "they said yes to your job: thank them and say plainly what to bring you (%s)" % o["want"]
        mem.add_episode("declined_job", "The traveller turned down your job (%s)." % o["want"], day)
        st["declined_offer"] = {"id": o["id"], "want": o["want"], "day": day, "at": len(self.history)}
        return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                "to do it anyway)")

    def d_why_prices(self, c):
        # "why fifteen for three in the job but three each otherwise?": the true why, from the game (B, owner 2026-11-29)
        line = c.line
        if not c.button and self.asks(line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|one|two|three|four|five|ten|fifteen|twenty)\b", line.lower()):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and (c.item_said in (None, it)):
                        return "they ask why the prices differ" + why
        return None

    # ---- the jobs' stages for an act (ACT_STAGES), and the new requests they own ---------------------------------------
    def a_why_prices(self, c):
        # "why fifteen in the job but three each otherwise?": the true why, whether or not the job is open (the old
        # routing answered it from the jobs; read as talk, the villager said "I did not say fifteen")
        if self.asks(c.line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|fifteen|twenty|three|five)\b", c.low):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and c.item in (None, it):
                        return "they ask why the prices differ" + why
        return None

    def a_sale_is_job(self, c):
        # a sale of exactly what an open job asks for, with the job's pay or a plain yes, is the job taken ("fifteen
        # coins then, deal" with the ore job open had been read as selling the ore at 3 each)
        a, pj = c.a, self.pending_job()
        if c.does == "new" and a.get("kind") == "sell" and pj and c.item in self.task(pj["id"])["requires"]:
            pay = self.task(pj["id"])["reward"].get("coin", 0)
            if (c.coins == pay or str(pay) in re.findall(r"\d+", digits(c.low))) or consents(c.line):
                return self.act_note(dict(a, does="yes", item=None), ("job_offer", pj), c.u, c.line)
        return None

    def a_work_offered(self, c):
        if c.does == "talk" and c.r0["type"] == "work" and re.search(r"\b(?:help|work|job|hand|chores?|tasks?|errands?)\b", c.low) \
                and any(self.is_ask(s_) or re.search(r"\b(?:you|u|ya)\b", s_, re.I) for s_ in self.sentences(c.line)):
            # (with an ask or offer to them in the line, "Do you need anything done? I work for cheese and coins": "He
            # sent me over with a few errands" only told of their own errands and was offered the job, btd_p22)
            # "if you need any help around the village let me know!": an offer to work, read as talk by the reader
            # (feel_blind1126 'herbs handed over'); the step-1 reading had it right
            return self.offer_job()
        return None

    def new_work(self, c):
        return self.offer_job()

    def new_gift(self, c):
        a, line = c.a, c.line
        if not FREE_SIGN.search(line) and self.asked_price(line) is not None and re.search(r"\bcoins?\b|\bprice\b|\bpay\b", c.low):
            # a gift has no price: "I've got three in my bag already... Fifteen coins for it, yes?" read as a gift had
            # taken the ore for nothing and every recall after told it so (nsf_p20: 6 wrong replies from it)
            return self.act_note(dict(a, kind="sell", coins=a.get("coins") or self.asked_price(line)), c.rec, c.u, line)
        return self.typed_give(c.content or c.u["request"].get("content", ""), line)
