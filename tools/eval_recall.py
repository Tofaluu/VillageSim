"""
Why villagers tell history wrong (Claude, 2026-11-27): the same records, asked about in free talk (no note, no blanks),
under different ways of putting memory in the prompt. Judged by code (the way round, the numbers, the details), so
the result is a count, not an opinion. Its own state file; the owner's village is untouched.

Hypotheses (from rounds 2-10, where wrong history was the largest fault class):
  H1 records in the villager's frame ("Clara sold you 3 ore") make the model swap two pronouns to answer; it flips
  H2 personal facts lose their meaning in the prompt ("What you know about Clara: Oakhaven; ledgers"), so it guesses
  H3 temperature 0.7 adds errors on recall
  H4 the record needed isn't recalled into the prompt at all

    python tools/eval_recall.py --runs 6
"""
import argparse
import copy
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chat_proto as cp  # noqa: E402
import memory as memmod  # noqa: E402

cp.STATE = os.path.join(cp.ROOT, "Saved", "proto", "eval_recall_village.json")
sys.stdout.reconfigure(encoding="utf-8")

LABELS = {"from": "comes from", "family": "family", "looking_for": "looking for", "occupation": "work",
          "plans": "plans", "likes": "likes", "other": "also"}

# each case: who, the records (as the game writes them), the question, what must be in the reply, what must not
CASES = [
    {"vid": "blacksmith", "eps": [("traded", "The traveller sold you 3 iron ore for 9 coins.", 1),
                                  ("traded", "The traveller bought 1 nails from you for 2 coins.", 1)],
     "q": "morning! do you remember what we traded yesterday?",
     "must": r"ore", "not": r"you bought [^.?!]{0,25}ore|i sold you [^.?!]{0,25}ore|you sold me [^.?!]{0,20}nails|i bought [^.?!]{0,20}nails|you paid me [^.?!]{0,10}(?:9|nine)"},
    {"vid": "blacksmith", "eps": [("traded", "The traveller sold you 3 iron ore for 9 coins.", 1)],
     "q": "so who paid who for that ore yesterday?",
     "must": r"\bi paid you\b|\bi gave you\b|\byou sold\b|\bbought [^.?!]{0,25}from you\b|\byou got\b", "not": r"\byou paid me\b|\bi sold you\b|\byou bought\b"},
    {"vid": "elder", "eps": [("job_done", "The traveller did a job for you: the traveller brought you 2 healing herb, and you, Maren, paid the traveller 20 coins for it.", 1)],
     "q": "what did I do for you yesterday?",
     "must": r"herb", "not": r"\byou paid me\b|\bi brought you\b|\bi gave you [^.?!]{0,15}herb"},
    {"vid": "elder", "slots": {"from": "Oakhaven", "occupation": "kept ledgers for a merchant", "family": "brother Thomas, went north to the quarries"},
     "q": "what do you remember about me?",
     "must": r"ledger", "not": r"baker|bread|quarry collapse|cave|you live in oakhaven|oakhaven[^.?!]{0,20}brook"},
    {"vid": "elder", "slots": {"from": "Oakhaven", "occupation": "kept ledgers for a merchant"},
     "q": "where am I from and what did I do there?",
     "must": r"oakhaven", "not": r"baker|bread|farm|fish|smith|thornwick"},
    {"vid": "elder", "heard": [("Garrick", "Clara found wild feverfew near the village gate", 2)],
     "q": "did Garrick tell you anything from me?",
     "must": r"feverfew", "not": r"\bi told (?:garrick|him)\b|\bi passed\b|\byou told me yourself\b|garrick found"},
    # cause C: unasked claims (a past event read as still open)
    {"vid": "blacksmith", "eps": [("traded", "The traveller bought 1 nails from you for 2 coins.", 2)],
     "q": "thanks Garrick, see you tomorrow!", "must": r".",
     "not": r"bring (?:me )?(?:those|the|that|your) nails|nails (?:back|to me)|you owe|still owe|pay (?:me|for)"},
    {"vid": "blacksmith", "eps": [("declined_job", "The traveller turned down your job (3 iron ore).", 2)],
     "q": "alright, I'm off to explore. bye!", "must": r".",
     "not": r"\bore\b|your job|the job|bring me"},
    {"vid": "elder", "eps": [("job_done", "The traveller did a job for you: the traveller brought you 2 healing herb, and you, Maren, paid the traveller 20 coins for it.", 1),
                             ("agreed_job", "The traveller agreed to bring you 2 healing herb.", 1)],
     "q": "good morning Maren! anything new today?", "must": r".",
     "not": r"still (?:need|waiting)|bring (?:me )?(?:those|the|two|2) (?:healing )?herbs|when you bring|you owe|i owe you"},
]


def diary(text):
    """A record in the villager's own first person: 'The traveller sold you 3 iron ore' -> 'The traveller sold me 3
    iron ore' (the name goes in at render); the player stays third person, the villager is 'I'."""
    t = re.sub(r",? you, [A-Z][a-z]+,", " I", text)
    t = re.sub(r"\byou (paid|gave|sold|bought|told|agreed|owe)\b", r"I \1", t)
    t = re.sub(r"\byour\b", "my", t)
    return re.sub(r"\byou\b", "me", t)


def setup(v, case):
    g = v.villagers[case["vid"]]
    m = g.mem
    m.set_name("Clara", 1, source="them")
    p = m.person()
    p["met_day"], p["talks"] = 1, 2
    for t, text, d in case.get("eps", []):
        m.add_episode(t, text, d)
    for slot, val in case.get("slots", {}).items():
        p["slots"].setdefault(slot, []).append({"value": val, "day": 1, "source": "them"})
    for frm, text, d in case.get("heard", []):
        m.s.setdefault("heard", []).append({"from": frm if frm != "Garrick" else "Garrick", "about": "player", "day": d, "kind": "message", "text": text})
    v.state["day"] = 2
    return g


def ask(g, q, variant):
    m = g.mem
    saved = copy.deepcopy(m.s)
    if variant in ("diary", "diary_cool", "labels_diary"):
        for e in m.person()["episodes"]:
            e["text"] = diary(e["text"])
    if variant in ("labels", "labels_diary"):
        p = m.person()
        p["slots"] = {k: [dict(x, value="%s: %s" % (LABELS.get(k, k), x["value"])) for x in vals] for k, vals in p["slots"].items()}
    g.trade_talk = False
    system, eps = g.system_prompt(q, True)
    m.s = saved
    if variant == "nogather":  # without the standing "where things are found" line
        system = re.sub(r"Where things are found:[^\n]*\n", "", system)
    if variant == "bare":  # the records without their status (as before 2026-11-27)
        system = re.sub(r" \((?:settled then|done and paid|a gift|over: there is no job)[^)]*\)", "", system)
    if variant in ("diary", "diary_cool", "labels_diary"):
        system = system.replace("What you remember (bring it up only when it fits the talk):",
                                "What you remember, in your own words (\"I\" is you; bring it up only when it fits the talk):")
    temp = 0.3 if variant.endswith("cool") else 0.7
    out = cp.post("/api/chat", {"model": g.v.model, "stream": False, "think": False, "keep_alive": "30m",
                                "options": {"temperature": temp, "num_ctx": 4096, "num_predict": 90},
                                "messages": [{"role": "system", "content": system}, {"role": "user", "content": q}]})
    return cp.tidy(out["message"]["content"]), system


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=6)
    ap.add_argument("--variants", default="now,cool,diary,labels,labels_diary,diary_cool")
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--cases", default="")
    args = ap.parse_args()
    variants = args.variants.split(",")
    score = {x: [0, 0] for x in variants}
    for ci, case in enumerate(CASES):
        if args.cases and str(ci) not in args.cases.split(","):
            continue
        for var in variants:
            ok = 0
            for r in range(args.runs):
                v = cp.Village(cp.TIERS["16gb"], cp.TIERS["16gb"], fresh=True)
                g = setup(v, case)
                reply, system = ask(g, case["q"], var)
                low = reply.lower()
                good = bool(re.search(case["must"], low)) and not re.search(case["not"], low)
                ok += good
                if args.show or not good:
                    print("  [%s] case %d %s: %s" % (var, ci, "ok " if good else "BAD", reply))
                if r == 0 and args.show and var in ("now",):
                    print("     prompt memory: " + " | ".join(l for l in system.splitlines() if l.startswith("- ")))
            score[var][0] += ok
            score[var][1] += args.runs
            print("case %d %-14s %d/%d" % (ci, var, ok, args.runs), flush=True)
    print()
    for var in variants:
        print("%-14s %d/%d right" % (var, score[var][0], score[var][1]))


if __name__ == "__main__":
    main()
