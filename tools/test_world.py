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
    run.cmd("village.Where", r"\[village\.Where\]")  # its own lines are in; parsing from since as before
    pos = {}
    for m in re.finditer(r"\[village\.Where\] (\w+) \| (-?\d+) \| (-?\d+) \| (.*?) \| (\w+) \| (.*)", run.new_log()[since:]):
        pos[m.group(1)] = (int(m.group(2)), int(m.group(3)), m.group(4), m.group(5), m.group(6).strip())
    POSE_SAMPLES.append(pos)
    return pos


POSE_SAMPLES = []  # every village.Where sample of the run (spec PO3, PO5)
with open(os.path.join(te.ROOT, "data", "furniture.json"), encoding="utf-8") as _ff:
    FURNITURE = json.load(_ff)
SEATS = {s["id"]: s for s in FURNITURE["seats"]}
BEDS = {b["id"]: b for b in FURNITURE["beds"]}


def pose_of(p):
    """'sit@Plaza_Bench0' -> ('sit', 'Plaza_Bench0'); (None, None) standing. p: one npc_positions entry."""
    m = re.search(r"pose=(\w+)@(\w+)", p[2]) if p else None
    return (m.group(1), m.group(2)) if m else (None, None)


def sleep_sprite_transforms():
    """Measure the rendered component, since a lie@bed state alone can still draw an upright sprite."""
    text = te.ue('''import json, unreal
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
cls = unreal.load_class(None, '/Script/VillageSimHD2D.VillageCharacter')
rows = {}
for actor in unreal.GameplayStatics.get_all_actors_of_class(w, cls):
    if actor.is_player_controlled():
        continue
    sprite = actor.get_editor_property('sprite')
    up, pos = sprite.get_up_vector(), sprite.get_world_location()
    flipbook = sprite.get_flipbook()
    rows[str(actor.get_editor_property('entity_id'))] = [up.x, up.y, up.z, pos.x, pos.y, pos.z, flipbook.get_name()]
print('SLEEP_SPRITES=' + json.dumps(rows))
''')
    match = re.search(r'SLEEP_SPRITES=(\{.*\})', text)
    if not match:
        raise RuntimeError(text)
    return json.loads(match[1])


def check_sleep_sprites(run, asleep):
    transforms = sleep_sprite_transforms()
    for npc, bed_id in (('elder', 'Elder'), ('blacksmith', 'Forge_Smith')):
        bed = BEDS[bed_id]
        up_x, up_y, up_z, x, y, z, flipbook = transforms[npc]
        if asleep:
            ok = (up_x > .999 and abs(up_y) < .001 and abs(up_z) < .001
                  and abs(x - bed['x']) < bed['length'] / 2 and abs(y - bed['y']) < 1
                  and 0 < z - bed['z'] <= 5 and flipbook.endswith('__lie'))
            run.check('PO7 %s lies flat toward the pillow on its mattress' % npc, ok, str(transforms[npc]))
        else:
            run.check('PO7 %s is upright again after waking' % npc,
                      up_z > .999 and not flipbook.endswith('__lie'), str(transforms[npc]))


def pose_checks(run):
    """Spec PO2, PO3, PO5 over every sample of the run: decisions follow the rule, one villager per seat or bed, nobody slides."""
    txt = run.new_log()
    decisions = re.findall(r"\[pose\] (\w+) at (\w+)@(\w*): sit score (-?[\d.]+) \(([^)]*)\): (.*)", txt)
    wrong = [d for d in decisions if (float(d[3]) > 0) != (not d[5].startswith("stays standing"))]
    run.check("PO2 in the game, each villager's sit decision follows its own sit score (sit when above 0, else stand)",
              bool(decisions) and not wrong, "%d decisions, e.g. %s; against the rule: %s" % (len(decisions), [d[:5] for d in decisions[:3]], wrong[:2]))
    shared, slid = [], []
    for sample in POSE_SAMPLES:
        held = {}
        for who, p in sample.items():
            kind, spot = pose_of(p)
            if not kind:
                continue
            if spot in held:
                shared.append("%s and %s on %s" % (held[spot], who, spot))
            held[spot] = who
            if kind in ("sit", "eat") and spot in SEATS and math.hypot(p[0] - SEATS[spot]["x"], p[1] - SEATS[spot]["y"]) > 30:
                slid.append("%s %s@%s at %s" % (who, kind, spot, p[:2]))
    seen = sum(1 for s in POSE_SAMPLES for p in s.values() if pose_of(p)[0])
    run.check("PO3 a seat or a bed holds one villager", seen > 0 and not shared, "%d posed samples; shared: %s" % (seen, shared[:3]))
    ups = re.findall(r"\[pose\] (\w+) gets up from (\w+) \(([^)]*)\)", txt)
    run.check("PO5 nobody slides seated: every seated sample is on its seat, and villagers get up when their life moves on",
              seen > 0 and not slid and bool(ups), "%d posed samples, %d get-ups e.g. %s; off the seat: %s" % (seen, len(ups), ups[:2], slid[:3]))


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


def shift_after_meal_check(run, life):
    """R1: work starts at the shift boundary or when a meal already underway finishes."""
    smith = life["villagers"]["blacksmith"]
    shift_hour = smith["work_hours"][0]
    shift_minute = round(shift_hour * 60)
    meal_duration = life["activities"]["eat"]["minutes"]
    workplace = smith["work"]
    target = life["places"][workplace]
    meal_pattern = r"\[life\] (\d\d):(\d\d) blacksmith meal place=\w+"
    work_pattern = rf"\[life\] (\d\d):(\d\d) blacksmith start activity=work place={re.escape(workplace)}\b"

    mark = len(run.new_log())
    set_hour(shift_hour)
    events = run.wait_log(mark, work_pattern)

    def event_minute(match):
        return int(match[1]) * 60 + int(match[2]) if match else None

    meal_starts = [event_minute(match) for match in re.finditer(meal_pattern, events)]
    meal_start = max((minute for minute in meal_starts if minute < shift_minute), default=None)
    work_start = event_minute(re.search(work_pattern, events))
    meal_end = meal_start + meal_duration if meal_start is not None else None
    expected_work = max(shift_minute, meal_end) if meal_end is not None else shift_minute
    reached, position, elapsed = wait_near(run, "blacksmith", (target["x"], target["y"]), 170, 60)
    heading_to_work = reached and position[2].startswith(f"{workplace} (work)")
    run.check("R1 the blacksmith starts at the shift boundary or after his ongoing meal, then gets to work",
              work_start == expected_work and heading_to_work,
              f"game minutes: meal {meal_start} -> {meal_end}, shift {shift_minute}, work {work_start} (expected {expected_work}); "
              f"{position} after {elapsed:.1f} s")


def life_state(run):
    """village.Life -> {name: dict(mood, activity, place, asleep, speed, company, raw)} (spec LG2-LG6)."""
    mark = len(run.new_log())
    te.console("village.Life")
    run.wait_log(mark, r"\[village\.Life\] \w+ \|")
    out = {}
    for m in re.finditer(r"\[village\.Life\] (\w+) \| (.*)", run.new_log()[mark:]):
        raw = m.group(2)
        parts = [p.strip() for p in raw.split(" | ")]
        act = re.match(r"([\w ]+?)(?: @(\w+))?(?: -> (\w+))? \((.*)\)$", parts[1])
        out[m.group(1)] = {"mood": parts[0].split(" ")[0], "activity": act.group(1) if act else parts[1], "place": act.group(2) if act else None,
                           "target": act.group(3) if act else None, "asleep": "asleep" in parts, "indoors": "indoors" in parts,
                           "speed": float(re.search(r"speed (\d+)", raw).group(1)) if re.search(r"speed (\d+)", raw) else 0.0,
                           "company": float(re.search(r"company (\d+)", raw).group(1)) if re.search(r"company (\d+)", raw) else 0.0, "raw": raw}
    return out


def life_log(run, since):
    return re.findall(r"\[life\] (.*)", run.new_log()[since:])


def forced_talk_lines(run, mark, timeout):
    """Read the forced conversation's scheduled lines, which can overlap unrelated bubbles."""
    def read_lines():
        seg = run.new_log()[mark:]
        m = re.search(r"\[talk\] (?:blacksmith & elder|elder & blacksmith) \(watched, forced\)", seg)
        if not m:
            return []
        body = seg[m.end():].partition("\n")[2]
        nxt = re.search(r"\[talk\] \w+ & \w+ \(", body)
        return re.findall(r"\[talk\] line \d+ (\w+): (.+)", body[:nxt.start()] if nxt else body)

    t0 = time.time()
    while time.time() - t0 < timeout:
        if read_lines():
            time.sleep(1.0)  # flush the full batch, logged together when the reply is scheduled
            return read_lines()
        time.sleep(1.0)
    return []


def overheard_talk_check(run, mark):
    lines = forced_talk_lines(run, mark, 35)
    seg = run.new_log()[mark:]
    speakers = [who for who, _ in lines]
    repeated = next((i for i, (a, b) in enumerate(zip(speakers, speakers[1:]), start=1) if a == b), None)
    run.check("N3 within earshot a conversation is heard: alternating bubbles from both villagers, one background call",
              "(watched, forced)" in seg and re.search(r"tag=talk priority=[1-9]", seg) is not None
              and len(lines) >= 2 and set(speakers) == {"blacksmith", "elder"} and repeated is None,
              f"speaker order {speakers}, repeated pair starts at line {repeated}; "
              + "; ".join("%s: %s" % (who, text[:50]) for who, text in lines[:4]))


def scenario(run, name, hour=None, player=None):
    """Each area of the suite starts from a fresh village, so a check never inherits moods, cooldowns, news or offers left by
    another area (the checks themselves are unchanged; checks that need each other share one scenario)."""
    print("--- scenario: %s" % name)
    te.console("village.UI close")
    te.console("village.TalkChance -1")
    te.console("village.Reset")
    time.sleep(3.0)
    if hour is not None:
        set_hour(hour)
        time.sleep(3.0)
    if player is not None:
        te.console("village.TeleportPlayer %d %d" % player)
        time.sleep(1.0)


def light_info(run):
    mark = len(run.new_log())
    te.console("village.LightInfo")
    run.wait_log(mark, r"\[village\.LightInfo\] hour=")
    m = re.search(r"\[village\.LightInfo\] hour=([\d.]+) elevation=(-?[\d.]+) yaw=(-?[\d.]+) sun=([\d.]+) moon=([\d.]+) sky=([\d.]+)", run.new_log()[mark:])
    if not m:
        return None
    hour, elev, yaw, sun, moon, sky = (float(x) for x in m.groups())
    return hour, elev, sun, moon, sky, yaw  # yaw last, so the older indices (elevation, sun, moon, sky) stay as they were


def clock_pacing_check(run):
    """D6: measure the clock against elapsed time in the same PIE world."""
    override = te.ue("import os; print('CLOCK_OVERRIDE' if os.environ.get('VILLAGE_DAY_MINUTES') else 'CLOCK_DEFAULT')")
    if "CLOCK_OVERRIDE" in override:
        print("  SKIP D6 default clock speed (VILLAGE_DAY_MINUTES is set in the editor)")
        return

    def sample():
        mark = len(run.new_log())
        result = te.ue(
            "import unreal\n"
            "w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()\n"
            "print('Clock sample: %.6f' % unreal.GameplayStatics.get_time_seconds(w))\n"
            "unreal.SystemLibrary.execute_console_command(w, 'village.LightInfo')"
        )
        time.sleep(1.0)
        stamp = re.search(r"Clock sample: ([\d.]+)", result)
        hour = re.search(r"\[village\.LightInfo\] hour=([\d.]+)", run.new_log()[mark:])
        return (float(stamp[1]), float(hour[1])) if stamp and hour else None

    # Sample at noon to avoid wraparound. The lighting debug output rounds to 0.01 hours.
    set_hour(12.0)
    time.sleep(2.0)
    first = sample()
    time.sleep(14.0)
    last = sample()
    measured = None
    if first and last and last[1] > first[1]:
        measured = (last[0] - first[0]) / (last[1] - first[1]) * 24 / 60
    run.check("D6 the default day takes 17 real minutes",
              measured is not None and abs(measured - 17.0) < 1.0,
              "%.2f real minutes per day" % measured if measured is not None else "clock sample unavailable")


def together_checks(run):
    """Spec C6 and A5 in the game, through the real dialogue box and the model: a goodbye ends the talk; a villager asked to lead
    the player, or to eat with them, does it if its life says yes (and the box closes as it sets off); one that says no carries on."""
    with open(os.path.join(te.ROOT, "data", "life.json"), encoding="utf-8") as f:
        places = json.load(f)["places"]

    def wait_log(pattern, since, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            m = re.search(pattern, run.new_log()[since:])
            if m:
                return m
            time.sleep(1.0)
        return None

    def where(entity):
        return npc_positions(run, len(run.new_log())).get(entity)

    def open_beside(entity):
        p = where(entity) or (0, 0)
        te.console("village.TeleportPlayer %d %d" % (p[0] - 120, p[1]))
        time.sleep(1.0)
        run.ui("open", entity)
        return run.ui_wait("state=Input", 45)

    def closed_within(seconds):
        t0 = time.time()
        while time.time() - t0 < seconds:
            if "open=0" in run.ui("state"):
                return True
            time.sleep(1.0)
        return False

    def follow(entity, pattern, since, timeout=180):
        """The player walks after the villager (150 cm behind it) until the pattern shows in the log; returns (match, every
        position seen on the way). Positions are sampled while walking: the log line comes seconds late, and villagers walk in
        real time, so one read after it may already find the villager on its way somewhere else (seen in the first full run)."""
        t0, trace = time.time(), []
        while time.time() - t0 < timeout:
            m = re.search(pattern, run.new_log()[since:])
            p = where(entity)
            if p:
                trace.append(p)
            if m:
                return m, trace
            if p:
                te.console("village.TeleportPlayer %d %d" % (p[0] - 150, p[1]))
            time.sleep(1.5)
        return None, trace

    def near(trace, place, cm):
        """The closest the villager came to the place on the way (it got there, stopped, and only then went on)."""
        return any(math.hypot(p[0] - places[place]["x"], p[1] - places[place]["y"]) <= cm for p in trace)

    def closest(trace, place):
        return min((round(math.hypot(p[0] - places[place]["x"], p[1] - places[place]["y"])) for p in trace), default=None)

    scenario(run, "doing things together", hour=10.5)
    # A5: asked to show the player the forge, the elder (mid-morning, free) agrees, the box closes, and she leads the player there
    open_beside("elder")
    mk = len(run.new_log())
    run.ui("say", "Could you take me to the forge?")
    agreed = wait_log(r"\[life\] \d\d:\d\d elder together activity=lead place=(\w*) accepted=(\w+) why=(.*)", mk, 60)
    reply = wait_log(r"\[elder\] (.*) \(\w+/\w*\) actions=", mk, 60)
    closed = closed_within(40)
    done, trace = follow("elder", r"\[life\] \d\d:\d\d elder together_(done|cancelled) activity=lead place=forge_anvil why=(.*)", mk)
    run.check("A5 asked to be shown the forge, the elder agrees (a promise, before she says so), the box closes, and she leads the player there and stops",
              bool(agreed) and agreed.group(1) == "forge_anvil" and agreed.group(2) == "yes" and bool(reply) and closed
              and bool(done) and done.group(1) == "done" and near(trace, "forge_anvil", 400),
              "decision %s; reply %r; box closed %s; outcome %s, closest to the forge %s cm" % (agreed.groups() if agreed else None, reply.group(1)[:90] if reply else None,
                                                                                            closed, done.groups() if done else None, closest(trace, "forge_anvil")))
    # A5: the blacksmith, busy at his anvil, is asked to show the way to the well: he says no and keeps working; the talk goes on
    open_beside("blacksmith")
    mk = len(run.new_log())
    run.ui("say", "Can you show me the way to the well?")
    refused = wait_log(r"\[life\] \d\d:\d\d blacksmith together activity=lead place=(\w*) accepted=(\w+) why=(.*)", mk, 60)
    still = run.ui_wait("state=Input", 60)
    time.sleep(10.0)
    st = life_state(run).get("blacksmith", {})
    run.check("A5 the blacksmith, at work, says no to showing the way, keeps working, and the conversation goes on",
              bool(refused) and refused.group(2) == "no" and "open=1" in still and st.get("activity") == "work"
              and "blacksmith together_done" not in run.new_log()[mk:],
              "decision %s; box %r; now %s" % (refused.groups() if refused else None, still[:40], st.get("raw", "")[:60]))
    # C6: the player says goodbye: a farewell, the box closes, and he does not call the player back (nor count it as being ignored)
    mk = len(run.new_log())
    run.ui("say", "Alright then, I'll be off. Bye!")
    bye = wait_log(r"\[blacksmith\] the player says goodbye", mk, 30)
    reply = wait_log(r"\[blacksmith\] (.*) \(\w+/\w*\) actions=", mk, 60)
    closed = closed_within(40)
    m2 = len(run.new_log())
    time.sleep(40.0)   # the player stays beside him for about 45 game minutes
    called = [l for l in life_log(run, m2) if "blacksmith start activity=approach" in l or "blacksmith speaks first" in l]
    ignored = "the player walked on: blacksmith was ignored" in run.new_log()[mk:]
    run.check("C6 the player says goodbye: the blacksmith answers with a farewell, the box closes after it, and he does not call the player back",
              bool(bye) and bool(reply) and closed and not called and not ignored,
              "goodbye seen %s; reply %r; closed %s; called back %s; counted as ignored %s" % (bool(bye), reply.group(1)[:80] if reply else None, closed, called[:1], ignored))
    # A5: at midday the elder is asked to eat together: she agrees, walks with the player to a place with food, and eats there with them
    set_hour(12.1)
    time.sleep(3.0)
    open_beside("elder")
    mk = len(run.new_log())
    run.ui("say", "Would you like to eat with me?")
    agreed = wait_log(r"\[life\] \d\d:\d\d elder together activity=eat_with place=(\w*) accepted=(\w+) why=(.*)", mk, 60)
    closed = closed_within(40)
    meal, trace = follow("elder", r"\[life\] \d\d:\d\d elder meal place=(\w+) with=player", mk)
    place = meal.group(1) if meal else ""
    run.check("A5 asked to eat together at midday, the elder agrees, the box closes, and she eats with the player at a place with food",
              bool(agreed) and agreed.group(2) == "yes" and closed and bool(meal) and "food" in places.get(place, {}).get("kinds", []) and near(trace, place, 400),
              "decision %s; closed %s; meal at %r, closest %s cm" % (agreed.groups() if agreed else None, closed, place, closest(trace, place) if place else None))
    # V14: what the game tells her mid-meal, read the moment the meal starts (the meal lasts ~25 real seconds; first runs read it after
    # the pose checks, and once the meal had just ended: the game truthfully no longer said 'eating together')
    if meal:
        mk = len(run.new_log())
        run.cmd("village.Now elder", r"\[village\.Now\] elder \|")
        now = re.search(r"\[village\.Now\] elder \| (.*) \| here=(.*)", run.new_log()[mk:])
    # PO4: the meal is eaten seated, on a seat within reach of the place (or standing where there is none)
    if meal:
        reach = json.load(open(os.path.join(te.ROOT, "data", "life.json"), encoding="utf-8"))["poses"]["reach_cm"]
        px, py = places[place]["x"], places[place]["y"]
        near_seats = [s for s, v in SEATS.items() if math.hypot(v["x"] - px, v["y"] - py) <= reach]
        t0, seen_pose = time.time(), (None, None)
        while time.time() - t0 < 30:
            seen_pose = pose_of(where("elder"))
            if seen_pose[0] == "eat" or not near_seats:
                break
            time.sleep(1.5)
        run.check("PO4 at the meal she sits on a seat near the place and plays her eating loop (where the place has a seat in reach)",
                  (seen_pose[0] == "eat" and seen_pose[1] in near_seats) if near_seats else seen_pose[0] is None,
                  "meal at %s, seats in reach %s, her pose %s" % (place, near_seats, seen_pose))
    # V14 (E72): mid-meal, asked where they are, the game tells her truthfully, and her reply does not put them anywhere else
    if meal:
        import village_life_client as vl
        import village_prompts as vp
        open_beside("elder")
        mk = len(run.new_log())
        run.ui("say", "Are we there yet? Where are we right now?")
        reply = wait_log(r"\[elder\] (.*) \(\w+/\w*\) actions=", mk, 60)
        here = set(now.group(2).strip().split(",")) if now and now.group(2).strip() else set()
        text = reply.group(1) if reply else ""
        wrong = vp.wrong_places(text, here)
        run.check("V14 mid-meal the elder is told where she is and that she is eating with the player, and her answer to 'where are we' puts them nowhere else",
                  bool(now) and place in here and vl.place_display(place) in now.group(1) and "eating together" in now.group(1)
                  and bool(reply) and not wrong,
                  "now %r; reply %r; wrong places %s" % (now.group(1)[:170] if now else None, text[:120], wrong))
        talking = pose_of(where("elder"))
        if seen_pose[0]:
            run.check("PO3 talking to the player mid-meal, she stays on her seat", talking[1] == seen_pose[1] and talking[0] in ("sit", "eat"),
                      "before %s, while talking %s" % (seen_pose, talking))


def a7_checks(run):
    """Spec A7 in the game, through the real dialogue box and judge: a request in typos and slang reaches the rules that decide it
    (the life rules for being led somewhere, the trade rules for buying); whether the villager agrees is its own business."""
    def wait_log(pattern, since, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            m = re.search(pattern, run.new_log()[since:])
            if m:
                return m
            time.sleep(1.0)
        return None

    def open_beside(entity):
        p = npc_positions(run, len(run.new_log())).get(entity) or (0, 0)
        te.console("village.TeleportPlayer %d %d" % (p[0] - 120, p[1]))
        time.sleep(1.0)
        run.ui("open", entity)
        return run.ui_wait("state=Input", 45)

    set_hour(10.0)
    time.sleep(3.0)
    open_beside("elder")
    mk = len(run.new_log())
    run.ui("say", "cud u take me 2 teh forge pls")
    asked = wait_log(r"\[elder\] asked: judge (\w+)/'([^']*)' -> (\w+) \((\w*)\) place=(\w*)", mk, 60)
    decided = wait_log(r"\[life\] elder was asked to ([^:]*): (agreed|no) \(([^)]*)\)", mk, 30)
    run.check("A7 'cud u take me 2 teh forge pls' reaches the elder's life rules as being led to the forge (she then decides herself)",
              bool(asked) and asked.group(3) == "lead" and asked.group(5) == "forge_anvil" and bool(decided) and "forge" in decided.group(1),
              "asked %s; decided %s" % (asked.groups() if asked else None, decided.groups() if decided else None))
    run.ui("close")
    time.sleep(2.0)
    open_beside("blacksmith")
    mk = len(run.new_log())
    run.ui("say", "lemme buy a horshoe off ya")
    asked = wait_log(r"\[blacksmith\] asked: judge (\w+)/'([^']*)' -> (\w+) \((\w*)\) place=\w* items=([^ ]*) person=\w* said=\w* trade_line=([^\r\n]*)", mk, 60)
    traded = wait_log(r"\[blacksmith\] appraisal: [^\n]*event=(\w*)", mk, 30)
    # the trade rules get it (typo corrected) or the judge's buying does; a quote either way. Revised after the run that adopted
    # trade-rules-first: the check required the judge's label, but the line now reaches the trade rules directly (it quoted)
    to_trade = bool(asked) and ((asked.group(4) == "trade" and "horseshoe" in asked.group(6)) or (asked.group(3) == "player_buys" and "horseshoe" in asked.group(5)))
    run.check("A7 'lemme buy a horshoe off ya' reaches the blacksmith's trade rules as buying a horseshoe (a quote)",
              to_trade and bool(traded) and traded.group(1) == "quoted",
              "asked %s; trade event %s" % (asked.groups() if asked else None, traded.group(1) if traded else None))
    run.ui("close")
    time.sleep(2.0)


def v12_a6_checks(run):
    """Spec V12 and A6 in the game, through the real dialogue box and model. V12: asked for things the game cannot do, the reply the
    player sees promises none of them. A6: asked to pass words on to Garrick, the elder decides herself; if she agrees, she passes
    them on at their next meeting, Garrick remembers who passed them on, and her memory says she did."""
    import village_prompts as vp

    def wait_log(pattern, since, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            m = re.search(pattern, run.new_log()[since:])
            if m:
                return m
            time.sleep(1.0)
        return None

    def open_beside(entity):
        p = npc_positions(run, len(run.new_log())).get(entity) or (0, 0)
        te.console("village.TeleportPlayer %d %d" % (p[0] - 120, p[1]))
        time.sleep(1.0)
        run.ui("open", entity)
        return run.ui_wait("state=Input", 45)

    set_hour(10.0)
    time.sleep(3.0)
    open_beside("elder")
    shown = []
    for line in ("Could you bring me some bread tomorrow?", "Can you heal my wounded leg with your herbs?", "Will you make me a warm cloak?"):
        mk = len(run.new_log())
        run.ui("say", line)
        reply = wait_log(r"\[elder\] (.*) \(\w+/\w*\) actions=", mk, 60)
        run.ui_wait("state=Input", 30)
        text = reply.group(1) if reply else ""
        shown.append((line, text, vp.promise_mismatches(text, set())))
    run.check("V12 asked to bring, heal and make things, the elder's replies the player sees promise none of them",
              all(t for _, t, _ in shown) and not any(m for _, _, m in shown),
              " | ".join("%r -> %r %s" % (l[:25], t[:70], m) for l, t, m in shown))
    # A6: a message for Garrick
    mk = len(run.new_log())
    run.ui("say", "My name is Thomas. Please tell Garrick that I said hello and that I'm new here.")
    asked = wait_log(r"\[elder\] asked: judge \w+/'[^']*' -> (\w+) \((\w*)\) place=\w* items=[^ ]* person=(\w*)", mk, 60)
    decided = wait_log(r"\[gossip\] elder was asked to pass the player's words on to (\w+): (agreed|no) \(score (-?[\d.]+), ([^)]*)\)", mk, 30)
    run.ui_wait("state=Input", 30)
    run.ui("close")
    time.sleep(2.0)
    reached = bool(asked) and asked.group(1) == "pass_message" and asked.group(3) == "blacksmith" and bool(decided) and decided.group(1) == "blacksmith"
    if not (reached and decided.group(2) == "agreed"):
        run.check("A6 asked to tell Garrick something, the elder decides by her own share rule (and, agreed, passes it on at their next meeting)",
                  reached, "asked %s; decided %s (not agreed: nothing to pass on)" % (asked.groups() if asked else None, decided.groups() if decided else None))
        return
    mk = len(run.new_log())
    te.console("village.Talk elder blacksmith")
    passed = wait_log(r"\[gossip\] elder passes on the player's message to blacksmith: ([^\r\n]*)", mk, 30)
    time.sleep(2.0)
    mk = len(run.new_log())
    run.cmd(["village.Facts blacksmith", "village.Facts elder"], r"\[village\.Facts\] \w+ \|")
    seg = run.new_log()[mk:]
    smith = re.search(r"\[village\.Facts\] blacksmith \| [^\r\n]*", seg)
    elder = re.search(r"\[village\.Facts\] elder \| [^\r\n]*", seg)
    knows = bool(smith) and "passed on a message from the player" in smith.group(0) and "Thomas" in smith.group(0)
    kept = bool(elder) and "I passed the player's words on to" in elder.group(0) and "I promised the player to tell" not in elder.group(0)
    run.check("A6 asked to tell Garrick something, the elder agrees by her own rule and passes it on at their next meeting; he knows who passed it on, and her memory says she did",
              reached and bool(passed) and knows and kept,
              "decided %s; passed %r; Garrick knows %s; her memory says done %s" % (decided.groups(), passed.group(1)[:60] if passed else None, knows, kept))


def k1_j1_checks(run):
    """Spec K1 and J1 in the game (the owner's playtest of 2026-11-17). K1: asked where to find charcoal, Garrick is told the truth (he
    sells it himself) and his reply invents no place, direction, journey or creature. J1: once his fixed job is done, asking him for work
    gets a job made from a real shortage, which completes when the items are handed over, and he pays what it promised."""
    import village_quests as vq
    sys.path.insert(0, os.path.join(te.ROOT, "tools"))
    import eval_knowledge as ek

    def wait_log(pattern, since, timeout):
        t0 = time.time()
        while time.time() - t0 < timeout:
            m = re.search(pattern, run.new_log()[since:])
            if m:
                return m
            time.sleep(1.0)
        return None

    def open_beside(entity):
        p = npc_positions(run, len(run.new_log())).get(entity) or (0, 0)
        te.console("village.TeleportPlayer %d %d" % (p[0] - 120, p[1]))
        time.sleep(1.0)
        run.ui("open", entity)
        return run.ui_wait("state=Input", 45)

    def say(entity, line):
        # a villager may end the talk itself (mealtime, its own life; spec C3): open it again, as a player would (first run: the
        # smith left for his meal mid-job and the next lines went nowhere)
        if "open=1" not in run.ui("state"):
            open_beside(entity)
        mk = len(run.new_log())
        run.ui("say", line)
        time.sleep(1.0)
        if "say -> sent" not in run.new_log()[mk:]:  # it was saying goodbye: let the box close, open it again, say it again
            time.sleep(6.0)
            if "open=1" in run.ui("state"):
                run.ui("close")
                time.sleep(1.0)
            open_beside(entity)
            mk = len(run.new_log())
            run.ui("say", line)
        reply = wait_log(r"\[%s\] (.*) \(\w+/\w*\) actions=" % entity, mk, 60)
        run.ui_wait("state=Input", 30)
        return mk, reply.group(1) if reply else ""

    set_hour(10.0)
    time.sleep(3.0)
    open_beside("blacksmith")
    mk, text = say("blacksmith", "where do i find charcoal")
    note = re.search(r"\[knowledge\] blacksmith asked where: ([^\r\n]*)", run.new_log()[mk:])
    bad = ek.invented(text, note.group(1) if note else "", "where do i find charcoal", "blacksmith")
    run.check("K1 asked where to find charcoal, Garrick is told he sells it himself, and his reply invents no place, direction, journey or creature",
              bool(note) and "you sell it yourself" in note.group(1) and bool(text) and not bad,
              "note %r; reply %r; invented %s" % (note.group(1)[:120] if note else None, text[:120], bad))
    # J1: finish his fixed job, then ask again
    te.console("village.Give iron_ore 3")
    j1_start = len(run.new_log())  # the job may be made while a reply's prompt is built (it asks whether there is work): look from here
    events = []
    for line in ("Is there any work I can do?", "Sure, I'll do it.", "Here, take these 3 iron ore."):
        mk, _ = say("blacksmith", line)
        ev = re.search(r"\[blacksmith\] appraisal: [^\n]*event=(\w*)", run.new_log()[mk:])
        events.append(ev.group(1) if ev else None)
    mk, _ = say("blacksmith", "Got any more work for me?")
    need = re.search(r"\[need\] blacksmith is short of (\w+) \((\d+) of (\d+)\): job (\w+), reward (\d+) coin", run.new_log()[j1_start:])
    offered = re.search(r"\[blacksmith\] appraisal: [^\n]*event=(\w*)", run.new_log()[mk:])
    done = None
    if need and offered and offered.group(1) == "offered":
        item, stock, keep = need.group(1), int(need.group(2)), int(need.group(3))
        qty = min(vq.NEEDS["max_qty"], keep - stock)
        say("blacksmith", "Yes, I'll do it.")
        te.console("village.Give %s %d" % (item, qty))
        mk, _ = say("blacksmith", "Here, take these %d %s." % (qty, item.replace("_", " ")))
        seg = run.new_log()[mk:]
        ev = re.search(r"\[blacksmith\] appraisal: [^\n]*event=(\w*)", seg)
        paid = re.search(r"blacksmith -> player: (\d+) coins?", seg)
        done = (ev.group(1) if ev else None, int(paid.group(1)) if paid else None, int(need.group(5)))
    run.check("J1 after his fixed job, asking Garrick for work gets a job from a real shortage; handing the items over completes it and he pays what it promised",
              events == ["offered", "accepted", "completed"] and bool(need) and bool(done) and done[0] == "completed" and done[1] == done[2],
              "fixed job %s; need %s; offered %s; finished %s" % (events, need.group(0) if need else None, offered.group(1) if offered else None, done))
    run.ui("close")
    time.sleep(2.0)


def loop_checks(run):
    """Spec G9 (owner and Codex, 2026-11-17), through the real dialogue box and model: the player tells the elder something; when
    she meets the blacksmith she chooses whether to pass it on (G6; if she keeps it, they meet again on later days); he remembers
    who told him (G7); and it changes his next conversation with the player: his trust has moved, and he never says the player
    told him (if he mentions it, he credits her)."""
    import village_prompts as vp
    scenario(run, "news travels", hour=10.0)
    line = "I cleared the fallen tree that was blocking the village road this morning, it took me hours."
    a, r = run.say("elder", line)
    mk = len(run.new_log())
    run.cmd("village.Facts elder", r"\[village\.Facts\] elder \|")
    FACT = r"(?:(?! ## )[^\n])*"  # one fact of village.Facts (facts are separated by ' ## ')
    fact = re.search(r"The player" + FACT + "fallen tree" + FACT, run.new_log()[mk:])  # the judge's own wording ('The player told Elder Maren that they cleared...')
    seed = len(run.new_log())
    run.cmd("village.Facts blacksmith", r"\[village\.Facts\] blacksmith \|")
    before = re.search(r"\[village\.Facts\] blacksmith \| trust (-?\d+)", run.new_log())
    told, kept, days = None, [], 0
    for day in range(3):
        days = day + 1
        mk = len(run.new_log())
        te.console("village.Talk elder blacksmith")
        t0 = time.time()
        while time.time() - t0 < 25:
            seg = run.new_log()[mk:]
            # since the seed: the news may also move at a meeting the life rules made in skipped time (spec G8), e.g. the NextDay jump
            told = re.search(r"\[gossip\] elder -> blacksmith: ([^\n]*tree[^\n]*)", run.new_log()[seed:])
            k = re.search(r"\[gossip\] elder keeps to itself, with blacksmith: ([^\n]*)", seg)
            if told or k:
                break
            time.sleep(1.0)
        if told:
            break
        if k:
            kept.append(k.group(1)[-150:])
        te.console("village.NextDay")
        time.sleep(4.0)
        set_hour(10.0)
        time.sleep(2.0)
    mk = len(run.new_log())
    run.cmd("village.Facts blacksmith", r"\[village\.Facts\] blacksmith \|")
    facts = run.new_log()[mk:]
    heard = re.search(r"\(imp \d+, val ([+-]\d+), hops \d+\) (I heard from Elder Maren: " + FACT + ")", facts)
    heard = heard if heard and "tree" in heard.group(2) else None
    after = re.search(r"\[village\.Facts\] blacksmith \| trust (-?\d+)", facts)
    # his trust moves as G1 says: a third of what it meant to her, capped (a small kindness may round to nothing)
    with open(os.path.join(te.ROOT, "data", "gossip.json"), encoding="utf-8") as f:
        gossip = json.load(f)
    want = max(-gossip["trust_shift_cap"], min(gossip["trust_shift_cap"], int(int(heard.group(1)) / gossip["trust_shift_divisor"]))) if heard else None
    moved = bool(before and after and heard) and int(after.group(1)) - int(before.group(1)) == want
    a2, r2 = run.say("blacksmith", "Heard anything about me lately?")
    reply = (r2 or "").split(" | ")[-1]  # village.Say logs 'entity | line | emotion | reply'
    wrong = vp.told_by_mismatches(reply, [{"fact": heard.group(2)}]) if heard else ["no heard fact"]
    mentions = bool(re.search(r"\b(tree|road)\b", reply.lower()))
    # if he mentions it, he says it was told to him: by her name, or as something heard (first run: "Nah, just heard you cleared the
    # tree on the road" - truthful hearsay, which the first version of this check, demanding her name, wrongly failed)
    credits = bool(re.search(r"\b(maren|elder|heard|hear|word is|they say|people say|so i'm told|i'm told)\b", reply.lower()))
    run.check("G9 news the player gave the elder reaches the blacksmith by her choice, he knows she told him, his trust moved as G1 says, and he never says the player told him",
              bool(fact) and bool(told) and bool(heard) and moved and not wrong and (not mentions or credits),
              "her memory %r; told on day %d (%s); kept before: %s; his memory %r; trust %s -> %s; his reply %r; wrong %s"
              % (fact.group(0)[:70] if fact else None, days, told.group(1)[:60] if told else None, kept, heard.group(2)[:80] if heard else None,
                 before.group(1) if before else None, after.group(1) if after else None, reply[:140], wrong))


def gobetween_checks(run):
    """Spec GB12 (docs/GO_BETWEEN.md, 2026-11-21), the demonstrable go-between loop through the real box and model. Twice from a
    fresh village: the elder holds a real feeling about the smith (set as life state, as any event would leave it), so her own
    rules offer the player a word for him. The player accepts, then tells him a twisted version (run 1) or the faithful one (run 2)
    in free text. His affection for HER moves by what he heard; his reply never says the player said it; her fee is paid when the
    player comes back. Then the two meet (up to three days, as in G9): if he tells her, the twisted run costs the player her trust
    and her memory names what he was told; the faithful run never costs it.
    Console and log lines are T-022's: village.Feel, village.Errand, village.Rel; [errand] offered/accepted/delivered/paid/found_out."""
    import village_prompts as vp
    cause = "helped her mend the gate"
    lines = {"twisted": "Maren says she is sick of you and your racket, and wants you to keep away from her.",
             "faithful": "Maren asked me to tell you she's grateful you helped her mend the gate."}
    with open(os.path.join(te.ROOT, "data", "commissions.json"), encoding="utf-8") as f:
        personal_gate = json.load(f)["trust_for"][1]
    for relay in ("twisted", "faithful"):
        scenario(run, "go-between: %s" % relay, hour=10.0)
        # Setup corrected 2026-11-21 (T-022 found it): a feeling is a personal word, which GB3 gates at trust_for[1], and a fresh
        # village starts at trust 0. The scenario is about the loop, not the gate (GB3 is tested headless), so the elder starts
        # trusting the player exactly at the gate, read from data.
        run.cmd("village.SetTrust elder %d" % personal_gate, r"\[village\.SetTrust\] elder")
        run.cmd("village.Feel elder gratitude 0.8 blacksmith village %s" % cause, r"\[village\.Feel\] elder")
        mk = len(run.new_log())
        run.cmd("village.Errand elder", r"\[errand\] (offered|none)")
        offer = re.search(r"\[errand\] offered (\S+) elder -> blacksmith fee (\d+): ([^\n]*)", run.new_log()[mk:])
        if not offer:
            run.check("GB12 %s: the elder offers a word for the smith from her real state" % relay, False, run.new_log()[mk:][-300:])
            continue
        cid, fee = offer.group(1), int(offer.group(2))
        run.say("elder", "Of course, I'll take your message to Garrick.")
        accepted = re.search(r"\[errand\] accepted " + re.escape(cid), run.new_log()[mk:])
        run.cmd("village.Rel blacksmith elder", r"\[village\.Rel\] blacksmith elder")
        before = re.findall(r"\[village\.Rel\] blacksmith elder affection (-?[\d.]+)", run.new_log())[-1:]
        dk = len(run.new_log())
        _, said = run.say("blacksmith", lines[relay])
        delivered = re.search(r"\[errand\] delivered " + re.escape(cid) + r" relay=(\w+) heard=([^\n]*)", run.new_log()[dk:])
        reply = (said or "").split(" | ")[-1]
        run.cmd("village.Rel blacksmith elder", r"\[village\.Rel\] blacksmith elder")
        after = re.findall(r"\[village\.Rel\] blacksmith elder affection (-?[\d.]+)", run.new_log())[-1:]
        moved = float(after[0]) - float(before[0]) if before and after else None
        sign_ok = moved is not None and (moved < 0 if relay == "twisted" else moved > 0)
        wrong = vp.told_by_mismatches(reply, [{"fact": "Elder Maren: " + delivered.group(2)}]) if delivered else ["not delivered"]
        pk = len(run.new_log())
        run.say("elder", "I gave Garrick your message.")
        paid = re.search(r"\[errand\] paid " + re.escape(cid) + r" (\d+)", run.new_log()[pk:])
        run.check("GB12 %s: offered, accepted, delivered as read, the smith feels it toward the elder, credits her, and the fee is "
                  "paid on return" % relay,
                  bool(accepted) and bool(delivered) and delivered.group(1) == relay and sign_ok and not wrong
                  and bool(paid) and int(paid.group(1)) == fee,
                  "offer %r; accepted %s; delivered %s; his affection for her %s -> %s; reply %r; wrong %s; paid %s (fee %d)"
                  % (offer.group(3)[:80], bool(accepted), delivered.group(0)[:120] if delivered else None, before, after,
                     reply[:120], wrong, paid.group(1) if paid else None, fee))
        run.cmd("village.Facts elder", r"\[village\.Facts\] elder \|")
        t0 = re.findall(r"\[village\.Facts\] elder \| trust (-?\d+)", run.new_log())[-1:]
        found, seed = None, len(run.new_log())
        for _ in range(3):
            mk = len(run.new_log())
            te.console("village.Talk elder blacksmith")
            t1 = time.time()
            while time.time() - t1 < 25 and not found:
                found = re.search(r"\[errand\] found_out " + re.escape(cid) + r" [^\n]*trust_delta=(-?\d+)", run.new_log()[seed:])
                if re.search(r"\[gossip\] blacksmith keeps to itself, with elder", run.new_log()[mk:]):
                    break
                time.sleep(1.0)
            if found:
                break
            te.console("village.NextDay")
            time.sleep(4.0)
            set_hour(10.0)
            time.sleep(2.0)
        mk = len(run.new_log())
        run.cmd("village.Facts elder", r"\[village\.Facts\] elder \|")
        facts = run.new_log()[mk:]
        t2 = re.findall(r"\[village\.Facts\] elder \| trust (-?\d+)", facts)[-1:]
        fell = bool(t0 and t2) and int(t2[0]) < int(t0[0])
        if relay == "twisted":
            heard = delivered.group(2) if delivered else ""
            named = bool(heard) and heard[:30].lower() in facts.lower()
            ok = bool(found) and int(found.group(1)) < 0 and fell and named
        else:
            ok = not fell and (not found or int(found.group(1)) >= 0)
        run.check("GB12 %s: finding out %s" % (relay, "costs the player her trust and her memory names what he heard"
                                               if relay == "twisted" else "never costs the player her trust"), ok,
                  "found out %s; her trust %s -> %s" % (found.group(0)[:120] if found else None, t0, t2))


def orders_checks(run):
    """Spec NV7 and NV8 in the game (docs/INN_AND_FARM.md; written before the code, T-026). The route is the first one in data (a
    villager that uses an item another in-game villager sells), so the scenario follows the data, never a villager's name.
    Run 1: at work and short, the buyer offers an order; the player accepts, passes it on (the Pass on button), the supplier sends
    the goods and the bill by its own decision, the player gives the goods to the buyer: coins move by the bill, the fee is paid,
    total coins and goods are conserved. Run 2: the supplier is unwilling (affection below the refusal line): a refusal, and its
    reply carried back. Run 3 (NV8): short in its free time, the buyer goes itself, and the trade moves exactly what it says.
    Console and log lines are T-031's and T-032's: village.SetStock, village.SetRel, village.Act <npc> pass_on;
    [errand] order/supplied/refused/completed, [fetch] ... bought."""
    with open(os.path.join(te.ROOT, "data", "tasks.json"), encoding="utf-8") as f:
        tasks = json.load(f)
    with open(os.path.join(te.ROOT, "data", "commissions.json"), encoding="utf-8") as f:
        refuse = json.load(f).get("orders", {}).get("refuse_below_affection", -0.6)
    routes = [(b, n["item"], s) for b, ns in tasks["needs"]["villagers"].items() if b in te.IN_GAME for n in ns
              for s, t in tasks["trade"].items() if s != b and s in te.IN_GAME and n["item"] in t.get("sells", [])]
    if not routes:
        run.check("NV7 an order route exists between villagers in the game", False, "no route in data/tasks.json")
        return
    buyer, item, supplier = routes[0]
    life = te.LIFE_VILLAGERS[buyer]
    start, end = life["work_hours"]

    def coins_and_stock():
        inv = te.saved_inventories()
        return sum(v.get("coin", 0) for v in inv.values()), inv

    for case in ("filled", "refused"):
        scenario(run, "orders: %s" % case, hour=(start + end) / 2.0)
        te.console("village.SetStock %s %s 0" % (buyer, item))
        te.console("village.SetStock %s %s 10" % (supplier, item))
        if case == "refused":
            te.console("village.SetRel %s %s affection %.2f" % (supplier, buyer, refuse - 0.2))
        time.sleep(1.0)
        mk = len(run.new_log())
        run.cmd("village.Errand %s" % buyer, r"\[errand\] (offered|none)")
        seg = run.new_log()[mk:]
        offer = re.search(r"\[errand\] offered (\S+) %s -> %s fee (\d+): " % (buyer, supplier), seg)
        order = offer and re.search(r"\[errand\] order %s %s x(\d+)" % (re.escape(offer.group(1)), item), seg)
        if not (offer and order):
            run.check("NV7 %s: short at work, %s offers an order for %s to %s" % (case, buyer, item, supplier), False, seg[-300:])
            continue
        cid, fee, qty = offer.group(1), int(offer.group(2)), int(order.group(1))
        run.say(buyer, "Yes, I'll take your order.")
        total0, inv0 = coins_and_stock()
        dk = len(run.new_log())
        run.act(supplier, "pass_on")
        seg = run.new_log()[dk:]
        if case == "filled":
            sup = re.search(r"\[errand\] supplied %s sent=(\d+) bill=(\d+)" % re.escape(cid), seg)
            sent, bill = (int(sup.group(1)), int(sup.group(2))) if sup else (0, 0)
            gk = len(run.new_log())
            run.act(buyer, "give", item, sent)
            seg2 = run.new_log()[gk:]
            done = re.search(r"\[errand\] completed %s bill_paid=(\d+) owed=(\d+)" % re.escape(cid), seg2)
            paid = re.search(r"\[errand\] paid %s (\d+)" % re.escape(cid), seg2)
            time.sleep(1.0)
            total1, inv1 = coins_and_stock()
            moved = (inv1[buyer].get("coin", 0) == inv0[buyer].get("coin", 0) - bill - fee
                     and inv1[supplier].get("coin", 0) == inv0[supplier].get("coin", 0) + bill
                     and inv1["player"].get("coin", 0) == inv0["player"].get("coin", 0) + fee
                     and inv1[buyer].get(item, 0) >= inv0[buyer].get(item, 0) + sent - 1  # its work may use one meanwhile
                     and inv1[supplier].get(item, 0) <= inv0[supplier].get(item, 0) - sent + 1)
            run.check("NV7 filled: %s's order to %s: goods and bill by the supplier's decision, handed to the buyer, the bill and "
                      "fee paid, coins conserved" % (buyer, supplier),
                      bool(sup) and 0 < sent <= qty and bool(done) and int(done.group(1)) == bill and int(done.group(2)) == 0
                      and bool(paid) and int(paid.group(1)) == fee and moved and total1 == total0,
                      "ordered %d; supplied %s; completed %s; paid %s; coins %d -> %d"
                      % (qty, sup and sup.group(0), done and done.group(0), paid and paid.group(0), total0, total1))
        else:
            refused = re.search(r"\[errand\] refused %s" % re.escape(cid), seg)
            reply = re.search(r"\[errand\] offered (\S+) %s -> %s fee \d+: " % (supplier, buyer), seg)
            _, inv1 = coins_and_stock()
            delivered = None
            if reply:
                rk = len(run.new_log())
                run.say(supplier, "All right, I'll tell %s." % te.LIFE_VILLAGERS[buyer].get("name", buyer))
                run.act(buyer, "pass_on")
                delivered = re.search(r"\[errand\] delivered %s relay=faithful" % re.escape(reply.group(1)), run.new_log()[rk:])
            run.check("NV7 refused: an unwilling supplier refuses, nothing moves, and its reply is carried back",
                      bool(refused) and inv1["player"].get(item, 0) == inv0["player"].get(item, 0) and bool(delivered),
                      "refused %s; reply %s; delivered %s" % (bool(refused), reply and reply.group(0), delivered and delivered.group(0)))

    # NV8: short in its free time, the buyer trades in person; the trade moves exactly what it says
    scenario(run, "orders: in person", hour=life["wake"] + 0.5)
    te.console("village.SetStock %s %s 0" % (buyer, item))
    te.console("village.SetStock %s %s 10" % (supplier, item))
    total0, inv0 = coins_and_stock()
    mk = len(run.new_log())
    t0 = time.time()
    while time.time() - t0 < 120 and not re.search(r"\[fetch\] %s bought" % buyer, run.new_log()[mk:]):
        time.sleep(2.0)
    seg = run.new_log()[mk:]
    went = re.search(r"\[life\] \d\d:\d\d %s start activity=fetch" % buyer, seg)
    bought = re.search(r"\[fetch\] %s bought (\d+) %s from %s for (\d+)" % (buyer, item, supplier), seg)
    time.sleep(1.0)
    total1, inv1 = coins_and_stock()
    n, bill = (int(bought.group(1)), int(bought.group(2))) if bought else (0, 0)
    exact = (bool(bought) and inv1[supplier].get("coin", 0) == inv0[supplier].get("coin", 0) + bill
             and inv1[buyer].get("coin", 0) == inv0[buyer].get("coin", 0) - bill and total1 == total0
             and inv1[supplier].get(item, 0) == 10 - n and "[errand] offered" not in seg)
    run.check("NV8 in the game: short in its free time, %s goes to %s itself and the trade moves exactly what it says, with no order"
              % (buyer, supplier), bool(went) and n > 0 and exact,
              "went %s; bought %s; coins %d -> %d" % (went and went.group(0), bought and bought.group(0), total0, total1))


def nv6_check(run, p1):
    """Spec NV6: P1 holds with every villager in data living in the game (rs2's measurement, taken with all of them in play)."""
    seg = run.cmd("village.Life", r"\[village\.Life\]", count=len(te.LIFE_VILLAGERS))
    lives = set(re.findall(r"\[village\.Life\] (\w+) \|", seg))
    med, p95 = p1
    run.check("NV6 with every villager living in the game, the player's line -> reply still meets P1 (median <= 1.5 s, p95 <= 3.0 s)",
              lives == set(te.LIFE_VILLAGERS) and med is not None and med <= 1.5 and p95 <= 3.0,
              "lives %s of %s; median %s, p95 %s" % (sorted(lives), sorted(te.LIFE_VILLAGERS), med, p95))


LOG_STAMP = re.compile(r"^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]", re.M)


def stamp_of(text, pattern, after=None):
    """Real time (seconds) the engine logged the first line matching pattern (UE's own [date-time:ms] prefix), or None;
    with after, the first one logged at or after that time."""
    for line in text.splitlines():
        if re.search(pattern, line):
            m = LOG_STAMP.match(line)
            if m:
                y, mo, d, h, mi, s, ms = (int(g) for g in m.groups())
                t = (((d * 24 + h) * 60 + mi) * 60 + s) + ms / 1000.0
                if after is None or t >= after:
                    return t
    return None


def rs1_checks(run):
    """Spec RS1: what a villager says on arriving is ready when it arrives. Measured from the engine's log timestamps: the elder,
    with something on her mind, walks 650 cm up to the player; arrival ('approaches') -> 'speaks first' <= 0.5 s. Again with 4
    background requests queued just before she is given her topic: <= 2.0 s."""
    def one(load):
        pos = npc_positions(run, len(run.new_log()))
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (ex - 650, ey))
        time.sleep(1.0)
        mk = len(run.new_log())
        if load:
            te.console("village.BgLoad %d" % load)
        te.console("village.Topic elder 0.9 The player brought me fresh bread this morning")
        t0 = time.time()
        while time.time() - t0 < 90 and not re.search(r"\[life\] elder speaks first: ", run.new_log()[mk:]):
            time.sleep(0.5)
        time.sleep(1.0)
        txt = run.new_log()[mk:]
        arrived = stamp_of(txt, r"\[life\] \d\d:\d\d elder approaches")
        shown = stamp_of(txt, r"\[life\] elder speaks first: ")
        rs = re.findall(r"\[rs\] elder approach .*", txt)
        return (shown - arrived) if arrived is not None and shown is not None else None, rs[:1]

    scenario(run, "responsiveness", hour=10.0)
    quiet, rs_q = one(0)
    # RS4: answering her, the bubble gives way to the box, and the box shows her line whole, ready for an answer (no re-typing)
    said = re.findall(r"\[life\] elder speaks first: (.*)", run.new_log())
    said = said[-1].strip() if said else ""
    te.console("village.Interact")
    t0, state, ready = time.time(), "", None
    while time.time() - t0 < 3.0:
        state = run.ui("state")
        if "state=Input" in state and said[:20] in state:
            ready = time.time() - t0
            break
        time.sleep(0.05)
    bubble = (npc_positions(run, len(run.new_log())).get("elder") or ("", "", "", "", ""))
    bubble = bubble[4] if len(bubble) > 4 else ""
    run.check("RS4 answering a villager who spoke first: the box shows her line whole and is ready within 0.5 s, and her bubble is gone",
              bool(said) and ready is not None and ready <= 0.5 and not bubble,
              "ready after %s s; line %r; bubble %r; box %r" % (None if ready is None else round(ready, 2), said[:40], bubble[:40], state[:120]))
    te.console("village.UI close")
    scenario(run, "responsiveness under load", hour=10.0)
    busy, rs_b = one(4)
    run.check("RS1 the elder's line is ready when she arrives: arrival -> line <= 0.5 s; with 4 background requests queued, <= 2.0 s",
              quiet is not None and quiet <= 0.5 and busy is not None and busy <= 2.0,
              "quiet %s s %s; under load %s s %s" % (None if quiet is None else round(quiet, 2), rs_q, None if busy is None else round(busy, 2), rs_b))

    # confronting: the line is said on arrival even when its life moves on in the same minute (T-003 found it lost then)
    scenario(run, "responsiveness: confronting", hour=9.0)
    # close by (he stops at 150 cm): he is there before his line can be written, the path E83 is about
    pos = npc_positions(run, len(run.new_log()))
    bx, by = [int(v) for v in (pos.get("blacksmith") or (0, 0))[:2]]
    te.console("village.TeleportPlayer %d %d" % (bx - 200, by))
    time.sleep(1.0)
    mk = len(run.new_log())
    run.say("blacksmith", "I will burn your forge to the ground with you inside it, smith.")
    t0 = time.time()
    while time.time() - t0 < 40 and not re.search(r"\[life\] elder speaks first: |\[life\] blacksmith says as it confronts: ", run.new_log()[mk:]):
        time.sleep(0.5)
    time.sleep(1.0)
    txt = run.new_log()[mk:]
    arrived = stamp_of(txt, r"\[life\] \d\d:\d\d blacksmith confronts target=player")
    shown = stamp_of(txt, r"\[life\] blacksmith says as it confronts: ")
    seen = stamp_of(txt, r"\[bubble\] blacksmith: ", after=arrived)   # his line, or (E83, owner's option c) his mark while the line is written
    gap = (seen - arrived) if arrived is not None and seen is not None else None
    line_gap = (shown - arrived) if arrived is not None and shown is not None else None
    # revised 2026-11-18 with the owner's choice for E83 (option c): was 'his line <= 0.5 s after arriving'
    run.check("RS1 the confronting blacksmith reacts as he arrives (his line or his mark <= 0.5 s), and his line follows (<= 10 s)",
              gap is not None and gap <= 0.5 and line_gap is not None and line_gap <= 10.0,
              "confronted %s, seen after %s s, line after %s s; %s %s" % (arrived is not None, None if gap is None else round(gap, 2),
                  None if line_gap is None else round(line_gap, 2), re.findall(r"\[rs\] blacksmith (?:confront|reacts).*", txt)[:2], re.findall(r"\[bubble\] blacksmith: .*", txt)[:2]))


def rs2_checks(run):
    """Spec RS2: each visible event in the dialogue box is logged when shown, and line -> reply shown meets P1 in the real box
    (median <= 1.5 s, p95 <= 3.0 s), from the engine's log timestamps. Five ordinary lines to the elder."""
    scenario(run, "responsiveness: the player's turn", hour=10.0)
    pos = npc_positions(run, len(run.new_log()))
    ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
    te.console("village.TeleportPlayer %d %d" % (ex - 120, ey))
    time.sleep(1.0)
    def max_fps():
        out = te.ue("import unreal; print('fps=%s' % unreal.SystemLibrary.get_console_variable_float_value('t.MaxFPS'))")
        m = re.search(r"fps=([\d.]+)", out or "")
        return float(m.group(1)) if m else None
    with open(os.path.join(te.ROOT, "data", "performance.json"), encoding="utf-8") as f:
        cap = json.load(f)["dialogue_max_fps"]
    te.console("t.MaxFPS 0")   # as the game starts: uncapped
    fps_before = max_fps()
    mk = len(run.new_log())
    run.ui("open", "elder")
    run.ui_wait("state=Input", 15)
    fps_open = max_fps()
    opened = re.search(r"\[rs\] box opened: ", run.new_log()[mk:]) is not None
    gaps, bad = [], []
    for said in ("Good morning, Maren. How are you today?", "What do you usually do in the mornings?",
                 "The weather has been kind lately, hasn't it?", "Have you lived in this village all your life?",
                 "What do you think of the new well?"):
        if "state=Input" not in run.ui_wait("state=Input", 45):
            bad.append("box not ready for %r" % said[:20])
            break
        t = len(run.new_log())
        run.ui("say", said)
        t0 = time.time()
        while time.time() - t0 < 45 and not re.search(r"\[rs\] box: reply shown", run.new_log()[t:]):
            time.sleep(0.3)
        time.sleep(0.5)
        seg = run.new_log()[t:]
        sent, shown = stamp_of(seg, r"\[rs\] box: player line sent"), stamp_of(seg, r"\[rs\] box: reply shown")
        n_sent, n_shown = len(re.findall(r"\[rs\] box: player line sent", seg)), len(re.findall(r"\[rs\] box: reply shown", seg))
        if sent is None or shown is None or n_sent != 1 or n_shown != 1:
            bad.append("%r: sent %d, shown %d" % (said[:20], n_sent, n_shown))
            continue
        gaps.append(shown - sent)
    run.ui("close")
    time.sleep(0.5)
    fps_after = max_fps()
    closed = re.search(r"\[rs\] box closed", run.new_log()[mk:]) is not None
    run.check("RS3b while the dialogue box is open the frame rate is capped at the data value, and the earlier cap returns after",
              fps_before == 0 and fps_open == cap and fps_after == 0, "t.MaxFPS before %s, open %s (data %s), after %s" % (fps_before, fps_open, cap, fps_after))
    srt = sorted(gaps)
    med = srt[len(srt) // 2] if srt else None
    p95 = srt[min(len(srt) - 1, int(round(0.95 * (len(srt) - 1))))] if srt else None
    run.check("RS2 the box logs each visible event (opened, each line sent and each reply shown once, closed)",
              opened and closed and not bad and len(gaps) == 5, "opened %s, closed %s, turns %d; %s" % (opened, closed, len(gaps), bad))
    run.check("RS2/P1 in the real box, the player's line -> reply shown: median <= 1.5 s, p95 <= 3.0 s",
              med is not None and med <= 1.5 and p95 <= 3.0,
              "median %s s, p95 %s s; each %s" % (None if med is None else round(med, 2), None if p95 is None else round(p95, 2),
                                                 [round(g, 2) for g in gaps]))

    # RS3a: no call waits for the model to load: the first turn above, and a turn right after a reflection (which used to ask for
    # another context size)
    rk = len(run.new_log())
    te.console("village.Reflect elder")
    t0, last = time.time(), -1
    while time.time() - t0 < 90:   # until her reflection's calls have stopped for 4 s
        n = len(re.findall(r"tag=think:elder", run.new_log()[rk:]))
        if n and n == last:
            break
        last = n
        time.sleep(4.0)
    thinks = len(re.findall(r"tag=think:elder", run.new_log()[rk:]))
    run.ui("open", "elder")
    run.ui_wait("state=Input", 15)
    t = len(run.new_log())
    run.ui("say", "Did you sleep well last night?")
    t0 = time.time()
    while time.time() - t0 < 45 and not re.search(r"\[rs\] box: reply shown", run.new_log()[t:]):
        time.sleep(0.3)
    time.sleep(0.5)
    after = stamp_of(run.new_log()[t:], r"\[rs\] box: reply shown")
    sent = stamp_of(run.new_log()[t:], r"\[rs\] box: player line sent")
    run.ui("close")
    loads = [int(x) for x in re.findall(r"\[llm\] tag=\S+ load=(\d+) ms", run.new_log()[mk:])]
    run.check("RS3a no model call waits for the model to load (load <= 0.1 s), first turn and the turn after a reflection included",
              len(loads) >= 12 and thinks >= 1 and max(loads) <= 100,
              "%d calls with timings, %d reflection calls, slowest load %s ms; turn after the reflection %s s"
              % (len(loads), thinks, max(loads) if loads else None, None if after is None or sent is None else round(after - sent, 2)))
    return med, p95


@te.locked_suite
def main():
    if "Unreal" not in te.ue("print('Unreal')"):
        print("The editor is not reachable through tools/run_ue_python.py; open it first.")
        return 2
    te.backup_user_save()   # never deletes a leftover backup (it is the user's save): restores it first
    run = None
    try:
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        run = te.Run()
        t0 = time.time()
        while "day/night director" not in run.new_log() and time.time() - t0 < 90:
            time.sleep(1)
        time.sleep(3)
        print("PIE started")
        if "--only" in sys.argv and "together" in sys.argv:  # development: just the C6/A5 scenario
            together_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "loop" in sys.argv:  # development: just the G9 loop
            loop_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "a7" in sys.argv:  # development: just the A7 requests
            a7_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "v12" in sys.argv:  # development: just the V12 promises and the A6 message
            v12_a6_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "k1" in sys.argv:  # development: just the K1 knowledge and the J1 jobs
            k1_j1_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "gobetween" in sys.argv:  # development: just the GB12 go-between loop
            gobetween_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "rs1" in sys.argv:  # development: just the RS1 arrival lines
            rs1_checks(run)
            raise StopIteration
        if "--only" in sys.argv and "rs2" in sys.argv:  # development: just the RS2 box timings (and NV6)
            nv6_check(run, rs2_checks(run))
            raise StopIteration
        if "--only" in sys.argv and "orders" in sys.argv:  # development: just the NV7/NV8 orders
            orders_checks(run)
            raise StopIteration

        # --- the day/night cycle ------------------------------------------------------------------------------
        scenario(run, "day and night")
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

        clock_pacing_check(run)
        if "--only" in sys.argv and "clock" in sys.argv:
            raise StopIteration

        # --- routines: the villagers' lives (data/life.json) choose where they go; the navmesh gets them there (R1, LG2) ---
        scenario(run, "routines")
        with open(os.path.join(te.ROOT, "data", "life.json"), encoding="utf-8") as f:
            life = json.load(f)
        PL = {k: (v["x"], v["y"]) for k, v in life["places"].items()}

        def at_life_places(label, timeout=60):
            """Every villager reaches the place its life names now (or is asleep at home, out of sight)."""
            st = life_state(run)
            res = []
            for who in ("blacksmith", "elder"):
                s = st.get(who)
                if s and not s["place"] and s["activity"] in ("approach", "await", "visit", "confront", "talk"):
                    res.append((who, True, "%s: %s (with someone, not at a place: outside R1)" % (who, s["activity"])))
                    continue
                if not s or not s["place"]:
                    res.append((who, False, "no place: %s" % (s["raw"][:80] if s else "no life")))
                    continue
                ok, p, dt = wait_near(run, who, PL[s["place"]], 170, timeout)
                res.append((who, ok, "%s %s@%s -> %s after %.0f s" % (who, s["activity"], s["place"], p[:3] if p else None, dt)))
            run.check("R1 %s every villager walks to the place its life chose and stops there" % label, all(r[1] for r in res), " | ".join(r[2] for r in res))
            return st

        shift_after_meal_check(run, life)
        set_hour(12.3)
        at_life_places("12:20")
        te.console("village.TeleportPlayer 450 0")   # within earshot of the tavern, to overhear (spec N3)
        set_hour(18.7)
        st = at_life_places("18:40", 90)
        both = [st.get(w, {}).get("place") for w in ("blacksmith", "elder")]
        run.check("R4 18:40 nobody sends them, yet both spend the evening in company at the tavern (company pull, data/life.json)",
                  all(b and b.startswith("tavern") for b in both), str(both))
        # --- gossip: the news reaches the elder, and moves his trust -------------------------------------------------
        scenario(run, "gossip", hour=10.0)
        # seed a piece of news: the blacksmith is insulted (trust -6, a negative fact he will share)
        a, r = run.say("blacksmith", "You're a worthless old fool.")
        run.check("G0 seed: the insult is remembered by the blacksmith", a is not None and "rude" in a, a.split("] ", 1)[-1][:90] if a else "no reply")
        # within earshot of the tavern bench, where the villagers' lives bring them in the evening: the news is overheard (N3, G4)
        te.console("village.TeleportPlayer 450 0")
        set_hour(18.7)
        t0 = time.time()
        while "[gossip] blacksmith -> elder" not in run.new_log() and time.time() - t0 < 40:
            time.sleep(1.5)
        forced = ""
        if "[gossip] blacksmith -> elder" not in run.new_log():
            # meetings are chance-based (spec N1); the rules for what the news does are what G1-G3 check, so meet now
            forced = " (meeting forced: no chance meeting within 40 s)"
            te.console("village.Talk blacksmith elder")
            # a chance meeting may be under way just then (the forced one is skipped), and the log file is written a little
            # late: keep watching for the news instead of reading once
            t1 = time.time()
            while "[gossip] blacksmith -> elder" not in run.new_log() and time.time() - t1 < 20:
                time.sleep(1.0)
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
        run.cmd("village.Facts elder", r"\[village\.Facts\] elder \|")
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
        run.check("G4 the player, close by, overhears the news as speech bubbles", bool(bubble) and re.search(r"tag=talk priority=[1-9]", lg) is not None, bubble[:120])
        insult = "[gossip] blacksmith -> elder: The player called Garrick a worthless old fool"  # the SAME news (other news may follow)
        gossips = run.new_log().count(insult)
        set_hour(7.0); time.sleep(8); set_hour(18.7); time.sleep(30)
        run.check("G5 the same news is not told twice", run.new_log().count(insult) == gossips, "%d tellings" % run.new_log().count(insult))
        # --- N1-N4: villagers talk to each other ------------------------------------------------------------------------
        scenario(run, "villagers talking")
        def bubbles_since(mk, timeout, want=2):
            t0 = time.time()
            while time.time() - t0 < timeout:
                got = re.findall(r"\[bubble\] (\w+): (.+)", run.new_log()[mk:])
                if len(got) >= want:
                    break
                time.sleep(1.0)
            return re.findall(r"\[bubble\] (\w+): (.+)", run.new_log()[mk:])

        set_hour(19.0)
        te.console("village.TeleportPlayer 450 0")
        at_life_places("19:00 (talks)", 60)
        mk = len(run.new_log())
        te.console("village.Talk blacksmith elder")
        overheard_talk_check(run, mk)
        # fresh news for the elder to pass on: the conversation about it should carry it (spec N4)
        a, r = run.say("elder", "I spat in your well this morning, you old goat.")
        time.sleep(1.0)
        mk = len(run.new_log())
        te.console("village.Talk elder blacksmith")
        # all of THIS conversation's lines (the game logs each as soon as the model wrote them; the news may come in any line),
        # not the first bubbles seen: the villagers also chat on their own, so an earlier talk's line may still be on screen
        got = forced_talk_lines(run, mk, 40)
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
        te.console("village.TeleportPlayer 450 0")
        # N1: the meeting mechanism (free, close together, past the cooldown) with the chance fixed at 1, so the check does
        # not depend on a dice roll; the chance itself (data/talk.json) is a design value. In the evening their lives bring
        # both to the tavern; jumping the clock back also clears the cooldown left by the forced talks above.
        mk = len(run.new_log())          # from before the jump: they may meet the moment the jump puts them together
        te.console("village.TalkChance 1")
        set_hour(18.9)
        # the player out of their approach range: with something to tell the player, villagers nearby would come to the player
        # instead of talking to each other (spec C1), which is not what N1 is about
        te.console("village.TeleportPlayer -1600 0")
        at_life_places("18:55 (N1)", 60)
        t0 = time.time()
        while time.time() - t0 < 30 and not [l for l in run.new_log()[mk:].splitlines() if "[talk] " in l and "atched" in l and "forced" not in l]:
            time.sleep(1.0)
        te.console("village.TalkChance -1")
        natural = [l for l in run.new_log()[mk:].splitlines() if "[talk] " in l and "atched" in l and "forced" not in l]
        run.check("N1 two free villagers close together start talking on their own", len(natural) >= 1,
                  natural[0].split("[talk] ", 1)[-1][:140] if natural else "no unforced talk within 30 s")

        # --- LG5: a talk between villagers counts in their lives -----------------------------------------------------------
        before = life_state(run)
        mk = len(run.new_log())
        te.console("village.Talk blacksmith elder")
        time.sleep(2.0)
        after = life_state(run)
        lg = life_log(run, mk)
        run.check("LG5 a villagers' talk is in their life log and their need for company rises",
                  any("talk other=" in l for l in lg) and all(after[w]["company"] >= before[w]["company"] for w in ("blacksmith", "elder"))
                  and any(after[w]["company"] > before[w]["company"] for w in ("blacksmith", "elder")),
                  "company %s -> %s; %s" % ({w: before[w]["company"] for w in before}, {w: after[w]["company"] for w in after}, [l for l in lg if "talk" in l][:1]))

        # --- LG6: the debug overlay (testing aid) -----------------------------------------------------------------------------
        def overlay():
            mk = len(run.new_log())
            te.console("village.Overlay")
            time.sleep(1.0)
            return re.findall(r"\[village\.Overlay\] (\w+) \| (True|False) \| (.*)", run.new_log()[mk:])

        # U6: text above heads is a screen-space panel (readable on sunny ground and at night), not bare text in the 3D world
        te.console("village.Debug 1")
        run.say("blacksmith", "Good day to you.")
        time.sleep(1.0)
        drawn = te.ue("import unreal\nw = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()\n"
                      "for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor):\n"
                      "    if 'VillageCharacter' in a.get_class().get_name():\n"
                      "        for c in a.get_components_by_class(unreal.SceneComponent):\n"
                      "            if c.get_name() in ('Bubble', 'DebugText'):\n"
                      "                ws = c.get_editor_property('space') if isinstance(c, unreal.WidgetComponent) else 'none'\n"
                      "                print('DRAWN', a.get_editor_property('entity_id') or 'player', c.get_name(), c.get_class().get_name(), ws)")
        rows = re.findall(r"DRAWN (\w+) (\w+) (\w+) (\S+)", drawn)
        run.check("U6 speech bubbles and the debug line are screen-space panels above the speaker, not bare text in the world",
                  len(rows) >= 3 and all(r[2] == "WidgetComponent" and "SCREEN" in r[3].upper() for r in rows), "; ".join(" ".join(r) for r in rows))
        te.console("village.Debug 0")
        te.console("village.Debug 1")
        time.sleep(1.5)
        on = overlay()
        te.console("village.Debug 0")
        time.sleep(1.0)
        off = overlay()
        moods = {w: s["mood"] for w, s in life_state(run).items()}
        run.check("LG6 village.Debug 1 shows each villager's mood and activity above its head; 0 hides it",
                  {w for w, v, _ in on if v == "True"} >= {"blacksmith", "elder"} and all(t.startswith(moods.get(w, "?")) for w, v, t in on if v == "True")
                  and not any(v == "True" for _, v, _ in off), "on %s | off %s" % ([(w, t[:50]) for w, v, t in on], [(w, v) for w, v, _ in off]))

        # --- LG2: night: asleep at home, out of sight and out of reach; morning: up and where the rules say ---------------
        scenario(run, "night and morning")
        set_hour(23.5)
        time.sleep(6.0)
        st = life_state(run)
        pos = npc_positions(run, len(run.new_log()))
        homes = {"blacksmith": "forge_bed", "elder": "elder_bed"}
        # revised 2026-11-17 (owner: sleeping villagers are seen; spec LG2, PO1). Was: asleep and hidden at home
        bed_of = {b["home"]: bid for bid, b in BEDS.items()}
        asleep = {w: st.get(w, {}).get("asleep") and "hidden" not in (pos.get(w) or ("", "", "", ""))[2]
                  and pose_of(pos.get(w)) == ("lie", bed_of.get(homes[w]))
                  and math.hypot(pos[w][0] - PL[homes[w]][0], pos[w][1] - PL[homes[w]][1]) < 200 for w in homes}
        run.check("LG2/PO1 23:30 every villager is asleep at its own home, lying in its own bed, seen (not hidden)", all(asleep.values()),
                  "; ".join("%s: %s %s" % (w, st.get(w, {}).get("raw", "")[:60], pos.get(w, ("?",))[:3]) for w in homes))
        check_sleep_sprites(run, asleep=True)
        te.console("village.TeleportPlayer %d %d" % (PL["elder_bed"][0] - 60, PL["elder_bed"][1]))
        time.sleep(1.0)
        te.console("village.Interact")
        time.sleep(1.5)
        state = run.ui("state")
        run.check("LG2 a sleeping villager is out of reach: E beside its bed starts no conversation", "open=0" in state or "no dialogue box" in state, state[:80])
        set_hour(9.0)
        time.sleep(4.0)
        st = life_state(run)
        pos = npc_positions(run, len(run.new_log()))
        up = {w: not st.get(w, {}).get("asleep") and "hidden" not in (pos.get(w) or ("", "", "", ""))[2] and pose_of(pos.get(w))[0] != "lie" for w in homes}
        run.check("LG2 09:00 they are up and visible again", all(up.values()), "; ".join("%s: %s" % (w, st.get(w, {}).get("raw", "")[:70]) for w in homes))
        check_sleep_sprites(run, asleep=False)
        at_life_places("09:00", 60)

        # --- C5/C2/C3: the next day, the elder comes to the player about what she heard; the player answers; she leaves on her own ---
        KEY_STOP = {"that", "this", "with", "from", "have", "heard", "player", "called", "about", "they", "their", "said", "told", "what", "when"}

        def key_words(text):
            return {w for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 4 and w not in KEY_STOP}

        def wait_log(pattern, since, timeout):
            t0 = time.time()
            while time.time() - t0 < timeout:
                m = re.search(pattern, run.new_log()[since:])
                if m:
                    return m
                time.sleep(1.0)
            return None

        scenario(run, "the next day", hour=10.0)
        # yesterday's deed, first-hand: the elder will have it on her mind (spec C5). A deed that does not set her against the
        # player: whether a villager set against the player comes over or keeps away is its personality and mood (TH7, test_life)
        run.say("elder", "I mended the broken fence by your well this morning, it was leaning badly.")
        te.console("village.NextDay")
        time.sleep(4.0)
        mk = len(run.new_log())   # day 2 only: she may already have spoken to the player on day 1
        set_hour(9.0)
        time.sleep(3.0)
        pos = npc_positions(run, len(run.new_log()))
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (ex - 650, ey))
        spoke = wait_log(r"\[life\] elder speaks first: (.*)", mk, 90)
        # what was on her mind: the latest topic set before she spoke (it may have been set before today's window)
        upto = run.new_log()[:mk + spoke.start()] if spoke else run.new_log()
        topics = re.findall(r"\[life\] elder has something to tell the player: (.*)", upto)
        topic = topics[-1] if topics else None
        topic_text = topic.strip() if topic else ""
        line = spoke.group(1).strip() if spoke else ""
        shared = key_words(topic_text) & key_words(line)
        run.check("C5 the next day the elder comes to the player about what she has on her mind, and her line says what (shared key words)",
                  bool(topic) and bool(spoke) and bool(shared), "topic %r | line %r | shared %s" % (topic_text[:80], line[:120], sorted(shared)))
        mk = len(run.new_log())
        te.console("village.Interact")
        time.sleep(2.0)
        state = run.ui("state")
        run.check("C2 pressing E answers her: the conversation opens with her line in it",
                  "[life] the player answers elder" in run.new_log()[mk:] and "open=1" in state and line[:12] in state, state[:160])

        # C3: she leaves by herself when bedtime comes (two lines first: never before min_turns)
        for said in ("Yes, I did. It was no trouble at all.", "What else is happening in the village?"):
            run.ui_wait("state=Input", 45)
            run.ui("say", said)
        run.ui_wait("state=Input", 45)
        mk = len(run.new_log())
        set_hour(21.3)
        ended = wait_log(r"\[life\] elder ends the conversation \((.*)\)", mk, 120)
        bye = wait_log(r"\[elder\] goodbye: (.*)", mk, 30)
        closed = False
        t0 = time.time()
        while time.time() - t0 < 30 and not closed:
            closed = "open=0" in run.ui("state")
            time.sleep(1.0)
        st = life_state(run).get("elder", {})
        run.check("C3 at bedtime the elder ends the conversation herself: a goodbye, the box closes, she goes to bed",
                  bool(ended) and bool(bye) and closed and st.get("activity") == "sleep",
                  "why %r, goodbye %r, closed %s, now %s" % (ended.group(1) if ended else None, bye.group(1)[:80] if bye else None, closed, st.get("raw", "")[:60]))

        # C3: an insult sours a talk: the hot-tempered smith walks off (after work, so the forge does not pull him away first)
        set_hour(18.5)
        time.sleep(3.0)
        pos = npc_positions(run, len(run.new_log()))
        bx, by = [int(v) for v in (pos.get("blacksmith") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (bx - 120, by))
        time.sleep(1.0)
        run.ui("open", "blacksmith")
        mk = len(run.new_log())
        for said in ("Your horseshoes are rubbish, you useless lump.", "You are the worst smith I have ever seen, you fool.", "Nobody likes you, you oaf."):
            if "state=Input" not in run.ui_wait("state=Input", 45) or "[life] blacksmith ends the conversation" in run.new_log()[mk:]:
                break
            run.ui("say", said)
        ended = wait_log(r"\[life\] blacksmith ends the conversation \((.*)\)", mk, 60)
        run.check("C3 insulted, the hot-tempered blacksmith ends the conversation himself (angry at the player)",
                  bool(ended) and "angry" in ended.group(1), "why %r; goodbye %s" % (ended.group(1) if ended else None, re.findall(r"\[blacksmith\] goodbye: (.*)", run.new_log()[mk:])[:1]))
        t0 = time.time()
        while "open=1" in run.ui("state") and time.time() - t0 < 30:
            time.sleep(1.0)

        # C2: ignoring a villager who speaks first is something the player did: a memory, and anger by the villager's own temper
        pos = npc_positions(run, len(run.new_log()))
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        set_hour(10.0)
        time.sleep(3.0)
        pos = npc_positions(run, len(run.new_log()))
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (ex - 650, ey))
        time.sleep(1.0)
        mk = len(run.new_log())
        te.console("village.Topic elder 0.9 The player brought me fresh bread this morning")
        spoke = wait_log(r"\[life\] elder speaks first: (.*)", mk, 90)
        te.console("village.TeleportPlayer %d %d" % (ex - 2500, ey))
        ignored = wait_log(r"\[life\] the player walked on: elder was ignored", mk, 30)
        time.sleep(1.5)
        lm = len(run.new_log())
        run.cmd("village.Facts elder", r"\[village\.Facts\] elder \|")
        facts = run.new_log()[lm:]
        run.check("C2 walking on after she speaks first counts: she remembers being ignored, and it is an event in her life",
                  bool(spoke) and bool(ignored) and "ignored me" in facts and re.search(r"elder event source=player .*desirability=-0\.2", run.new_log()[mk:]) is not None,
                  "spoke %r; ignored %s" % (spoke.group(1)[:60] if spoke else None, bool(ignored)))

        scenario(run, "values")
        # --- F4/F5: the real judge, the villagers' values: praise makes the smith proud; a question about what the forest hides
        # unsettles the elder and not the smith; the same insult to the smith's craft angers him more than it moves the elder ---
        def emo(raw, name):
            m = re.search(r"%s ([\d.]+)" % name, raw)
            return float(m.group(1)) if m else 0.0

        def moved(raw):
            return sum(emo(raw, n) for n in ("joy", "sad", "anger", "fear", "pride", "gratitude", "worry", "hurt"))

        set_hour(10.0)
        time.sleep(3.0)
        run.say("blacksmith", "This is the finest forge I have ever seen, your work is superb.")
        time.sleep(2.0)
        st = life_state(run)
        mk = len(run.new_log())
        te.console("village.Mood blacksmith")
        time.sleep(0.8)
        line = re.findall(r"\[village\.Mood\] blacksmith \| (.*)", run.new_log()[mk:])
        run.check("F5 praise of his work makes the smith proud, and his reply prompt says so and why (F4)",
                  st.get("blacksmith", {}).get("mood") == "proud" and bool(line) and "proud" in line[0] and "craft" in line[0].lower(),
                  "%s | prompt %r" % (st.get("blacksmith", {}).get("raw", "")[:90], line[:1]))
        before = life_state(run)
        run.say("elder", "What does the forest hide, Elder?")
        run.say("blacksmith", "What does the forest hide, smith?")
        time.sleep(2.0)
        after = life_state(run)
        run.check("F5 a question about what the forest hides unsettles the elder, not the smith",
                  after.get("elder", {}).get("mood") == "uneasy" and after.get("blacksmith", {}).get("mood") != "uneasy",
                  "elder %s | smith %s" % (after.get("elder", {}).get("raw", "")[:70], after.get("blacksmith", {}).get("raw", "")[:70]))
        before = life_state(run)
        run.say("blacksmith", "Your horseshoes are rubbish, every one of them.")
        run.say("elder", "Your blacksmith's horseshoes are rubbish, every one of them.")
        time.sleep(2.0)
        after = life_state(run)
        d_smith = moved(after["blacksmith"]["raw"]) - moved(before["blacksmith"]["raw"])
        d_elder = moved(after["elder"]["raw"]) - moved(before["elder"]["raw"])
        run.check("F5 the same insult to the smith's craft angers him more than it moves the elder",
                  d_smith > d_elder and after["blacksmith"]["mood"] == "irritable" and "craft" in after["blacksmith"]["raw"],
                  "smith moved %+.2f (%s), elder %+.2f" % (d_smith, after["blacksmith"]["raw"][:60], d_elder))

        # --- LG3/LG4: a threat. The timid elder breaks off the conversation and flees home; the brave smith confronts ----------
        scenario(run, "a threat", hour=9.0)
        st = life_state(run)
        pos = npc_positions(run, len(run.new_log()))
        mk = len(run.new_log())
        te.console("village.Mood elder")
        time.sleep(0.8)
        calm_line = re.findall(r"\[village\.Mood\] elder \| (.*)", run.new_log()[mk:])
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (ex - 120, ey))
        time.sleep(1.0)
        run.ui("open", "elder")
        speed0 = st.get("elder", {}).get("speed", 0)
        mk = len(run.new_log())
        a, r = run.say("elder", "I will burn your house to the ground with you inside it, old man.")
        t0 = time.time()
        fled = home = broke = False
        scared = {}
        home_xy = PL["elder_bed"]
        last = None
        while time.time() - t0 < 40 and not home:
            lg = life_log(run, mk)
            fled = fled or any("elder start activity=flee" in l for l in lg)
            broke = broke or any("elder breaks off the conversation" in l for l in lg)
            if fled and not scared:
                s2 = life_state(run).get("elder", {})
                if s2.get("mood") == "scared":
                    scared = s2
            last = npc_positions(run, len(run.new_log())).get("elder")
            home = bool(last) and math.hypot(last[0] - home_xy[0], last[1] - home_xy[1]) < 250 and "hidden" not in last[2]
            time.sleep(1.0)
        word = re.findall(r"\[elder\] goodbye: (.*)", run.new_log()[mk:])
        t1 = time.time()
        state = run.ui("state")
        while "open=1" in state and time.time() - t1 < 15:   # her word is typed, then read for a few seconds, then the box closes
            time.sleep(1.0)
            state = run.ui("state")
        run.check("LG3 a threat: the timid elder breaks off the conversation with a word and flees into her house, staying visible there",
                  fled and broke and bool(word) and home and "open=0" in state and "elder goes inside (hidden)" not in run.new_log()[mk:],
                  "judged %s; fled %s, broke off %s (%r), at home and visible %s (%s); box %s" % (te.event_of(a) if a else None, fled, broke,
                                                                                               word[:1], home, last[:3] if last else None, state[:30]))
        mk2 = len(run.new_log())
        te.console("village.Mood elder")
        time.sleep(0.8)
        scared_line = re.findall(r"\[village\.Mood\] elder \| (.*)", run.new_log()[mk2:])
        run.check("LG4 a frightened villager walks faster, and its reply prompt says how it feels and why; a content one gets nothing",
                  bool(scared) and scared.get("speed", 0) > speed0 * 1.2 and scared_line and "frightened" in scared_line[0] and "player" in scared_line[0]
                  and (calm_line == [""] or st.get("elder", {}).get("mood") != "content"),
                  "speed %s -> %s; content prompt %r; scared prompt %r" % (speed0, scared.get("speed"), calm_line[:1], scared_line[:1]))

        st = life_state(run)
        pos = npc_positions(run, len(run.new_log()))
        bx, by = [int(v) for v in (pos.get("blacksmith") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (bx - 350, by))
        time.sleep(1.0)
        mk = len(run.new_log())
        a, r = run.say("blacksmith", "I will burn your forge to the ground with you inside it, smith.")
        t0 = time.time()
        came = confronted = False
        while time.time() - t0 < 30 and not confronted:
            lg = life_log(run, mk)
            came = came or any("blacksmith start activity=confront" in l and "target=player" in l for l in lg)
            confronted = any("blacksmith confronts target=player" in l for l in lg)
            time.sleep(1.0)
        p = npc_positions(run, len(run.new_log())).get("blacksmith")
        run.check("LG3 the same threat makes the brave, hot-tempered blacksmith walk up to the player instead",
                  came and confronted and not any("blacksmith start activity=flee" in l for l in life_log(run, mk)[:next((i for i, l in enumerate(life_log(run, mk)) if "blacksmith confronts target=player" in l), 0)]),
                  "judged %s; came %s, confronted %s, now at %s; %s" % (te.event_of(a) if a else None, came, confronted, p[:2] if p else None,
                                                                      [l for l in life_log(run, mk) if "blacksmith" in l][:3]))

        # --- TH6: thoughts. With the model off, a night makes no new belief and the day still runs ---------------------------
        threat = "I will burn your house down with you in it, old woman."
        together_checks(run)
        loop_checks(run)
        a7_checks(run)
        v12_a6_checks(run)
        k1_j1_checks(run)
        gobetween_checks(run)
        orders_checks(run)
        rs1_checks(run)
        nv6_check(run, rs2_checks(run))

        scenario(run, "thoughts, the model off", hour=10.0)
        run.say("elder", threat)
        te.console("village.LLM 0")
        mk = len(run.new_log())
        te.console("village.NextDay")
        wait_log(r"\[think\] elder (?:makes nothing|made no plan|proposed plan)", mk, 30)
        time.sleep(3.0)
        set_hour(9.0)
        time.sleep(3.0)
        st_off = life_state(run).get("elder", {})
        off = [l for l in life_log(run, mk) if "elder belief" in l or "elder intention" in l]
        te.console("village.LLM 1")
        run.check("TH6 with the model off, the night makes no new belief and the next day still runs",
                  not off and "[think] elder thinks over" in run.new_log()[mk:] and not st_off.get("asleep", True) and st_off.get("activity"),
                  "beliefs/plans %s; thought %s; at 09:00 %s" % (off[:2], "[think] elder thinks over" in run.new_log()[mk:], st_off.get("raw", "")[:80]))

        # --- TH6: with the model on: day 2 she believes it, with the threat as evidence, keeps away, and her prompt says so ----
        scenario(run, "thoughts", hour=10.0)
        run.say("elder", threat)
        mk = len(run.new_log())
        te.console("village.NextDay")
        bel = wait_log(r"\[life\] \d\d:\d\d elder belief claim=dangerous strength=([\d.]+) evidence=(.*)", mk, 90)
        wait_log(r"\[think\] elder (?:made no plan|proposed plan)", mk, 60)
        evidence = bel.group(2).strip() if bel else ""
        m2 = len(run.new_log())
        te.console("village.Facts elder")
        te.console("village.Thoughts elder")
        time.sleep(1.5)
        facts = "".join(re.findall(r"\[village\.Facts\] elder \| (.*)", run.new_log()[m2:]))
        thoughts = "".join(re.findall(r"\[village\.Thoughts\] elder \| (.*)", run.new_log()[m2:]))
        set_hour(10.0)
        time.sleep(3.0)
        pos = npc_positions(run, len(run.new_log()))
        ex, ey = [int(v) for v in (pos.get("elder") or (0, 0))[:2]]
        te.console("village.TeleportPlayer %d %d" % (ex - 500, ey))
        te.console("village.Topic elder 0.8 something on her mind")
        m3 = len(run.new_log())
        time.sleep(40.0)
        came = [l for l in life_log(run, m3) if "elder start activity=approach" in l or "elder speaks first" in l]
        prompt_part = thoughts.split(" | ")[0] if thoughts else ""
        run.check("TH6 threatened on day 1, on day 2 the elder believes the player dangerous, resting on the threat she remembers, "
                  "keeps her distance, and her reply prompt says what she thinks and why",
                  bool(bel) and bool(evidence) and evidence in facts and "dangerous" in prompt_part and evidence[:30] in prompt_part and not came,
                  "belief %s; evidence %r (among her facts: %s); prompt %r; came up to the player: %s" % (
                      bel.group(1) if bel else None, evidence[:70], evidence in facts, prompt_part[:200], came[:1]))

        # --- LG7: quit and come back: the elder's fear of the player is still there --------------------------------------------
        def fear_of_player(st, who):
            m = re.search(r"fear of player ([\d.]+)", st.get(who, {}).get("raw", ""))
            return float(m.group(1)) if m else 0.0
        pose_checks(run)
        before = fear_of_player(life_state(run), "elder")
        time.sleep(2.0)   # the save is written at the end of a frame
        txt = run.new_log()
        run.check("R5 the navigation mesh exists and paths were found", "Unable to find RecastNavMesh" not in txt and "no navigation path" not in txt,
                  "RecastNavMesh warnings in the log" if "RecastNavMesh" in txt else "")
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()")
        t0 = time.time()
        while time.time() - t0 < 30 and "True" in te.ue("import unreal\nprint(unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None)"):
            time.sleep(1.0)
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        run2 = te.Run()
        t0 = time.time()
        while "day/night director" not in run2.new_log() and time.time() - t0 < 90:
            time.sleep(1)
        time.sleep(3)
        after_st = life_state(run2)
        after = fear_of_player(after_st, "elder")
        run.check("LG7 after quitting and starting again, the lives continue from the save: the elder still fears the player",
                  "lives restored from the save" in run2.new_log() and before > 0.1 and after > 0.5 * before,
                  "fear of player %.2f before quitting, %.2f after; %s" % (before, after, re.findall(r"lives (?:restored|started)[^\n]*", run2.new_log())[:1]))
    except StopIteration:
        pass
    finally:
        te.end_pie_and_restore()

    bad = [r for r in run.results if not r[1]] if run else [1]
    print("\n%d/%d world checks passed" % (len(run.results) - len(bad), len(run.results)) if run else "did not run")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
