"""How a line is read: the sentence reader and the readings of things, counts, prices and times in it."""
from convo.common import *  # noqa: F401,F403


class ReadingMixin:
    # ---- how a line is read, sentence by sentence (2026-12-03) -------------------------------------------------------
    # Every decision about what the player is DOING (asking, telling, proposing, handing over) reads the sentence that
    # does it, never the whole line: a check on the whole line ("does it end with '?'", "does it say 'meet' anywhere")
    # fired notes on what a line only mentioned, the largest cause of false and stiff replies in the 12-02 and 12-03
    # blind batches (~65 of 132, then ~14 of 104 in paths still reading the whole line). New checks go through these.
    @staticmethod
    def sentences(line):
        return [s_.strip() for s_ in re.split(r"(?<=[.!?])\s+", line or "") if s_.strip()]

    @staticmethod
    def is_ask(sent):
        """A sentence that asks: a question, or 'remind me' / 'tell me' / 'let me know'."""
        return bool("?" in sent or QUESTION.search(sent) or re.search(r"\b(?:remind me|tell me|let me know)\b", sent, re.I))

    @classmethod
    def asking_part(cls, line):
        """The sentences of a line that ask, joined ("" if none)."""
        return " ".join(s_ for s_ in cls.sentences(line) if cls.is_ask(s_))

    @classmethod
    def telling_part(cls, line):
        """The sentences of a line that tell (not ask), joined ("" if none)."""
        return " ".join(s_ for s_ in cls.sentences(line) if not cls.is_ask(s_))

    @classmethod
    def asks(cls, line, rx):
        """A sentence that asks says this (rx a compiled pattern or a pattern string)."""
        rx = re.compile(rx, re.I) if isinstance(rx, str) else rx
        return any(cls.is_ask(s_) and rx.search(s_) for s_ in cls.sentences(line))

    @classmethod
    def tells(cls, line, rx):
        """A sentence that tells (does not ask) says this."""
        rx = re.compile(rx, re.I) if isinstance(rx, str) else rx
        return any(not cls.is_ask(s_) and rx.search(s_) for s_ in cls.sentences(line))

    @classmethod
    def proposes(cls, line):
        """A sentence that proposes doing something together, to them: an ask to meet or go along in a question, or
        said to them ('let's', 'we', 'you'). "I'm going to meet Maren later" proposes nothing to you."""
        # a visit to them is said to them by its own words ("I'll come by the forge tomorrow", newstyles)
        return any(re.search(r"\b(?:come by|stop by|drop by|come over|come (?:and )?see you|come find you)\b", s_, re.I)
                   or MEET_ASK.search(s_) and (cls.is_ask(s_) or re.search(r"\b(?:let'?s|shall we|we|us|you|u|ya)\b", s_, re.I))
                   for s_ in cls.sentences(line))

    DEAL_RX = (r"\b(?:trades?|traded|trading|bought|buy|sold|sell|paid|pay|payment|deals?|dealings|owe|owed|gave|given|"
               r"gifts?|brought|coins?|price|cost|purchases?|holding(?! up\b))\b")  # "the herbs holding up?" asks no deal
    # "before" with a clause after it looks ahead ("before I go, could I buy a herb?", "before it goes stale, would you
    # buy a loaf?": the deal record read out for both, blind batch F); "before" alone looks back ("as I did before")
    PAST_RX = (r"\b(?:remember|recall|forget|forgot|agreed|planned|we said|you said|i said|told you|yesterday|earlier|"
               r"before(?!\s+(?:i|you|u|we|it|he|she|they|the|my|your|our|this|that|then|long|dark|dusk|nightfall)\b)|"
               r"already|last time|the other day|ago|first day|day one|so far|did (?:you|we|i)|didn'?t (?:you|we|i)|"
               r"who (?:paid|gave|owes?|owed|bought|sold|brought)|how (?:much|many) did|what did (?:i|we|you))\b")

    def asks_past_deal(self, line):
        """The asking sentences about you and them that ask after a past deal: the deal and the past in the same
        sentence. "Do you remember what I used to do? ... would you like to buy a loaf?" asks no past deal (bta_p15),
        however the two parts sit in one line."""
        return " ".join(s_ for s_ in re.split(r"(?<=[.!?])\s+", self.asking_part(line))
                        if not (self.v.world.person_in(s_, exclude=self.vid) and not re.search(r"\b(?:you|u|ya|we|us)\b", s_, re.I))
                        and re.search(self.DEAL_RX, self.deal_sense(s_)) and re.search(self.PAST_RX, s_.lower()))

    @staticmethod
    def deal_sense(sent):
        """A sentence, lower-cased, with the deal words that name no exchange taken out (batch E cause B: the record was
        read out for "do you remember my name and trade?" and "did those herbs I brought you help?"): a trade that is
        someone's work ("my trade", "by trade"), and a deal word inside a reference to a thing ("the herbs I brought
        you", "those nails you sold me"), unless the sentence asks whether they remember or recall it."""
        low = sent.lower()
        low = re.sub(r"\b(?:my|your|his|her|their|what|which) (?:old |former |own |usual |first )?(?:\w+ (?:and|or) )?trade\b(?!s)|\bby trade\b|\btrade (?:are|were|is) (?:you|u)\b", " ", low)
        # someone's own work, and work done or to do ("my old work", "the trade I used to work", "doing good work"):
        # work that is a life, not a deal between you (batch G: 'do you remember what my old trade was' got the deals)
        low = re.sub(r"\b(?:my|your|his|her|their|our) (?:old |former |own |usual |first )?(?:work|job)\b|\b(?:used to|i|we) work\b|"
                     r"\b(?:good|hard|honest|steady|fine) work\b", " ", low)
        if not re.search(r"\b(?:remember|recall|forget|forgot)\b", low):
            low = re.sub(r"\b(?:the|those|these|that|this|my|your)\s+(?:\w+\s+){1,3}?(?:that\s+|which\s+)?(?:i|you|u|we)\s+"
                         r"(?:just\s+)?(?:bought|sold|brought|gave|paid|traded)\b", " ", low)
        return low

    def about_us(self, line):
        """The part of a line about you and them, lower-cased: its sentences less those about someone else (another
        villager named, and no 'you'). "Maren gave me 20 coins for two herbs. Do you remember where I said I came
        from?" asks no deal of yours (feel_sonnet1); "didn't we settle the ore? i think you still owe me" does."""
        keep = [s_ for s_ in re.split(r"(?<=[.!?])\s+", line) if not (
            self.v.world.person_in(s_, exclude=self.vid) and not re.search(r"\b(?:you|u|ya|we|us)\b", s_, re.I))]
        return " ".join(keep).lower() or line.lower()

    def asks_about_them(self, line):
        """A question about the player themselves, in a sentence that asks it ("do you remember where I said I came
        from?", "what's my sister's name?"): words about them in a sentence that tells ("my sister Wren writes to me")
        ask nothing."""
        for s_ in re.split(r"(?<=[.!?])\s+", line):
            low_ = s_.lower()
            if not ("?" in s_ or QUESTION.search(s_)):
                continue
            if ABOUT_ME.search(s_) or any(re.search(rx, low_) for rx in SLOT_ASK.values()) or re.search(
                    r"\b(?:remember|recall|forget|forgot|know)\b[^?.!]{0,40}\b(?:me|my|i|i'?d|i've)\b", low_):
                return True
        return False

    def names_offer(self, o, line):
        """Does the line point back at this offer (its thing, its price, 'the deal', 'the job')?"""
        low = line.lower()
        items = self.task(o["id"])["requires"] if o["type"] == "job" else {o["item"]: o["qty"]}
        nums = {str(o.get("cost", "")), str(o.get("qty", ""))} - {""}
        if self.v.world.item_in(line)[0] in items:
            # a counter to this offer's price ("only 1 coin? how about 3 a loaf?") is about this offer, whatever its
            # numbers (round 15: taken as a new ask, then answered the other way round)
            if o["type"] in ("buy", "sell") and re.search(r"\b(?:how about|what about|make it|would you (?:do|take|give|pay)|could you do|"
                                                         r"only \d+|just \d+|\d+ coins? (?:for|each|a|per)|at least \d+)\b|\?!", low):
                return True
            # the same thing with other numbers ("2 herbs for 8" after "1 for 5") is a new ask, not this offer
            said_nums = set(re.findall(r"\d+", low)) | {str(n) for w_, n in (("one", 1), ("two", 2), ("three", 3), ("four", 4),
                                                                               ("five", 5), ("six", 6)) if re.search(r"\b%s\b" % w_, low)}
            return not (said_nums - nums) or o["type"] == "job"
        return bool(re.search(r"\b(?:deal|job|trade|offer|price|work)\b", low) or set(re.findall(r"\d+", low)) & nums)

    def find_item(self, content, line):
        """The thing and how many, from what step 1 settled (content), else the line; a number for something else
        ("for two coins") is never the count."""
        w = self.v.world
        item, c = w.item_in(content or "")
        if not item:
            item, c = w.item_in(line)
        elif not c:
            m = re.match(r"\s*(\d+|%s)\b" % COUNT_ALT, content or "", re.I)
            c = m.group(1).lower() if m else ""
            if not c:  # the model's summary has no count ("charcoal"): the player's own words do ("twelve charcoal")
                i2, c2 = w.item_in(line)
                c = c2 if i2 == item else ""
        nums = dict(COUNT_WORDS, a=1, an=1, some=1, **{"a couple": 2})
        qty = int(c) if c.isdigit() else nums.get(c, 1)
        return item, qty
        # (no "Nothing changes hands now": the writer said it as its own line, even right after a gift had moved,
        # tcc_p17; what moves is the game's, and the claim check holds the reply to it)

    def asked_price(self, line):
        """A coin amount the player names ("18 coins", "for 3", "give me 6", "make it 6"), or None."""
        nums = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "twelve": 12, "fifteen": 15, "twenty": 20}
        ms = list(re.finditer(r"\b(\d+|%s)\s*(?:coins?|gold)\b|\b(?:for|give me|make it|how about|what about|at least|pay me) (\d+)\b"
                              % "|".join(nums), line.lower()))
        if not ms:
            return None
        o = self.st.get("offer")
        things = self.v.world.items_named(line)
        if o and o.get("item") and len(things) >= 2:
            # several things priced in one line: the figure said with the deal's own thing
            low = norm(line)
            alts = "|".join(re.escape(a) for a in sorted(set([self.cat[o["item"]]["name"]] + self.cat[o["item"]].get("aliases", [])), key=len, reverse=True))
            mm = re.search(r"\b(?:%s)\b(?:\s+\w+){0,2}?\s+for\s+(\d+|%s)\b|\b(\d+|%s)\s+coins?\s+for\s+(?:the\s+|your\s+|my\s+)?(?:\w+\s+)?(?:%s)\b"
                           % (alts, "|".join(nums), "|".join(nums), alts), low)
            if mm:
                n = mm.group(1) or mm.group(2)
                return int(n) if n.isdigit() else nums[n]
        m = ms[-1]  # their own figure is the last they name: "only 3 coins for 3?! how about 6": 6
        n = m.group(1) or m.group(2)
        return int(n) if n.isdigit() else nums[n]

    def message_words(self, content):
        """A stored message as the reply note says it: "their name is Pip; Pip brought bread"."""
        return self.mem.plain(re.sub(r"^the traveller's name is", "their name is", content))

    def when_said(self, text):
        """A time later than now in the words ("tomorrow morning", "this evening", "later"): (day, period) or None."""
        low, day, now = text.lower(), self.v.day, self.v.period
        per = next((p for p in sorted(PERIODS, key=len, reverse=True) if re.search(r"\b%s\b" % p, low)), None)
        if re.search(r"\btonight\b", low):
            per = "night"
        if re.search(r"\bnoon\b", low):
            per = "midday"
        if re.search(r"\bday after tomorrow\b", low):
            return day + 2, per or "morning"
        if re.search(r"\btomorrow\b", low):
            return day + 1, per or "morning"
        if per and PERIODS.index(per) > now:
            return day, per
        if re.search(r"\blater\b", low) and now + 1 < len(PERIODS):
            return day, PERIODS[now + 1]
        return None

    def place_named(self, text):
        """A place of the village named in the words, by its main name, or None."""
        low = " %s " % text.lower()
        best = None
        for p in self.v.life["places"].values():
            for n in sorted(p.get("names", []), key=len, reverse=True):
                if re.search(r"(?<![a-z])%s(?![a-z])" % re.escape(n), low) and (best is None or len(n) > len(best[1])):
                    best = (p["names"][0], n)
        return best[0] if best else None

    def meet_place(self, line):
        """The place of a meeting in the words: a place of the village right after a word of meeting or coming
        ("meet at the well", "come by the forge", "see you at the tavern"), or None. A place of their own errand ("I'll
        sleep at the inn and see you tomorrow", "I'm out to the gate for ore") is no meeting place (gha_p19: both had
        become meetings)."""
        low = " %s " % line.lower()
        for p in self.v.life["places"].values():
            for n in sorted(p.get("names", []), key=len, reverse=True):
                if re.search(r"\b(?:meet(?: me| you| up)?|come (?:by|to|over to)|stop by|drop by|swing by|see you|find (?:me|you)|"
                             r"join (?:me|you)|go to|walk (?:me )?to|head to|over to)\s+(?:at\s+|by\s+|to\s+|near\s+|in\s+)?"
                             r"(?:the\s+|your\s+|my\s+)?%s\b" % re.escape(re.sub(r"^the ", "", n)), low):
                    return p["names"][0]
        return None

    def meeting_sentence(self, line):
        """The sentence of a line that asks to meet or go along: its time and place are the meeting's, nothing else in
        the line is (12-02, both writers' rounds: 'Thanks for the tip about the south gate. ... Shall we meet tomorrow
        afternoon for tea?' became a meeting at the gate; a message for Garrick, 'he's welcome to a slice if he stops
        by', became a plan with Maren that night). A sentence carrying word for someone else asks no meeting of you."""
        sents = [x for x in re.split(r"(?<=[.!?])\s+|\s+[—–-]\s+", line) if x.strip()]
        carry = r"\b(?:tell|let) (?:him|her|them|%s)\b|\bpass (?:it |this |that )?on\b" % "|".join(
            re.escape(n.split()[-1].lower()) for n in self.v.world.people if n)
        asks = [x for x in sents if (MEET_ASK.search(x) or self.meet_place(x)) and not re.search(carry, x.lower())]
        return " ".join(asks)

    def line_parts(self, line):
        """The asks in a line, in order (a question, a request, an offer), each a short piece of it; the rest is talk
        around them. A line asking several things had most of them left unanswered (dodges, a third of replies)."""
        pieces = []
        for sent in re.split(r"(?<=[.!?])\s+|\s+(?=(?:also|btw|oh,? and|and also|plus)\b)", line.strip()):
            sent = sent.strip(" ,;-—")
            if len(words(sent)) >= 2 and self.ASK.search(sent):
                pieces.append(sent)
        return pieces[:4]

    @staticmethod
    def buy_ask(line):
        """Asking whether or how they buy a thing ("do you buy iron ore too, one at a time?", "what would you pay for
        one?"): a question about trade, not the job's things offered (the job-rate question had become "Aye. Hand them
        over now.")."""
        return QUESTION.search(line) and re.search(
            r"\b(?:do|would|will|could|can) (?:you|u|ya) (?:also )?(?:buy|take|pay)\b|\bwhat (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|"
            r"\bhow much (?:do|would|will) (?:you|u|ya) (?:pay|give)\b|\bone at a time\b|\bsingly\b", line.lower())
