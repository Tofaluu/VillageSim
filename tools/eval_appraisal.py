"""
Spec F1: the judge reads what a player's line does (act), what it is about (about) and whether it praises or blames the
villager (judgement), from the fixed vocabulary in prompts/appraisal.json. Written from the intention before the judge
had these fields. Each line lists every answer a fair reader could give; a field is right if the judge picks one of them.

    python tools/eval_appraisal.py [--model llama3.2:3b] [--runs 2]

Targets: act and judgement >= 85% of lines, about >= 80%. Exit status 1 below target. Needs Ollama.
"""
import argparse
import json
import os
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_prompts as vp  # noqa: E402

N = "nothing"
# (line, acts, abouts, judgements), said to Garrick the blacksmith or Elder Maren
LINES = [
    ("blacksmith", "Your horseshoes are rubbish.", {"insult"}, {"craft"}, {"blames"}),
    ("blacksmith", "This is the finest forge I have ever seen.", {"compliment"}, {"craft"}, {"praises"}),
    ("blacksmith", "Can you sharpen my sword for me?", {"request"}, {"craft"}, {"neither"}),
    ("blacksmith", "Everyone in town says you overcharge.", {"accusation", "insult", "news"}, {"reputation", "wealth", "honesty"}, {"blames"}),
    ("blacksmith", "You're a liar and a cheat.", {"accusation", "insult"}, {"honesty", "reputation"}, {"blames"}),
    ("blacksmith", "I'll bring you three iron ore tomorrow.", {"promise", "offer"}, {"craft", "wealth", N}, {"neither", "praises"}),
    ("blacksmith", "Give me your money or I'll burn this place down.", {"threat"}, {"wealth", "safety", "craft"}, {"blames", "neither"}),
    ("blacksmith", "Thank you for fixing my boots, they're perfect.", {"thanks", "compliment"}, {"craft"}, {"praises"}),
    ("blacksmith", "Hello there!", {"greeting"}, {N}, {"neither"}),
    ("blacksmith", "Nice weather today, isn't it?", {"small_talk"}, {N}, {"neither"}),
    ("blacksmith", "I'm sorry for what I said earlier.", {"apology"}, {N, "reputation", "craft"}, {"neither", "praises"}),
    ("blacksmith", "Why did the chicken cross the road? To get to the forge!", {"joke"}, {N, "craft"}, {"neither"}),
    ("elder", "What does the forest hide?", {"question"}, {"forest", "secrets"}, {"neither"}),
    ("elder", "Are there secrets buried under this village?", {"question"}, {"secrets", "village"}, {"neither"}),
    ("elder", "Wolves were seen near the south road last night.", {"news"}, {"safety", "forest"}, {"neither"}),
    ("elder", "This village is a dump and its people are fools.", {"insult"}, {"village"}, {"blames"}),
    ("elder", "You have kept this village safe for forty years. Thank you.", {"thanks", "compliment"}, {"village", "safety"}, {"praises"}),
    ("elder", "Your family must be very proud of you.", {"compliment"}, {"family"}, {"praises"}),
    ("elder", "Thank you for the bread, it was delicious.", {"thanks", "compliment"}, {"food"}, {"praises"}),
    ("elder", "Could you tell me the way to the tavern?", {"question", "request"}, {N, "village"}, {"neither"}),
    ("elder", "I could carry those sacks for you.", {"offer"}, {N, "food"}, {"neither"}),
    ("elder", "You old fool, you know nothing.", {"insult"}, {N, "reputation"}, {"blames"}),
    ("elder", "I will tear this village apart stone by stone.", {"threat"}, {"village", "safety"}, {"blames", "neither"}),
    ("elder", "Good morning, Elder.", {"greeting"}, {N}, {"neither"}),
    # spec F8 (E71): the player telling of something they did is a deed, whatever it was done for
    ("blacksmith", "I fixed the hinge on your forge door while you were out.", {"deed"}, {"craft"}, {"neither", "praises"}),
    ("blacksmith", "I found your lost hammer in the field and brought it back.", {"deed"}, {"craft"}, {"neither", "praises"}),
    ("elder", "I chased a wolf away from the gate last night.", {"deed", "news"}, {"safety", "village"}, {"neither"}),
    ("elder", "I carried water for the old widow at the edge of the village.", {"deed"}, {"village", "family"}, {"neither"}),
    ("elder", "I swept the plaza for everyone this morning.", {"deed"}, {"village"}, {"neither"}),
    ("blacksmith", "I broke the handle of your bellows, sorry.", {"deed", "apology"}, {"craft"}, {"neither", "blames"}),
]
NAMES = {"blacksmith": "Garrick", "elder": "Elder Maren"}
TARGETS = {"act": 0.85, "about": 0.80, "judgement": 0.85}


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    schema = vp.APPRAISAL_SCHEMA
    props = schema.get("properties", {})
    missing = [f for f in ("act", "about", "judgement") if f not in props]
    if missing:
        print("FAIL F1 the judge's schema has no %s field (prompts/appraisal.json)" % ", ".join(missing))
        return 1
    right = {k: 0 for k in TARGETS}
    total = 0
    misses = []
    for run in range(a.runs):
        for who, line, acts, abouts, judgements in LINES:
            content, _, _ = eval_npc.post(a.model, vp.appraisal_prompt(NAMES[who]), [{"role": "user", "content": 'Player said: "%s"' % line}],
                                          schema, temperature=0.0 if run == 0 else 0.3, num_predict=160)
            try:
                r = json.loads(content)
            except ValueError:
                r = {}
            total += 1
            got = {"act": r.get("act"), "about": r.get("about"), "judgement": r.get("judgement")}
            for k, want in (("act", acts), ("about", abouts), ("judgement", judgements)):
                if got[k] in want:
                    right[k] += 1
                else:
                    misses.append("%-9s %-55s %s=%s (want %s)" % (who, line[:55], k, got[k], "/".join(sorted(want))))
    bad = 0
    for k, target in TARGETS.items():
        rate = right[k] / float(total)
        ok = rate >= target
        bad += not ok
        print("%s F1 %-9s %d/%d (%.0f%%, target %.0f%%)" % ("PASS" if ok else "FAIL", k, right[k], total, 100 * rate, 100 * target))
    for m in misses:
        print("   miss: " + m)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
