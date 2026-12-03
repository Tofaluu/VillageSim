"""tools/test_core_without_trade.py (Claude, 2026-12-03): the conversation core runs with no trade in the game, as the
next game will: Villager put together without TradeMixin and without trade's stages, villagers selling and buying
nothing. The feel scenarios that don't touch trade are played through it with the model; no step may raise, and no
note may speak of selling, buying or prices.

    python tools/test_core_without_trade.py            # needs Ollama
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402
import test_feel as tf  # noqa: E402
from convo.trade import TradeMixin  # noqa: E402

cp.STATE = os.path.join(cp.ROOT, "Saved", "proto", "test_core_without_trade.json")
TRADE_STAGES = {"quote_eclipse", "quote_numbers", "swap", "priced_offer", "hand_sale", "quote_agrees", "trade_request",
                "trade", "swap_or_buy_back"}


class CoreVillager(*[b for b in cp.Villager.__bases__ if b is not TradeMixin]):
    say = cp.Villager.say
    end_conversation = cp.Villager.end_conversation
    DECIDE_STAGES = tuple(s for s in cp.Villager.DECIDE_STAGES if s not in TRADE_STAGES)
    ACT_STAGES = tuple(s for s in cp.Villager.ACT_STAGES if s not in TRADE_STAGES)

    def __init__(self, vid, village):
        cp.Villager.__init__(self, vid, village)
        self.sells, self.buys = [], []


def main():
    import json
    model = os.environ.get("VILLAGE_MODEL", "village-one")
    files = sorted(f for f in os.listdir(cp.ROOT + "/tools") if f.startswith("feel_") and f.endswith(".json"))
    scs = [s for f in files for s in json.load(open(os.path.join(cp.ROOT, "tools", f), encoding="utf-8"))["scenarios"]]
    scs = [s for s in scs if not ({"trade", "job", "gift"} & tf.covers(s))][:int(os.environ.get("N", "12"))]
    errors = trade_notes = steps = 0
    for sc in scs:
        v = cp.Village(model, model, fresh=True)
        v.villagers = {vid: CoreVillager(vid, v) for vid in v.villagers}
        cur = v.villagers[sc["start"]]
        for st in sc["steps"]:
            line = st if isinstance(st, str) else st["line"]
            cmd = line.split()[0]
            try:
                if cmd == "/talk":
                    cur.end_conversation(); cur = v.villagers[line.split()[1]]; continue
                if cmd in ("/bye", "/meet", "/day", "/time", "/inv"):
                    cur.end_conversation()
                    {"/meet": v.meet, "/day": v.next_day}.get(cmd, lambda: None)()
                    continue
                reply = cur.say(line)
                steps += 1
                note = cur.last.get("note") or ""
                if re.search(r"\b(?:sell|buy|price|wares|coins each|trade menu)\b", note, re.I):
                    trade_notes += 1
                    print("TRADE NOTE  %s | %s" % (line[:70], note[:150]))
            except Exception as e:
                errors += 1
                print("ERROR  %s: %s: %s" % (sc["name"][:40], line[:60], repr(e)[:200]))
        print("played %-45s" % sc["name"][:45], flush=True)
    print("\n%d steps in %d scenarios: %d errors, %d notes speaking of trade" % (steps, len(scs), errors, trade_notes))
    sys.exit(1 if errors or trade_notes else 0)


if __name__ == "__main__":
    main()
