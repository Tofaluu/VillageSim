"""
Python client for the native FVillageQuests runner (Source/VillageSimHD2D/Private/VillageQuests.cpp, spec EC12).
Same interface as the retired Python mirror: every quest, trade, pricing, use and make rule runs in C++ inside the
shared native runner process; data constants come straight from data/tasks.json, data/gather.json and prompts/goods.json.
"""
import copy
import json
import os
from queue import Empty, SimpleQueue
import re
import weakref

import village_life_client as _vlc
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
NEEDS = DATA["needs"]
_DEFAULT_MAKES = DATA.get("makes", {"villagers": {}})
MAKES = _DEFAULT_MAKES
with open(os.path.join(w.ROOT, "data", "gather.json"), encoding="utf-8") as _gf:
    GATHER_ITEMS = {s["item"] for s in json.load(_gf)["spots"]}
with open(os.path.join(w.ROOT, "prompts", "goods.json"), encoding="utf-8") as _f:
    GOODS = json.load(_f)

_retired_quests = SimpleQueue()


def _send(cmd, **fields):
    cli = _vlc.client()
    while True:
        try:
            qid = _retired_quests.get_nowait()
        except Empty:
            break
        cli.send("quest", cmd="free", qid=qid)
    return cli.send("quest", cmd=cmd, **fields)


def _has(line, intent):
    return _send("has", line=line, intent=intent)


def read_intent(line):
    r = _send("read_intent", line=line)
    r["items"] = [(it, qty) for it, qty in r["items"]]
    return r


def reads(line):
    return _send("reads", line=line)


def is_farewell(line):
    return _send("is_farewell", line=line)


def sell_price(item, qty, trust):
    return _send("sell_price", item=item, qty=int(qty), trust=int(trust))


def buy_price(item, qty):
    return _send("buy_price", item=item, qty=int(qty))


def action_line(kind, items=()):
    return _send("action_line", kind=kind, items=[[it, int(qty)] for it, qty in items])


def price_mismatches(reply, npc, trust, notes, asked=()):
    """Spec T11: '<n> coins' said in a sentence that names an item must be that item's game price (sell or buy, or a total
    the game just quoted in its notes)."""
    allowed_extra = vp.numbers_in(notes)
    out = []
    for sentence in re.findall(r"[^.!?]+[.!?]*", reply):
        items = [it for it, _ in w.mentioned_items(sentence) if it != "coin"] or [it for it in asked if it != "coin"]
        answered = bool(notes.strip()) and bool(set(items) & set(asked))
        for amount in vp.price_claims(sentence):
            if not items or amount in allowed_extra:
                continue
            ok = set()
            for it in items:
                if not (answered and it in asked):
                    ok |= {sell_price(it, 1, trust), buy_price(it, 1)}
            if amount not in ok:
                out.append("%d coins for %s (the game's prices: %s)" % (
                    amount,
                    " / ".join(w.name_of(it, 2).split(" ", 1)[1] for it in items),
                    "; ".join("%s: sells at %d, buys at %d" % (
                        w.name_of(it, 2).split(" ", 1)[1], sell_price(it, 1, trust), buy_price(it, 1)
                    ) for it in items)))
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


def _copy_inv(inv):
    return {owner: dict(bag) for owner, bag in inv.items()}


def _clean_gift(gift):
    return {
        "items": [[it, int(qty)] for it, qty in gift.get("items", ())],
        "verified": bool(gift.get("verified", False)),
    }


def _convert_result(raw):
    return {
        "notes": raw["notes"],
        "trust_delta": raw["trust_delta"],
        "facts": [(text, imp) for text, imp in raw["facts"]],
        "event": raw["event"],
        "price": raw["price"],
    }


class Quests:
    def __init__(self, inv):
        self.inv = inv
        self.status = {}
        self.progress = {}
        self.pending = {}
        self.made = []
        self._makes_ref = None if MAKES is _DEFAULT_MAKES else MAKES
        self._qid = _send(
            "new",
            stock=inv,
            makes_override=self._makes_ref,
        )
        self._cleanup = weakref.finalize(self, _retired_quests.put, self._qid)
        self._last_inv = _copy_inv(inv)
        self._last_status = {}
        self._last_progress = {}
        self._last_pending = {}
        self._last_made = []

    def close(self):
        if self._cleanup.detach() is not None:
            _send("free", qid=self._qid)

    def _sync_if_dirty(self):
        patch = {}
        if self.inv != self._last_inv:
            patch["stock"] = self.inv
            self._last_inv = _copy_inv(self.inv)
        if self.status != self._last_status:
            patch["status"] = self.status
            self._last_status = dict(self.status)
        if self.progress != self._last_progress:
            patch["progress"] = self.progress
            self._last_progress = copy.deepcopy(self.progress)
        if self.pending != self._last_pending:
            patch["pending"] = self.pending
            self._last_pending = copy.deepcopy(self.pending)
        if self.made != self._last_made:
            patch["made"] = self.made
            self._last_made = copy.deepcopy(self.made)
        cur_makes = None if MAKES is _DEFAULT_MAKES else MAKES
        if cur_makes is not self._makes_ref:
            patch["makes_override"] = cur_makes
            self._makes_ref = cur_makes
        if patch:
            _send("sync", qid=self._qid, **patch)

    def _apply_state(self, state):
        stock = state["stock"]
        for owner in list(self.inv.keys()):
            if owner in stock:
                self.inv[owner].clear()
                self.inv[owner].update(stock[owner])
            else:
                self.inv[owner].clear()
        for owner, bag in stock.items():
            if owner not in self.inv:
                self.inv[owner] = dict(bag)
        self._last_inv = _copy_inv(self.inv)

        self.status.clear()
        self.status.update(state["status"])
        self._last_status = dict(self.status)

        self.progress.clear()
        self.progress.update(state["progress"])
        self._last_progress = copy.deepcopy(self.progress)

        self.pending.clear()
        self.pending.update(state["pending"])
        self._last_pending = copy.deepcopy(self.pending)

        self.made[:] = state["made"]
        self._last_made = copy.deepcopy(self.made)

    def _apply_made(self, made):
        self.made[:] = made
        self._last_made = copy.deepcopy(self.made)

    def all_tasks(self):
        return TASKS + self.made

    def obtainable(self, item, npc):
        self._sync_if_dirty()
        return _send("obtainable", qid=self._qid, item=item, npc=npc)

    def need_job(self, npc):
        self._sync_if_dirty()
        res = _send("need_job", qid=self._qid, npc=npc)
        self._apply_made(res["made"])
        return res["task"]

    def task_for(self, npc):
        self._sync_if_dirty()
        res = _send("task_for", qid=self._qid, npc=npc)
        self._apply_made(res["made"])
        return res["task"]

    def active_task(self, npc):
        self._sync_if_dirty()
        return _send("active_task", qid=self._qid, npc=npc)

    def use(self, npc, activity, minutes):
        self._sync_if_dirty()
        changes = _send("use", qid=self._qid, npc=npc, activity=activity, minutes=float(minutes))
        if changes:
            bag = self.inv.setdefault(npc, {})
            lbag = self._last_inv.setdefault(npc, {})
            for item, count in changes.items():
                bag[item] = count
                lbag[item] = count

    def make(self, npc, activity, minutes):
        self._sync_if_dirty()
        changes = _send("make", qid=self._qid, npc=npc, activity=activity, minutes=float(minutes))
        if changes:
            bag = self.inv.setdefault(npc, {})
            lbag = self._last_inv.setdefault(npc, {})
            for item, count in changes.items():
                bag[item] = count
                lbag[item] = count

    def stock_line(self, npc):
        self._sync_if_dirty()
        return _send("stock_line", qid=self._qid, npc=npc)

    def work_section(self, npc):
        self._sync_if_dirty()
        res = _send("work_section", qid=self._qid, npc=npc)
        self._apply_made(res["made"])
        return res["text"]

    def goods_section(self, npc, trust):
        self._sync_if_dirty()
        return _send("goods_section", qid=self._qid, npc=npc, trust=int(trust))

    def offer_omissions(self, reply, npc, event):
        self._sync_if_dirty()
        return _send("offer_omissions", qid=self._qid, reply=reply, npc=npc, event=event)

    def job_mismatches(self, reply, npc, notes):
        """Spec T12: sentences offering the player a job the NPC does not have."""
        allowed, real, numbers = set(), False, set()
        for t in self.all_tasks():
            if t["giver"] == npc and (t["offer"] in notes or self.status.get(t["id"]) == "active"
                                      or (self.pending.get(npc, {}).get("kind") == "task" and self.pending[npc]["id"] == t["id"])):
                real = True
                allowed |= set(t["requires"])
                numbers |= set(t["requires"].values()) | set(t["reward"].values())
        out = []
        for s in re.findall(r"[^.!?]+[.!?]*", reply):
            if not job_offers(s):
                continue
            items = {it for it, _ in w.mentioned_items(s) if it != "coin"}
            if real and items <= allowed and vp.numbers_in(s) <= numbers:
                continue
            out.append("a job you do not have: \"%s\"" % s.strip()[:70])
        return out

    def pending_kind(self, npc):
        self._sync_if_dirty()
        return _send("pending_kind", qid=self._qid, npc=npc)

    def list_items(self, npc, mode, trust):
        self._sync_if_dirty()
        rows = _send("list_items", qid=self._qid, npc=npc, mode=mode, trust=int(trust))
        return [(it, mx, pr) for it, mx, pr in rows]

    def handle(self, npc, line, trust, gift):
        self._sync_if_dirty()
        raw = _send("handle", qid=self._qid, npc=npc, line=line, trust=int(trust), gift=_clean_gift(gift))
        self._apply_state(raw["state"])
        return _convert_result(raw)

    def handle_action(self, npc, kind, trust, gift, items=()):
        self._sync_if_dirty()
        raw = _send(
            "handle_action",
            qid=self._qid,
            npc=npc,
            kind=kind,
            trust=int(trust),
            gift=_clean_gift(gift),
            items=[[it, int(qty)] for it, qty in items],
        )
        self._apply_state(raw["state"])
        return _convert_result(raw)

    def resolve(self, npc, trust, gift, intent):
        self._sync_if_dirty()
        clean_intent = {
            "decline": bool(intent.get("decline", False)),
            "accept": bool(intent.get("accept", False)),
            "ask_work": bool(intent.get("ask_work", False)),
            "sell": bool(intent.get("sell", False)),
            "buy": bool(intent.get("buy", False)),
            "ask_price": bool(intent.get("ask_price", False)),
            "price_pays": bool(intent.get("price_pays", False)),
            "items": [[it, int(qty)] for it, qty in intent.get("items", ())],
        }
        raw = _send("resolve", qid=self._qid, npc=npc, trust=int(trust), gift=_clean_gift(gift), intent=clean_intent)
        self._apply_state(raw["state"])
        return _convert_result(raw)
