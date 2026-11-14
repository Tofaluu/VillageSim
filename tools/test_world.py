"""
In-engine test of the living village (ROADMAP M2): the day/night director and the NPC daily routines. Starts PIE in the
open editor, jumps the village clock with village.SetHour and checks the log / NPC positions.

    python tools/test_world.py          # needs the editor open on Demo_Village

Your Saved/Village/*.json are backed up first and restored afterwards. Exit status 1 if a check fails.
"""
import json
import glob
import math
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_in_engine as te  # noqa: E402  (ue(), console(), Run helpers)

ROOT = te.ROOT
SAVE_DIR, BACKUP = te.SAVE_DIR, te.BACKUP


def set_hour(h):
    te.console("village.SetHour %s" % h)


def npc_positions(run, since):
    te.console("village.Where")
    time.sleep(1.2)
    pos = {}
    for m in re.finditer(r"\[village\.Where\] (\w+) \| (-?\d+) \| (-?\d+) \| (.*?) \| (\w+) \| (.*)", run.new_log()[since:]):
        pos[m.group(1)] = (int(m.group(2)), int(m.group(3)), m.group(4), m.group(5), m.group(6).strip())
    return pos


BUBBLES = []  # every speech bubble seen while polling (they only last a few seconds)


def wait_near(run, entity, target, radius, timeout):
    """Polls village.Where until the NPC is within radius of target (x, y)."""
    t0 = time.time()
    last = None
    while time.time() - t0 < timeout:
        mark = len(run.new_log())
        every = npc_positions(run, mark)
        for ent, v in every.items():
            if len(v) > 4 and v[4]:
                BUBBLES.append(ent + ": " + v[4])
        p = every.get(entity)
        if p:
            last = p
            if math.hypot(p[0] - target[0], p[1] - target[1]) <= radius:
                return True, p, time.time() - t0
        time.sleep(1.5)
    return False, last, time.time() - t0


def light_info(run):
    mark = len(run.new_log())
    te.console("village.LightInfo")
    time.sleep(1.0)
    m = re.search(r"\[village\.LightInfo\] hour=([\d.]+) elevation=(-?[\d.]+) yaw=(-?[\d.]+) sun=([\d.]+) moon=([\d.]+) sky=([\d.]+)", run.new_log()[mark:])
    if not m:
        return None
    hour, elev, yaw, sun, moon, sky = (float(x) for x in m.groups())
    return hour, elev, sun, moon, sky, yaw  # yaw last, so the older indices (elevation, sun, moon, sky) stay as they were


def main():
    if "Unreal" not in te.ue("print('Unreal')"):
        print("The editor is not reachable through tools/run_ue_python.py; open it first.")
        return 2
    if os.path.isdir(BACKUP):
        shutil.rmtree(BACKUP)
    if os.path.isdir(SAVE_DIR):
        shutil.copytree(SAVE_DIR, BACKUP)
        for f in glob.glob(os.path.join(SAVE_DIR, "*.json")):
            os.remove(f)
    run = None
    try:
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        run = te.Run()
        t0 = time.time()
        while "day/night director" not in run.new_log() and time.time() - t0 < 90:
            time.sleep(1)
        time.sleep(3)
        print("PIE started")

        # seed a piece of news for the gossip test: the blacksmith is insulted (trust -6, a negative fact he will share)
        a, r = run.say("blacksmith", "You're a worthless old fool.")
        run.check("G0 seed: the insult is remembered by the blacksmith", a is not None and "rude" in a, a.split("] ", 1)[-1][:90] if a else "no reply")

        # --- the day/night cycle ------------------------------------------------------------------------------
        expect = {  # hour: (sun on?, moon on?)  - clear day, clear night
            12.0: (True, False), 7.0: (True, False), 17.0: (True, False), 19.5: (False, True), 0.0: (False, True),
        }
        info = {}
        for h, (sun_on, moon_on) in expect.items():
            set_hour(h)
            time.sleep(1.5)
            info[h] = light_info(run)
            li = info[h]
            ok = li is not None and ((li[2] > 0.5) == sun_on) and ((li[3] > 0.05) == moon_on)
            run.check("D1 lighting at %05.2f h" % h, ok, "elevation %.0f sun %.2f moon %.2f sky %.2f" % (li[1], li[2], li[3], li[4]) if li else "no LightInfo line")
        # D4: sprites are flat planes facing the camera (which looks down +X). Their shadow only has body when the sun's light has a
        # good component along X, so the sun must keep shining toward the camera (cos(yaw) <= -0.45) at every hour it is up.
        import math
        worst = max(math.cos(math.radians(info[h][5])) for h in (7.0, 12.0, 17.0) if info.get(h))
        run.check("D4 the sun always shines toward the camera, so character shadows stay visible", all(info.get(h) for h in (7.0, 12.0, 17.0)) and worst <= -0.45,
                  "yaw %s, worst cos %.2f" % ({h: round(info[h][5]) for h in (7.0, 12.0, 17.0) if info.get(h)}, worst))
        # dusk is a smooth hand-over: at the horizon both lights are partly on, never a pop to black
        set_hour(18.0)
        time.sleep(1.5)
        horizon = light_info(run)
        run.check("D3 at 18:00 the sun is fading while the moon rises", horizon is not None and 0.1 < horizon[2] < info[17.0][2] and 0.0 < horizon[3] < 0.25,
                  "sun %.2f moon %.2f" % (horizon[2], horizon[3]) if horizon else "no LightInfo line")
        if all(info.values()) and horizon:
            run.check("D2 the sun is dimmer at the horizon than at noon, and the sky is darkest at night", info[12.0][2] > horizon[2] and info[12.0][4] > horizon[4] > info[0.0][4],
                      "sun noon %.2f horizon %.2f; sky noon %.2f horizon %.2f night %.2f" % (info[12.0][2], horizon[2], info[12.0][4], horizon[4], info[0.0][4]))

        # --- routines -----------------------------------------------------------------------------------------
        with open(os.path.join(te.ROOT, "data", "schedules.json"), encoding="utf-8") as f:
            PL = {k: (v["x"], v["y"]) for k, v in json.load(f)["places"].items()}
        set_hour(6.0)   # blacksmith -> forge_anvil
        ok, p, dt = wait_near(run, "blacksmith", PL["forge_anvil"], 100, 60)
        run.check("R1 06:00 the blacksmith walks to the forge", ok, "%s after %.0f s" % (p, dt))
        set_hour(12.3)  # blacksmith -> plaza_south, elder -> well
        ok, p, dt = wait_near(run, "blacksmith", PL["plaza_south"], 100, 60)
        run.check("R2 12:30 the blacksmith takes his lunch break in the plaza", ok, "%s after %.0f s" % (p, dt))
        ok, p, dt = wait_near(run, "elder", PL["well"], 100, 60)
        run.check("R3 12:30 the elder rests by the well", ok, "%s after %.0f s" % (p, dt))
        te.console("village.TeleportPlayer 450 0")   # within earshot of the tavern terrace, to overhear (spec N3)
        set_hour(18.7)  # both -> the tavern terrace
        ok1, p1, dt1 = wait_near(run, "blacksmith", PL["tavern_terrace"], 100, 90)
        ok2, p2, dt2 = wait_near(run, "elder", PL["tavern_bench"], 100, 60)
        run.check("R4 18:40 both gather at the tavern", ok1 and ok2, "smith %s (%.0f s), elder %s (%.0f s)" % (p1, dt1, p2, dt2))
        # --- gossip: the news reaches the elder, and moves his trust -------------------------------------------------
        t0 = time.time()
        while "[gossip] blacksmith -> elder" not in run.new_log() and time.time() - t0 < 40:
            time.sleep(1.5)
        forced = ""
        if "[gossip] blacksmith -> elder" not in run.new_log():
            # meetings are chance-based (spec N1); the rules for what the news does are what G1-G3 check, so meet now
            forced = " (meeting forced: no chance meeting within 40 s)"
            te.console("village.Talk blacksmith elder")
            time.sleep(3.0)
        run.check("G1 the blacksmith tells the elder when they meet", "[gossip] blacksmith -> elder" in run.new_log(), "%.0f s%s" % (time.time() - t0, forced))
        # The overheard line is phrased by the model at background priority and then shows for 9 s, so keep watching for it
        # (earlier this was only collected while waiting for the NPCs to walk, which made G4 miss it now and then).
        t0 = time.time()
        while not BUBBLES and time.time() - t0 < 40:
            for ent, v in npc_positions(run, len(run.new_log())).items():
                if len(v) > 4 and v[4]:
                    BUBBLES.append(ent + ": " + v[4])
            time.sleep(0.5)
        mark = len(run.new_log())
        te.console("village.Facts elder")
        time.sleep(1.2)
        facts = run.new_log()[mark:]
        run.check("G2 the elder now holds the news, in third person", "I heard from Garrick: The player called Garrick a worthless old fool" in facts, facts.split("[village.Facts] ", 1)[-1][:170])
        run.check("G3 and his trust in the player dropped by a third of the insult", "trust -2" in facts, facts.split("| ", 1)[-1][:20])
        # the gossip can happen as soon as both reach the tavern (even during the lighting checks above, which pass 19:30),
        # so read the bubble from the log instead of hoping to catch it on screen (E46)
        lg = run.new_log()
        after = lg[lg.find("[gossip] blacksmith -> elder"):] if "[gossip] blacksmith -> elder" in lg else ""
        t1 = time.time()
        while not re.search(r"\[bubble\] (blacksmith|elder): ", lg[lg.find("[gossip] blacksmith -> elder"):] if "[gossip] blacksmith -> elder" in lg else "") and time.time() - t1 < 30:
            time.sleep(1.0)
            lg = run.new_log()
        after = lg[lg.find("[gossip] blacksmith -> elder"):] if "[gossip] blacksmith -> elder" in lg else ""
        m = re.search(r"\[bubble\] (?:blacksmith|elder): (.+)", after)
        bubble = m.group(1) if m else ""
        run.check("G4 the player, close by, overhears the news as speech bubbles", bool(bubble) and "tag=talk priority=1" in lg, bubble[:120])
        gossips = run.new_log().count("[gossip] blacksmith -> elder")
        set_hour(7.0); time.sleep(8); set_hour(18.7); time.sleep(30)
        run.check("G5 the same news is not told twice", run.new_log().count("[gossip] blacksmith -> elder") == gossips, "%d tellings" % run.new_log().count("[gossip] blacksmith -> elder"))
        # --- N1-N4: villagers talk to each other ------------------------------------------------------------------------
        def bubbles_since(mk, timeout, want=2):
            t0 = time.time()
            while time.time() - t0 < timeout:
                got = re.findall(r"\[bubble\] (\w+): (.+)", run.new_log()[mk:])
                if len(got) >= want:
                    break
                time.sleep(1.0)
            return re.findall(r"\[bubble\] (\w+): (.+)", run.new_log()[mk:])

        set_hour(12.3)
        te.console("village.TeleportPlayer -250 0")
        wait_near(run, "blacksmith", PL["plaza_south"], 100, 40)
        wait_near(run, "elder", PL["well"], 100, 40)
        mk = len(run.new_log())
        te.console("village.Talk blacksmith elder")
        got = bubbles_since(mk, 35, 2)
        seg = run.new_log()[mk:]
        speakers = {w for w, _ in got}
        run.check("N3 within earshot a conversation is heard: alternating bubbles from both villagers, one background call",
                  "(watched, forced)" in seg and "tag=talk priority=1" in seg and len(got) >= 2 and speakers == {"blacksmith", "elder"},
                  "; ".join("%s: %s" % (w, t[:50]) for w, t in got[:4]))
        # fresh news for the elder to pass on: the conversation about it should carry it (spec N4)
        a, r = run.say("elder", "I spat in your well this morning, you old goat.")
        time.sleep(1.0)
        mk = len(run.new_log())
        te.console("village.Talk elder blacksmith")
        got = bubbles_since(mk, 40, 2)
        seg = run.new_log()[mk:]
        said = " ".join(t for _, t in got).lower()
        run.check("N4 a conversation about news carries it (key words of the told fact appear)",
                  "[gossip] elder -> blacksmith" in seg and any(k in said for k in ("spat", "spit", "well")),
                  re.findall(r"\[gossip\] elder -> blacksmith: .*", seg)[:1] + ["; ".join(t[:60] for _, t in got[:3])])
        te.console("village.TeleportPlayer -1600 0")
        time.sleep(16.0)   # let the previous conversation's lines finish playing
        mk = len(run.new_log())
        te.console("village.Talk blacksmith elder")
        time.sleep(6.0)
        seg = run.new_log()[mk:]
        run.check("N3 out of earshot a conversation is silent: no model call, no bubbles", "(unwatched, forced)" in seg and "tag=talk" not in seg and "[bubble] blacksmith" not in seg and "[bubble] elder" not in seg,
                  re.findall(r"\[talk\].*", seg)[:1])
        te.console("village.TeleportPlayer -400 0")
        # N1: the meeting mechanism (free, close together, past the cooldown) with the chance fixed at 1, so the check does
        # not depend on a dice roll; the chance itself (data/talk.json) is a design value
        # 12:30-13:00 is when their routines put both on the plaza (smith's lunch, elder at the well); jumping the clock back
        # to it also clears the cooldown left by the forced talks above (a meeting 'in the future' does not count)
        set_hour(12.5)
        wait_near(run, "blacksmith", PL["plaza_south"], 100, 30)
        wait_near(run, "elder", PL["well"], 100, 30)
        mk = len(run.new_log())
        te.console("village.TalkChance 1")
        t0 = time.time()
        while time.time() - t0 < 30 and not [l for l in run.new_log()[mk:].splitlines() if "[talk] " in l and "atched" in l and "forced" not in l]:
            time.sleep(1.0)
        te.console("village.TalkChance -1")
        natural = [l for l in run.new_log()[mk:].splitlines() if "[talk] " in l and "atched" in l and "forced" not in l]
        run.check("N1 two free villagers close together start talking on their own", len(natural) >= 1,
                  natural[0].split("[talk] ", 1)[-1][:140] if natural else "no unforced talk within 30 s")

        txt = run.new_log()
        run.check("R5 the navigation mesh exists and paths were found", "Unable to find RecastNavMesh" not in txt and "no navigation path" not in txt,
                  "RecastNavMesh warnings in the log" if "RecastNavMesh" in txt else "")
    finally:
        te.end_pie_and_restore()

    bad = [r for r in run.results if not r[1]] if run else [1]
    print("\n%d/%d world checks passed" % (len(run.results) - len(bad), len(run.results)) if run else "did not run")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
