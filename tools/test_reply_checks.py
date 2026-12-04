"""tools/test_reply_checks.py (Claude, 2026-12-04): the reply and reading rules from blind batch G, from what they are
meant to do (written before measuring them on the logs). No model: the rules are code.

  RC1 wares: what a villager says it sells or doesn't must be its real wares (the elder 'can only sell bread, herbs or
      ale' keeps no ale; 'I don't sell bread right now' with loaves on the shelf). Talk about selling that claims nothing
      false passes, and so do the goods of the other side of a deal ('I sell nails and buy ore').
  RC2 places told: a place the traveller said they came from is a place when named again, never a person never met.
  RC3 own work: work named only as the traveller's own ('what trade I used to work') is not a request for work; a
      request for work in any words still is.
  RC4 life sentences: the sentences that tell a life (the traveller's, a past shared, the speaker's own) are found;
      ordinary talk is not sent to the life check.

    python tools/test_reply_checks.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("VILLAGE_TURN_LOG", "0")
import chat_proto as cp  # noqa: E402
import understand as U  # noqa: E402

cp.STATE = os.path.join(cp.ROOT, "Saved", "proto", "test_reply_checks.json")
FAILS = []


def check(spec, ok, detail):
    print("%s %-5s %s" % ("PASS" if ok else "FAIL", spec, detail))
    if not ok:
        FAILS.append(spec)


def rc1(v):
    elder, smith = v.villagers["elder"], v.villagers["blacksmith"]
    wrong = [  # (villager, reply): each says something false of its wares
        (elder, "I can only sell bread, healing herbs, or iron daggers."),
        (elder, "It's a fair point, and I don't sell bread right now either."),
        (elder, "I'm not selling anything myself, only buying."),
        (smith, "I don't sell ore or charcoal, and I don't buy bread either."),
        (smith, "I sell horseshoes and mugs of ale."),
    ]
    right = [
        (elder, "I sell bread and healing herbs."),
        (elder, "I don't sell nails; try the forge."),
        (smith, "I don't sell bread, nor do I buy it—I only trade in iron goods, charcoal, and nails."),
        (smith, "I'm not selling ore, and the deal on the table is for 6 bundles of nails."),
        (smith, "I sell horseshoes and daggers, and buy iron ore when I can get it."),
        (smith, "If you want to sell me bread, I'm not buying."),
        (elder, "I don't sell anything useful for the road, only bread and herbs."),
        (smith, "Would you sell me some ore?"),
    ]
    for vil in (elder, smith):  # stock as the game starts: something of each ware on the shelf
        for i in vil.sells:
            vil.st["stock"][i] = max(vil.st["stock"].get(i, 0), 2)
    missed = [t for vil, t in wrong if not vil.wares_said(t.lower())]
    flagged = ["%s (%s)" % (t, vil.wares_said(t.lower())) for vil, t in right if vil.wares_said(t.lower())]
    check("RC1", not missed and not flagged, "%d false, %d true; missed %s; wrongly flagged %s" % (len(wrong), len(right), missed, flagged))


def rc2(v):
    elder = v.villagers["elder"]
    p = elder.mem.person()
    p["name"] = {"value": "Callum", "source": "player"}
    p["slots"].setdefault("from", []).append({"value": "Callum is from Redbrook, two valleys south", "day": v.day})
    p["slots"].setdefault("family", []).append({"value": "Callum's sister Beth writes to Callum", "day": v.day})
    place = elder.strangers("Do you remember what trade I used to work, or why I left Redbrook?")
    person = elder.strangers("Have you ever met my sister Beth?")
    unknown = elder.strangers("Do you know Tamsin?")
    check("RC2", "Redbrook" not in place and "Beth" in person and "Tamsin" in unknown,
          "told place named again -> %s (want no Redbrook); told sister asked of -> %s (want Beth); never told -> %s (want Tamsin)"
          % (place, person, unknown))


def rc3(v):
    w = v.world

    def reads(line, model_type):
        u = {"meaning": "", "kind": "question", "name": "", "facts": [], "request": {"type": model_type, "target": "", "content": ""},
             "agrees": "none", "toward": "none", "recall": []}
        out = U.check(u, line, [], "elder", w, None, None)
        return (out[0] if isinstance(out, tuple) else out)["request"]["type"]
    own = ["Do you remember what trade I used to work, or why I left Redbrook?",
           "I'll keep showing up and doing good work, then. Do you remember my old trade?",
           "My work back home was tanning hides."]
    asks = ["Do you have any work for me?", "Got anything for me to do?", "I'm looking for work, anything going?",
            "Is there work around the forge today?", "Need a hand with anything?",
            "Morning. Name's Bram, trader out of Oakhaven. Got three iron ore to sell if you're buying, or work that pays.",
            "I'll look for ore near the gate tomorrow, but could I help you at the bellows right now instead?",
            "Is there somewhere in the village I could sleep tonight? I have a little coin, and I can work for it.",
            "Well, I'm not shy of hard work if you ever want to test me out, or I can keep an eye out."]
    wrongly = [l for l in own if reads(l, "work") == "work"]
    missed = [l for l in asks if reads(l, "work") != "work"]
    check("RC3", not wrongly and not missed, "own work read as asked %s; asks missed %s" % (wrongly, missed))


def rc4(v):
    vil = v.villagers["blacksmith"]
    life = ["You're the smith's apprentice, are you?", "We've known each other since you were a boy at the forge.",
            "I only taught myself the trade.", "My wife keeps the books.", "You were a soldier once, weren't you?",
            "I've known Garrick since he was a boy."]
    talk = ["That'll be 8 coins for the horseshoe.", "Morning! Busy day at the forge.", "Are you heading to the well?",
            "You're welcome, come back any time.", "I need three lumps of iron ore."]
    missed = [s for s in life if not vil.life_sentences(s)]
    flagged = [s for s in talk if vil.life_sentences(s)]
    check("RC4", not missed and not flagged, "life sentences missed %s; talk sent to the check %s" % (missed, flagged))


def rc5(v):
    """RC5 a past from before you met: the traveller is new here, so a past between you from before the day you met is
    false (the elder's 'we've known each other since you were a boy at the forge', batch G); a past with someone else,
    and a past since you met, are not."""
    elder = v.villagers["elder"]
    elder.mem.person()["met_day"] = v.day - 2
    elder.history, elder.cur_line = [], "so whats the deal with u and garrick, u guys been here long?"
    # a turn's own state, as say() sets it: nothing moved, no note, no facts to say
    elder.facts, elder.moved, elder.gave, elder.received, elder.last_note, elder.declined = [], False, [], [], "", None
    wrong = ["We've known each other since you were a boy at the forge, Kyle.", "I've known you since you were little.",
             "We go way back, you and I.", "I've known you for years, dear."]
    right = ["I've known Garrick since he was a boy at the forge.", "I've known you only since the day before yesterday.",
             "We've known each other a couple of days now.", "When you were at the well yesterday, I saw you."]
    missed = [t for t in wrong if not elder.check_state(t)]
    flagged = ["%s (%s)" % (t, elder.check_state(t)) for t in right if elder.check_state(t)]
    check("RC5", not missed and not flagged, "missed %s; wrongly flagged %s" % (missed, flagged))


def main():
    v = cp.Village("village-one", "village-one", fresh=True)
    for fn in (rc1, rc2, rc3, rc4, rc5):
        try:
            fn(v)
        except Exception as e:  # a rule that raises fails as itself
            check(fn.__name__.upper(), False, "raised %s: %s" % (type(e).__name__, e))
    print("\n%d failed: %s" % (len(FAILS), ", ".join(FAILS)) if FAILS else "\nall passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
