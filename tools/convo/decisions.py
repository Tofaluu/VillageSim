"""What the game decides a line does (the note for the writer): the routing over the other parts."""
from convo.common import *  # noqa: F401,F403


class DecisionsMixin:
    # ------------------------------------------------------------ 2. decide: code, from what was understood
    def decide(self, u, line, button=None):
        """Returns the note for the reply ('what just happened'), or ''. Every game change happens here."""
        day, mem, st, inv = self.v.day, self.mem, self.st, self.v.inv
        o = st["offer"]
        rt0 = u["request"]["type"]
        if o:  # an offer lapses after three lines about something else (asking about it keeps it open)
            o["idle"] = 0 if u["kind"] in ("question", "confused", "answer") or u["agrees"] != "none" else o.get("idle", 0) + 1
            if o["idle"] >= 3:
                st["offer"] = o = None
        item_said = self.v.world.item_in(line)[0]
        if o and not button and (rt0 in ("pass_message", "keep_secret", "accompany", "other") or
                                 (rt0 in ("buy", "sell", "price") and item_said and not self.names_offer(o, line))):
            o["eclipsed"] = True  # the talk moved on to another ask: a later "yep" answers that, not this offer
        if o and o["type"] == "job" and not o.get("eclipsed") and rt0 in ("price", "buy", "sell") and not item_said and not button:
            # "20 coins?" while a job is on offer: about the job's pay, not a trade
            return ("they ask about the job you offered: bring you %s, and you pay %s; say it plainly and ask if they'll do it"
                    % (o["want"], o["text"].rsplit(" for ", 1)[-1]))
        j = st["job"]
        if j and j["status"] == "accepted" and not button and re.search(r"\b(?:the pay|pay again|my pay|reward|wages?|get paid|what do i get|how much (?:do|will) (?:i|you) (?:get|pay))\b", line.lower()) \
                and not self.v.world.item_in(line)[0]:
            # "what's the pay again?" with a job agreed: the job's pay, not a price
            t = self.task(j["id"])
            pay = t["reward"].get("coin", 0)
            self.say_fact("It's %d coins when you've brought %s." % (pay, self.items_text(t["requires"])), PAY="%d coins" % pay, THING=self.items_text(t["requires"]))
            return "they ask about the pay for the job they agreed to: %d coins, paid when they bring %s; say so" % (pay, self.items_text(t["requires"]))
        # buttons, handovers and answers to an open offer come first
        if button == "give":
            return self.give()
        asked = self.asked_price(line)
        if not button and COMPLAINT.search(line) and mem.person()["episodes"] and rt0 not in ("work",):
            return self.past_dealings(line)  # "you owe me 2 more", "give one loaf back": what really happened; nothing moves
        if o and o["type"] in ("buy", "sell") and asked is not None and not button and consents(line) \
                and asked in (o["cost"], o["cost"] // max(1, o["qty"])) and item_said in (None, o["item"]):
            st["offer"] = None  # "deal, 2 coins" to the 2-coin sale on the table: the yes, in its own numbers
            return self.trade_done(o)
        if o and o["type"] in ("buy", "sell") and not o.get("eclipsed") and not button and asked is not None \
                and asked not in (o["cost"], o["cost"] // max(1, o["qty"])) and item_said in (None, o["item"]):
            # "two coins?! give me 6": a counter to the deal on the table; the game's price stands, the deal stays open
            o["idle"] = 0
            terms = (self.items_text({o["item"]: o["qty"]}), self.price_text(o))
            # the same whole clause as the offer, the right way round ("I'm selling one iron ore" when buying it)
            self.say_fact("My price is %s for %s. Do we have a deal?" % (terms[1], terms[0]), TERMS=self.offer_terms(o))
            return ("they want %d coins instead, for the deal on the table (you offered %s). Your price stands: say it "
                    "plainly in your own manner (it is your usual price, the same for anyone) and ask if they'll take it; nothing has "
                    "changed hands%s" % (asked, o["text"], self.job_rate(o["item"]) if o["type"] == "sell" else ""))
        things = self.v.world.items_named(line)
        if len(things) >= 2 and not button and rt0 in ("give", "sell", "buy", "price", "none") and self.goods_for_goods(line, things) \
                and not TYPED_TRADE:
            return self.menu_pointer("trade")  # a swap is trade talk too: the menu (owner, 12-03)
        if len(things) >= 2 and not button and rt0 in ("give", "sell", "buy", "price", "none") and self.goods_for_goods(line, things):
            # goods for goods: not done; each thing gets the one price that fits it, from the game: what is theirs
            # ("my bread", "give you my ore") what you'd pay; what they want, what you sell it for (round 11: given
            # both of the herb's prices, the model said the wrong one)
            low = norm(line)
            theirs = {i for i in things if any(re.search(r"\b(?:my|give (?:you|u))\s+(?:\w+\s+){0,3}?%s\b|\bof my %s\b" % (re.escape(a), re.escape(a)), low)
                                               for a in [self.cat[i]["name"]] + self.cat[i].get("aliases", []))}
            parts = []
            for i in things:
                nm_ = self.cat[i]["name"]
                if i in theirs or (not theirs and i not in self.sells):
                    parts.append("for %s you'd pay %d coins each" % (nm_, self.pay_price(i)) if i in self.buys else "you don't buy %s" % nm_)
                else:
                    parts.append("%s costs %d coins each" % (nm_, self.price(i)) if i in self.sells else "you don't sell %s" % nm_)
            terms = "; ".join(parts)
            self.say_fact("I don't swap goods, only coins. %s." % (terms[0].upper() + terms[1:]), WARES=terms)
            return ("they offer to swap %s; you don't swap goods, only sell for coins and buy for coins. The prices: %s. "
                    "Nothing changes hands" % (" and ".join(self.cat[i]["name"] for i in things), terms))
        open_deal = bool(o and o["type"] in ("buy", "sell") and not o.get("eclipsed"))
        if rt0 in ("give", "sell") and asked is not None and not button and not (open_deal and item_said in (None, o["item"])):
            # "got 3 right here. 18 coins": a price named is an offer to sell, never a gift
            item, qty = self.find_item(u["request"]["content"], line)
            if item and item in self.job_items():
                t = self.task((st["job"] or {}).get("id") if st["job"] and st["job"]["status"] == "accepted" else self.pending_job()["id"])
                pay = t["reward"].get("coin", 0)
                if asked != pay:
                    return ("they want %d coins for your job's %s instead of the %d you pay. The pay is %d: say so plainly; "
                            "they can still do it. Nothing has changed hands" % (asked, self.items_text(t["requires"]), pay, pay))
                return self.give(item)  # the job's things, not a quote on the table for something else
            if item:
                return self.trade("sell", self.v.world.item_names[item] if not qty else "%d %s" % (qty, self.v.world.item_names[item]), line, asked)
        handing = rt0 == "give" or (u["kind"] in ("statement", "answer", "request", "question") and self.tells(line, HANDOVER))  # "would you want them?" offers; it does not hand over
        if handing and item_said and not button:
            if o and o["type"] == "sell" and o["item"] == item_said and (asked is None or asked in (o["cost"], o["cost"] // max(1, o["qty"]))):
                return self.give()  # "here's the two lumps" after agreeing a price: the sale
            if item_said in self.job_items():
                return self.give(item_said)  # "I brought those two herbs": the job's things, handed over
        j_ = st["job"]
        # asking whether or how they buy the thing ("do you buy iron ore too, one at a time?", "what would you pay for
        # one?") is a question about trade, not the job's things offered: it goes to trade (the job-rate question had
        # become "Aye. Hand them over now.")
        buy_ask = QUESTION.search(line) and re.search(
            r"\b(?:do|would|will|could|can) (?:you|u|ya) (?:also )?(?:buy|take|pay)\b|\bwhat (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|"
            r"\bhow much (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|\bone at a time\b|\bsingly\b", line.lower())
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
                st["offer"] = o = None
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
        if handing and not item_said and not button and HANDOVER.search(line):
            # "sure, here they are" names nothing: it completes what is open between you, the sale on the table or the
            # job they agreed to (it had gone out as a gift of one herb)
            j_ = st["job"]
            if (o and o["type"] in ("sell", "gift")) or (j_ and j_["status"] == "accepted" and any(self.v.inv.get(i, 0) for i in self.job_items())):
                return self.give()
        agrees = u["agrees"] if not button else {"accept": "yes", "decline": "no"}.get(button, "none")
        dj = st.get("declined_offer")
        if button == "accept" and dj and dj["day"] == day and len(self.history) - dj["at"] <= 6 \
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
        named = item_said or re.search(r"\b(\d+|one|two|three|four|five|six)\b", line.lower())
        if o and o["type"] in ("buy", "sell") and rt0 in ("buy", "sell") and named and not button and not self.names_offer(o, line):
            agrees = "none"  # "I'll take two" after a quote for five: a new ask, quoted again ("yeah deal" is a yes)
        if o and o.get("eclipsed") and agrees != "none" and not button and not self.names_offer(o, line):
            agrees = "none"  # "yep thats right" to the villager's last question, not to the ore sale three lines back
        if o and agrees != "none" and not button and o["type"] in ("buy", "sell") and asked is not None \
                and asked not in (o["cost"], o["cost"] // max(1, o["qty"])):
            agrees = "none"  # "ok deal, 1 pair for 8 coins" while charcoal at 4 was on the table: a new ask (a counter, quoted again)
        if o and agrees == "yes" and not button and not consents(line):
            agrees = "none"  # "two coins?! fine..." or "wait, EACH?": talk about the deal, not a yes; the terms are said again
            if o["type"] in ("buy", "sell") and (u["request"]["type"] not in ("buy", "sell", "price") or item_said is None or self.names_offer(o, line)):
                self.say_fact("It's %s for %s, no other price. Do we have a deal?" % (self.items_text({o["item"]: o["qty"]}), self.price_text(o)),
                              THING=self.items_text({o["item"]: o["qty"]}), PRICE=self.price_text(o))
                return ("they're talking about the deal on the table, but haven't plainly agreed to it: you offered %s, and "
                        "nothing has changed hands yet. Say the terms plainly and ask if they agree" % o["text"])
        if o and agrees == "yes" and not button and o["type"] in ("buy", "sell") and item_said and item_said != o["item"]:
            agrees = "none"  # "deal!! one herb for five" while bread was quoted: a new ask for the herb
        if o and agrees in ("yes", "no") and o["type"] != "gift":  # a gift waits for the handover, not a yes
            st["offer"] = None
            if o["type"] == "job":
                st["job_offer"] = None
                if agrees == "yes":
                    st["job"] = {"id": o["id"], "status": "accepted", "day": day}
                    mem.add_episode("agreed_job", "The traveller agreed to bring you %s." % o["want"], day)
                    return "they said yes to your job: thank them and say plainly what to bring you (%s)" % o["want"]
                mem.add_episode("declined_job", "The traveller turned down your job (%s)." % o["want"], day)
                st["declined_offer"] = {"id": o["id"], "want": o["want"], "day": day, "at": len(self.history)}
                return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                        "to do it anyway)")
            if o["type"] in ("buy", "sell"):
                if agrees == "no":  # who keeps what, said: left out, it was "I'll keep the bread" of their bread
                    self.declined = o
                    nm_ = self.cat[o["item"]]["name"]
                    keep = ("they keep their coins, and you keep your %s" % nm_) if o["type"] == "buy" else                         ("they keep their %s, and you keep your coins" % nm_)
                    return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
                return self.trade_done(o)
        r = u["request"]
        rt = r["type"]
        if rt == "work":
            return self.offer_job()
        if rt in ("buy", "sell", "price", "give") and o and o["type"] in ("buy", "sell") and not o.get("eclipsed") and not button \
                and item_said is None and (asked is not None or not re.search(r"\b(?:\d+|one|two|three|four|five|six)\b", line.lower())) \
                and re.search(r"\b(?:deal|price|coins?|buy|sell|take|it|that|those|them|offer|cost|each|pay|worth|cheaper)\b", line.lower()):
            # "wait, 2 coins EACH?" with the deal on the table and no new thing or count: about that deal, said again as it is
            terms = (self.items_text({o["item"]: o["qty"]}), self.price_text(o))
            self.say_fact("It's %s for %s. Do we have a deal?" % (terms[0], terms[1]), THING=terms[0], PRICE=terms[1])
            return ("they ask about the deal on the table: you offered %s. Say the terms plainly and ask if they agree; "
                    "nothing has changed hands" % o["text"])
        if rt in ("buy", "sell") and consents(line) and not QUESTION.search(line):
            # "yes, I'll take the bundle of nails for two coins!": the game's own price, and a plain yes: quoted and
            # agreed in one line, so done (it had quoted it back and asked again)
            note = self.trade(rt, r["content"], line, self.asked_price(line))
            o2 = st["offer"]
            said = self.asked_price(line)
            if o2 and o2["type"] in ("buy", "sell") and said is not None and said in (o2["cost"], o2["cost"] // max(1, o2["qty"])):
                st["offer"] = None
                del self.facts[:]
                return self.trade_done(o2)
            return note
        # "do you buy iron ore too?", a thing named and asked whether they buy it: a price question whatever the model
        # read (it came back as nothing to decide, and the reply made up "I buy iron ore near the village gate")
        if rt == "none" and buy_ask and item_said and not button:
            rt, r = "price", dict(r, type="price", content=self.v.world.item_names[item_said])
        # a thing named with a price ("ok, 1 charcoal for 4 coins") is a deal, its way set by who has what (the trade
        # rules), whatever the model read (it came back as nothing, and the sale was never set up: feel_blind3)
        if rt == "none" and item_said and self.asked_price(line) is not None and not button:
            rt, r = "price", dict(r, type="price", content=line)
        # "why fifteen for three in the job but three each otherwise?": the true why, from the game (B, owner 2026-11-29)
        if not button and self.asks(line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|one|two|three|four|five|ten|fifteen|twenty)\b", line.lower()):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and (item_said in (None, it)):
                        return "they ask why the prices differ" + why
        if rt in ("buy", "sell", "price"):
            return self.trade(rt, r["content"], line, self.asked_price(line))
        if rt == "give" and (HANDOVER.search(line) or GIFT_SIGN.search(line)):
            return self.typed_give(r["content"], line)
        return self.decide_talk(u, line, r, rt, item_said)

    def decide_acts(self, items, acts, u, line):
        """Each act the reading found (dialogue_state), decided by the game's own handlers, in the line's order; the
        notes joined as the old routing joined a line's parts. A deal moves only through these handlers, which hold
        it to may_move (a plain yes, a hand-over or a button)."""
        st = self.st
        notes, touched = [], False
        before, self.offers_made = st.get("offer"), []
        for a in acts[:3]:
            rec = items[a["item"] - 1][1] if a.get("item") else None
            touched |= bool(rec and rec[0] == "quote")
            n = self.act_note(a, rec, u, line)
            if n and n not in notes:
                notes.append(n)
                if st.get("offer") is not before and st.get("offer") is not None and st["offer"] not in self.offers_made:
                    self.offers_made.append(st["offer"])
        if self.offers_made and st.get("offer") is not self.offers_made[0]:
            st["offer"] = self.offers_made[0]  # until the reply says which (stated_offer, after the reply)
        o = st.get("offer")
        if o and not touched and o["type"] in ("buy", "sell"):  # a quote nobody answers lapses after three lines
            o["idle"] = o.get("idle", 0) + 1
            if o["idle"] >= 3:
                st["offer"] = None
        return "; and also: ".join(notes)

    def act_note(self, a, rec, u, line):
        st, mem, day, w = self.st, self.mem, self.v.day, self.v.world
        kind, obj = rec if rec else (None, None)
        does = a["does"]
        item = w.item_in(a.get("thing") or "")[0] or w.item_in(line)[0]
        nm = self.cat[item]["name"] if item else ""
        qty = a.get("qty")
        content = ("%d %s" % (qty, nm) if qty else nm) if item else (a.get("thing") or "")
        coins = a.get("coins")
        none_r = {"type": "none", "target": "", "content": ""}
        low = line.lower()
        r0 = u["request"]
        # what the reading has no act for, the step-1 reading still decides: a secret, a part to play, word carried from
        # the other villager (whole suite with the reader on, 11-30: these went noteless)
        if r0["type"] in ("keep_secret", "other") or u.get("carried_from") or SECRET_SIGN.search(line):
            if does in ("talk", "new", "ask_past") and not (does == "new" and a.get("kind") in ("buy", "sell", "work", "gift")):
                return self.decide_talk(u, line, r0, r0["type"], item)
        if re.search(r"\b(?:borrow|lend|loan)\b", low) and re.search(r"\bcoins?|money|gold\b", low) and does in ("new", "talk", "ask"):
            # "Can I borrow 10 coins until tomorrow?": the game has no lending (nsc_p20: read as a walk, then as a message)
            return "they ask to borrow coins: you don't lend money; say no in your own way; nothing changes hands"
        # where a thing is found: the thing named, else the job's or the quote's thing the line points to ("them")
        src = item
        if not src and re.search(r"\b(?:them|it|those|these|they)\b", low):
            if rec and rec[0] in ("job_offer", "job"):
                src = next(iter(self.task(rec[1]["id"])["requires"]), None)
            elif rec and rec[0] == "quote":
                src = rec[1].get("item")
            else:
                src = next(iter(self.job_items()), None)
        wn = self.where_to_get(src, line)
        if wn:
            return wn
        # "why fifteen in the job but three each otherwise?": the true why, whether or not the job is open (the old
        # routing answered it from the jobs; read as talk, the villager said "I did not say fifteen")
        if self.asks(line, r"\b(?:why|how come|what'?s the difference)\b") \
                and re.search(r"\b(?:job|each|price|pay|coins?|\d+|fifteen|twenty|three|five)\b", low):
            for t in self.jobs:
                for it in t["requires"]:
                    why = self.job_rate(it)
                    if why and item in (None, it):
                        return "they ask why the prices differ" + why
        # goods for goods, and buying their own thing back, by the game's own rules (they read the direction from who
        # has what: "buy this charcoal back?" is them selling; "my ore and 5 coins for the dagger" is a swap)
        things = w.items_named(line)
        if does in ("new", "counter", "cancel") and len(things) >= 2 and self.goods_for_goods(line, things):
            return self.decide(u, line)
        if does in ("new", "cancel") and re.search(r"\bbuy (?:this|these|that|those|it|them|my)\b[^.?!]{0,25}\bback\b|\bbuy back\b", low) and item:
            return self.trade("sell", content, line, coins)
        # a sale of exactly what an open job asks for, with the job's pay or a plain yes, is the job taken ("fifteen
        # coins then, deal" with the ore job open had been read as selling the ore at 3 each)
        pj = self.pending_job()
        if does == "new" and a.get("kind") == "sell" and pj and item in self.task(pj["id"])["requires"]:
            pay = self.task(pj["id"])["reward"].get("coin", 0)
            if (coins == pay or str(pay) in re.findall(r"\d+", digits(low))) or consents(line):
                return self.act_note(dict(a, does="yes", item=None), ("job_offer", pj), u, line)
        if does == "yes":
            if kind == "quote":
                st["offer"] = obj
                return self.trade_done(obj)
            if kind == "job_offer":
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
            if kind == "gift":
                return self.give()
        if does == "no":
            if kind == "quote":
                st["offer"] = None
                self.declined = obj
                nm_ = self.cat[obj["item"]]["name"]
                keep = ("they keep their coins, and you keep your %s" % nm_) if obj["type"] == "buy" else \
                    ("they keep their %s, and you keep your coins" % nm_)
                return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
            if kind == "job_offer":
                st["job_offer"] = None
                if (st.get("offer") or {}).get("type") == "job":
                    st["offer"] = None
                mem.add_episode("declined_job", "The traveller turned down your job (%s)." % obj["want"], day)
                st["declined_offer"] = {"id": obj["id"], "want": obj["want"], "day": day, "at": len(self.history)}
                return ("they said no to your job: that is fine with you; let it go (don't ask again, and don't tell them "
                        "to do it anyway)")
        if does in ("ask", "talk") and rec and rec[0] in ("job", "job_offer") and HANDOVER.search(line)                 and all(self.v.inv.get(i, 0) >= n for i, n in self.task(obj["id"])["requires"].items()):
            # "oh i already have 3 ore on me lol. here" with the job open: the job's things, handed over (ghb_p18: read
            # as a question about the job, and the reply paid out before anything moved)
            does = "hand_over"
        if does == "ask":
            if kind == "quote" and not qty:  # the count in the words when the reading left it out ("the 5 nails")
                cw = w.item_in(line)[1]
                qty = int(cw) if cw.isdigit() else COUNT_WORDS.get(cw)
            if kind == "quote" and qty and qty != obj["qty"] and item in (None, obj["item"]):
                # "What about the 5 nails?" with 1 quoted: a new count, quoted again (gha_p20: the 1 was said again)
                return self.trade("buy" if obj["type"] == "buy" else "sell", "%d %s" % (qty, self.cat[obj["item"]]["name"]), line, coins)
            if kind == "quote":
                terms = (self.items_text({obj["item"]: obj["qty"]}), self.price_text(obj))
                self.say_fact("It's %s for %s. Do we have a deal?" % terms, THING=terms[0], PRICE=terms[1])
                return ("they ask about the deal on the table: you offered %s. Say the terms plainly and ask if they "
                        "agree; nothing has changed hands" % obj["text"])
            if kind in ("job_offer", "job"):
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
            if kind == "quote":
                direction = "buy" if obj["type"] == "buy" else "sell"
                thing = nm or self.cat[obj["item"]]["name"]
                return self.trade(direction, "%d %s" % (qty or obj["qty"], thing), line, coins)
            if kind in ("job_offer", "job"):
                t = self.task(obj["id"])
                pay = t["reward"].get("coin", 0)
                return ("they want %s coins for your job's %s instead of the %d you pay. The pay is %d: say so plainly%s; "
                        "they can still do it. Nothing has changed hands" % (
                            coins if coins is not None else "other", self.items_text(t["requires"]), pay, pay,
                            "".join(self.job_rate(i) for i in t["requires"])))
        if does == "hand_over":
            return self.give(item if item in self.job_items() else None)
        if does == "cancel" and kind in ("message_out", "plan"):
            # a cancel aimed at a message or a plan is no deal undone: "no, tell him my name's thomas" says again what to
            # tell (feel_cases: read as a cancel, it got 'there are no deals between us'); only a real take-back drops it
            if re.search(r"\b(?:don'?t|never ?mind|forget (?:it|that|about)|no need|call (?:it|that) off|cancel)\b", low):
                obj["state"] = "dropped"
                return ("they take back what they asked (%s): that's fine with you; you won't %s: say so briefly"
                        % ("the message for %s" % obj["to_whom"] if kind == "message_out" else "the plan",
                           "pass it on" if kind == "message_out" else "go"))
            if kind == "message_out":
                r = r0 if r0["type"] == "pass_message" else {"type": "pass_message", "target": obj["to_whom"], "content": ""}
                return self.decide_talk(u, line, r, "pass_message", item)
            return self.decide_talk(u, line, none_r, "none", item)
        if does == "cancel" and not (item or re.search(r"\b(?:back|refund|return|undo|trades?|traded|bought|buy|sold|sell|"
                                                       r"paid|pay|deals?|coins?|money|gave|give)\b", low)):
            # a take-back with nothing open and no exchange in it is talk ("No, I promised I'd come tomorrow morning,
            # and here I am" had the deals recited as if undone, tcb_p19)
            return self.decide_talk(u, line, none_r, "none", item)
        if does == "cancel":
            return self.past_dealings(line) + ("; a deal done stays done (you don't take things back or give coins back): "
                                               "say so kindly, and say plainly what really happened")
        if does == "new":
            k = a.get("kind")
            if k in ("buy", "sell"):
                if k == "sell":
                    # the reading takes offers of a thing for a sale ("i got 3 bread, want one? free", "u want some
                    # bread tho? take one"), and the price was quoted (nsa_p18, nsa_p20, nsb_p20: 7 lines). The sentence
                    # with the thing decides: free is a gift; "u got bread?" asks what you have; only telling what
                    # they carry ("I have iron ore in my bag") offers nothing
                    thing_w = [w_ for w_ in words(a.get("thing") or nm or "") if len(w_) > 2]
                    sents = re.findall(r"[^.!?]+[.!?]*", line)
                    sent = next((s_ for s_ in sents if thing_w and set(thing_w) & set(words(s_))), line)
                    if FREE_SIGN.search(line) and not re.search(r"\b(?:coins?|price|pay)\b", sent, re.I):
                        return self.typed_give(content, line)
                    if w.person_in(sent, exclude=self.vid) and re.search(r"\b(?:gave|paid|bought|sold|traded|got)\b", sent, re.I) \
                            and not QUESTION.search(sent):
                        # an exchange with someone else, told ("Maren gave me 20 coins for two healing herbs"): news,
                        # not an offer to you (it was quoted as 'you don't buy healing herbs', feel_sonnet1)
                        return self.decide_talk(u, line, none_r, "none", item)
                    if QUESTION.search(sent) and re.search(r"\b(?:u|you|ya) (?:got|have|sell|selling)\b", sent, re.I):
                        k = "buy"  # "k. u got bread?": they ask what you have
                    elif not (QUESTION.search(sent) or SALE_SIGN.search(sent)):
                        if item and any(item in t["requires"] for t in self.jobs):
                            # "i got some healing herbs in my pack" to the one whose job wants them: the job, offered
                            return self.offer_job()
                        return self.decide_talk(u, line, none_r, "none", item)
                if not item and not (a.get("thing") or "").strip():
                    return "they want to %s something, but it isn't clear what: ask what" % k
                # a thing not in the game goes through trade too, which says plainly you don't have it; a question
                # about it is a price ask ("two herbs, what do you want for them?"), as the old routing read it
                return self.trade("price" if QUESTION.search(line) and k == "buy" else k, content, line, coins)
            if k == "work":
                return self.offer_job()
            if k == "gift" and not FREE_SIGN.search(line) and self.asked_price(line) is not None \
                    and re.search(r"\bcoins?\b|\bprice\b|\bpay\b", low):
                # a gift has no price: "I've got three in my bag already... Fifteen coins for it, yes?" read as a gift had
                # taken the ore for nothing and every recall after told it so (nsf_p20: 6 wrong replies from it)
                return self.act_note(dict(a, kind="sell", coins=a.get("coins") or self.asked_price(line)), rec, u, line)
            if k == "gift":
                return self.typed_give(content or u["request"].get("content", ""), line)
            if k == "message" and u["request"]["type"] != "pass_message" and not re.search(
                    r"\b(?:tell|told|pass|let (?:him|her|them|\w+) know|message|word|say to|send|carry|relay|mention|ask (?:him|her))\b", low):
                return self.decide_talk(u, line, none_r, "none", item)  # no word to carry in it: no message
            if k == "message":
                r = u["request"] if u["request"]["type"] == "pass_message" else None
                if not r:
                    who = w.person_in(line, exclude=self.vid)
                    r = {"type": "pass_message", "target": w.name(who) if who else "", "content": ""}
                return self.decide_talk(u, line, r, "pass_message", item)
            if k in ("buy", "sell") and self.own_promise(line) and not re.search(r"\b(?:coins?|price|pay|cost|how much|\d+)\b", low):
                return self.own_promise(line)  # "ill bring u more herbs tmrw if u want them": no sale now (nsd_p18)
            if k == "plan" and not self.proposes(line) and not self.meet_place(line):
                # a meeting needs an ask to meet or go along, or a place: "Can I borrow 10 coins until tomorrow? I'll pay
                # you back 12" had become a walk to the square (nsc_p20); their own plan, or just talk
                return self.own_promise(line) or self.decide_talk(u, line, none_r, "none", item)
            if k == "plan":
                place = next((p_["names"][0] for p_ in self.v.life["places"].values() if p_.get("names")
                              and any(n_ in line.lower() for n_ in p_["names"])), "here")
                r = u["request"] if u["request"]["type"] == "accompany" else {"type": "accompany", "target": place, "content": ""}
                return self.decide_talk(u, line, r, "accompany", item)
        if does == "talk" and r0["type"] == "work" and re.search(r"\b(?:help|work|job|hand|chores?|tasks?|errands?)\b", low) \
                and any(self.is_ask(s_) or re.search(r"\b(?:you|u|ya)\b", s_, re.I) for s_ in self.sentences(line)):
            # (with an ask or offer to them in the line, "Do you need anything done? I work for cheese and coins": "He
            # sent me over with a few errands" only told of their own errands and was offered the job, btd_p22)
            # "if you need any help around the village let me know!": an offer to work, read as talk by the reader
            # (feel_blind1126 'herbs handed over'); the step-1 reading had it right
            return self.offer_job()
        # "what have i bought from u so far": the deals, from the records (ghb_p18: no note, and the villager denied
        # the nails and charcoal sold the same day)
        # the deal words must be in a sentence that asks, about you and them: "Maren gave me 20 coins for two herbs. Do
        # you remember where I said I came from?" is no question about deals with you (feel_sonnet1, 'we've made no
        # deals'), and "Those nails you sold me worked wonders! Did Maren stop by?" asks nothing of the deals (bta_p15)
        ask_ = self.asking_part(line)
        asking = self.about_us(ask_) if ask_ else ""
        deal_words = re.search(r"\b(?:bought|sold|buy|sell|paid|pay|traded|trade|purchases?|deals?|owe)\b", asking)
        past_deal = self.asks_past_deal(line)
        if does == "ask_past" and past_deal and not self.asks(line, ABOUT_ME):
            # a question about what passed between you is answered from the records, always ("who's holding the
            # coins?" was read as one and got no note at all: "check your pockets", tch_p20)
            return self.past_dealings(past_deal)
        if does in ("ask_past", "talk") and past_deal:
            return self.past_dealings(past_deal)  # what they ask of the deals, from the records
        if does == "ask_past" and past_deal and "deals" not in (u.get("recall") or []):
            u.setdefault("recall", []).append("deals")  # answered from the records in other_parts
        return self.decide_talk(u, line, none_r, "none", item)

    def decide_talk(self, u, line, r, rt, item_said):
        """The rest of a line's decision once no deal is in it: a message, a secret, a plan, a question about the past
        or the other villager, a greeting or goodbye. Split from decide (2026-11-30) so the open-record reading
        (dialogue_state) can hand a line's non-deal acts here, unchanged."""
        day, mem = self.v.day, self.mem
        if rt in ("pass_message", "keep_secret") and SECRET_SIGN.search(line) and re.search(r"\b(?:tell|let|pass|message)\b", line[:SECRET_SIGN.search(line).start()].lower()):
            # one line, two asks: "tell Maren X. Also, just between us, Y": the message is only what comes before the
            # secret, and the secret is kept (never passed on as the message)
            cut = SECRET_SIGN.search(line).start()
            before, secret = line[:cut], line[cut:]
            m = re.search(r"\b(?:tell|let)\b\s+(?:her|him|them|[A-Z]?[a-z]+(?:\s+[A-Z][a-z]+)?)\s+(?:know\s+)?(?:that\s+)?(.+?)(?:[.?!]|\balso\b|$)", before, re.I)
            target = r["target"] or self.v.world.name(self.v.world.person_in(before, exclude=self.vid)) if self.v.world.person_in(before, exclude=self.vid) else r["target"]
            from understand import resolve_message
            content = resolve_message(m.group(1).strip(" .,-—"), target, before, self.v.world.pron(target)) if m and target else ""
            sec = re.sub(r"^\W*(?:also,?\s*)?", "", secret).strip()
            self.keep_secret(sec[:200])
            if target and content:
                return self.pass_message(target, content) + "; and they told you something private and asked you to keep it: you will"
            return "they told you something private and asked you to keep it: you will; and they want a message passed, but it isn't clear what: ask"
        if rt == "pass_message" and not (r.get("content") or "").strip() and not re.search(r"\\b(?:tell|let (?:him|her|them|\\w+) know|pass (?:it |this |that )?(?:on|along)|give (?:him|her|them)|say (?:to|hi|hello)|send|ask (?:him|her|them|\\w+))\\b", line, re.I):
            # read as a message, with nothing said to pass on and no ask to tell anyone: no message. "Did you see Maren
            # since yesterday?" had become "what did you want me to tell Maren?" (bta_p15)
            rt = "none"
        if rt == "pass_message":
            return self.pass_message(r["target"], r["content"])
        if rt == "keep_secret":
            return self.keep_secret(r["content"])
        brought = self.word_from(line)
        if rt == "none" and brought and not u.get("carried_from"):
            return brought
        if rt == "none":
            sent = self.sent_word_note(line)
            if sent:
                return sent
            if any(("?" in s_ or QUESTION.search(s_)) and re.search(
                    r"\b(?:promise|promised|agreed|arranged|planned|(?:said|say|told you) (?:i'?d|i would|i'?ll|we'?d|we would))\b", s_, re.I)
                    for s_ in re.split(r"(?<=[.!?])\s+", line)):
                return self.plans_said()  # "what did I promise you yesterday?": from the records (their word, your plans)
            prom = self.own_promise(line)  # "I'll swing by tomorrow morning": their word, kept as a record (gma_p19)
            if prom:
                return prom
            if self.carry_offer(line):
                return self.offer_note("")
            sugg = self.carry_suggestion(line)
            if sugg:
                return sugg
        if u.get("carried_from"):
            # "Garrick asked me to let you know he's stuck at the forge": word for you, from them, carried by the player
            m = re.search(r"\b(?:tell|let)\s+you(?:\s+know)?\s+(?:that\s+)?(.+?)(?:[.!?]|$)", line, re.I)
            word = m.group(1).strip() if m else u["meaning"]
            return ("they bring you word from %s: %s. It is news for you, from %s (not a message for you to carry): "
                    "answer it as yourself" % (u["carried_from"], word, u["carried_from"].split()[-1]))
        if rt == "none" and not u.get("carried_from") and any(
                # a visit is to them by its own words ("I'll come by the forge tomorrow", newstyles); a meeting needs them
                # in it ("I'm meeting Maren later" proposes nothing to you)
                (re.search(r"\b(?:come by|come find you|see you|catch you|stop by|drop by)\b", s_.lower())
                 or (re.search(r"\bmeet(?: up)?\b", s_.lower())
                     and (self.is_ask(s_) or re.search(r"\b(?:let'?s|shall we|we|us|you|u)\b", s_.lower()))))
                for s_ in self.sentences(line)) \
                and self.when_said(line) and not u["kind"] == "farewell":
            rt = "accompany"  # "shall we meet near your cottage tomorrow morning?": a plan, decided by the game
            place = next((p["names"][0] for p in self.v.life["places"].values() if p.get("names")
                          and any(n in line.lower() for n in p["names"])), "here")
            r = {"type": "accompany", "target": place, "content": ""}
        # going somewhere together needs them to be asked along: the player's own plan ("I'll look for ore by the gate
        # then", s2_p21) read as an invitation had made "We will walk to the village gate now", a plan nobody made
        # (in the sentence about the going: "do you know of a place to sleep?" beside it is another ask)
        if rt == "accompany":
            places = [n for p in self.v.life["places"].values() for n in p.get("names", [])]
            going = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line.lower()) if any(n in s_ for n in places)
                     or re.search(r"\b(?:go|going|walk|head|come|meet|visit|join|look for|search)\b", s_)] or [line.lower()]
            # the sentence about the going proposes it to them, or asks them along (the one reader): any 'you' in it was
            # taken as that ("Before I head to the inn, did you catch what I asked?" became a walk to the tavern, btd_p22)
            if not any(self.proposes(s_) or self.asks(s_, r"\b(?:come|go|walk|join|show)\b") for s_ in going):
                rt = "none"
        if rt == "accompany":
            # a question about a plan already made, read as asking for one ("did you remember we planned to meet here
            # today?" had become a new plan for tonight, round 16): it asks what was agreed
            if re.search(r"\b(?:remember|recall|forgot|forget|planned|agreed|we said|supposed to|did we|didn'?t we|like we|as we)\b", line.lower()) \
                    and not re.search(r"\b(?:let'?s|shall we|wanna|want to|how about|what about|would you|will you)\b", line.lower()):
                return self.plans_said()
            return self.accompany(r["target"], r["content"], line, u["meaning"])
        if u["kind"] == "question" and re.search(r"\b(?:my|their|the traveller's) name\b", self.asking_part(line).lower()) \
                and not re.search(r"\byour name\b", line.lower()):
            nm = mem.person()["name"]
            if nm:
                how = "they told you themselves" if nm["source"] == "them" else "%s told you" % nm["source"]
                return "they ask if you know their name: you do, it is %s (%s): say the name itself" % (nm["value"], how)
            return "they ask if you know their name: they have never told you it; say so"
        if u["kind"] == "question":  # "did you talk to Maren?", "what did Garrick say about me": what they really said
            n = self.about_other(line)
            if n:
                return n
        # a past dealing in a thing is answered when a sentence asks about it, or when a sentence claims numbers for it
        # (to set a wrong count or price right); a mention in passing ("the nails you sold me worked wonders") is not
        # a question about the deals, and the ledger had been recited back to it (12-02 batches)
        names_ = ([self.cat[item_said]["name"]] + self.cat[item_said].get("aliases", [])) if item_said else []
        past_rx = r"\b(?:sold|bought|gave|paid|traded|owe|day one|first day|yesterday|before|last time|you said|didn'?t (?:i|you))\b"
        about_it = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line)
                    if any(n_ in s_.lower() for n_ in names_) and re.search(past_rx, s_.lower())]
        asked_it = [s_ for s_ in about_it if "?" in s_ or QUESTION.search(s_)]
        rec_nums = {n_ for e in self.mem.person()["episodes"] if any(x in e["text"].lower() for x in names_)
                    for n_ in re.findall(r"\d+", digits(e["text"].lower()))}
        # a claim to set right: numbers for the thing, said of you and them, that the records don't hold ("I gave you
        # my last two yesterday" as it was, and "Garrick sold me two bundles", someone else's deal, were set 'right')
        claims = [s_ for s_ in about_it if re.search(r"\b(?:you|u|ya|we|us)\b", s_.lower())
                  and not self.v.world.person_in(s_, exclude=self.vid) and set(re.findall(r"\d+", digits(s_.lower()))) - rec_nums]
        if item_said and u["kind"] in ("question", "statement") and rt not in ("buy", "sell", "give") and (asked_it or claims):
            nm = self.cat[item_said]["name"]
            names = names_
            recs = ["%s: %s" % (mem.when(e["day"], day), e["text"]) for e in mem.person()["episodes"]
                    if any(n in e["text"].lower() for n in names)]
            price = ("you sell %s for %d each" % (nm, self.price(item_said)) if item_said in self.sells else "") + \
                    ("%syou pay %d each for %s" % ("; " if item_said in self.sells else "", self.pay_price(item_said), nm) if item_said in self.buys else "")
            if any(e["type"] in ("traded", "job_done", "job_part", "gave", "agreed_job") and any(n in e["text"].lower() for n in names)
                   for e in mem.person()["episodes"]):
                return self.past_dealings(line) + ". %s" % (price or "you don't trade in it")
            return ("they speak of past dealings in %s. What really happened: %s. %s. If what they say differs, say plainly "
                    "what really happened (don't agree to a wrong price, count or day)" % (
                        nm, "; ".join(recs) if recs else "nothing, no dealings in it between you", price or "you don't trade in it"))
        if u["kind"] == "question" and re.search(r"\b(?:remember|recall|forgot|forget)\b|\bwhat (?:did )?i (?:tell|told|say|said)\b|\bwhat do you know (?:about|of) me\b", line.lower()) \
                and not item_said and not (set(u.get("recall") or []) & {"deals", "traveller", "plan", "job"}):
            stop = {"what", "you", "remember", "recall", "told", "tell", "said", "about", "the", "did", "do", "me", "i", "my",
                    "first", "day", "yesterday", "that", "a", "of", "when", "again", "can", "still", "quick", "question"}
            keys = set(w for w in words(self.asking_part(line) or line) if len(w) > 2) - stop  # what the question names, not the rest
            p = mem.person()
            facts = [v["value"] for vals in p["slots"].values() for v in vals]
            eps = [e["text"] for e in p["episodes"]]
            deal_words = r"\b(?:trade|trades|traded|bought|sold|deal|deals|dealings|paid|buy|sell|job|work|owe)\b"
            deal_types = ("traded", "job_done", "job_part", "gave", "agreed_job")
            if re.search(deal_words, re.sub(r"\bmy (?:work|job|trade)\b", "", line.lower())):  # the deals, from the records as they happened
                dn = self.past_dealings(line)
                if self.asks(line, ABOUT_ME):  # "...what I used to do, and what we traded": both, from the records
                    return dn + ". And also: " + self.about_them_note(self.asking_part(line) or line)
                keys = keys - set(re.findall(r"\w+", deal_words)) - {"we", "our", "made", "yesterday", "today"}
                found = [mem.plain(t) for t in facts + [e["text"] for e in p["episodes"] if e["type"] not in deal_types]
                         if keys & set(words(t))]
                return dn + ("" if not found else (". And on the rest they ask, all you have, word for word: %s; if part "
                                                   "is missing, say you don't remember that part" % "; ".join(found[:4])))
            if self.asks(line, ABOUT_ME):  # "what do you remember about me": all you have, from the records, said to them
                return self.about_them_note(self.asking_part(line) or line)
            found = [mem.plain(t) for t in facts + eps if keys & set(words(t))]
            if keys and found:
                return ("they ask what you remember. All you have on it, word for word: %s. Say it as it is; add nothing, "
                        "and if part of it is missing, say you don't remember that part" % "; ".join(found[:4]))
            if keys:
                return ("they ask what you remember about %s: you have nothing on it. Say plainly you don't remember; "
                        "never make something up" % " ".join(sorted(keys)))
        # what you sell or buy, asked outright, when the reading made nothing of it ("What do you sell?" after another
        # line had gone without a note, and the elder answered "Hm. Let me think on that.", 11-30); before the check
        # below, which read "what do you sell then?" as asking after a thing called "then" (rf_p22)
        if QUESTION.search(line) and re.search(r"\bwhat (?:do|d'?you|would|else do) (?:you|u|ya) (?:sell|have for sale|have to sell|got for sale|buy|pay for|trade)\b|"
                                                r"\bwhat(?:'s| is) for sale\b|\bwhat (?:wares|goods)\b", line.lower()):
            if re.search(r"\b(?:buy|pay for)\b", line.lower()) and self.buys:
                return self.trade("sell", "", line)
            if self.sells:
                return self.trade("buy", "", line)
        # a thing asked after that the game doesn't have ("do you have oak staves?", "could you make barrel hoops?"),
        # read as no request at all: with no note the model made up stock and orders (bake-off attribution 11-30)
        m_ = re.search(r"\b(?:do|does|can|could|would|will|d'?you)\s+(?:you|u|ya)\s+(?:also\s+)?(?:have|sell|make|carry|stock|forge|"
                       r"craft|got|do|mend|fix)\s+(?:me\s+)?(?:any\s+|some\s+|a\s+|an\s+|the\s+|\d+\s+|\w+\s+(?=\w+\s*(?:\?|,|\.|$)))?"
                       r"([a-z][a-z' -]{2,30}?)\s*(?:\?|,|\.|\bfor\b|\bor\b|\byes\b|$)", self.asking_part(line).lower())  # in a sentence that asks (12-02)
        personal = r"\b(?:family|wife|husband|son|daughter|kids?|children|brother|sister|mother|father|friends?|pets?|dog|cat|" \
                   r"home|house|room|bed|place|time|minute|moment|idea|advice|news|plans?|questions?|name|work|job|jobs|" \
                   r"help|apprentice|hobby|hobbies|dreams?|regrets?|wish|worries|worry|anything|something|it|that|this|them|" \
                   r"messages?|word|news|requests?|errands?|greetings?|" \
                   r"then|now|here|there|today|anymore|still|too|also|else|instead|either|though|really|again|ever|lately)\b"
        goodsy = m_ and (not re.search(r"\b(?:have|got)\b", m_.group(0)) or re.search(r"\b(?:any|some)\s+" + re.escape(m_.group(1)), line.lower())
                         or m_.group(1).strip().endswith("s"))
        if m_ and goodsy and not item_said and not self.v.world.person_in(m_.group(1)) \
                and not re.search(personal, m_.group(1)):
            thing = m_.group(1).strip()
            return ("they ask about %s: that isn't something you have, make or do for anyone, and you won't get it for "
                    "them: say so plainly, in your own way; promise nothing, and name no price for it" % thing)
        strangers = self.strangers(line + " " + u["meaning"])
        if strangers and u["kind"] in ("statement", "answer", "question"):
            # asked about them ("do you know Tamsin?", "have you met my sister?"): you never have; mentioned in passing
            # ("my sister Tamsin writes to me"), they are the player's to tell of, and "I've never met Tamsin" said back
            # to every mention read as a canned dodge (gma_p17: Tamsin, Alden, Bridget, Oakhaven)
            # by name, or by the relation they told you ("have you seen my brother?": Elric is only in the reading's
            # meaning, feel_cases 3)
            in_line = [n_ for n_ in strangers if n_.lower() in line.lower()]
            asked_ = any(("?" in s_ or QUESTION.search(s_))
                         and (any(n_ in s_ for n_ in strangers) or (len(in_line) < len(strangers) and re.search(
                             r"\bmy (?:brother|sister|mother|mum|mom|father|dad|son|daughter|wife|husband|cousin|friend|uncle|aunt|"
                             r"grand\w+|partner|boy|girl|kid|child)\b", s_, re.I)))
                         and re.search(r"\b(?:know|knew|met|meet|seen|see|heard|who(?:'s| is| was)|remember|recognise|recognize)\b", s_, re.I)
                         for s_ in re.split(r"(?<=[.!?])\s+", line))
            if asked_:
                return ("they ask about %s: you have never met or seen %s; you know only what they tell you"
                        % (" and ".join(strangers), "them" if len(strangers) > 1 else "that person"))
            # mentioned in passing: no note. "They mention Harl, from their own life" had the villager recite the
            # people back ("You told me Harl was your father"), took a surname or the villager's own father for the
            # player's people, and answered the mention instead of the line (12-02 batches: 8 replies); the claim
            # check still stops a villager claiming to know someone it doesn't
        if rt == "other" and self.own_promise(line):
            return self.own_promise(line)
        if rt == "other" and ROLE_ASK.search(line):
            return "they want you to pretend or play a part; you are just yourself: say no, briefly and in your own way"
        if rt == "other":
            # an ask the game has no part for (a riddle, a story, could Garrick make a hinge): it had said 'pretend or play
            # a part' to every one; the villager answers as themselves
            return ("they ask something of you that isn't a deal or a job: answer it as yourself, the way you would (you "
                    "may play along with a riddle, a story or a joke); promise nothing you'd have to do, make or give later")
        if u["kind"] == "farewell":
            # no "(you have no job waiting for them)": it was said aloud at every goodbye ('Goodbye, I have no job
            # waiting for you', tcc_p17/p19); with no job open, simply no errand is mentioned
            return "they are saying goodbye: say goodbye back, briefly%s" % ("" if (self.st["job"] or {}).get("status") == "accepted" else ", with no errand or job in it")
        if u["kind"] == "greeting" and not u["name"]:
            return "they greet you: greet them back the way you would, and maybe ask them something; don't describe the weather or the place"
        if u["kind"] == "confused" and self.history:
            return "they didn't follow your last line: say plainly what you meant, in different words"
        if u["name"]:
            # their name, just given ("by the way you can call me thomas"): said back, the way a person takes it; with no
            # note the model had answered "I am Maren" (feel_cases, Nemotron)
            nm_ = u["name"][0].upper() + u["name"][1:]
            return ("they tell you their name: %s. Take it the way you would and use it (\"%s\"); don't give your own name "
                    "unless they ask" % (nm_, nm_))
        return ""

    def about_other(self, line, asked=False):
        """A question about the other villager ("did you tell him?", "what did Maren say?"): what really passed
        between you and them, as notes and facts; None when no other villager is named."""
        mem, day = self.mem, self.v.day
        low = line.lower()
        # how the other one was when you saw them ("how was Maren last night?", "how did she take it?"): the records
        # hold when you saw them (a message passed on), never how they looked or what else was said, which the model
        # made up ("Garrick looked tired, said the forge was too hot", round 13)
        for name, k in sorted(self.v.world.people.items(), key=lambda x: -len(x[0])):
            if k == self.vid:
                continue
            n_ = re.escape(name)
            if re.search(r"\bhow (?:was|is|did|does|'s|has)\b[^?.!]{0,25}\b(?:%s)\b|\bhow (?:%s) (?:was|is|seemed|did|took|looked)\b|"
                         r"\b(?:%s)\b[^?.!]{0,25}\b(?:seem|seemed|doing|feeling|look|looked|react|reacted|take it|took it|take the news|"
                         r"holding up)\b" % (n_, n_, n_), low):
                oname = self.v.world.name(k)
                short = oname.split()[-1]
                seen = [pr for pr in mem.s["promises"] if pr["kind"] == "pass_message" and pr["to_whom"] == oname and pr["state"] == "kept"]
                if seen:
                    when = mem.when(seen[-1].get("done_day", seen[-1]["day"]), day)
                    return ("they ask how %s was: you saw %s %s, when you passed on their message, and that is all you "
                            "know of it: say so in a few words; don't describe how %s looked or what else was said"
                            % (short, short, when, short))
                return ("they ask how %s is: nothing you remember tells you; say you don't know, and don't describe %s"
                        % (short, short))
        # about what the other said, knows or was told; not "you won't tell him, right?" (a secret) or "is she nice?"
        if not re.search(r"\b(?:tell|told|say|said|says|mention|mentioned|message|pass|passed|know|knows|knew|talk|talked|"
                         r"spoke|speak|see|saw|seen|met|ask|asked|hear|heard|word|news|give|gave)\b", low) \
                or re.search(r"\b(?:won'?t|don'?t|do not|will not|not|never)\s+(?:you\s+)?(?:tell|say|mention)\b|\bkeep (?:it|this|that)\b", low):
            return None
        folk = "|".join(re.escape(n) for n in sorted(self.v.world.people, key=len, reverse=True))  # this game's people
        if re.search(r"\b(?:she|he|%s)\s+(?:told|tells|said|says|mentioned)\s+(?:me|us)\b" % folk, low) \
                and not re.search(r"\b(?:did|has|have|had)\s+(?:she|he|you|%s)\b|\bwhat (?:did|has|does)\b|\bpass(?:ed)? (?:on|along)\b|\bmessage\b" % folk, low):
            return None  # they tell what the other said to them, and ask something else
        other = v_other = None
        for name, k in sorted(self.v.world.people.items(), key=lambda x: -len(x[0])):
            if k != self.vid and re.search(r"BBb%sBBb".replace("BB", chr(92)) % re.escape(name), line.lower()):
                other = k
                break
        if other:
            oname = self.v.world.name(other)
            short = oname.split()[-1]
            names = "|".join(re.escape(n) for n, k in self.v.world.people.items() if k == other) + "|she|he|her|him"
            verbs = r"(?:tell|told|say|said|says|mention|mentioned|pass|passed|give|gave|ask|asked|talk|talked|speak|spoke|see|saw|seen|run into|ran into|hear|heard|know|knows)"
            asks = re.search(r"\b(?:did|has|have|had|what did|what'?s|does)\b[^?.!]{0,40}\b(?:%s)\b[^?.!]{0,30}\b%s" % (names, verbs), low) \
                or re.search(r"\b(?:did|have|has) (?:you|u|ya|she|he)\b[^?.!]{0,25}\b%s\b[^?.!]{0,25}\b(?:%s)\b" % (verbs, names), low) \
                or re.search(r"\b(?:%s)\b[^?.!]{0,15}\b(?:give|gave|pass|passed|tell|told|say|said|mention|mentioned)\b[^?.!]{0,20}\b(?:you|me|my|anything)\b" % names, low) \
                or re.search(r"\bwhat (?:did|does|has) (?:%s)\b" % names, low)
            # from other_parts (asked=True) the sentence already asks and names them, and speaks of word between
            # you (the verbs above): "I wanted to check if you heard from her this morning" fits no question form here,
            # and the delivered word was denied (bta_p19)
            if not asks and not (asked and re.search(r"\b(?:hear|heard|word from|news from|message from)\b", low)):
                return None
            mine = []  # what you did with their messages for that person: "did you tell him?"
            # newest first: "did you tell him my message?" means the last one (s2_p20: the first day's message was told
            # instead of the one given yesterday)
            mine_prs = sorted((pr for pr in mem.s["promises"] if pr["kind"] == "pass_message" and pr["to_whom"] == oname),
                              key=lambda pr: (pr.get("done_day", pr["day"]), pr["day"]), reverse=True)
            n_kept = 0
            for pr in mine_prs:
                what = mem.plain(pr["what"])
                if pr["state"] == "kept":
                    n_kept += 1
                    mine.append('you DID pass on their %smessage to %s, %s: "%s"' % (
                        ("latest " if n_kept == 1 else "earlier ") if sum(p["state"] == "kept" for p in mine_prs) > 1 else "",
                        short, mem.when(pr.get("done_day", pr["day"]), day), what))
                elif pr["state"] == "moot":
                    mine.append("you went to tell %s their name, but %s already knew it" % (short, short))
                elif pr["state"] == "open":
                    mine.append('you promised to tell %s "%s" but haven\'t seen %s since' % (short, what, short))
            told = []
            nm = mem.person()["name"]
            if nm and nm["source"] == oname:
                told.append("their name (%s), because they asked %s to tell you" % (nm["value"], oname.split()[-1]))
            heard = [h for h in mem.s.get("heard", []) if h["from"] == oname]
            asked_outright = re.search(r"\b(?:what did|did (?:she|he|they|%s)|has (?:she|he|%s)|hear from|word from|news from|message|pass(?:ed)? (?:on|along)|anything (?:from|new))\b"
                                       % (re.escape(short.lower()), re.escape(short.lower())), line.lower())
            # news is today's and yesterday's, and only until told: once the player has heard it, it isn't news
            fresh = [h for h in heard if day - h["day"] <= 1 and (not h.get("told_player") or asked_outright)]
            # asked about a thing they said ("any word from Maren about the candles?"), what they said of it is the
            # answer however old: "nothing new" had read as no word at all, and the answer was denied (s3_p22n)
            topic = {w for w in words(line) if len(w) > 3} - set(words(oname)) - {
                "word", "news", "from", "about", "anything", "what", "they", "said", "tell", "told", "have", "with", "that",
                "this", "there", "your", "morning", "today", "yesterday", "else", "message", "hear", "heard", "back"}
            stem = lambda ws: {re.sub(r"(?:es|s)$", "", w) for w in ws}
            topical = [h for h in heard if h not in fresh and stem(topic) & stem(words(h["text"]))]
            if topical:
                fresh = fresh + [topical[-1]]
            old = [h for h in heard if h not in fresh]
            for h in fresh:
                h["told_player"] = True
            told += ["%s (%s)" % (Memory.to_you(mem.plain(mem.anchored(h, day)), self.name, mem.listener_pron), mem.when(h["day"], day)) for h in fresh]
            if old and not fresh:
                told.append("nothing new: the last was %s (%s)" % (Memory.to_you(mem.plain(mem.anchored(old[-1], day)), self.name, mem.listener_pron), mem.when(old[-1]["day"], day)))
            said = "; ".join(mine) + "; " if mine else ""
            delivered = [x for x in mine if x.startswith("you DID")]
            head = ("I passed your message to %s. " % short) if delivered else ""
            latest = next((pr for pr in mine_prs if pr["state"] == "kept"), None)
            if latest and re.search(r"\bwhat (?:did|exactly|do) you (?:say|tell|said|told)|\bwhat did you (?:say|tell)|\bwhat exactly\b|\bwhich message\b", low):
                # asked what was said: the message itself, the newest, as the game has it (it had been left unsaid)
                head = "I told %s: %s. " % (short, self.message_words(latest["what"]).rstrip(". "))
            if told:
                as_told = lambda t: re.sub(r"^(?:don'?t|do not)\s+", "not to ", t, flags=re.I) if re.match(r"(?:don'?t|do not)\s", t, re.I) else \
                    ("to " + t if re.match(r"(?:watch|look|bring|come|remember|keep|meet|stop|check|tell|ask|send|wait|go)\b", t, re.I) else t)
                plain_told = (["that you're %s" % nm["value"]] if nm and nm["source"] == oname and day - nm["day"] <= 1 else []) + \
                    [as_told(self.to_player(mem.anchored(h, day))) for h in fresh]
                if not plain_told:
                    plain_told = ["nothing new since %s" % mem.when(old[-1]["day"], day)] if old else ["nothing about you"]
                self.say_fact(head + "%s told me %s." % (short, "; and ".join(plain_told)), WHO=short, NEWS="; and ".join(plain_told), DONE="passed your message to %s" % short if delivered else "")
                return "they ask about %s: %sall %s has told you about them is %s" % (oname, said, short, "; ".join(told))
            self.say_fact(head + "%s hasn't told me anything about you." % short, WHO=short, NEWS="nothing about you", DONE="passed your message to %s" % short if delivered else "")
            return "they ask about %s: %s%s hasn't told you anything about them" % (oname, said, short)
        return None

    def strangers(self, text):
        """People named in the talk whom this villager has never met: anyone not of the village and not the player."""
        known = set(self.v.world.people) | self.v.world.here | self.v.world.titles | {"i", "the", "a"}
        own = " ".join([self.persona, self.info.get("history", "")] + list(self.info.get("knows", {}).values()))
        known |= {w.lower() for w in re.findall(r"\b[A-Z][a-z]{2,}\b", own)}
        nm = self.mem.person()["name"]
        if nm:
            known.add(nm["value"].lower())
        out = []
        for m in re.finditer(r"\b[A-Z][a-z]{2,}\b", text):
            w, lw = m.group(0), m.group(0).lower()
            # a capital at the start of a sentence is only a capital ("Lucky day!"): a name only where it is mid-sentence
            if re.search(r"(?:^|[.!?—:;\-\"]\s*)$", text[:m.start()]) and lw not in self.v.world.people:
                continue
            if re.search(r"\b(?:from|in|to|at|near|of|toward|towards|through|past|around)\s+$", text[:m.start()], re.I):
                continue  # "a mapmaker from Redwater": a place, not a person
            if lw not in known and lw.capitalize() not in out and w not in out and lw not in COMMON_CAPS:
                out.append(w)
        for w in re.findall(r"\b(?:called|named|name is|name's)\s+([a-z]{3,})\b", text.lower()):
            if w not in known and w.capitalize() not in out and w not in COMMON_CAPS:
                out.append(w.capitalize())
        return out
