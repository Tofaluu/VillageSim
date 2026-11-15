"""
Spec checks L1-L8 (docs/NPC_BEHAVIOR_SPEC.md, "Living world") for the headless life simulation (tools/village_life.py).
No model and no editor: runs in seconds.  python tools/test_life.py [--seeds 5] [--days 30]

The checks use DIFFERENT sources for the same kind of event (the player, a wolf, another villager) and expect the same
kind of reaction, so a source-specific rule in the simulation cannot pass them.
"""
import argparse
import hashlib
import statistics
import sys

from village_life import LIFE, PLACES, Sim, dist

FAILS = []


def check(cid, ok, detail=""):
    print("%s %-4s %s" % ("PASS" if ok else "FAIL", cid, detail))
    if not ok:
        FAILS.append(cid)


class Observer:
    """Per-minute measurements of a run."""

    def __init__(self, sim):
        self.sleep_home = {}   # (name, night) -> minutes asleep at own home; night n = from 12:00 day n to 12:00 day n+1
        self.min_need = {n: {k: 100.0 for k in ("energy", "satiety")} for n in sim.v}
        self.work_min = {}     # (name, day) -> minutes at work during work hours
        self.mood_min = {}     # (name, day, label) -> minutes
        self.near = {}         # (name, day, other) -> minutes within 300 cm of other
        self.day_sleep = {}    # (name, day) -> minutes asleep between that day's wake and bed time

    def __call__(self, sim):
        night = (sim.minute - 720) // 1440 + 1
        day = sim.day
        h = sim.hour
        for name, vil in sim.v.items():
            if vil.asleep and vil.place == vil.home:
                self.sleep_home[(name, night)] = self.sleep_home.get((name, night), 0) + 1
            if day > 1:  # day 1 starts from arbitrary needs
                for k in ("energy", "satiety"):
                    self.min_need[name][k] = min(self.min_need[name][k], vil.needs[k])
            wh = vil.d.get("work_hours")
            if wh and wh[0] <= h < wh[1] and vil.activity == "work" and dist(vil.pos, sim.place_pos(vil.work)) < 50:
                self.work_min[(name, day)] = self.work_min.get((name, day), 0) + 1
            if vil.asleep and not sim._night(vil):
                self.day_sleep[(name, day)] = self.day_sleep.get((name, day), 0) + 1
            if not vil.asleep:
                key = (name, day, vil.mood_label)
                self.mood_min[key] = self.mood_min.get(key, 0) + 1
            for other in list(sim.v) + list(sim.sources):
                if other == name:
                    continue
                op = sim.pos_of(other)
                if op is not None and dist(vil.pos, op) <= 300:
                    self.near[(name, day, other)] = self.near.get((name, day, other), 0) + 1


def full_run(seed, days):
    sim = Sim(seed=seed)
    obs = Observer(sim)
    sim.run(days * 1440, obs)
    return sim, obs


def l1_l2_l3_l7(runs, days):
    # L1 needs
    bad = []
    for seed, (sim, obs) in runs.items():
        for name, vil in sim.v.items():
            for night in range(1, days):
                m = obs.sleep_home.get((name, night), 0)
                if m < 300:
                    bad.append("seed %d %s night %d slept %d min at home" % (seed, name, night, m))
            meals = {}
            for minute, who, kind, kw in sim.log:
                if who == name and kind == "meal":
                    d = minute // 1440 + 1
                    meals[d] = meals.get(d, 0) + 1
            for d in range(2, days):
                if meals.get(d, 0) < 2:
                    bad.append("seed %d %s day %d ate %d meals" % (seed, name, d, meals.get(d, 0)))
            for d in range(2, days + 1):
                if obs.day_sleep.get((name, d), 0) > 90:
                    bad.append("seed %d %s day %d slept %d min in the daytime" % (seed, name, d, obs.day_sleep[(name, d)]))
            for k, v in obs.min_need[name].items():
                if v < LIFE["needs"]["critical"]:
                    bad.append("seed %d %s %s fell to %.0f" % (seed, name, k, v))
    check("L1", not bad, "; ".join(bad[:6]) or "every villager slept at home each night (not by day), ate 2+ meals a day, needs stayed above the floor")

    # L2 drift and work
    bad, info = [], []
    for seed, (sim, obs) in runs.items():
        wakes = {}
        for minute, who, kind, kw in sim.log:
            if kind == "wake" and 3 <= kw["hour"] <= 11:
                wakes.setdefault(who, {}).setdefault(minute // 1440 + 1, kw["hour"])
        for name, vil in sim.v.items():
            w = [h for d, h in sorted(wakes.get(name, {}).items()) if d > 1]
            sd = statistics.pstdev(w) * 60 if len(w) > 2 else 0
            info.append("%s %.0f" % (name[:5], sd))
            if not 5 <= sd <= 60:
                bad.append("seed %d %s wake-time sd %.0f min" % (seed, name, sd))
            if vil.traits["diligence"] >= 0.6:
                wh = vil.d["work_hours"]
                total = sum(obs.work_min.get((name, d), 0) for d in range(2, days + 1))
                share = total / ((wh[1] - wh[0]) * 60.0 * (days - 1))
                if share < 0.6:
                    bad.append("seed %d %s at work %.0f%% of work hours" % (seed, name, share * 100))
    check("L2", not bad, "; ".join(bad[:6]) or "wake sd (min, seed %d): %s; diligent villagers at work >= 60%%" % (min(runs), ", ".join(info[:4])))

    # L3 moods vary and have causes
    bad = []
    for seed, (sim, obs) in runs.items():
        for name in sim.v:
            shown = {lab for (n, d, lab), m in obs.mood_min.items() if n == name and m >= 120}
            if len(shown) < 3:
                bad.append("seed %d %s showed only %s" % (seed, name, sorted(shown)))
        for minute, who, kind, kw in sim.log:
            if kind == "mood" and kw["mood"] != "content" and not kw["cause"]:
                bad.append("seed %d %s %s without a cause" % (seed, who, kw["mood"]))
    check("L3", not bad, "; ".join(bad[:6]) or "every villager showed 3+ moods; every non-content mood had a cause")

    # L7 explainable decisions
    bad = [(s, who, kw) for s, (sim, obs) in runs.items() for minute, who, kind, kw in sim.log if kind == "start" and not kw.get("reason")]
    check("L7", not bad, str(bad[:3]) if bad else "every started activity carries its reason")


def threat_scene(seed, source, target, hour=9.5):
    """Put the source next to the target at the given hour of day 2 and threaten. Returns (sim, activities in the next 10 min, distance before/after)."""
    sim = Sim(seed=seed)
    sim.run_until(2, hour)
    tv = sim.v[target]
    spot = (tv.pos[0] + 120, tv.pos[1])
    if source in sim.v:
        sim.teleport(source, spot)
        sim.v[source].activity, sim.v[source].place = "idle", ""
    else:
        sim.set_source(source, spot)
    d0 = dist(tv.pos, sim.pos_of(source))
    feat = LIFE["judge_to_event"]["threatening"]
    sim.event(source, target, desirability=feat["desirability"], threat=feat["threat"], what="threatened")
    acts = set()
    for _ in range(10):
        if source in sim.v:  # hold the aggressor in place for the scene
            sim.teleport(source, spot)
        sim.step()
        acts.add(tv.activity)
    return sim, acts, d0, dist(tv.pos, sim.pos_of(source))  # caller also accepts "indoors at home" as safety


def l4(seeds):
    bad = []
    for seed in seeds:
        for source in ("player", "wolf", "blacksmith"):
            sim, acts, d0, d1 = threat_scene(seed, source, "elder")
            if "flee" not in acts or not (d1 > d0 or sim.v["elder"].indoors):
                bad.append("seed %d elder vs %s: %s, distance %.0f -> %.0f" % (seed, source, sorted(acts), d0, d1))
        for source in ("player", "wolf", "farmer"):
            sim, acts, d0, d1 = threat_scene(seed, source, "blacksmith", hour=9.0)
            if "confront" not in acts:
                bad.append("seed %d blacksmith vs %s: %s" % (seed, source, sorted(acts)))
    check("L4", not bad, "; ".join(bad[:6]) or "the timid elder fled the player, a wolf and the blacksmith; the brave blacksmith confronted the player, a wolf and the farmer")


def favourite_place(seed, name):
    """Where the villager spends most of its awake, non-home time in a quiet week (so the test does not depend on the layout)."""
    sim = Sim(seed=seed)
    mins = {}

    def obs(s):
        v = s.v[name]
        if not v.asleep and v.place and v.place != v.home and dist(v.pos, s.place_pos(v.place)) < 50:
            mins[v.place] = mins.get(v.place, 0) + 1
    sim.run(7 * 1440, obs)
    return max(mins, key=mins.get)


def l5(seeds):
    """The player stands at the elder's favourite spot for a week; in one run they threaten the elder there on day 1."""
    def run(seed, threaten):
        sim = Sim(seed=seed)
        well = sim.place_pos(favourite_place(seed, "elder"))
        sim.set_source("player", well)
        obs = Observer(sim)
        sim.run_until(1, 9.0, obs)
        if threaten:
            sim.teleport("elder", (well[0] + 100, well[1]))
            f = LIFE["judge_to_event"]["threatening"]
            sim.event("player", "elder", f["desirability"], f["threat"], what="threatened")
        sim.run_until(8, 4.0, obs)
        return {d: obs.near.get(("elder", d, "player"), 0) for d in range(1, 8)}

    day2 = [0, 0]
    late = [0, 0]
    for seed in seeds:
        c, t = run(seed, False), run(seed, True)
        day2[0] += c[2]
        day2[1] += t[2]
        late[0] += c[6] + c[7]
        late[1] += t[6] + t[7]
    ok_next = day2[1] < 0.6 * day2[0] if day2[0] > 0 else False
    ok_fade = late[1] >= 0.75 * late[0]
    check("L5", ok_next and ok_fade, "minutes near the player, without/with the threat: day 2 %d/%d, days 6-7 %d/%d" % (day2[0], day2[1], late[0], late[1]))


def l6(runs, days):
    good, details = 0, []
    for seed, (sim, obs) in runs.items():
        names = sorted(sim.v)
        pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:]]
        compat = {p: sim._compat(sim.v[p[0]], sim.v[p[1]]) for p in pairs}
        best = max(pairs, key=lambda p: compat[p])
        worst = min(pairs, key=lambda p: compat[p])

        def talks(p, d0, d1):
            return sum(1 for minute, who, kind, kw in sim.log if kind == "talk" and {who, kw["other"]} == set(p) and d0 <= minute // 1440 + 1 <= d1)

        def aff(p):
            return (sim.v[p[0]].r(p[1])["affection"] + sim.v[p[1]].r(p[0])["affection"]) / 2

        affs = [aff(p) for p in pairs]
        early, late = talks(best, 1, 10), talks(best, days - 9, days)
        ok = late > early and aff(best) > aff(worst) and statistics.pstdev(affs) > 0.08
        good += ok
        details.append("seed %d %s-%s talks %d->%d aff %+.2f vs %s-%s %+.2f sd %.2f" % (seed, best[0][:5], best[1][:5], early, late, aff(best), worst[0][:5], worst[1][:5], aff(worst), statistics.pstdev(affs)))
    check("L6", good >= 0.8 * len(runs), "%d/%d seeds; %s" % (good, len(runs), " | ".join(details[:3])))


def l8(days):
    def h(seed):
        sim = Sim(seed=seed)
        sim.run(min(days, 5) * 1440)
        return hashlib.sha1(repr(sim.log).encode()).hexdigest()
    check("L8", h(7) == h(7) and h(7) != h(8), "same seed gives the same log; another seed differs")


def line_scene(target, sentiment, act, about, judgement, seed=1):
    """A player's line, as the judge read it, said to target at 10:00 (the player standing next to it). Returns the villager
    a few minutes later and how much its feelings moved in all (the sum over every emotion)."""
    sim = Sim(seed=seed, villagers=["elder", "blacksmith"])
    sim.run_until(1, 10.0)
    vil = sim.v[target]
    sim.set_source("player", list(vil.pos))
    before = sum(vil.emo.values())
    aff_before = vil.r("player")["affection"]
    n = len(sim.log)
    sim.line_event("player", target, sentiment, act, about, judgement)
    sim.run(3)
    # the feeling the line caused: the first mood it produced (a minute later the villager may already act on it, e.g. confront
    # the player standing next to it and vent its anger); feelings that change no mood leave the label as it was
    first = next(((e[3]["mood"], e[3]["cause"]) for e in sim.log[n:] if e[1] == target and e[2] == "mood"), (vil.mood_label, vil.mood_cause))
    vil.mood_label, vil.mood_cause = first
    return vil, sum(vil.emo.values()) - before, vil.r("player")["affection"] - aff_before


def f2_f3():
    """Spec F2, F3: the same kind of line lands differently by what each villager values; richer feelings, each with a cause
    that says what it was about. Only general rules: the cases use both villagers and several topics."""
    # F2: what a villager values makes a line weigh more, and two villagers take the same line differently
    smith_craft, d_sc, _ = line_scene("blacksmith", "rude", "insult", "craft", "blames")
    elder_craft, d_ec, _ = line_scene("elder", "rude", "insult", "craft", "blames")
    smith_none, d_sn, _ = line_scene("blacksmith", "rude", "insult", "nothing", "blames")
    elder_secret, d_es, _ = line_scene("elder", "neutral", "question", "secrets", "neither")
    smith_secret, d_ss, _ = line_scene("blacksmith", "neutral", "question", "secrets", "neither")
    check("F2", d_sc > d_ec and d_sc > d_sn and d_es > d_ss + 0.05,
          "insult about craft: smith %.2f vs elder %.2f, smith about nothing %.2f; question about secrets: elder %.2f vs smith %.2f" % (d_sc, d_ec, d_sn, d_es, d_ss))
    # F3: richer feelings with causes
    proud, _, _ = line_scene("blacksmith", "kind", "compliment", "craft", "praises")
    grateful, _, gained = line_scene("elder", "kind", "thanks", "food", "praises")
    _, _, gained_chat = line_scene("elder", "neutral", "small_talk", "nothing", "neither")
    hurt, _, _ = line_scene("elder", "rude", "insult", "village", "blames")
    angry, _, _ = line_scene("blacksmith", "rude", "insult", "craft", "blames")
    uneasy, _, _ = line_scene("elder", "neutral", "question", "secrets", "neither")
    chat, d_chat, _ = line_scene("blacksmith", "neutral", "small_talk", "nothing", "neither")
    cases = [("praise of his craft -> proud", proud, "proud", "craft"),
             ("thanks for the bread -> grateful", grateful, "grateful", "food"),
             ("insult to her village -> hurt (mild temper)", hurt, "hurt", "village"),
             ("insult to his craft -> irritable (hot temper)", angry, "irritable", "craft"),
             ("question about secrets -> uneasy", uneasy, "uneasy", "secrets")]
    bad = ["%s: got %s (%s)" % (label, v.mood_label, v.mood_cause) for label, v, mood, word in cases if v.mood_label != mood or word not in v.mood_cause]
    check("F3", not bad and gained > gained_chat and abs(d_chat) < 0.01,
          "; ".join(bad) or "all five; affection from thanks %+.3f vs small talk %+.3f; small talk moved %.3f" % (gained, gained_chat, d_chat))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--days", type=int, default=30)
    args = ap.parse_args()
    seeds = list(range(1, args.seeds + 1))
    runs = {s: full_run(s, args.days) for s in seeds}
    l1_l2_l3_l7(runs, args.days)
    l4(seeds)
    l5(seeds)
    l6(runs, args.days)
    l8(args.days)
    f2_f3()
    print("\n%d failed: %s" % (len(FAILS), ", ".join(FAILS)) if FAILS else "\nall passed")
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
