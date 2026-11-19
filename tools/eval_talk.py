"""
Eval for overheard conversations between villagers (spec N3, N4): the SAME prompt and schema as the game
(prompts/talk.json, filled like VillageTalkSubsystem.cpp), run many times against the local model.

    python tools/eval_talk.py [--runs 10]

Measures, per conversation:
  usable   at least 2 lines that pass the game's filters (the game falls back to template lines otherwise)
  carried  for news: a key word of the told fact appears in the lines (spec N4, target >= 90%)
  self     no speaker calls themselves by their own name (e.g. the elder saying "Elder Maren's wisdom") - informational
Exit code 1 if usable < 95% or carried < 90%.
"""
import argparse
import json
import os
import re
import sys

from village_agent_lock import locked_suite

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_npc  # noqa: E402  (post(): same request shape as the game)
import village_prompts as vp  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "prompts", "talk.json"), encoding="utf-8") as f:
    TALK = json.load(f)
with open(os.path.join(ROOT, "tools", "personas.json"), encoding="utf-8") as f:
    PERSONAS = {v["entity"]: v for v in json.load(f).values()}

NEWS = [  # (teller, listener, the teller's own words, key words that must come through)
    ("elder", "blacksmith", "The traveller spat in my well", ("spat", "spit", "well")),
    ("blacksmith", "elder", "The traveller called me a worthless old fool", ("fool", "worthless", "insult")),
    ("blacksmith", "elder", "The traveller gave me 3 iron ore", ("ore", "iron", "gave", "gift")),
    ("elder", "blacksmith", "I heard from Garrick: The traveller called Garrick a worthless old fool", ("fool", "worthless", "insult")),
]
SMALL = [("blacksmith", "elder", "village"), ("elder", "blacksmith", "village")]


def fill(s, **kw):
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def strip_actions(t):
    return re.sub(r"\*[^*]*\*|\([^)]*\)|\[[^\]]*\]", "", t).strip()


def run_one(a, b, topic, news, lines, seed):
    pa, pb = PERSONAS[a], PERSONAS[b]
    system = fill(TALK["system"], a=pa["name"], b=pb["name"], a_persona=pa["persona"], b_persona=pb["persona"], place="the plaza",
                  period="afternoon", topic=topic, news=news, lines=lines)
    content, dt, _ = eval_npc.post(eval_npc.DEFAULT_MODEL if hasattr(eval_npc, "DEFAULT_MODEL") else "llama3.2:3b", system,
                                   [{"role": "user", "content": "(write the conversation)"}], TALK["schema"], num_predict=260, seed=seed)
    try:
        obj = json.loads(content)
        out = [(l.get("speaker"), strip_actions(l.get("text", ""))) for l in obj.get("lines", [])]
    except ValueError:
        out = []
    kept = [(s, t) for s, t in out if t and not eval_npc.LEAK.search(t) and not vp.ungrounded(t, system)]
    run_one.dropped += len(out) - len(kept)
    run_one.lines += len(out)
    return kept, dt


run_one.dropped = 0
run_one.lines = 0


@locked_suite
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=10)
    args = ap.parse_args()
    usable = carried = self_named = total = news_total = 0
    times = []
    for r in range(args.runs):
        for i, (teller, listener, fact, keys) in enumerate(NEWS):
            news = fill(TALK["news"], teller=PERSONAS[teller]["name"], listener=PERSONAS[listener]["name"], fact=fact, trust=-4)
            lines, dt = run_one(teller, listener, TALK["topic_news"], news, 2 + (r + i) % 3, 1000 * r + i)
            times.append(dt)
            total += 1
            news_total += 1
            ok = len(lines) >= 2
            usable += ok
            said = " ".join(t for _, t in lines).lower()
            carried += ok and any(k in said for k in keys)
            names = {"A": PERSONAS[teller]["name"], "B": PERSONAS[listener]["name"]}
            self_named += any(names.get(s, "") and names[s].split()[-1] in t for s, t in lines)
            if r == 0:
                print("news %d: %s" % (i, " / ".join("%s: %s" % (s, t) for s, t in lines)))
        for i, (a, b, interest) in enumerate(SMALL):
            lines, dt = run_one(a, b, fill(TALK["topic_small_talk"], interest=interest), "", 2 + (r + i) % 3, 5000 + 1000 * r + i)
            times.append(dt)
            total += 1
            usable += len(lines) >= 2
            if r == 0:
                print("small %d: %s" % (i, " / ".join("%s: %s" % (s, t) for s, t in lines)))
    times.sort()
    print("\nusable   %d/%d (%.0f%%)  target >= 95%%" % (usable, total, 100.0 * usable / total))
    print("carried  %d/%d (%.0f%%)  target >= 90%% (spec N4)" % (carried, news_total, 100.0 * carried / news_total))
    print("self     %d/%d news conversations where a speaker names themselves (informational)" % (self_named, news_total))
    print("dropped  %d/%d lines made up numbers or names (removed, as the game does)" % (run_one.dropped, run_one.lines))
    print("latency  median %.2f s, p95 %.2f s" % (times[len(times) // 2], times[int(len(times) * 0.95) - 1]))
    sys.exit(0 if usable >= 0.95 * total and carried >= 0.9 * news_total else 1)


if __name__ == "__main__":
    main()
