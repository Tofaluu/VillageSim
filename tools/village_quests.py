"""
Python mirror of the game's tasks and trade rules (VillageQuestSubsystem.cpp). Data comes from data/tasks.json, shared with
the game. The game detects intents (asking for work, accepting, declining, buying, selling) from whole-word tokens and
decides every outcome against the inventory, trust and task state; the model only phrases what happened.
"""
import json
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


def _has(line, intent):
    toks = w.tokens(line)
    padded = " " + " ".join(toks) + " "
    spec = INTENTS[intent]
    return any(t in toks for t in spec.get("words", [])) or any((" " + p + " ") in padded for p in spec.get("phrases", []))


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


class Quests:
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
        self.pending = {}  # npc entity -> proposal dict

    def task_for(self, npc):
        for t in TASKS:
            if t["giver"] == npc and t["id"] not in self.status:
                return t
        return None

    def active_task(self, npc):
        for t in TASKS:
            if t["giver"] == npc and self.status.get(t["id"]) == "active":
                return t
        return None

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

        # 1. a verified handover that satisfies the active task completes it
        task = self.active_task(npc)
        if verified and task:
            given = dict(gift["items"])
            if all(given.get(it, 0) >= q for it, q in task["requires"].items()):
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
            if intent["accept"]:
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
        if kind == "buy":
            if item not in rules["sells"] or w.count(self.inv, npc, item) < qty:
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
            task = next(t for t in TASKS if t["id"] == pend["id"])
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
