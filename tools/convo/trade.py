"""Trade: the menu's linear script, and trade talk (the game's facts, or typed deals with VILLAGE_TYPED_TRADE=1)."""
from convo.common import *  # noqa: F401,F403


class TradeMixin:
    def stated_offer(self, reply):
        """A line that opens two offers ("one last loaf if you'd like it, or I can sell it"): the one on the table, behind
        the buttons, is the one the reply states (its coins said in it), not the first one read; the gift had been kept
        while the reply offered 1 coin, and Give booked a gift (glc_p19)."""
        made = getattr(self, "offers_made", None) or []
        if len(made) < 2:
            return
        low = digits(reply.lower())
        for o in made:
            if o.get("cost") is not None and re.search(r"\b%d\b" % o["cost"], low):
                self.st["offer"] = o
                return

    # The game's own deal sentences, a few ways each and in each villager's manner (12-01: one fixed sentence per kind
    # was 18% of local replies, "I'll sell you 1 iron dagger for 20 coins. Will you take it?" over and over, tagged
    # stiff). Every way keeps who gives what, the whole clause, the right way round. {T} things, {P} price, {it} it/them.
    TERMS_WAYS = {
        "sell": {"blacksmith": ["I'll sell you {T} for {P}. Will you take {it}?", "{T}, {P}. Want {it}?",
                                "You can have {T} for {P}. Deal?", "{P} buys you {T}. Yes or no?"],
                 "elder": ["I'll sell you {T} for {P}. Will you take {it}?", "I can let you have {T} for {P}, dear. Shall we?",
                           "{T} would be {P} from me. Would you like {it}?"],
                 "": ["I'll sell you {T} for {P}. Will you take {it}?", "You can have {T} for {P}. Deal?"]},
        "buy": {"blacksmith": ["For your {T} I'd give you {P}. Will you sell {it}?", "I'll pay you {P} for your {T}. Deal?",
                               "Your {T}? {P} from me. Selling?"],
                "elder": ["For your {T} I'd give you {P}. Will you sell {it}?", "I could pay you {P} for your {T}. Would that do?",
                          "I'd give you {P} for your {T}, if you'll part with {it}."],
                "": ["For your {T} I'd give you {P}. Will you sell {it}?", "I'll pay you {P} for your {T}. Deal?"]},
        "sold": {"blacksmith": ["I've sold you {T} for {P}, and it's yours now.", "There. {T} for {P}, yours now.",
                                "Done: you've bought {T} for {P}. Mind how you use it."],
                 "elder": ["I've sold you {T} for {P}, and it's yours now.", "There we are: {T} for {P}. It's yours now, dear.",
                           "You've bought {T} from me for {P}. Use it well."],
                 "": ["I've sold you {T} for {P}, and it's yours now."]},
        "bought": {"blacksmith": ["You've sold me {T}, and here's your {P}.", "Good. {T} for me, {P} for you.",
                                  "That's {T} into my stock and {P} into your hand."],
                   "elder": ["You've sold me {T}, and here's your {P}.", "Thank you: {T} for me, and {P} for you.",
                             "I'll take {T} gladly, and here's your {P}."],
                   "": ["You've sold me {T}, and here's your {P}."]},
    }

    def terms_way(self, kind, o):
        """One of this villager's ways of saying a deal's terms (TERMS_WAYS), picked by the game's noise: the same
        moment says the same, the next moment may say it another way."""
        ways = self.TERMS_WAYS[kind].get(self.vid) or self.TERMS_WAYS[kind][""]
        w_ = ways[self.pick(len(ways))]
        things = self.items_text({o["item"]: o["qty"]})
        out = w_.replace("{T}", things).replace("{P}", self.terms_price(o)).replace("{it}", "it" if o["qty"] == 1 else "them")
        # lower-case at the start ("Aye, [TERMS]" mid-sentence); sentence starts are capitalised where it's placed
        return out if re.match(r"I\b|I'", out) else out[0].lower() + out[1:]

    def offer_terms(self, o):
        """A deal on the table as one clause, the right way round, with its question: the game's words for [TERMS]."""
        return self.terms_way("sell" if o["type"] == "buy" else "buy", o)  # "buy": they buy from you

    @staticmethod
    def terms_price(o):
        """A deal's coins inside its terms sentence: "9 coins (3 each)" for several, "2 coins" for one."""
        return "%d coins" % o["cost"] if o["qty"] <= 1 else "%d coins (%d each)" % (o["cost"], o["cost"] // o["qty"])

    def price_text(self, o):
        """A deal's price as said: a total for several says so ("4 coins in all, 2 each"), so it can't be heard as each."""
        return "%d coins" % o["cost"] if o["qty"] <= 1 else "%d coins in all, %d each" % (o["cost"], o["cost"] // o["qty"])

    def goods_for_goods(self, line, things):
        """Goods offered against goods: one thing "for" another with nothing but a count or a few words between
        ("1 herb for 2 loaves of my bread", "my ore and 5 coins for the dagger"), or swap words with two things."""
        low = norm(line)
        names = "|".join(re.escape(a) for i in things for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
        if re.search(r"\b(?:swap|exchange|barter|trade (?:you|u|my|your|\d|one|two|a))\b", low):
            return True
        alt = lambda i: "|".join(re.escape(a) for a in sorted(set([self.cat[i]["name"]] + self.cat[i].get("aliases", [])), key=len, reverse=True))
        return any(re.search(r"\b(?:%s)\b(?: and (?:\w+ ){0,3}coins?)? for (?:\w+ ){0,4}?(?:%s)\b" % (alt(a), alt(b)), low)
                   for a in things for b in things if a != b)

    # ---- the trade menu (owner, 2026-12-03): fixed prices, a quote, Accept or Decline, fixed lines; no model -------
    def wares(self):
        """The menu's lists: what you sell (with stock) and what you buy, at your set prices."""
        sell = ["%s: %d coins each (%d left)" % (self.cat[i]["name"], self.price(i), self.st["stock"].get(i, 0))
                for i in self.sells if i in self.cat and self.st["stock"].get(i, 0) > 0]
        buy = ["%s: %d coins each" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        return sell, buy

    def menu_trade(self, kind, thing="", qty=1):
        """A menu step: "buy"/"sell" a thing gives the fixed quote; "accept"/"decline" answers the quote. Returns the
        villager's fixed line (data/trade_script.json), or None when no menu quote is waiting (for accept/decline)."""
        script = json.load(open(os.path.join(ROOT, "data", "trade_script.json"), encoding="utf-8"))
        q = self.st.get("menu_quote")
        if kind in ("accept", "decline"):
            if not q:
                return None
            self.st["menu_quote"] = None
            if kind == "decline":
                return script["declined"]
            inv, stock, item, n, cost = self.v.inv, self.st["stock"], q["item"], q["qty"], q["cost"]
            what = self.items_text({item: n})
            if q["kind"] == "buy":
                if inv.get("coin", 0) < cost or stock.get(item, 0) < n:
                    return script["failed"]
                inv["coin"] -= cost
                inv[item] = inv.get(item, 0) + n
                stock[item] -= n
                self.mem.add_episode("traded", "The traveller bought %s from you for %d coins." % (what, cost), self.v.day)
            else:
                if inv.get(item, 0) < n:
                    return script["failed"]
                inv[item] -= n
                inv["coin"] = inv.get("coin", 0) + cost
                stock[item] = stock.get(item, 0) + n
                self.mem.add_episode("traded", "The traveller sold you %s for %d coins." % (what, cost), self.v.day)
            self.v.save()
            return script["traded"]
        item = self.v.world.item_in(thing)[0] if thing else None
        if not item or (kind == "buy" and item not in self.sells) or (kind == "sell" and item not in self.buys):
            return script["refused"]
        n = max(1, int(qty or 1))
        if kind == "buy" and self.st["stock"].get(item, 0) < n:
            return script["refused"]
        cost = n * (self.price(item) if kind == "buy" else self.pay_price(item))
        self.st["menu_quote"] = {"kind": kind, "item": item, "qty": n, "cost": cost}
        line = script["quoted_buy" if kind == "buy" else "quoted_sell"]
        return line.replace("{items}", self.items_text({item: n})).replace("{price}", str(cost))

    # Trade talk with trading in the menu (12-03, batch E cause A): the game shows the Buy and Sell buttons itself, so the
    # note never sends the villager to invite anyone to a menu (that invitation, with 'say no number', was ~11 of batch
    # E's 56 faults: tacked onto lines where trade was incidental, prices and haggles left unanswered, 'glad to buy'
    # bread the smith doesn't buy). The note holds the game's facts about the thing named, its set price and stock, and
    # that the price is not haggled; the deal itself is only made with the buttons.
    NO_DEAL_IN_TALK = "; nothing changes hands in talk"

    def menu_pointer(self, rt):
        """Trade talk naming no thing (what do you sell? a swap?): your wares and what you buy, at your set prices;
        say only what fits what they asked."""
        # (the lists as plain data, not sentences: "you sell loaf of bread (2 coins each)..." was copied out whole, "I sell
        # you sell...", bte_p19 replays)
        sells = ["%s %d" % (self.cat[i]["name"], self.price(i)) for i in self.sells
                 if i in self.cat and self.st["stock"].get(i, 0) > 0]
        buys = ["%s %d" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat]
        what = "; ".join(x for x in ("for sale, coins each: %s" % ", ".join(sells) if sells else "",
                                     "wanted, coins each you pay: %s" % ", ".join(buys) if buys else "") if x) or "you don't trade in goods"
        if sells or buys:
            self.say_fact(what[0].upper() + what[1:] + ".", WARES=what)
        swap = "; you don't swap goods for goods, only coins" if rt == "trade" else ""
        self.trade_talk = True
        return ("they talk of trade. Your set prices, the same for anyone, not haggled (%s)%s. Answer only the part they "
                "asked, in a few words of your own; never read the list out%s" % (what, swap, self.NO_DEAL_IN_TALK))

    def menu_facts(self, rt, item, qty, asked):
        """Trade talk naming a thing, with trading in the menu: whether you sell or buy it, at what set price, how many
        you have; a price they name instead is not taken (you don't haggle)."""
        nm = self.cat[item]["name"]
        each_sell, each_buy = self.price(item), self.pay_price(item)
        self.trade_talk = True
        have = self.st["stock"].get(item, 0)
        firm = lambda each: ("; they named %d coins, but you don't haggle: %d each is your set price, the same for "
                             "anyone; say so in your own way" % (asked, each)) if asked is not None and asked not in (each, each * max(1, qty)) else ""
        if rt == "sell":
            j_ = self.st["job"]
            if j_ and j_["status"] == "accepted" and item in self.job_items() and self.v.inv.get(item, 0) > 0:
                t = self.task(j_["id"])  # the job's things, brought at the job's pay (jobs stay in talk)
                return ("they offer you %s, the things for your job (%s, %d coins): say yes and ask them to hand them over; "
                        "it's the job's pay, not a sale (nothing has changed hands yet)" % (nm, self.items_text(t["requires"]), t["reward"].get("coin", 0)))
            if item not in self.buys:
                return "they'd sell you %s, but you don't buy it: say so plainly%s" % (nm, self.NO_DEAL_IN_TALK)
            self.say_fact("I pay %d coins each for %s." % (each_buy, nm), THING=nm, PRICE="%d coins each" % each_buy)
            return "they'd sell you %s: you buy it, at %d coins each%s%s" % (nm, each_buy, firm(each_buy), self.NO_DEAL_IN_TALK)
        if item not in self.sells:
            if item in self.buys:
                self.say_fact("I don't sell %s, but I pay %d coins each for it." % (nm, each_buy), THING=nm, PRICE="%d coins each" % each_buy)
                return "they ask about %s: you don't sell it, but you buy it at %d coins each; say so%s" % (nm, each_buy, self.NO_DEAL_IN_TALK)
            return "they ask about %s: you neither sell nor buy it: say so plainly and name no price" % nm
        if have <= 0:
            self.say_fact("I've no %s left to sell." % nm, THING=nm, STOCK="none left")
            return "they'd buy %s from you: you sell it, but you have none left: say so" % nm
        self.say_fact("%s is %d coins each." % (nm.capitalize(), each_sell), THING=nm, PRICE="%d coins each" % each_sell)
        return "they'd buy %s from you: you sell it, at %d coins each, your set price, and you have %d%s%s" % (
            nm, each_sell, have, firm(each_sell), self.NO_DEAL_IN_TALK)

    def trade(self, rt, content, line, asked=None):
        item, qty = self.find_item(content, line)
        if not item:
            # (with trading in the menu, a thing the game doesn't have is still a plain no, and a general ask ("what do
            # you sell?") goes to the menu below: "do you sell candles?" was pointed to the menu, records 1129)
            # a thing named that the game doesn't have ("do you have oak staves?", "could you make barrel hoops?"):
            # said plainly, and nothing promised; with only the wares list as the note, the model made up stock and
            # orders ("half now, half later", hoops "coming along": bake-off fault attribution 11-30)
            thing = re.sub(r"^\W*(?:some|any|a|an|the|a few|two|three|\d+)\s+", "", (content or "").strip(" .?!"), flags=re.I)
            generic = {"something", "anything", "stuff", "goods", "wares", "things", "what", "it", "them", "that", "this", ""}
            asks_wares = re.search(r"\bwhat (?:do|d'?you|would|else do) (?:you|u|ya) (?:sell|have|buy|trade)\b|\bfor sale\b", line.lower())
            if thing.lower() not in generic and len(thing) >= 3 and not asks_wares \
                    and not re.search(r"\b(?:coin|coins|price|deal)\b", thing, re.I):
                return ("they ask about %s: that isn't something you have, make or do for anyone, and you won't get it "
                        "for them: say so plainly, in your own way; promise nothing, and name no price for it" % thing)
            if not TYPED_TRADE:
                self.st["offer"] = None if (self.st.get("offer") or {}).get("type") in ("buy", "sell") else self.st.get("offer")
                return self.menu_pointer(rt)
            if rt in ("buy", "price") and self.sells:
                wares = "; ".join("%s for %d coins each" % (self.cat[i]["name"], self.price(i)) for i in self.sells
                                  if i in self.cat and self.st["stock"].get(i, 0) > 0)
                self.say_fact("I sell %s." % (wares or "nothing right now"), WARES=wares or "nothing right now")
                return "they ask what you sell: tell them plainly, with the prices"
            if rt == "sell" and self.buys:
                wants = "; ".join("%s for %d coins each" % (self.cat[i]["name"], self.pay_price(i)) for i in self.buys if i in self.cat)
                self.say_fact("I buy %s." % wants, WANTS=wants)
                return "they ask what you buy: tell them plainly, with what you pay"
            return "they ask about buying or selling, but you don't trade in anything like that: say so"
        nm = self.cat[item]["name"]
        # whose thing it is, said in the line, sets the way round: "sell you my bread", "my bread to you" is them
        # selling; "buy your bread", "sell me a loaf" is them buying (round 15: read the other way twice, when both
        # carry bread); a counter to the deal on the table keeps that deal's way
        alts = "|".join(re.escape(a) for a in sorted(set([nm] + self.cat[item].get("aliases", [])), key=len, reverse=True))
        low_ = line.lower()
        o_ = self.st.get("offer")
        if re.search(r"\bsell (?:you |u )?(?:my|some of my|one of my|a few of my)\b[^.?!]{0,20}\b(?:%s)|\bmy (?:\w+ )?(?:%s) (?:to you|for)\b|"
                     r"\b(?:want|wanna|like) (?:to buy )?(?:one of |some of |two of )?my\b[^.?!]{0,15}\b(?:%s)|"
                     # "do you buy fresh bread? I brought three loaves": whether you buy it, so they'd sell
                     r"\b(?:do|would|will|d'?you|could) (?:you|u|ya)\b[^.?!]{0,60}?\bbuy\b[^.?!]{0,15}\b(?:%s)|"
                     # "buy this charcoal back? 3 coins": their own thing back to you, so they'd sell (feel_blind3)
                     r"\bbuy (?:this|these|that|those|it|them|my)\b[^.?!]{0,25}\bback\b|\bbuy back\b" % (alts, alts, alts, alts), low_) \
                and not re.search(r"\b(?:i|i'?d|i'?ll|can i|could i|may i) (?:like to |want to |wanna )?buy\b", low_):
            rt = "sell"
        elif re.search(r"\bbuy\b[^.?!]{0,20}\b(?:your|yer)\b[^.?!]{0,12}\b(?:%s)|\bsell me\b" % alts, low_):
            rt = "buy"
        elif re.search(r"^\W*(?:(?:you\s+)?(?:want|wanna|would you like|like)\s+to\s+buy|need)\b", low_) and QUESTION.search(line) \
                and self.v.inv.get(item, 0) > 0:
            rt = "sell"  # "want to buy a loaf of bread for one coin?": asking whether you'd buy theirs (the 'do you' dropped)
        elif o_ and o_.get("item") == item and o_["type"] in ("buy", "sell") and rt in ("buy", "sell", "price") and \
                (asked is not None or self.names_offer(o_, line)):
            rt = o_["type"]
        # "1 iron ore for 3 coins?": a price named with the thing is an offer, its way set by who has what
        if rt == "price" and asked is not None:
            if item in self.buys and self.v.inv.get(item, 0) > 0 and item not in self.sells:
                rt = "sell"
            elif item in self.sells:
                rt = "buy"
        # what you'd pay for a thing they'd bring later ("how much would you pay me if I brought you charcoal?"): the
        # words set the way round; that they carry none now only shapes the answer (it was turned into selling them
        # charcoal, tcb_p19)
        if rt == "sell" and self.v.inv.get(item, 0) <= 0 and re.search(
                r"\b(?:pay|give) (?:me|u)\b|\bif i (?:brought|bring|got|get|found|find|fetch|fetched)\b|\bbuy (?:it|them|some|any|one)? ?from me\b", low_):
            nm_ = self.cat[item]["name"]
            if item in self.buys:
                return ("they ask what you'd pay for %s they'd bring you later (they carry none now): you pay %d coins each; "
                        "say so; nothing changes hands now" % (nm_, self.pay_price(item)))
            return ("they ask what you'd pay for %s they'd bring you later: you don't buy %s%s; say so plainly; nothing "
                    "changes hands" % (nm_, nm_, (" (you sell it, %d coins each)" % self.price(item)) if item in self.sells else ""))
        # the direction must be possible: they can't sell what they don't carry, nor buy what you don't sell
        if rt == "sell" and self.v.inv.get(item, 0) <= 0 and item in self.sells:
            rt = "buy"
        elif rt == "buy" and item not in self.sells and item in self.buys and self.v.inv.get(item, 0) > 0:
            rt = "sell"
        if not TYPED_TRADE:  # the way round decided as above; the facts of it, no deal in words
            self.st["offer"] = None if (self.st.get("offer") or {}).get("type") in ("buy", "sell") else self.st.get("offer")
            return self.menu_facts(rt, item, qty, asked)
        if rt == "price":
            if item in self.sells:
                have = self.st["stock"].get(item, 0)
                # the quote stands as an offer (Accept or "deal" buys it), of as many as they asked about and you have
                # ("I'd like two healing herbs, what do you want for them?" had stood as one, and Accept sold one: s2_p16)
                n_ = max(1, min(qty, have)) if have else 1
                o_ = {"type": "buy", "item": item, "qty": n_, "cost": self.price(item) * n_, "asked_at": len(self.history)}
                o_["text"] = "to sell them %s for %d coins" % (self.items_text({item: n_}), o_["cost"])
                if have and item not in self.job_items():
                    self.st["offer"] = o_
                if have and n_ > 1:
                    self.say_fact("%s are %s." % (self.items_text({item: n_}).capitalize(), self.terms_price(o_)),
                                  THING=self.items_text({item: n_}), PRICE=self.terms_price(o_))
                elif have:
                    self.say_fact("%s is %d coins each." % (nm.capitalize(), self.price(item)), THING=nm, PRICE="%d coins each" % self.price(item))
                else:
                    self.say_fact("I've no %s left to sell." % nm, THING=nm, STOCK="none left")
                if have and n_ > 1:
                    return "they ask the price of %s: %s, and you have %s; say it plainly" % (self.items_text({item: n_}), self.terms_price(o_), have)
                return "they ask the price of %s: %d coins each, and you have %s; say it plainly" % (nm, self.price(item), have or "none left")
            if item in self.buys:
                if self.v.inv.get(item, 0) > 0 and item not in self.job_items():  # the quote stands as an offer to buy what they have
                    q = self.v.inv[item]
                    self.st["offer"] = {"type": "sell", "item": item, "qty": q, "cost": q * self.pay_price(item), "asked_at": len(self.history),
                                        "text": "to buy %d %s from them for %d coins" % (q, nm, q * self.pay_price(item))}
                self.say_fact("I don't sell %s, but I pay %d coins each for it." % (nm, self.pay_price(item)), THING=nm, PRICE="%d coins each" % self.pay_price(item))
                return "they ask about %s: you don't sell it, but you buy it for %d coins each; say so%s" % (nm, self.pay_price(item), self.job_rate(item))
            return "they ask about %s: you neither sell nor buy it; say so and name no price" % nm
        if rt == "buy":
            if item not in self.sells:
                return "they want to buy %s, but you don't sell it: say so" % nm
            have = self.st["stock"].get(item, 0)
            if have <= 0:
                return "they want to buy %s, but you have none left: say so" % nm
            short = qty > have  # asked for more than you have: said, not quietly fewer ("two charcoal" got one, twice: s3_p22n)
            asked_n = qty
            qty = min(qty, have)
            cost = qty * self.price(item)
            self.st["offer"] = {"type": "buy", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                                "text": "to sell them %d %s for %d coins" % (qty, nm, cost)}
            if short:
                short_terms = "I've only %s left, not %d; that's %s for %s" % (
                    self.items_text({item: qty}), asked_n, self.terms_price(self.st["offer"]), "it" if qty == 1 else "them")
                self.say_fact(short_terms, TERMS=short_terms)  # in the blank itself: the model may write only [TERMS]
                return ("they want %d %s, but you have only %d: say so plainly; you can sell them the %d for %d coins "
                        "(%d each); ask if they'll take it" % (asked_n, nm, qty, qty, cost, self.price(item)))
            self.say_fact("That's %d coins for %s. Will you take it?" % (cost, self.items_text({item: qty})),
                          TERMS=self.offer_terms(self.st["offer"]))
            return "they want to buy %d %s: that's %d coins (%d each)%s; say the price and ask if they'll take it" % (
                qty, nm, cost, self.price(item), self.haggle(asked, cost, self.price(item)))
        j_ = self.st["job"]
        if j_ and j_["status"] == "accepted" and item in self.job_items() and self.v.inv.get(item, 0) > 0:
            # selling you what their job brings is the job's things brought, at the job's pay: as a sale, the job
            # stayed open and was asked for again the next day (s3_p22)
            t = self.task(j_["id"])
            return ("they offer you %s, the things for your job (%s, %d coins): say yes and ask them to hand them over; "
                    "it's the job's pay, not a sale (nothing has changed hands yet)" % (nm, self.items_text(t["requires"]), t["reward"].get("coin", 0)))
        if item not in self.buys:
            return "they want to sell you %s, but you don't buy it: say so" % nm
        if self.v.inv.get(item, 0) <= 0:
            return "they offer to sell you %s, but they have none on them: say so" % nm
        qty = min(qty, self.v.inv[item])
        cost = qty * self.pay_price(item)
        self.st["offer"] = {"type": "sell", "item": item, "qty": qty, "cost": cost, "asked_at": len(self.history),
                            "text": "to buy %d %s from them for %d coins" % (qty, nm, cost)}
        self.say_fact("I'd give you %d coins for %s." % (cost, self.items_text({item: qty})),
                      TERMS=self.offer_terms(self.st["offer"]))
        return "they want to sell you %d %s: you'd pay %d coins (%d each)%s%s; say so and ask if they agree" % (
            qty, nm, cost, self.pay_price(item), self.haggle(asked, cost, self.pay_price(item)), self.job_rate(item))

    @staticmethod
    def haggle(asked, cost, each):
        """Their own price, if they named one: the game's price stands (the price is the game's, not the model's)."""
        if asked is None or asked in (cost, each):
            return ""
        # firm, with the true reason (owner, 2026-11-29: villagers keep their price and say why): it is their usual
        # price, the same for anyone; no made-up reason (scarcity, costs) the game doesn't hold
        return ("; they named %d coins, but your price stands: it is your usual price, the same for anyone; say that in "
                "your own words if you like, and say only these numbers" % asked)

    def trade_done(self, o):
        inv, stock, nm = self.v.inv, self.st["stock"], self.cat[o["item"]]["name"]
        if not self.may_move():
            self.st["offer"] = o  # still on the table
            return self.held("the deal (%s)" % o.get("text", nm))
        if o["type"] == "buy":
            if inv.get("coin", 0) < o["cost"]:
                return "they agree, but they only have %d coins, not %d: say so" % (inv.get("coin", 0), o["cost"])
            inv["coin"] -= o["cost"]
            inv[o["item"]] = inv.get(o["item"], 0) + o["qty"]
            stock[o["item"]] -= o["qty"]
            self.moved, self.received, self.gave = True, ["coin"], [o["item"]]
            self.last_deal = (o["item"], o["cost"])
            self.mem.add_episode("traded", "The traveller bought %s from you for %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]), self.v.day)
            self.say_fact("There: %s for %d coins. It's yours." % (self.items_text({o["item"]: o["qty"]}), o["cost"]),
                          TERMS=self.terms_way("sold", o))
            return ("the deal is done: you gave them %d %s, and they gave you %d coins (the %s is theirs now, the coins "
                    "are yours); confirm it" % (o["qty"], nm, o["cost"], nm))
        if inv.get(o["item"], 0) < o["qty"]:
            return "they agree, but they don't have %d %s on them any more: say so" % (o["qty"], nm)
        self.moved, self.received, self.gave = True, [o["item"]], ["coin"]
        self.last_deal = (o["item"], o["cost"])
        inv[o["item"]] -= o["qty"]
        inv["coin"] = inv.get("coin", 0) + o["cost"]
        stock[o["item"]] = stock.get(o["item"], 0) + o["qty"]
        self.mem.add_episode("traded", "The traveller sold you %s for %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]), self.v.day)
        self.say_fact("That's %s for me, and here's your %d coins." % (self.items_text({o["item"]: o["qty"]}), o["cost"]),
                      TERMS=self.terms_way("bought", o))
        return ("the deal is done: they gave you %d %s, and you gave them %d coins (the %s is yours now, the coins are "
                "theirs); confirm it" % (o["qty"], nm, o["cost"], nm))

    def quote_act(self, does, obj, a, u, line, qty, item, nm, coins):
        """What was done to the quote on the table (typed deals): yes, no, asked about, countered."""
        st, w = self.st, self.v.world
        if does == "yes":
            st["offer"] = obj
            return self.trade_done(obj)
        if does == "no":
            st["offer"] = None
            self.declined = obj
            nm_ = self.cat[obj["item"]]["name"]
            keep = ("they keep their coins, and you keep your %s" % nm_) if obj["type"] == "buy" else \
                ("they keep their %s, and you keep your coins" % nm_)
            return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
        if does == "ask":
            if not qty:  # the count in the words when the reading left it out ("the 5 nails")
                cw = w.item_in(line)[1]
                qty = int(cw) if cw.isdigit() else COUNT_WORDS.get(cw)
            if qty and qty != obj["qty"] and item in (None, obj["item"]):
                # "What about the 5 nails?" with 1 quoted: a new count, quoted again (gha_p20: the 1 was said again)
                return self.trade("buy" if obj["type"] == "buy" else "sell", "%d %s" % (qty, self.cat[obj["item"]]["name"]), line, coins)
            terms = (self.items_text({obj["item"]: obj["qty"]}), self.price_text(obj))
            self.say_fact("It's %s for %s. Do we have a deal?" % terms, THING=terms[0], PRICE=terms[1])
            return ("they ask about the deal on the table: you offered %s. Say the terms plainly and ask if they "
                    "agree; nothing has changed hands" % obj["text"])
        if does == "counter":
            direction = "buy" if obj["type"] == "buy" else "sell"
            thing = nm or self.cat[obj["item"]]["name"]
            return self.trade(direction, "%d %s" % (qty or obj["qty"], thing), line, coins)
        return None

    # ---- trade's stages in decide (DECIDE_STAGES) ----------------------------------------------------------------------
    def d_quote_eclipse(self, c):
        o = c.o
        if o and not c.button and c.rt0 in ("buy", "sell", "price") and c.item_said and not self.names_offer(o, c.line):
            o["eclipsed"] = True  # another thing asked about: a later "yep" answers that, not this quote
        return None

    def d_quote_numbers(self, c):
        st, o, asked, line, button, item_said = self.st, c.o, c.asked, c.line, c.button, c.item_said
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
        return None

    def d_swap(self, c):
        line, button, rt0 = c.line, c.button, c.rt0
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
        return None

    def d_priced_offer(self, c):
        st, o, asked, line, u, item_said = self.st, c.o, c.asked, c.line, c.u, c.item_said
        open_deal = bool(o and o["type"] in ("buy", "sell") and not o.get("eclipsed"))
        if c.rt0 in ("give", "sell") and asked is not None and not c.button and not (open_deal and item_said in (None, o["item"])):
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
        return None

    def d_hand_sale(self, c):
        o, asked = c.o, c.asked
        if c.handing and c.item_said and not c.button:
            if o and o["type"] == "sell" and o["item"] == c.item_said and (asked is None or asked in (o["cost"], o["cost"] // max(1, o["qty"]))):
                return self.give()  # "here's the two lumps" after agreeing a price: the sale
        return None

    def d_quote_agrees(self, c):
        o, line, button, item_said, asked, u = c.o, c.line, c.button, c.item_said, c.asked, c.u
        named = item_said or re.search(r"\b(\d+|one|two|three|four|five|six)\b", line.lower())
        if o and o["type"] in ("buy", "sell") and c.rt0 in ("buy", "sell") and named and not button and not self.names_offer(o, line):
            c.agrees = "none"  # "I'll take two" after a quote for five: a new ask, quoted again ("yeah deal" is a yes)
        if o and o.get("eclipsed") and c.agrees != "none" and not button and not self.names_offer(o, line):
            c.agrees = "none"  # "yep thats right" to the villager's last question, not to the ore sale three lines back
        if o and c.agrees != "none" and not button and o["type"] in ("buy", "sell") and asked is not None \
                and asked not in (o["cost"], o["cost"] // max(1, o["qty"])):
            c.agrees = "none"  # "ok deal, 1 pair for 8 coins" while charcoal at 4 was on the table: a new ask (a counter, quoted again)
        if o and c.agrees == "yes" and not button and not consents(line):
            c.agrees = "none"  # "two coins?! fine..." or "wait, EACH?": talk about the deal, not a yes; the terms are said again
            if o["type"] in ("buy", "sell") and (u["request"]["type"] not in ("buy", "sell", "price") or item_said is None or self.names_offer(o, line)):
                self.say_fact("It's %s for %s, no other price. Do we have a deal?" % (self.items_text({o["item"]: o["qty"]}), self.price_text(o)),
                              THING=self.items_text({o["item"]: o["qty"]}), PRICE=self.price_text(o))
                return ("they're talking about the deal on the table, but haven't plainly agreed to it: you offered %s, and "
                        "nothing has changed hands yet. Say the terms plainly and ask if they agree" % o["text"])
        if o and c.agrees == "yes" and not button and o["type"] in ("buy", "sell") and item_said and item_said != o["item"]:
            c.agrees = "none"  # "deal!! one herb for five" while bread was quoted: a new ask for the herb
        return None

    def buy_answer(self, o, agrees):
        """A plain yes or no to the quote on the table (d_offer_answer)."""
        if agrees == "no":  # who keeps what, said: left out, it was "I'll keep the bread" of their bread
            self.declined = o
            nm_ = self.cat[o["item"]]["name"]
            keep = ("they keep their coins, and you keep your %s" % nm_) if o["type"] == "buy" else \
                ("they keep their %s, and you keep your coins" % nm_)
            return "they don't want the deal after all: fine; nothing changes hands (%s)" % keep
        return self.trade_done(o)

    sell_answer = buy_answer

    def d_trade_request(self, c):
        st, o, line, button, item_said = self.st, c.o, c.line, c.button, c.item_said
        r, rt = c.r, c.rt
        if rt in ("buy", "sell", "price", "give") and o and o["type"] in ("buy", "sell") and not o.get("eclipsed") and not button \
                and item_said is None and (c.asked is not None or not re.search(r"\b(?:\d+|one|two|three|four|five|six)\b", line.lower())) \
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
        if rt == "none" and self.buy_ask(line) and item_said and not button:
            c.rt, c.r = "price", dict(r, type="price", content=self.v.world.item_names[item_said])
        # a thing named with a price ("ok, 1 charcoal for 4 coins") is a deal, its way set by who has what (the trade
        # rules), whatever the model read (it came back as nothing, and the sale was never set up: feel_blind3)
        if c.rt == "none" and item_said and self.asked_price(line) is not None and not button:
            c.rt, c.r = "price", dict(c.r, type="price", content=line)
        return None

    def d_trade(self, c):
        if c.rt in ("buy", "sell", "price"):
            return self.trade(c.rt, c.r["content"], c.line, self.asked_price(c.line))
        return None

    # ---- trade's stages for an act (ACT_STAGES), and the new requests it owns -----------------------------------------
    def a_swap_or_buy_back(self, c):
        # goods for goods, and buying their own thing back, by the game's own rules (they read the direction from who
        # has what: "buy this charcoal back?" is them selling; "my ore and 5 coins for the dagger" is a swap)
        things = self.v.world.items_named(c.line)
        if c.does in ("new", "counter", "cancel") and len(things) >= 2 and self.goods_for_goods(c.line, things):
            return self.decide(c.u, c.line)
        if c.does in ("new", "cancel") and re.search(r"\bbuy (?:this|these|that|those|it|them|my)\b[^.?!]{0,25}\bback\b|\bbuy back\b", c.low) and c.item:
            return self.trade("sell", c.content, c.line, c.coins)
        return None

    def new_buy(self, c):
        return self.new_trade(c, "buy")

    def new_sell(self, c):
        return self.new_trade(c, "sell")

    def new_trade(self, c, k):
        a, line, item, nm, w = c.a, c.line, c.item, c.nm, self.v.world
        if k == "sell":
            # the reading takes offers of a thing for a sale ("i got 3 bread, want one? free", "u want some
            # bread tho? take one"), and the price was quoted (nsa_p18, nsa_p20, nsb_p20: 7 lines). The sentence
            # with the thing decides: free is a gift; "u got bread?" asks what you have; only telling what
            # they carry ("I have iron ore in my bag") offers nothing
            thing_w = [w_ for w_ in words(a.get("thing") or nm or "") if len(w_) > 2]
            sents = re.findall(r"[^.!?]+[.!?]*", line)
            sent = next((s_ for s_ in sents if thing_w and set(thing_w) & set(words(s_))), line)
            if FREE_SIGN.search(line) and not re.search(r"\b(?:coins?|price|pay)\b", sent, re.I):
                return self.typed_give(c.content, line)
            if w.person_in(sent, exclude=self.vid) and re.search(r"\b(?:gave|paid|bought|sold|traded|got)\b", sent, re.I) \
                    and not QUESTION.search(sent):
                # an exchange with someone else, told ("Maren gave me 20 coins for two healing herbs"): news,
                # not an offer to you (it was quoted as 'you don't buy healing herbs', feel_sonnet1)
                return self.decide_talk(c.u, line, c.none_r, "none", item)
            if QUESTION.search(sent) and re.search(r"\b(?:u|you|ya) (?:got|have|sell|selling)\b", sent, re.I):
                k = "buy"  # "k. u got bread?": they ask what you have
            elif not (QUESTION.search(sent) or SALE_SIGN.search(sent)):
                if item and any(item in t["requires"] for t in self.jobs):
                    # "i got some healing herbs in my pack" to the one whose job wants them: the job, offered
                    return self.offer_job()
                return self.decide_talk(c.u, line, c.none_r, "none", item)
        if not item and not (a.get("thing") or "").strip():
            return "they want to %s something, but it isn't clear what: ask what" % k
        # a thing not in the game goes through trade too, which says plainly you don't have it; a question
        # about it is a price ask ("two herbs, what do you want for them?"), as the old routing read it
        # (the check after this in the old act_note, "ill bring u more herbs tmrw if u want them" as their own
        # promise for buy/sell, could never be reached: this always answers; dropped in the split, 12-03)
        return self.trade("price" if QUESTION.search(line) and k == "buy" else k, c.content, line, c.coins)

    # ---- trade's answers inside talk (decide_talk's hooks) ------------------------------------------------------------
    def item_terms(self, item):
        """A thing's prices with you, for a note about past dealings in it ("" if you don't trade in it)."""
        nm = self.cat[item]["name"]
        return ("you sell %s for %d each" % (nm, self.price(item)) if item in self.sells else "") + \
            ("%syou pay %d each for %s" % ("; " if item in self.sells else "", self.pay_price(item), nm) if item in self.buys else "")

    def wares_asked(self, line):
        """What you sell or buy, asked outright: trade answers it (None if you trade in neither)."""
        if re.search(r"\b(?:buy|pay for)\b", line.lower()) and self.buys:
            return self.trade("sell", "", line)
        if self.sells:
            return self.trade("buy", "", line)
        return None
