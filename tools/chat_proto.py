"""
Conversation prototype (Claude, 2026-11-26; owner: "all I want is actually feeling like I'm talking with someone").
A terminal village (Garrick and Elder Maren) outside Unreal, to get conversations right in minutes instead of editor
runs. The system (docs/CONVERSATION_FEEL.md, "The system: memory and requests"), for every line the player says:

  1. understand (tools/understand.py): what the line MEANS in context, in fixed fields, checked against the words
  2. decide (code, here): jobs, trades, messages to pass on, secrets, walks, roles: real decisions, through the
     villager's traits and how they feel about you; a refusal stands for the day
  3. remember (tools/memory.py): records the game owns (name, facts, what happened between you, promises, feelings)
  4. recall: a few plain sentences about what matters now, never raw old lines
  5. reply: a short prompt, the talk as real chat turns, "(what just happened: ...)" beside the line, one code check
     with one retry (never a canned line)

    python tools/chat_proto.py elder --fresh                 # chat (type /help); /talk blacksmith switches
    python tools/chat_proto.py blacksmith --script tools/feel_scripts/garrick_1126.txt --fresh --debug
"""
import os  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from convo.common import *  # noqa: E402,F401,F403
from convo.common import _emb_cache  # noqa: E402,F401
from convo.reading import ReadingMixin  # noqa: E402
from convo.records import RecordsMixin  # noqa: E402
from convo.trade import TradeMixin  # noqa: E402
from convo.jobs import JobsMixin  # noqa: E402
from convo.messages import MessagesMixin  # noqa: E402
from convo.decisions import DecisionsMixin  # noqa: E402
from convo.writing import WritingMixin  # noqa: E402

STATE = os.path.join(ROOT, "Saved", "proto", "village.json")


class Villager(ReadingMixin, RecordsMixin, TradeMixin, JobsMixin, MessagesMixin, DecisionsMixin, WritingMixin):
    # the order decide() goes through (convo/decisions.py): the core's stages with each part's own in their places; a
    # game without trade (the next game) leaves trade's out
    DECIDE_STAGES = ("offer_upkeep", "quote_eclipse", "job_offer_pay", "job_pay", "give_button", "read_price", "complaint",
                     "quote_numbers", "swap", "priced_offer", "read_handing", "hand_sale", "hand_job", "job_things",
                     "read_agrees", "accept_after_decline", "quote_agrees", "offer_answer", "work", "trade_request",
                     "why_prices", "trade", "typed_give")
    ACT_STAGES = ("unread", "borrow", "where_found", "why_prices", "swap_or_buy_back", "sale_is_job", "open_item",
                  "hand_over", "cancel", "new", "work_offered", "past_deals")

    def __init__(self, vid, village):
        self.vid, self.v = vid, village
        w = village.world
        life, personas, voices = village.life, village.personas, village.voices
        self.info = life["villagers"][vid]
        self.name = self.info["name"]
        self.traits = self.info["traits"]
        self.persona = next(p["persona"] for p in personas.values() if p["entity"] == vid)
        self.voice = voices.get(vid, {})
        # with how you see each of them (life.json villagers.<id>.knows): your own opinion of the others is yours to
        # give, and both sides tell the same story ('I don't know her well enough' vs 'known him long', tch_p19)
        knows = life["villagers"].get(vid, {}).get("knows", {})
        others = ["%s (%s, %s%s)" % (o["name"], o["role"].replace("the ", ""), o.get("pronouns", "they/them"),
                                     ("; to you: " + knows[k]) if knows.get(k) else "")
                  for k, o in w.villagers.items() if k != vid]
        self.village_line = "%s is a small village. The other people here: %s." % (w.village_name or "This", ", ".join(others))
        self.places_line = "Places, and which way they lie from the well: %s." % place_directions(life["places"])
        self.place_words = {w for pl in life["places"].values() for n_ in pl.get("names", []) for w in words(n_) if len(w) > 3}
        tasks, items = village.tasks, village.items
        self.cat = items["items"]
        trade = tasks["trade"].get(vid, {})
        self.sells, self.buys = trade.get("sells", []), trade.get("buys", [])
        self.sell_pct = tasks["pricing"]["sell_percent"] / 100.0
        # what the persona says you sell is what the game stocks (round 14: "tools and plain iron weapons" had Garrick
        # price a hammer he can't hand over, then deny selling one)
        goods = [re.sub(r"^\d+ ", "", self.items_text({i: 2})) for i in self.sells if i in self.cat]
        if goods:
            said = goods[0] if len(goods) == 1 else ", ".join(goods[:-1]) + " and " + goods[-1]
            self.persona = re.sub(r"\bYou sell .*?(?=,\s*and\s+you\b|\s+and\s+(?:need|you)\b|[.;])",
                                  "You sell %s (nothing else)" % said, self.persona, count=1)
        self.jobs = [t for t in tasks["tasks"] if t["giver"] == vid]
        self.st = village.state["villagers"].setdefault(vid, {"memory": {}, "job": None, "offer": None, "recent": [],
                                                              "stock": dict(items["start_inventory"].get(vid, {}))})
        self.mem = Memory(self.st["memory"], self.traits, embed, chatter)
        self.mem.listener_pron = w.pron(self.name)  # a message for me, with my own he/she in it, is said to me as "you"
        self.history = []
        self.last = {}
        self.trade_talk = False
        self.moved, self.received, self.gave, self.last_note = False, [], [], ""

    def say(self, line, button=None):
        t0 = time.time()
        self.cur_line = "" if button else line  # the line being answered (checks look at it too)
        self.cur_button = button
        mem, v = self.mem, self.v
        self.last_deal = None
        self.trade_talk = False  # a trade note this turn: the game shows Buy and Sell (menu_facts)
        self.fact, self.facts = None, []
        self.offer_before = self.st.get("offer")
        self.offers_made = []
        self.met_note = None
        self.moved, self.received, self.gave = False, [], []  # set when the game moves things or coins this line: only then may a reply say so
        self.declined = None  # the deal they turned down this line, if any (who keeps what)
        pname = (mem.person()["name"] or {}).get("value")
        if re.search(r"\b%s\b" % re.escape(self.name.split()[-1].lower()), line.lower()):
            self.st["told_name"] = True  # they called you by your name: they know it, so no introducing yourself
        if button:
            u = {"meaning": {"give": "The traveller hands something over.", "accept": "The traveller says yes to the offer.",
                             "decline": "The traveller says no to the offer."}[button],
                 "kind": "answer", "name": "", "facts": [], "request": {"type": "none", "target": "", "content": ""},
                 "agrees": "none", "toward": "none", "recall": [], "notes": []}
        else:
            u = understand(line, self.history[-4:], self.vid, v.world, pname, self.offer_text(), model=v.understand_model)
        t_u = time.time() - t0
        mem.talked(v.day)
        # they came as planned: talking with you on the day, at the hour or one either side, keeps the plan (nothing
        # ever kept one, so every plan read "it didn't happen" the next day: rounds 16 and Sonnet s1; from branch r15)
        kept_now = []
        for pr in mem.s["promises"]:
            here_ = self.place_now()
            if pr["kind"] in ("plan", "their_plan") and pr["state"] == "open" and pr.get("due_day") == v.day and pr.get("due_period") in PERIODS \
                    and abs(PERIODS.index(pr["due_period"]) - v.period) <= 1 \
                    and (pr["kind"] == "their_plan" or pr.get("where") in ("", "here", None) or not here_ or pr.get("where") == here_):
                pr["state"], pr["done_day"], pr["done_period"] = "kept", v.day, v.period
                kept_now.append(pr)
        added = self.remember(u, line) if not button else []
        self.acts = None
        if v.open_reading and not button:
            try:
                import dialogue_state
                items, acts = dialogue_state.read_acts(self, line, os.environ.get("VILLAGE_READER", "village-reader2") or v.understand_model)  # a reading-only model (village-reader2), if set
                self.acts = (items, acts)
                note = self.decide_acts(items, acts, u, line)
            except Exception as e:  # the reading failed: the old routing, and say so in the record
                self.acts = ("failed", repr(e)[:200])
                note = self.decide(u, line, button)
        else:
            note = self.decide(u, line, button)
        if kept_now and not button and all(k_["kind"] == "their_plan" for k_ in kept_now):
            note = (note + "; and also: " if note else "") + "they came back when they said they would: you're glad to see them"
        elif kept_now and not button:
            met = [k_ for k_ in kept_now if k_["kind"] == "plan"][-1]
            note = (note + "; and also: " if note else "") + ("they came to meet you as you'd agreed (%s): you're glad they came"
                                                             % (met["where"] if met["where"] not in ("", "here") else "here"))
        extra = self.other_parts(u, line, note, button)
        extra = [x for x in dict.fromkeys(extra) if x not in (note or "")]  # each part's answer once (a plan had come twice)
        if extra:
            note = (note + "; and also: " if note else "") + "; and also: ".join(extra)
        # every question of the line is answered (12-02 batches: 17 replies had a question with no decision, dropped or
        # made up). The game decides what it has records and rules for; the questions themselves are set before the
        # writer whenever a line asks more than one thing, or asks something the game had no note for
        qs = [q_.strip() for q_ in re.split(r"(?<=[.!?])\s+", self.asking_part(line)) if q_.strip()] if not button else []
        if len(qs) >= 2 or (qs and not note):
            note = (note + "; and also: " if note else "") + (
                "their questions, each answered in turn (from these notes where they cover it; otherwise as yourself, "
                "plainly, and say you don't know what you don't know): " + " / ".join('"%s"' % q_ for q_ in qs))
        # a question that names another villager carries what the game knows of when you last saw them, whatever its
        # form ('u end up seeing maren?' fits no form the ask-about reading knows, and the writer said "No, I haven't
        # seen her" with the meeting in its context; blind batch F)
        # (the line naming them anywhere, or the turn after one that did: 'u see him?' names no one, fixF replays)
        seen_ = self.last_met() if (qs or QUESTION.search(line)) and not button else ""
        named_ = self.v.world.person_in(line, exclude=self.vid) or (
            self.st.get("met_said_at") == len(self.history) - 2 and re.search(r"\b(?:he|she|him|her|they|them)\b", line, re.I))
        if seen_ and named_ and not re.search(r"\byou (?:saw|haven't seen)\b", note or ""):
            note = (note + "; and also: " if note else "") + seen_[0].lower() + seen_[1:].rstrip(".")
        if seen_ and named_:
            self.st["met_said_at"] = len(self.history)
        self.last_note = note
        past = bool(re.search(r"\b(yesterday|last time|earlier|the other day|what i said|what i did|before)\b", line, re.I))
        r = u["request"]["type"]
        about = (line + " " + u["meaning"]).lower()
        self.trade_talk = (r in ("buy", "sell", "price") or bool(self.st["offer"] and self.st["offer"]["type"] != "job")
                           or bool(v.world.item_in(about)[0]) or bool(set(words(about)) & v.trade_words))
        system, eps = self.system_prompt(u["meaning"] or line, past)
        self.system = system
        msgs = [{"role": "system", "content": system}]
        # the talk so far, newest first, up to a budget: the whole of a long talk had filled the writer's window (4096
        # tokens: ~4090 in by turn 33 of a 52-line talk, 4 tokens left, so 'The name is Pipp', 12-02); what passed
        # earlier stays in the records above, and whole exchanges are kept or dropped together
        keep, size = len(self.history), 0
        while keep >= 2 and size + len(self.history[keep - 1][1]) + len(self.history[keep - 2][1]) <= HISTORY_CHARS:
            size += len(self.history[keep - 1][1]) + len(self.history[keep - 2][1])
            keep -= 2
        for who, t in self.history[keep:]:
            msgs.append({"role": "user" if who == "player" else "assistant", "content": t})
        side = []
        if u["meaning"] and u["kind"] not in ("greeting", "farewell", "reaction") and not button:
            who = pname or "they"
            # your own name is "you" here too ("Tessa asks Garrick ..." read by Garrick is "Tessa asks you ...")
            side.append("they mean: " + Memory.to_you(u["meaning"].replace("The traveller's", who + "'s").replace("the traveller's", who + "'s")
                        .replace("The traveller", who).replace("the traveller", who), self.name))
        self.plan_parts = None
        plan = self.reply_plan(line, note) if not button and self.v.plans else None
        if plan:  # several asks: each with the game's answer to it, or theirs to answer (a reply plan)
            side.append(plan.replace("the traveller's", "their"))
        elif note:
            side.append("what just happened: " + note.replace("the traveller's", "their"))
        said = line + ("\n(%s)" % "; ".join(side) if side else "")
        msgs.append({"role": "user", "content": said})
        self.gens, self.blank_pair, self.rewrote, self.life_log = [], None, None, []
        reply = self.with_blanks(msgs, said) if self.v.facts and self.facts else None
        blanked = bool(reply)
        if reply:
            problem = None
        else:
            reply = self.generate(msgs)
            problem = self.check(reply)
        if problem:
            msgs[-1] = {"role": "user", "content": said + "\n(%s)" % problem}
            retry = self.generate(msgs)
            if self.check(retry):
                retry2 = self.generate(msgs)
                if not self.check(retry2) or (self.check_truth(retry) and not self.check_truth(retry2)):
                    retry = retry2
            # (a blank of its own making is as bad as a false word: shown raw, '[name]', owner's replayed playtest 12-04)
            hard = lambda x: (self.check_truth(x) or self.check_state(x) or self.check_price(x) or self.check_who(x)
                              or self.check_voice(x, system) or self.own_blank(x) or self.check_life(x))
            if not self.check(retry):
                reply = retry
            elif hard(reply):  # what is untrue goes, sentence by sentence; a style fault alone is not worth a stub
                kept = [x for x in re.split(r"(?<=[.!?])\s+", retry) if not hard(x)]
                reply = " ".join(kept) if kept else self.safe_line(msgs, said)
        if self.v.facts and self.facts and not blanked and all(not (set(b) & RAW_UNSAYABLE) for _, b in self.facts):
            # the blanks failed: the game's facts in its own plain sentences, and of the model's words only what states
            # no fact of its own (no number, thing, coins, or deal word), so a fact can't come out wrong or backwards
            own = [x for x in re.split(r"(?<=[.!?])\s+", reply) if x and not re.search(
                r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty)\b|\bcoins?\b|\b(?:sold|bought|paid|gave|traded|deal|price|owe|"
                r"buy|buying|sell|selling|keep|yours|mine|take it|take them|want it|want them|pay)\b", x, re.I)
                and not self.v.world.item_in(x)[0]]
            # a deal's terms in the game's own whole clause (who gives what, and the right question back)
            said_facts = [(b_["TERMS"][0].upper() + b_["TERMS"][1:] + ("" if b_["TERMS"][-1] in ".!?" else "."))
                          if "TERMS" in b_ else self.vary(t) for t, b_ in self.facts]
            reply = " ".join(said_facts + own[:1])
            self.rewrote = "game sentences"
            blanked = True  # the game's own words: true by being the records
        # a reply carrying the game's facts was checked against them already (values, numbers, the way round); the
        # claim reader on top misread a past deal told right as goods moving now and dropped it
        reply, self.claim_faults = (reply, []) if (self.v.facts and self.facts and blanked) else self.check_claims(reply, msgs, said)
        if self.v.drafts and self.touches_state(reply):
            # the reply read back against all the villager knows, and written again when false; not the game's own
            # sentences (code built them from the records), not small talk that can't contradict anything
            reply = self.draft_until_clean(reply, msgs, said)
        # a part of their line still unanswered gets its own short sentence, asked for alone (a small model asked to
        # cover three things in one reply still dropped one; one thing at a time it answers): checked like any reply
        self.cover_log = []  # each try: the part unanswered, the sentence written, kept or not (the replays print it)
        for _ in range(2):
            gap = self.uncovered(reply)
            # one sentence per part: a part still read as unanswered after its sentence is the reader missing the answer,
            # and a second sentence on it only said it again or said the opposite (coverE2: 4 of 4 seconds made it worse)
            if not gap or any(g_ == gap for g_, _, how_ in self.cover_log if how_ == "kept"):
                break
            ask_one = (line + "\n(You have already said: \"%s\". Now answer ONLY this part of what they said, in one short "
                       "sentence of your own, as yourself: \"%s\". You know %s well: say what you think, as yourself. No "
                       "numbers, prices or deals, and no news or events that aren't in what you know; if they ask for a fact "
                       "you don't have, say so plainly.)" % (reply, gap, " and ".join(o.name for o in self.v.villagers.values() if o is not self)))
            one = re.split(r"(?<=[.!?])\s+", self.generate(msgs[:-1] + [{"role": "user", "content": ask_one}]).strip())[0]
            self._cover_free = False
            # and it must be a sentence that says something: a bare "No." / "Stands." / "I don't know." tacked on after
            # an answer read as stiff fragments (s2 replays: stiff slips 16 -> 25 with the plan), and so did a repeat
            ow = set(words(one))
            # (no "must be a question" here: that is talk_on's rule for a follow-up, pasted into this loop on 12-01, and
            # every answer to a dropped part was thrown away since; batch E, 9 of 28 remaining faults were parts dropped)
            bad = (not one or self.check(one) or re.search(r"\d", one) or one.strip().lower() in reply.lower()
                   or len(words(one)) < 4
                   or re.fullmatch(r"\W*(?:no|yes|aye|nay|maybe|perhaps|i (?:don'?t|do not) know|not sure|stands)\b.{0,12}", one.strip(), re.I)
                   or any(len(ow & set(words(s))) >= max(3, int(0.7 * len(ow))) for s in re.split(r"(?<=[.!?])\s+", reply)))
            self._cover_free = True
            self.cover_log.append((gap, one, "dropped" if bad else "kept"))
            if bad:
                break
            reply = closed(reply) + " " + one
        self.followed = None
        self.stated_offer(reply)
        o_ = self.st.get("offer")
        if o_ and o_ is not self.offer_before and o_.get("type") in ("buy", "sell") and o_.get("cost") is not None:
            # the buttons show for an offer the reply never stated ('Healing herb is 5 coins each.' under [Accept]
            # [Decline], then 'I offered to sell you 1 herb', gma_p15): the game's own terms go in, once
            nums = [n_ for n_ in re.findall(r"\d+", digits(self.offer_terms(o_)))]
            if not all(re.search(r"\b%s\b" % n_, digits(reply.lower())) for n_ in nums):
                t_ = self.offer_terms(o_)
                reply = reply.rstrip() + " " + t_[0].upper() + t_[1:] + ("" if t_[-1] in ".!?" else ".")
        elif o_ and o_ is not self.offer_before and o_.get("type") == "job" and self.task(o_["id"]):
            # the job on the table is said too ('Selling?' under the job's buttons, gma_p18)
            pay_ = self.task(o_["id"])["reward"].get("coin", 0)
            if not re.search(r"\b%d\b" % pay_, digits(reply.lower())):
                reply = reply.rstrip() + " I need %s brought to me; %d coins when you do. Will you?" % (o_["want"], pay_)
        reply = self.own_question_cut(reply, note, button)
        reply = self.talk_on(reply, line, note, u, msgs)
        self.keep_sent_word(note, reply)
        if getattr(self, "asking", None) and "?" in reply and self.asking not in self.st["asked"]:
            self.st["asked"].append(self.asking)  # asked once; not again
        reply = self.tidy(reply)  # whichever way it was made (the blanks, the game's own sentences, a retry)
        self.history += [("player", line), ("npc", reply)]
        # your answer to what they asked of your wishes ("would Maren buy candles this winter?" - "I have no need for
        # candles this winter"), kept: the game decides no stance there, so the answer had lived only in the talk, and
        # two days on she said "I did not say a thing about candles" (s3_p22n). Recalled by meaning like any episode.
        if not button and not self.moved and QUESTION.search(line) and re.search(
                r"\b(?:would|will|do|does|could|might|can) (?:you|u|ya)\b[^?]{0,50}\b(?:want|need|like|buy|take|order|"
                r"be interested|care for|use|have use)\b|\binterested in\b|\bany (?:need|use) for\b", line, re.I):
            said_ = " ".join(re.split(r"(?<=[.!?])\s+", reply.strip())[:2])
            self.mem.add_episode("answered", "They asked you: \"%s\" You answered: \"%s\"" % (line.strip()[:160], said_[:200]), self.v.day)
        elif not button and not self.moved and any(("?" in x or QUESTION.search(x)) and re.search(r"\b(?:you|your|yours|u|ur)\b", x, re.I)
                                                     and not re.search(r"\b(?:sell|buy|price|cost|coins?|pay|job|work for me|deal)\b", x, re.I)
                                                     for x in re.split(r"(?<=[.!?])\s+", line)):
            # a question about you ('what are you working on today?'), and your answer: kept as your own word, so it is
            # recalled, not denied, later ('I haven't seen the horseshoe', glc_p19)
            said_ = " ".join(re.split(r"(?<=[.!?])\s+", reply.strip())[:2])
            if not re.search(r"\d", said_):
                self.mem.add_episode("answered", "They asked you: \"%s\" You answered: \"%s\"" % (line.strip()[:160], said_[:200]), self.v.day)
        elif not button and not self.moved:
            # what you said of yourself and your day ("I'm finishing a horseshoe for the miller"), kept as your own word,
            # so it is recalled, not denied, later ('I haven't seen the horseshoe', glc_p19); never deals, numbers or goods
            # (the game's records hold those)
            own_ = [x for x in re.split(r"(?<=[.!?])\s+", reply.strip())
                    if re.match(r"\W*(?:i'?m|i am|i'?ve|i have|i was|i'?ll|i will|i'?d|my|i\s+\w+(?:ed|ing))\b", x, re.I)
                    and not re.search(r"\d|\bcoins?\b|\b(?:sell|sold|buy|bought|pay|paid|deal|owe|job|work for you|bring me)\b", x, re.I)
                    and len(words(x)) >= 5]  # a thing in your own doings is fine ("finishing a horseshoe"); with a deal word or number it is not
            if own_:
                self.mem.add_episode("said", "You told them about yourself: \"%s\"" % own_[0][:200], self.v.day, weight=4)
        if re.search(r"\b%s\b" % re.escape(self.name.split()[-1]), reply):
            self.st["told_name"] = True
        self.st["recent"] = (self.st["recent"] + [reply])[-12:]
        if not button:
            added += self.remember_after(u)
        self.last = {"claim_faults": getattr(self, "claim_faults", []), "moved_text": self.moved_text(), "u": u, "note": note, "added": added, "eps": [e["text"] for e in eps], "problem": problem,
                     "t_understand": t_u, "t": time.time() - t0, "system": system, "said": said,
                     "msgs": msgs,  # the turn's base input (see "train" for the call the reply came from)
                     # for training: the exact input of the model call whose own words became the reply, and those words
                     # (blanks unfilled); none when the game rewrote the reply (rescued, cut, or its own sentences)
                     "train": self.train_record(reply), "rewrote": self.rewrote}
        v.save()
        # Blind rounds can be sorted by cause from the log, without a replay.
        if os.environ.get("VILLAGE_TURN_LOG", "1") != "0" and os.path.abspath(STATE) != os.path.abspath(os.path.join(ROOT, "Saved", "proto", "village.json")):
            try:
                reading = getattr(self, "acts", None)
                is_reading = isinstance(reading, tuple) and len(reading) == 2
                open_items = [entry[0] for entry in reading[0] if isinstance(entry, (list, tuple)) and entry] if is_reading and isinstance(reading[0], list) else None
                acts = ([{key: act.get(key) for key in ("does", "item", "kind", "thing", "qty", "coins")} for act in reading[1]]
                        if is_reading and isinstance(reading[1], list) else None)
                turn = {"t": datetime.datetime.now().astimezone().isoformat(), "day": v.day,
                        "period": PERIODS[v.period], "villager": self.name, "button": button, "line": line,
                        "acts": acts, "open": open_items, "note": self.last_note, "moved": self.moved,
                        "received": self.received, "gave": self.gave, "reply": reply,
                        "inv": dict(v.state.get("inv", {})),
                        # why a reply is the game's and not the model's (12-01): what the checks found and the model's drafts
                        "rewrote": getattr(self, "rewrote", None), "problem": locals().get("problem"),
                        "drafts": [g[1][:300] for g in getattr(self, "gens", [])][:5],
                        "followed": getattr(self, "followed", None), "life": getattr(self, "life_log", [])}
                with open(os.path.join(os.path.dirname(os.path.abspath(STATE)), "turns.jsonl"), "a", encoding="utf-8") as log:
                    log.write(json.dumps(turn, ensure_ascii=False) + "\n")
            except Exception:
                pass
        return reply

    def end_conversation(self):
        if self.st["offer"]:
            self.st["offer"] = None  # walking away is not a yes
        self.history = []
        self.st["recalled"] = []  # a new conversation may ask again


class Village:
    def __init__(self, model, understand_model, fresh, claims=False, facts=True, drafts=False, diet=True, records=False, think=False, plans=True,
                 full_memory=False, open_reading=None):
        self.model, self.understand_model, self.claims, self.facts, self.drafts = model, understand_model, claims, facts, drafts
        # open_reading (2026-11-30, docs/DIALOGUE_STATE.md): the line is read against the numbered open items
        # (dialogue_state.read_acts) and each act decided by the game's own handlers, in place of the pattern routing
        # in decide; off by default until paired blind rounds say otherwise. VILLAGE_OPEN_READING=1 turns it on.
        # on by default since 2026-11-30 with the trained reader (village-reader2): blind rounds mean 4.9 -> 6.4, wrong
        # 12.7% -> 7.3%; VILLAGE_OPEN_READING=0 for the old pattern routing
        self.open_reading = open_reading if open_reading is not None else os.environ.get("VILLAGE_OPEN_READING", "1") == "1"
        # button_deals (2026-11-30, owner: "whatever you think is best ... if it doesn't break the immersion too much"):
        # goods and coins move only on a button (Accept / Give, a handshake); typed words propose, haggle, agree and
        # ask, and the villager answers them, but a misread can never move the wrong thing. Deals going wrong capped
        # every 11-29 blind round at 4. VILLAGE_BUTTON_DEALS=1 turns it on.
        self.button_deals = os.environ.get("VILLAGE_BUTTON_DEALS", "1") == "1"  # on by default since 2026-11-30 (paired blind rounds)
        # full_memory (owner, 2026-11-29, to measure): everything between you and this player is in the prompt every turn
        # (no diet, no scope filter), so remembering doesn't hang on the game seeing that a line asks about the past
        self.full_memory = full_memory
        # the life check (12-04): sentences telling a life read against the facts of lives; VILLAGE_LIFE_CHECK=0 for A/B
        self.life_check = os.environ.get("VILLAGE_LIFE_CHECK", "1") != "0"
        # diet: the prompt carries only the places and player facts the line touches. Measured on all 15 rounds
        # (2026-11-28) with the cleaned fact store: 11.7% -> 9.8% wrong, ok 43% -> 44%; on by default
        self.diet = diet
        self.think = think  # the reply model thinks before it answers (slower; for hybrid models)
        self.plans = plans  # a line asking several things gets a reply plan, each part with the game's answer or theirs
        self.records = records  # the shared past told in the game's own sentence ([RECORD]); see with_blanks
        load = lambda p: json.load(open(os.path.join(ROOT, p), encoding="utf-8"))
        self.life, self.personas, self.voices = load("data/life.json"), load("tools/personas.json"), load("data/voices.json")
        self.tasks, self.items = load("data/tasks.json"), load("data/items.json")
        self.schedules = load("data/schedules.json")["schedules"]
        self.world = World()
        self.state = {"day": 1, "period": 1, "inv": dict(self.items["start_inventory"].get("player", {})), "villagers": {}}
        if not fresh and os.path.exists(STATE):
            self.state = json.load(open(STATE, encoding="utf-8"))
        named = [(pl["names"][0], pl["x"], pl["y"]) for pl in self.life["places"].values() if pl.get("names")]
        spots, self.gather_spots = {}, []
        for g in load("data/gather.json")["spots"]:
            near = min(named, key=lambda n: (n[1] - g["x"]) ** 2 + (n[2] - g["y"]) ** 2)[0]
            spots.setdefault(self.items["items"][g["item"]]["name"], []).append("%s near %s" % (g.get("label", "some"), near))
            self.gather_spots.append((g["item"], g.get("label", "some"), near))
        self.gathering = "; ".join("%s: %s" % (k, " and ".join(v)) for k, v in spots.items())
        Memory.village_people = set(self.world.people) | self.world.here | self.world.titles
        # what talk of trade sounds like here: the general words, and this game's trades and workplaces ("forge", "smith")
        self.trade_words = TRADE_WORDS | self.world.work_words | {r for r in self.world.role_phrases if " " not in r}
        self.villagers = {vid: Villager(vid, self) for vid in self.world.villagers}

    day = property(lambda s: s.state["day"])
    period = property(lambda s: s.state["period"])
    inv = property(lambda s: s.state["inv"])

    def save(self):
        os.makedirs(os.path.dirname(STATE), exist_ok=True)
        json.dump(self.state, open(STATE, "w", encoding="utf-8"), ensure_ascii=False)

    def meet(self):
        """The villagers meet (their lives bring them together each day): promised messages are passed on. If the
        listener already knows it (the player told them first), the promise is simply done."""
        out = []
        # that they met is a fact too: asked "did you see Garrick?" right after, they had said "I haven't seen him this
        # morning" (blind batch F, 8 of 58 faults; owner's UE5 playtest). Kept as when, read by today_line and the notes.
        self.state["met"] = {"day": self.day, "period": self.period}
        for a in self.villagers.values():
            for pr in a.mem.s["promises"]:
                if pr["state"] != "open" or pr["kind"] != "pass_message":
                    continue
                b = next((x for x in self.villagers.values() if x.name == pr["to_whom"]), None)
                if not b:
                    continue
                pr["done_day"] = self.day
                rest = pr["what"]
                m = re.match(r"the traveller's name is (\w+)(?:\s*;\s*(.*))?$", rest, re.I)
                if m:  # the name is a record itself; anything else the message said is passed on as well
                    rest = (m.group(2) or "").strip()
                    known = b.mem.person()["name"]
                    if known and known["value"].lower() == m.group(1).lower():
                        pr["state"] = "moot" if not rest else "kept"
                        out.append("%s went to tell %s %s's name, but %s already knew it" % (a.name, b.name, a.mem.display(), b.name))
                    else:
                        b.mem.set_name(m.group(1).capitalize(), self.day, source=a.name)
                        pr["state"] = "kept"
                        out.append("%s told %s %s's name" % (a.name, b.name, m.group(1).capitalize()))
                if rest:
                    text = a.mem.plain(rest) if a.mem.person()["name"] else rest  # by the name the teller knows them by
                    an = a.mem.person()["name"]
                    if an and not b.mem.person()["name"] and an["value"].lower() in text.lower():
                        b.mem.set_name(an["value"], self.day, source=a.name)  # "Sam asked me to tell you...": now you know it
                    b.mem.s.setdefault("heard", []).append({"from": a.name, "about": "player", "day": self.day, "said_day": pr["day"],
                                                             "kind": "message", "text": text})
                    pr["state"] = "kept"
                    out.append("%s told %s: %s" % (a.name, b.name, text))
        self.save()
        return out

    def next_day(self):
        """Night passes; in the morning the villagers meet (so what they pass on is this morning's news)."""
        self.state["day"] += 1
        self.state["period"] = 1
        for vil in self.villagers.values():
            vil.mem.overnight(self.day)
        out = self.meet()
        self.save()
        return out


HELP = """/talk <blacksmith|elder>  go and talk to someone else (ends this conversation)
/bye       end this conversation      /day   next day (the villagers meet first)
/meet      the villagers meet now     /time  time of day moves on
/give      the Give button            /accept, /decline   the offer buttons
/wares     the trade menu's lists     /buy <thing> [n], /sell <thing> [n]   trade (fixed prices; then /accept)
/inv       what you carry             /mem   what they remember (records)
/prompt    the last prompt            /quit"""


def main():
    ap = argparse.ArgumentParser()
    in_game = [k for k, v in json.load(open(os.path.join(ROOT, "data", "life.json"), encoding="utf-8"))["villagers"].items()
               if v.get("in_game", True)]  # whoever this game's data puts in it
    ap.add_argument("villager", choices=in_game)
    ap.add_argument("--tier", choices=["16gb", "8gb"], default="16gb", help="16gb: Nemotron 3.5 Bolt E4B, 8gb: Qwen3 4B Instruct 2507 (model screen, 2026-11-29)")
    ap.add_argument("--model", default=None, help="override the tier's model")
    ap.add_argument("--understand-model", default=None, help="the model for step 1 (default: --model)")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--script")
    ap.add_argument("--debug", action="store_true")
    args = ap.parse_args()
    args.model = args.model or TIERS[args.tier]
    v = Village(args.model, args.understand_model or args.model, args.fresh)
    cur = v.villagers[args.villager]
    print("== %s (%s). /help for commands.\n" % (cur.name, args.model))
    lines = open(args.script, encoding="utf-8").read().splitlines() if args.script else None
    while True:
        if lines is not None:
            if not lines:
                break
            line = lines.pop(0).strip()
            if not line or line.startswith("#"):
                continue
            print("you> " + line)
        else:
            try:
                line = input("you> ").strip()
            except EOFError:
                break
        if not line:
            continue
        cmd = line.split()[0]
        if cmd == "/quit":
            break
        if cmd == "/help":
            print(HELP); continue
        if cmd == "/talk":
            cur.end_conversation()
            cur = v.villagers[line.split()[1]]
            print("   (you walk over to %s)\n" % cur.name); continue
        if cmd == "/bye":
            cur.end_conversation(); print("   (conversation over)\n"); continue
        if cmd == "/meet":
            cur.end_conversation()
            for x in v.meet() or ["nothing to pass on"]:
                print("   (%s)" % x)
            print(); continue
        if cmd == "/day":
            cur.end_conversation()
            for x in v.next_day():
                print("   (%s)" % x)
            print("   (next day: day %d)\n" % v.day); continue
        if cmd == "/time":
            v.state["period"] = (v.period + 1) % len(PERIODS); v.save()
            print("   (it is now %s)" % PERIODS[v.period]); continue
        if cmd == "/inv":
            print("   you carry: %s" % ", ".join("%s x%d" % (k, n) for k, n in v.inv.items() if n)); continue
        if cmd == "/mem":
            print(json.dumps({k: x for k, x in cur.mem.s.items()}, default=lambda o: None, ensure_ascii=False, indent=1)[:4000])
            continue
        if cmd == "/prompt":
            print(cur.last.get("system", "")); print("--- last line as sent:\n" + cur.last.get("said", "")); continue
        if cmd == "/wares":
            sell, buy = cur.wares()
            print("   %s sells: %s" % (cur.name, "; ".join(sell) or "nothing"))
            print("   %s buys: %s" % (cur.name, "; ".join(buy) or "nothing")); continue
        if cmd in ("/buy", "/sell"):
            rest = line.split()[1:]
            qty = int(rest[-1]) if rest and rest[-1].isdigit() else 1
            thing = " ".join(rest[:-1] if rest and rest[-1].isdigit() else rest)
            print("%s> %s" % (cur.name, cur.menu_trade(cmd[1:], thing, qty)))
            if cur.st.get("menu_quote"):
                print("   [Accept] [Decline]")
            print(); continue
        if cmd in ("/accept", "/decline") and cur.st.get("menu_quote"):
            print("%s> %s" % (cur.name, cur.menu_trade(cmd[1:])))
            print(); continue
        button = {"/give": "give", "/accept": "accept", "/decline": "decline"}.get(cmd)
        if button:
            line = {"give": "Here, take these.", "accept": "Yes, it's a deal.", "decline": "No thanks, not now."}[button]
            print("   (button: %s)" % button)
        reply = cur.say(line, button)
        print("%s> %s" % (cur.name, reply))
        if cur.last.get("moved_text"):
            print("   (%s)" % cur.last["moved_text"])
        if v.button_deals and cur.ui_hint():
            print("   %s" % cur.ui_hint())
        if args.debug:
            L, u = cur.last, cur.last["u"]
            bits = ["%.1fs (understand %.1fs)" % (L["t"], L["t_understand"]), "%s: %s" % (u["kind"], u["meaning"])]
            if u["request"]["type"] != "none":
                bits.append("request %s -> %s: %s" % (u["request"]["type"], u["request"]["target"], u["request"]["content"]))
            if u["agrees"] != "none":
                bits.append("agrees " + u["agrees"])
            if u["toward"] != "none":
                bits.append("toward " + u["toward"])
            if L["note"]:
                bits.append("decided: " + L["note"])
            if L["added"]:
                bits.append("stored: " + "; ".join(L["added"]))
            if L["eps"]:
                bits.append("recalled: " + "; ".join(L["eps"]))
            if L["problem"]:
                bits.append("retried: " + L["problem"])
            if u.get("notes"):
                bits.append("checks: " + "; ".join(u["notes"]))
            print("   [" + "\n    ".join(bits) + "]")
        print()


if __name__ == "__main__":
    main()
