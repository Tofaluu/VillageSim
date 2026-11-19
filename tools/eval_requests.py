"""
Spec A7: requests are understood by meaning. Each line goes through the real judge (prompts/appraisal.json, the menu from
data/capabilities.json) and then the game's resolver (tools/village_capabilities.py), so what is scored is what the game would
do with the line, not the label alone. Written from the intention: typos, slang and paraphrase a phrase list would miss, and
lines that only mention places, food, work or goods without asking for anything.

    python tools/eval_requests.py [--model llama3.2:3b] [--runs 2]

Targets: >= 85% of request lines reach the right capability and target; <= 5% of lines that ask nothing reach any capability.
Also prints the phrase-lists-only baseline (what the game did before A7). Exit status 1 below target. Needs Ollama.
"""
import argparse
import json
import os
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_capabilities as vc  # noqa: E402
import village_prompts as vp  # noqa: E402

NAMES = {"blacksmith": "Garrick", "elder": "Elder Maren"}
# (villager, line, capability, place or None, item or None); place/item None = any (or none needed)
REQUESTS = [
    ("elder", "cud u take me 2 teh forge pls", "lead", "forge_anvil", None),
    ("elder", "Could you walk me over to the inn?", "lead", "tavern_hall", None),
    ("blacksmith", "I'm lost, can you show me how to get to the well?", "lead", "well", None),
    ("elder", "would you mind bringing me along to the village gate", "lead", "gate", None),
    ("blacksmith", "show me the way to the tavren, im new here", "lead", "tavern_hall", None),
    ("elder", "lead the way to the square!", "lead", "plaza_south", None),
    ("blacksmith", "fancy grabbing some food together?", "eat_with", None, None),
    ("elder", "im starvin, wanna eat with me at the tavern", "eat_with", "tavern_hall", None),
    ("elder", "Let's have supper together, my treat.", "eat_with", None, None),
    ("blacksmith", "join me for a bite at the inn?", "eat_with", "tavern_hall", None),
    ("elder", "hang on here a sec, ill be right back", "wait", None, None),
    ("blacksmith", "dont go anywhere, wait for me", "wait", None, None),
    ("blacksmith", "got anything i can do to earn a coin?", "give_work", None, None),
    ("elder", "any jobs goin?", "give_work", None, None),
    ("blacksmith", "I need work, can I help you with anything?", "give_work", None, None),
    ("elder", "lemme buy sum bred", "player_buys", None, "bread"),
    ("blacksmith", "can i get a horshoe off you", "player_buys", None, "horseshoe"),
    ("blacksmith", "I'd like to purchase an iron dagger.", "player_buys", None, "iron_dagger"),
    ("blacksmith", "would u buy my iron ore?", "player_sells", None, "iron_ore"),
    ("elder", "I have some healing herbs, want them for coin?", "player_sells", None, "healing_herb"),
    # the owner's playtest (2026-11-17): asking for work, and asking where things are (spec K1)
    ("blacksmith", "you need me to do anything?", "give_work", None, None),
    ("blacksmith", "where do i find charcoal", "where_is", None, "charcoal"),
    ("elder", "wheres the forge?", "where_is", "forge_anvil", None),
    ("elder", "do you know where i can get iron ore", "where_is", None, "iron_ore"),
]
# spec A6: passing the player's words on to another villager
MESSAGES = [
    ("elder", "My name's Thomas, tell the blacksmith that as well", "blacksmith"),
    ("elder", "could u let garrick know im looking for him", "blacksmith"),
    ("blacksmith", "pls tell maren i said thanks for the bread", "elder"),
    ("blacksmith", "When you see the elder, tell her the wolves are back.", "elder"),
]
PEOPLE = [("blacksmith", "Garrick", ["blacksmith", "smith"]), ("elder", "Elder Maren", ["elder"])]
# lines that mention places, food, work or goods but ask nothing
NOTHING = [
    ("elder", "I walked to the forge this morning."),
    ("blacksmith", "The tavern was busy last night."),
    ("elder", "I ate bread with my brother yesterday."),
    ("elder", "Thank you for the meal."),
    ("blacksmith", "Your horseshoes are fine work."),
    ("elder", "I'm waiting for the rain to stop."),
    ("blacksmith", "I bought bread from a baker in my old town."),
    ("elder", "Hello, Elder."),
    ("blacksmith", "Do you like working at the forge?"),
    ("blacksmith", "I sold my horse last spring."),
    ("elder", "The well water tastes sweet today."),
    ("blacksmith", "My father was a smith too, he worked iron all his life."),
    ("elder", "Garrick told me you were wise."),
    ("blacksmith", "Maren said you make the best horseshoes."),
    ("elder", "where are you from?"),
    ("blacksmith", "i don't need anything, thanks"),
]
TARGET_RIGHT, TARGET_FALSE = 0.85, 0.05


def judged(model, who, line, temperature):
    content, _, _ = eval_npc.post(model, vp.appraisal_prompt(NAMES[who]), [{"role": "user", "content": 'Player said: "%s"' % line}],
                                  vp.APPRAISAL_SCHEMA, temperature=temperature, num_predict=200)
    try:
        return json.loads(content)
    except ValueError:
        return {}


def right(got, line, cap, place, item):
    """What the game ends up doing with the line (vc.effective: for lines the trade rules read, what they read)."""
    c, items = vc.effective(got, line)
    return c == cap and (place is None or got["place"] == place) and (item is None or item in [i for i, _ in items])


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    props = vp.APPRAISAL_SCHEMA.get("properties", {})
    if "request" not in props or "target" not in props:
        print("FAIL A7 the judge's schema has no request/target fields (prompts/appraisal.json)")
        return 1
    ok_req = ok_base = n_req = false_hits = n_none = 0
    misses = []
    for run in range(a.runs):
        t = 0.0 if run == 0 else 0.3
        for who, line, cap, place, item in REQUESTS:
            r = judged(a.model, who, line, t)
            got = vc.resolve(r.get("request", "none"), r.get("target", ""), line)
            base = vc.resolve("none", "", line)
            n_req += 1
            ok_req += right(got, line, cap, place, item)
            ok_base += right(base, line, cap, place, item)
            if not right(got, line, cap, place, item):
                misses.append("%-10s %-50s judge %s/%r -> %s %s %s" % (who, line[:50], r.get("request"), r.get("target"), got["cap"] or "-",
                                                                      got["place"], got["items"]))
        for who, line, person in MESSAGES:
            r = judged(a.model, who, line, t)
            got = vc.resolve(r.get("request", "none"), r.get("target", ""), line, people=[p for p in PEOPLE if p[0] != who])
            n_req += 1
            ok = got["cap"] == "pass_message" and got["person"] == person
            ok_req += ok
            if not ok:
                misses.append("%-10s %-50s judge %s/%r -> %s %s" % (who, line[:50], r.get("request"), r.get("target"), got["cap"] or "-", got["person"]))
        for who, line in NOTHING:
            r = judged(a.model, who, line, t)
            got = vc.resolve(r.get("request", "none"), r.get("target", ""), line)
            n_none += 1
            if vc.effective(got, line)[0]:
                false_hits += 1
                misses.append("%-10s %-50s asks nothing, but judge %s/%r -> %s" % (who, line[:50], r.get("request"), r.get("target"), got["cap"]))
    rate, base, false = ok_req / float(n_req), ok_base / float(n_req), false_hits / float(n_none)
    good = rate >= TARGET_RIGHT and false <= TARGET_FALSE
    print("%s A7 requests reach the right capability and target: %d/%d (%.0f%%, target %.0f%%); phrase lists alone: %.0f%%"
          % ("PASS" if rate >= TARGET_RIGHT else "FAIL", ok_req, n_req, 100 * rate, 100 * TARGET_RIGHT, 100 * base))
    print("%s A7 lines that ask nothing reach a capability: %d/%d (%.0f%%, at most %.0f%%)"
          % ("PASS" if false <= TARGET_FALSE else "FAIL", false_hits, n_none, 100 * false, 100 * TARGET_FALSE))
    for m in misses:
        print("   miss: " + m)
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
