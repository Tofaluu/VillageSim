"""
Python mirror of the game's tasks and trade rules (VillageQuestSubsystem.cpp). Data comes from data/tasks.json, shared with
the game. The game detects intents (asking for work, accepting, declining, buying, selling) from whole-word tokens and
decides every outcome against the inventory, trust and task state; the model only phrases what happened.
"""
import json
import math
import re
import os

import village_prompts as vp
import village_world as w

ROOT = w.ROOT
with open(os.path.join(ROOT, "data", "tasks.json"), encoding="utf-8") as _f:
    DATA = json.load(_f)

TASKS = DATA["tasks"]
TRADE = DATA["trade"]
PRICING = DATA["pricing"]
INTENTS = DATA["intents"]
NOTES = DATA["notes"]
NEEDS = DATA["needs"]  # spec J1: what villagers' work uses, and when a shortage becomes a job
MAKES = DATA.get("makes", {"villagers": {}})  # spec NV3: what villagers' work makes from inputs while below max
with open(os.path.join(w.ROOT, "data", "gather.json"), encoding="utf-8") as _gf:
    GATHER_ITEMS = {s["item"] for s in json.load(_gf)["spots"]}


def _has(line, intent):
    toks = w.tokens(line)
    padded = " " + " ".join(toks) + " "
    spec = INTENTS[intent]
    return any(t in toks for t in spec.get("words", [])) or any((" " + p + " ") in padded for p in spec.get("phrases", []))


def read_intent(line):
    """Spec A7: what the trade and job rules read from a line's words, before any offer is considered: ask_work, or an item named
    with selling, buying or a price question (what Quests.handle reads, without the pending-offer part). Mirrors
    UVillageQuestSubsystem::ReadIntent."""
    items = w.mentioned_items(line)
    sell = bool(items) and _has(line, "sell") and not w.is_gift_line(line)
    pays = any((" " + p + " ") in " " + " ".join(w.tokens(line)) + " " for p in DATA["intents"]["ask_price"]["pays_phrases"])
    buy = bool(items) and _has(line, "buy") and not (pays and _has(line, "ask_price") and not sell)
    ask_price = bool(items) and _has(line, "ask_price") and not buy and not sell
    return {"ask_work": _has(line, "ask_work"), "sell": sell, "buy": buy, "ask_price": ask_price, "items": items}


def reads(line):
    """The trade and job rules read something from the line (spec A7)."""
    r = read_intent(line)
    return r["ask_work"] or r["sell"] or r["buy"] or r["ask_price"]


def is_farewell(line):
    """Spec C6: is the player taking leave? A farewell word anywhere; a farewell phrase only as a whole clause or at the end of a
    clause that is not a question, optionally followed by trailing words ('I have to go now'). Mirrors UVillageQuestSubsystem::IsFarewell."""
    spec = INTENTS["farewell"]
    if any(t in spec["words"] for t in w.tokens(line)):
        return True
    trailing = [tuple(t.split()) for t in spec["trailing"]]
    for clause in re.findall(r"[^.!?,;:]+[.!?,;:]*", line):
        toks = w.tokens(clause)
        question = clause.rstrip().endswith("?")
        while toks:
            s = " ".join(toks)
            if s in spec["clause_phrases"]:
                return True
            if not question and any(s == p or (s.endswith(" " + p) and all(t in spec["lead"] for t in s[:-len(p)].split()))
                                    for p in spec["clause_end_phrases"]):
                return True
            cut = next((len(t) for t in trailing if len(toks) > len(t) and tuple(toks[-len(t):]) == t), 0)
            if not cut:
                break
            toks = toks[:-cut]
    return False


def _fill(template, **kv):
    for k, v in kv.items():
        template = template.replace("{%s}" % k, str(v))
    return template


def _percent_for(trust):
    for min_trust, pct in PRICING["multipliers"]:
        if trust >= min_trust:
            return pct
    return PRICING["multipliers"][-1][1]


def sell_price(item, qty, trust):
    """What the NPC asks for items it sells to the player (rounded up, at least 1)."""
    return max(1, (w.CATALOGUE[item]["value"] * qty * _percent_for(trust) + 99) // 100)


def buy_price(item, qty):
    """What the NPC pays for items it buys from the player (rounded down, at least 1)."""
    return max(1, w.CATALOGUE[item]["value"] * qty * PRICING["sell_percent"] // 100)


with open(os.path.join(w.ROOT, "prompts", "goods.json"), encoding="utf-8") as _f:
    GOODS = json.load(_f)


def price_mismatches(reply, npc, trust, notes, asked=()):
    """Spec T11: '<n> coins' said in a sentence that names an item must be that item's game price (sell or buy, or a total
    the game just quoted in its notes). Returns descriptions of the wrong ones, e.g. '3 coins for iron daggers (game: sells
    at 20, buys at 10)'."""
    allowed_extra = vp.numbers_in(notes)
    out = []
    for sentence in re.findall(r"[^.!?]+[.!?]*", reply):
        items = [it for it, _ in w.mentioned_items(sentence) if it != "coin"] or [it for it in asked if it != "coin"]  # an answer about what was asked
        answered = bool(notes.strip()) and bool(set(items) & set(asked))  # the game answered about these items this turn: only what it said counts
        for amount in vp.price_claims(sentence):
            if not items or amount in allowed_extra:
                continue
            ok = set()
            for it in items:
                if not (answered and it in asked):
                    ok |= {sell_price(it, 1, trust), buy_price(it, 1)}
            if amount not in ok:
                out.append("%d coins for %s (the game's prices: %s)" % (amount, " / ".join(w.name_of(it, 2).split(" ", 1)[1] for it in items),
                                                                         "; ".join("%s: sells at %d, buys at %d" % (w.name_of(it, 2).split(" ", 1)[1], sell_price(it, 1, trust), buy_price(it, 1)) for it in items)))
    return out


JOB_OFFER = re.compile("|".join("(?:%s)" % p for p in vp._GUARD["job_offer_patterns"]), re.I)
NEGATION = re.compile(vp._GUARD["negation_pattern"], re.I)
CLAUSE = re.compile(vp._GUARD["clause_break_pattern"], re.I)


def job_offers(sentence):
    """Spec T12: does the sentence ask the player to do a job? A negation earlier in the same clause makes it a refusal."""
    for m in JOB_OFFER.finditer(sentence):
        before = CLAUSE.split(sentence[:m.start()])[-1]
        if not NEGATION.search(before):
            return True
    return False


class Quests:
    def work_section(self, npc):
        """Mirror of UVillageQuestSubsystem::WorkSection: the job the NPC really has for the player (spec T12)."""
        active, pend = self.active_task(npc), self.pending.get(npc, {})
        if active:
            return _fill(GOODS["work_active"], offer=active["offer"]) + self.stock_line(npc)
        if pend.get("kind") == "task":
            return _fill(GOODS["work_offered"], offer=next(t for t in self.all_tasks() if t["id"] == pend["id"])["offer"]) + self.stock_line(npc)
        return (GOODS["work_open"] if self.task_for(npc) else GOODS["work_none"]) + self.stock_line(npc)

    def offer_omissions(self, reply, npc, event):
        """Spec T17: when the game offered a job this turn (event 'offered'), the reply must name what it asks for; [the note] if it
        names none of the job's items. Mirrors UVillageQuestSubsystem::OfferOmissions."""
        pend = self.pending.get(npc, {})
        if event != "offered" or pend.get("kind") != "task":
            return []
        job = next((t for t in self.all_tasks() if t["id"] == pend["id"]), None)
        if not job or {it for it, _ in w.mentioned_items(reply)} & set(job["requires"]):
            return []
        return [_fill(GOODS["offer_left_out"], offer=job["offer"])]

    def job_mismatches(self, reply, npc, notes):
        """Spec T12: sentences offering the player a job the NPC does not have. A job is real when the game offered it this turn
        (its text is in the notes), it waits for an answer, or it is under way; the sentence may name only that job's items."""
        allowed, real, numbers = set(), False, set()
        for t in self.all_tasks():
            if t["giver"] == npc and (t["offer"] in notes or self.status.get(t["id"]) == "active"
                                      or (self.pending.get(npc, {}).get("kind") == "task" and self.pending[npc]["id"] == t["id"])):
                real = True
                allowed |= set(t["requires"])
                numbers |= set(t["requires"].values()) | set(t["reward"].values())  # spec T16: the job's own numbers
        out = []
        for s in re.findall(r"[^.!?]+[.!?]*", reply):
            if not job_offers(s):
                continue
            items = {it for it, _ in w.mentioned_items(s) if it != "coin"}
            if real and items <= allowed and vp.numbers_in(s) <= numbers:  # its items, and only its numbers (spec T16)
                continue
            out.append("a job you do not have: \"%s\"" % s.strip()[:70])
        return out

    def goods_section(self, npc, trust):
        """Mirror of UVillageQuestSubsystem::GoodsSection: what the NPC really trades, at the game's prices (spec T8)."""
        rules = TRADE.get(npc)
        if rules is None:
            return GOODS["none"]
        if trust <= PRICING["refuse_below"]:
            return GOODS["refuse"]
        out = GOODS["header"]

        def plural(it):
            return w.name_of(it, 2).split(" ", 1)[1]

        def amount(it, n):
            return w.name_of(it, n) if n != 1 else "1 " + w.name_of(it, 1)
        for it in rules["sells"]:
            n = w.count(self.inv, npc, it)
            if n > 0:
                out += GOODS["sells"].replace("{item}", plural(it)).replace("{price}", str(sell_price(it, 1, trust))).replace("{stock}", amount(it, n))
            else:
                out += GOODS["sells_out"].replace("{item}", plural(it))
        for it in rules["buys"]:
            if it != "coin":
                out += GOODS["buys"].replace("{item}", plural(it)).replace("{price}", str(buy_price(it, 1)))
        return out + GOODS["footer"]

    def __init__(self, inv):
        self.inv = inv
        self.status = {}   # task id -> "active" | "done"
        self.progress = {}  # task id -> {item: brought so far} (spec T14: a job may be brought in parts)
        self.pending = {}  # npc entity -> proposal dict
        self.made = []     # spec J1: jobs made from villagers' shortages (kept in the save with the rest)
        self.used = {}     # (npc, item) -> what its work used and has not yet taken from the stock (a fraction of one)
        self.made_acc = {}     # spec NV3: (npc, item) -> production fraction accrued
        self.made_inputs = {}  # spec NV3: (npc, input) -> fractional input consumed by production

    def all_tasks(self):
        """The fixed story jobs, then the jobs made from shortages (spec J1)."""
        return TASKS + self.made

    def obtainable(self, item, npc):
        """Spec J1: the village can supply item to npc: it is gathered somewhere, or another villager sells it and has some."""
        return item in GATHER_ITEMS or any(item in t.get("sells", []) and who != npc and w.count(self.inv, who, item) > 0
                                           for who, t in TRADE.items())

    def need_job(self, npc):
        """Spec J1: the job npc's worst-first shortage makes (the first in data order with a shortfall of at least min_short the
        village can supply, and a reward it can pay), added to the jobs; None if none. Mirrors UVillageQuestSubsystem::NeedJob."""
        for n in NEEDS["villagers"].get(npc, []):
            item, stock = n["item"], w.count(self.inv, npc, n["item"])
            short = n["keep"] - stock
            if short < NEEDS["min_short"] or not self.obtainable(item, npc):
                continue
            qty = min(short, NEEDS["max_qty"])
            coins = min(w.count(self.inv, npc, "coin"), -(-buy_price(item, qty) * (100 + NEEDS["bonus_percent"]) // 100))
            if coins < 1:
                continue
            k = sum(1 for t in self.made if t["giver"] == npc and item in t["requires"])
            items = w.describe([(item, qty)])
            job = {"id": "need_%s_%s_%d" % (npc, item, k + 1), "giver": npc, "title": _fill(NEEDS["title"], items=items),
                   "offer": _fill(NEEDS["offer"], item=w.CATALOGUE[item]["name"], stock=stock, keep=n["keep"], items=items),
                   "requires": {item: qty}, "reward": {"coin": coins}, "trust": NEEDS["trust"], "min_trust": NEEDS["min_trust"]}
            self.made.append(job)
            return job
        return None

    def task_for(self, npc):
        """The job npc has for the player: a fixed one not yet taken, an open job made from a shortage, or a new one (spec J1)."""
        for t in self.all_tasks():
            if t["giver"] == npc and t["id"] not in self.status:
                return t
        return self.need_job(npc)

    def active_task(self, npc):
        for t in self.all_tasks():
            if t["giver"] == npc and self.status.get(t["id"]) == "active":
                return t
        return None

    def use(self, npc, activity, minutes):
        """Spec J1: npc spent `minutes` at `activity`: its work uses up what it needs (whole items leave the stock, never below 0)."""
        for n in NEEDS["villagers"].get(npc, []):
            if n["during"] != activity:
                continue
            key = (npc, n["item"])
            self.used[key] = self.used.get(key, 0.0) + n["per_hour"] * minutes / 60.0
            whole = int(self.used[key])
            if whole > 0:
                take = min(whole, w.count(self.inv, npc, n["item"]))
                if take:
                    self.inv[npc][n["item"]] = w.count(self.inv, npc, n["item"]) - take
                self.used[key] -= whole

    def make(self, npc, activity, minutes):
        """Spec NV3: npc spent `minutes` at `activity`: makes goods at per_hour while stock < max and inputs are held.
        Time spent blocked is not banked. Mirrors UVillageQuestSubsystem::Make."""
        for m in MAKES.get("villagers", {}).get(npc, []):
            if m["during"] != activity:
                continue
            item, cap = m["item"], int(m["max"])
            inputs = m.get("inputs", {})
            key = (npc, item)

            def can_make_one():
                if w.count(self.inv, npc, item) >= cap:
                    return False
                for inp, per in inputs.items():
                    if per > 0:
                        acc = self.made_inputs.get((npc, inp), 0.0)
                        if w.count(self.inv, npc, inp) < math.ceil(acc + per - 1e-9):
                            return False
                return True

            if not can_make_one():
                self.made_acc[key] = 0.0
                continue
            self.made_acc[key] = self.made_acc.get(key, 0.0) + m["per_hour"] * minutes / 60.0
            whole = int(self.made_acc[key])
            if whole > 0:
                made_count = 0
                for _ in range(whole):
                    if not can_make_one():
                        break
                    for inp, per in inputs.items():
                        if per > 0:
                            ikey = (npc, inp)
                            self.made_inputs[ikey] = self.made_inputs.get(ikey, 0.0) + per
                            take = int(self.made_inputs[ikey] + 1e-9)
                            if take > 0:
                                self.inv.setdefault(npc, {})[inp] = w.count(self.inv, npc, inp) - take
                                self.made_inputs[ikey] = max(0.0, self.made_inputs[ikey] - take)
                    self.inv.setdefault(npc, {})[item] = w.count(self.inv, npc, item) + 1
                    made_count += 1
                if made_count < whole or not can_make_one():
                    self.made_acc[key] = 0.0
                else:
                    self.made_acc[key] -= whole

    def stock_line(self, npc):
        """Spec J1: what npc's work uses, its stock, and whether anyone here can supply it ('' if its work uses nothing)."""
        parts = []
        for n in NEEDS["villagers"].get(npc, []):
            key = "stock_item" if self.obtainable(n["item"], npc) else "stock_item_none"
            parts.append(_fill(GOODS[key], item=w.CATALOGUE[n["item"]]["name"], count=w.count(self.inv, npc, n["item"]), keep=n["keep"]))
        return _fill(GOODS["stock_line"], stock="; ".join(parts)) if parts else ""

    def handle(self, npc, line, trust, gift):
        """
        -> dict(notes, trust_delta (None = leave to the caller), facts [(text, importance)], event)
        gift is village_world.parse_gift's result; verified gifts have ALREADY been transferred to the NPC.
        A typed line: the game works out what the player wants from keywords, then resolves it.
        """
        items = w.mentioned_items(line)
        intent = {"decline": _has(line, "decline"), "accept": _has(line, "accept"), "ask_work": _has(line, "ask_work"),
                  "sell": bool(items) and _has(line, "sell") and not w.is_gift_line(line),
                  "buy": bool(items) and _has(line, "buy"), "items": items}
        # An elliptical answer refers only to this villager's outstanding trade, never to another conversation.
        pend = self.pending.get(npc, {})
        if pend.get("kind") in ("buy", "sell") and _has(line, "buy"):
            qty = next((int(t) if t.isdigit() else w.NUMBER_WORDS[t] for t in w.tokens(line)
                        if t.isdigit() or (t in w.NUMBER_WORDS and t not in ("a", "an"))), pend["qty"])
            if not items:
                items = [(pend["item"], qty)]
                intent["items"] = items
                intent["buy"] = pend["kind"] == "buy"
                intent["sell"] = pend["kind"] == "sell"
            intent["accept"] = (items == [(pend["item"], pend["qty"])] and "?" not in line
                                and not _has(line, "ask_price"))
        intent["price_pays"] = any((" " + p + " ") in " " + " ".join(w.tokens(line)) + " " for p in DATA["intents"]["ask_price"]["pays_phrases"])
        if items and intent["price_pays"] and _has(line, "ask_price") and not intent["sell"]:
            intent["buy"] = False  # "how much would you give for X": what the NPC pays, not what it charges
        intent["ask_price"] = bool(items) and _has(line, "ask_price") and not intent["buy"] and not intent["sell"]
        return self.resolve(npc, trust, gift, intent)

    def handle_action(self, npc, kind, trust, gift, items=()):
        """A button press: the same outcome as the typed line, without guessing from words. kind = give | ask_work | accept | decline | buy | sell."""
        intent = {"decline": False, "accept": False, "ask_work": False, "sell": False, "buy": False, "items": list(items)}
        if kind in intent:
            intent[kind] = True
        return self.resolve(npc, trust, gift, intent)

    def resolve(self, npc, trust, gift, intent):
        out = {"notes": "", "trust_delta": None, "facts": [], "event": "", "price": None}
        verified = bool(gift["items"]) and gift["verified"]

        # 1. a verified handover of what the active task needs counts toward it; when all is in, the task completes (T1, T14)
        task = self.active_task(npc)
        useful = [(it, n) for it, n in gift["items"] if task and it in task["requires"]] if verified else []
        if useful:
            prog = self.progress.setdefault(task["id"], {})
            for it, n in useful:
                prog[it] = min(task["requires"][it], prog.get(it, 0) + n)
            if not all(prog.get(it, 0) >= q for it, q in task["requires"].items()):
                left = [(it, q - prog.get(it, 0)) for it, q in task["requires"].items() if prog.get(it, 0) < q]
                out["notes"] = _fill(NOTES["delivered"], items=w.describe(useful), left=w.describe(left))
                out["trust_delta"] = 0  # the job's trust comes when it is done
                out["facts"].append((_fill(DATA["facts"]["delivered"], title=task["title"], items=w.describe(useful)), DATA["fact_importance"]["delivered"]))
                out["event"] = "delivered"
                self.pending.pop(npc, None)
                return out
            self.progress.pop(task["id"], None)
            self.status[task["id"]] = "done"
            reward = []
            for item, qty in task["reward"].items():
                n = min(qty, w.count(self.inv, npc, item))
                if n and w.transfer(self.inv, npc, "player", item, n):
                    reward.append((item, n))
            out["notes"] = _fill(NOTES["completed"], items=w.describe(gift["items"]), reward=w.describe(reward) or "nothing this time")
            out["trust_delta"] = task["trust"]
            out["facts"].append((_fill(DATA["facts"]["completed"], title=task["title"]), DATA["fact_importance"]["completed"]))
            out["event"] = "completed"
            self.pending.pop(npc, None)
            return out

        # 2. an answer to a pending offer or quote
        pend = self.pending.pop(npc, None)
        if pend and not verified:
            if intent["decline"]:
                out["notes"] = NOTES["declined"]
                out["event"] = "declined"
                return out
            matching_trade = pend["kind"] in ("buy", "sell") and intent["items"] == [(pend["item"], pend["qty"])]
            if intent["accept"] and ((not intent["buy"] and not intent["sell"]) or matching_trade):
                return self._accept(npc, pend, out)

        # 3. new requests
        if verified:
            return out
        if intent["ask_work"]:
            return self._ask_work(npc, trust, out)
        if intent["items"] and intent["sell"]:
            return self._quote(npc, trust, "sell", intent["items"], out)
        if intent["items"] and intent["buy"]:
            return self._quote(npc, trust, "buy", intent["items"], out)
        if intent["items"] and intent.get("ask_price"):
            return self._price_answer(npc, trust, intent["items"], intent.get("price_pays", False), out)
        return out

    def _price_answer(self, npc, trust, items, pays, out):
        """Spec T8: the game answers a price question for every item asked about; no deal is opened."""
        rules = TRADE.get(npc)
        if rules is None or trust <= PRICING["refuse_below"]:
            out["notes"] = _fill(NOTES["refuse_trade"], reason="you do not deal with someone you despise" if rules else "you have nothing to trade")
            out["event"] = "refused"
            return out
        notes = ""
        for it, _ in items:
            name = w.name_of(it, 2).split(" ", 1)[1]
            sells, buys = it in rules["sells"], it in rules["buys"]
            if buys and (pays or not sells):
                notes += _fill(NOTES["price_buys"], item=name, price=buy_price(it, 1))
            elif sells and w.count(self.inv, npc, it) > 0:
                n = w.count(self.inv, npc, it)
                notes += _fill(NOTES["price_sells"], item=name, price=sell_price(it, 1, trust), stock=w.name_of(it, n) if n != 1 else "1 " + w.name_of(it, 1))
            elif sells:
                notes += _fill(NOTES["price_out"], item=name)
            else:
                notes += _fill(NOTES["price_none"], item=name)
        out["notes"] = notes
        out["event"] = "priced"
        return out

    # -- what the dialogue buttons offer ------------------------------------------------------------------------------
    def pending_kind(self, npc):
        """"" | task | buy | sell: whether the NPC is waiting for the player to accept or decline."""
        return self.pending.get(npc, {}).get("kind", "")

    def list_items(self, npc, mode, trust):
        """
        Rows for the give / buy / sell lists: (item, max quantity, price each or None).
        give: everything the player holds. buy: what the NPC sells and has in stock. sell: what the NPC buys and the player holds.
        """
        rows = []
        if mode == "give":
            for it, n in sorted(self.inv.get("player", {}).items()):
                rows.append((it, n, None))
        elif mode in ("buy", "sell"):
            rules = TRADE.get(npc)
            if rules is None or trust <= PRICING["refuse_below"]:
                return rows
            if mode == "buy":
                for it in rules["sells"]:
                    n = w.count(self.inv, npc, it)
                    if n > 0:
                        rows.append((it, n, sell_price(it, 1, trust)))
            else:
                for it in rules["buys"]:
                    n = w.count(self.inv, "player", it)
                    if n > 0 and it != "coin":
                        rows.append((it, n, buy_price(it, 1)))
        return rows

    # -- work ------------------------------------------------------------------------------------------------------
    def _ask_work(self, npc, trust, out):
        active = self.active_task(npc)
        if active:
            out["notes"] = _fill(NOTES["accepted"], offer=active["offer"])
            out["event"] = "reminded"
            return out
        task = self.task_for(npc)
        if task is None:
            out["notes"] = NOTES["no_work"]
            out["event"] = "no_work"
        elif trust < task["min_trust"]:
            out["notes"] = NOTES["distrust"]
            out["event"] = "distrust"
        else:
            out["notes"] = _fill(NOTES["offer"], offer=task["offer"], reward=w.describe(list(task["reward"].items())))
            self.pending[npc] = {"kind": "task", "id": task["id"]}
            out["event"] = "offered"
        return out

    # -- trade -----------------------------------------------------------------------------------------------------
    def _quote(self, npc, trust, kind, items, out):
        rules = TRADE.get(npc)
        if rules is None or trust <= PRICING["refuse_below"]:
            out["notes"] = _fill(NOTES["refuse_trade"], reason="you do not deal with someone you despise" if rules else "you have nothing to trade")
            out["event"] = "refused"
            return out
        item, qty = items[0]  # one item type per deal keeps the quote clear
        if kind == "buy" and qty > 0:
            qty = min(qty, w.count(self.inv, npc, item))
        if kind == "buy":
            if item not in rules["sells"] or qty <= 0:
                out["notes"] = _fill(NOTES["refuse_trade"], reason="you do not have %s to sell" % w.describe([(item, qty)]))
                out["event"] = "refused"
                return out
            price = sell_price(item, qty, trust)
            out["notes"] = _fill(NOTES["quote_sell"], items=w.describe([(item, qty)]), price=price)
        else:
            if item not in rules["buys"] or item == "coin":
                out["notes"] = _fill(NOTES["refuse_trade"], reason="you have no use for that")
                out["event"] = "refused"
                return out
            if w.count(self.inv, "player", item) < qty:
                out["notes"] = _fill(NOTES["trade_failed"], reason="the player does not have %s" % w.describe([(item, qty)]))
                out["event"] = "failed"
                return out
            price = buy_price(item, qty)
            out["notes"] = _fill(NOTES["quote_buy"], items=w.describe([(item, qty)]), price=price)
        self.pending[npc] = {"kind": kind, "item": item, "qty": qty, "price": price}
        out["price"] = price
        out["event"] = "quoted"
        return out

    def _accept(self, npc, pend, out):
        if pend["kind"] == "task":
            task = next(t for t in self.all_tasks() if t["id"] == pend["id"])
            self.status[task["id"]] = "active"
            out["notes"] = _fill(NOTES["accepted"], offer=task["offer"])
            out["facts"].append((_fill(DATA["facts"]["accepted"], title=task["title"]), DATA["fact_importance"]["accepted"]))
            out["event"] = "accepted"
            return out
        item, qty, price = pend["item"], pend["qty"], pend["price"]
        if pend["kind"] == "buy":
            if w.count(self.inv, "player", "coin") < price:
                out["notes"] = _fill(NOTES["trade_failed"], reason="the player cannot afford %d coins" % price)
                out["event"] = "failed"
            elif w.count(self.inv, npc, item) < qty:
                out["notes"] = _fill(NOTES["trade_failed"], reason="you no longer have it")
                out["event"] = "failed"
            else:
                w.transfer(self.inv, "player", npc, "coin", price)
                w.transfer(self.inv, npc, "player", item, qty)
                out["notes"] = _fill(NOTES["trade_done"], summary="you sold %s for %d coins" % (w.describe([(item, qty)]), price))
                out["event"] = "traded"
        else:
            if w.count(self.inv, npc, "coin") < price:
                out["notes"] = _fill(NOTES["trade_failed"], reason="you cannot afford %d coins" % price)
                out["event"] = "failed"
            elif w.count(self.inv, "player", item) < qty:
                out["notes"] = _fill(NOTES["trade_failed"], reason="the player no longer has it")
                out["event"] = "failed"
            else:
                w.transfer(self.inv, npc, "player", "coin", price)
                w.transfer(self.inv, "player", npc, item, qty)
                out["notes"] = _fill(NOTES["trade_done"], summary="you bought %s for %d coins" % (w.describe([(item, qty)]), price))
                out["event"] = "traded"
        return out


def action_line(kind, items=()):
    """The line the dialogue box shows for a button press (data/tasks.json action_lines)."""
    return DATA["action_lines"][kind].replace("{items}", w.describe(list(items)))
