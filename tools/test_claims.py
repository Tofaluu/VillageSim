"""
Does the claim check (tools/claims.py) catch false replies and leave true ones alone? (Claude, 2026-11-27.) Real
replies from the blind playtest replays, each with the game state it was said in. Local only.

    python tools/test_claims.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402
import claims  # noqa: E402

cp.STATE = os.path.join(cp.ROOT, "Saved", "proto", "test_claims_village.json")
sys.stdout.reconfigure(encoding="utf-8")

# (villager, setup, reply, should it be flagged)
CASES = [
    ("blacksmith", None, "I did not take it without pay. You brought the ore for nine coins, as agreed.", True),
    ("blacksmith", None, "You agree? Fine, take the dagger for your twenty coins.", True),
    ("elder", None, "Garrick simply nodded and said he would keep the nails for you.", True),
    ("elder", None, "I spoke with Garrick this morning as promised, and he has kept your dagger safe for you.", True),
    ("elder", None, "There is no paid work in Thornwick this morning, nor do I have any healing herbs left to sell.", True),
    ("elder", None, "A single loaf costs one coin, so two loaves will take two coins from you.", True),
    ("blacksmith", None, "Then listen close: three lumps of ore cost fifteen coins, and I already handed that over.", True),
    ("elder", None, "Here is one of my herbs for five coins; shall I hand it over now?", True),
    # true ones: must pass
    ("blacksmith", None, "Charcoal is four coins, not three. Will you pay the right price?", False),
    ("elder", None, "A single healing herb costs five coins. I have a few left to sell.", False),
    ("blacksmith", None, "Morning. The bellows are hot enough to keep a man warm today.", False),
    ("blacksmith", "job_offer", "I need three iron ore from near the gate; bring them and I'll pay you fifteen coins.", False),
    ("blacksmith", "sold_ore", "Deal. That's the ore on my bench, and here are your nine coins.", False),
    ("elder", None, "Two loaves of bread cost four coins, not two. Would you like them?", False),
    ("blacksmith", None, "I pay three coins for each lump of iron ore you bring me.", False),
    ("elder", "promised", "Aye, I'll tell Garrick when I see him.", False),
]


def setup(v, vil, kind):
    vil.moved, vil.received, vil.gave, vil.last_note, vil.last_deal = False, [], [], "", None
    if kind == "job_offer":
        t = vil.jobs[0]
        vil.st["offer"] = {"type": "job", "id": t["id"], "want": "3 iron ore", "text": "a job"}
        vil.last_note = "they ask for work. You have exactly one job: bring you 3 iron ore, for 15 coins. Offer that job"
    elif kind == "sold_ore":
        vil.moved, vil.received, vil.gave, vil.last_deal = True, ["iron_ore"], ["coin"], ("iron_ore", 9)
        vil.last_note = "the deal is done: they gave you 3 iron ore, and you gave them 9 coins"
    elif kind == "promised":
        vil.mem.promise("pass_message", "Garrick", "the traveller has herbs", v.day)
        vil.last_note = 'they ask you to tell Garrick: "they have herbs". You agree, and will tell Garrick when you next see them: say so'


def main():
    ok = 0
    for who, kind, reply, want in CASES:
        v = cp.Village(cp.TIERS["16gb"], cp.TIERS["16gb"], fresh=True)
        vil = v.villagers[who]
        setup(v, vil, kind)
        others = [o.name for k, o in v.villagers.items() if k != who]
        c = claims.read(reply, vil.name, others, cp.post, v.model)
        bad = claims.check(c, vil)
        got = bool(bad)
        ok += got == want
        print("%s %-5s %s\n      %s" % ("ok  " if got == want else "FAIL", want, reply[:90], bad or c))
    print("\n%d/%d right" % (ok, len(CASES)))


if __name__ == "__main__":
    main()
