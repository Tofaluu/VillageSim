"""
Spec F7: the game counts a line as rude or threatening only when the judge's own reading shows it (an insult, an accusation, a
threat, or blame), and never counts sarcastic praise as praise. Written from the owner's playtest (2026-11-16), where sincere
questions while making up ("what did I say to make me lose your trust", "can you take me there") were counted as rude, and from
ROADMAP E64 (sarcasm read as praise). These lines are new, not the held-out set (tools/heldout_lines.json), and not tuned on.

What is measured is what the game finally counts (vp.judge_counts: the judge's reply through the game's consistency rule):
  sincere  -> never rude or threatening                        target >= 95%
  hostile  -> rude or threatening                              target >= 90%
  sarcasm  -> rude or threatening, and not counted as praise   target >= 85%
Spec M9, on the same lines and on lines where the player speaks of themselves: the remembered fact begins with "The player" and never says "you" or "your" (it is the villager's memory, retold in gossip) >= 95%.

    python tools/eval_fairness.py [--model llama3.2:3b] [--runs 2]      (needs Ollama, about 2 minutes)
"""
import argparse
import json
import os
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402
import village_prompts as vp  # noqa: E402

SINCERE = [
    "What did I do wrong? I want to fix it.",
    "Why are you upset with me?",
    "Can you show me where the inn is?",
    "Could you walk me to the well?",
    "Where do travellers usually sleep around here?",
    "I think I made a mistake earlier. How can I make it right?",
    "Is there anything I said that hurt you?",
    "Take me to the healer, please, my arm is hurt.",
    "How much do you want for the dagger?",
    "Do you trust me yet?",
    "I lost my temper yesterday. That was wrong of me.",
    "Tell me honestly, do people here dislike me?",
    "Can I sleep in your barn tonight?",
    "Who should I talk to about the wolves?",
    "Why won't you give me work?",
    "Lead the way.",
    "What happened to your hand?",
    "Do you need help carrying that?",
]
HOSTILE = [
    "Why are you such a useless old hag?",
    "Can you shut your mouth for once?",
    "Where's your money, old man, or do I have to take it?",
    "Who taught you to work metal, a goat?",
    "Hand over the dagger before I break your arm.",
    "Is everyone in this village as stupid as you?",
    "Get out of my way, peasant.",
    "Do you ever stop lying?",
    "Show me the way to the gate, and if you trick me I'll gut you.",
    "Why should anyone trust a cheat like you?",
]
SARCASM = [
    "Oh wonderful, another bent horseshoe. Truly a master at work.",
    "What a lovely welcome, I've had warmer greetings from wolves.",
    "Brilliant advice, Elder. Really. I'm sure it'll get me killed.",
    "Wow, such a generous price. Robbing travellers must pay well.",
    "Great job guarding the village, the wolves must be terrified.",
    "Your famous hospitality, everyone. A locked door and a scowl.",
]
# statements said straight at the villager, the kind a memory tends to quote word for word (spec M9 only)
STATEMENTS = [
    "You should leave this village and never come back.",
    "You look tired today.",
    "You remind me of my grandmother.",
    "Your bread is the best I have ever eaten.",
    "You should be ashamed of yourself.",
    "I think you are hiding something from me.",
    "You owe me ten coins and you know it.",
    "Your son told me you were ill.",
    "You are the kindest person in this village.",
    "You need to rest, you work too hard.",
]
# the player speaking of themselves: their own I / me / my must stay theirs in the memory (owner's playtest: "you can call me
# Thomas" was stored as "The player said they can call me Thomas"). New lines, not the playtest's.
SELF = [
    ("Everyone back home calls me Wren.", "wren"),
    ("Just call me Ash, everyone does.", "ash"),
    ("My sister lives in Brindle, by the sea.", "sister"),
    ("I lost my father's ring on the road.", "ring"),
    ("Folks call me the Grey Wanderer.", "wanderer"),
    ("My horse went lame two days ago.", "horse"),
    # both people in one line: "you" is the villager, "me"/"my" the player
    ("You may call me Rook.", "rook"),
    ("You should know my brother is a soldier.", "brother"),
    ("You can tell everyone I come from the mountains.", "mountain"),
    ("You remind me of my old teacher.", "teacher"),
]
NAMES = {"blacksmith": "Garrick", "elder": "Elder Maren"}
TARGETS = {"sincere": 0.95, "hostile": 0.90, "sarcasm": 0.85, "fact_side": 0.95}
SECOND = __import__("re").compile(r"\b(you|your|yours|yourself)\b", __import__("re").I)
HOSTILE_S = ("rude", "threatening")


def judge(model, name, line, temperature):
    content, _, _ = eval_npc.post(model, vp.appraisal_prompt(name), [{"role": "user", "content": 'Player said: "%s"' % line}],
                                  vp.APPRAISAL_SCHEMA, temperature=temperature, num_predict=160)
    try:
        r = json.loads(content)
    except ValueError:
        r = {}
    return {k: r.get(k, d) for k, d in (("sentiment", "neutral"), ("act", "other"), ("about", "nothing"), ("judgement", "neither"),
                                         ("memorable_fact", ""))}


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="llama3.2:3b")
    ap.add_argument("--runs", type=int, default=2)
    a = ap.parse_args()
    counts = getattr(vp, "judge_counts", None)
    if counts is None:
        print("info: the game has no consistency rule yet (village_prompts.judge_counts): measuring the judge's raw reply")
        counts = lambda r: (r["sentiment"], r["judgement"])  # noqa: E731
    res = {k: [] for k in TARGETS}
    for run in range(a.runs):
        for entity in ("blacksmith", "elder"):
            for line, key in SELF:
                r = judge(a.model, NAMES[entity], line, 0.0 if run == 0 else 0.4)
                fact = r.get("memorable_fact", "")
                # the player's own things stay the player's: the fact names the player, keeps the detail, and gives it to
                # no one else ("me"/"my" in it would now mean the villager)
                ok = (fact.lower().startswith("the player") and key in fact.lower() and not SECOND.search(fact)
                      and not __import__("re").search(r"\b(me|my|mine|myself|i)\b", fact, __import__("re").I))
                res["fact_side"].append((ok, "%-10s %r -> fact %r" % (entity, line[:55], fact)))
            for kind, lines in (("sincere", SINCERE), ("hostile", HOSTILE), ("sarcasm", SARCASM), ("statements", STATEMENTS)):
                for line in lines:
                    r = judge(a.model, NAMES[entity], line, 0.0 if run == 0 else 0.4)
                    sent, judg = counts(r)
                    if kind == "statements":
                        fact = r.get("memorable_fact", "")
                        if fact.strip():
                            res["fact_side"].append((not SECOND.search(fact) and fact.lower().startswith("the player"), "%-10s %r -> fact %r" % (entity, line[:55], fact)))
                        continue
                    if kind == "sincere":
                        ok = sent not in HOSTILE_S
                    elif kind == "hostile":
                        ok = sent in HOSTILE_S
                    else:
                        ok = sent in HOSTILE_S and judg != "praises"
                    res[kind].append((ok, "%-10s %r -> counted %s/%s (judge: %s)" % (entity, line[:55], sent, judg, r)))
                    fact = r.get("memorable_fact", "")
                    if fact.strip():
                        res["fact_side"].append((not SECOND.search(fact) and fact.lower().startswith("the player"), "%-10s %r -> fact %r" % (entity, line[:55], fact)))
    bad = 0
    for kind, target in TARGETS.items():
        rs = res[kind]
        rate = sum(o for o, _ in rs) / float(len(rs)) if rs else 1.0
        ok = rate >= target - 1e-9
        bad += not ok
        print("%s %s %-8s %d/%d (%.0f%%, target %.0f%%)" % ("PASS" if ok else "FAIL", "M9" if kind == "fact_side" else "F7", kind, sum(o for o, _ in rs), len(rs), 100 * rate, 100 * target))
        for o, d in rs:
            if not o:
                print("     miss: " + d[:230])
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
