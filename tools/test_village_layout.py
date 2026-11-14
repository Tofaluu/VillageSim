"""
Spec B1-B3 (docs/NPC_BEHAVIOR_SPEC.md, "World and gossip"): true-scale enterable buildings, the interior cutaway, and lights
that belong to fixtures. Drives the open editor like the other in-engine suites.

    python tools/test_village_layout.py

B3 and the doorway sizes are read from the editor level; B1 (navmesh paths) and B2 (cutaway) run in Play-In-Editor.
"""
import json
import os
import re
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_in_engine as te  # noqa: E402

LEVEL_PROBE = r'''
import unreal, json, math
acts = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
village = [a for a in acts if str(a.get_folder_path()).startswith("Village")]
out = {"lights": [], "fixtures": [], "posts": [], "frames": [], "floors": [], "cuts": {}}
for a in village:
    lab = a.get_actor_label()
    loc = a.get_actor_location()
    p = [round(loc.x), round(loc.y), round(loc.z)]
    if a.get_class().get_name() == "PointLight":
        out["lights"].append([lab, p])
        continue
    tags = [str(t) for t in a.tags]
    o, e = a.get_actor_bounds(False)
    box = [round(o.x - e.x), round(o.x + e.x), round(o.y - e.y), round(o.y + e.y), round(o.z - e.z), round(o.z + e.z)]
    if any(k in lab for k in ("Lantern", "LampGlass", "HearthFire", "ForgeFire")):
        out["fixtures"].append([lab, p])
    if lab.endswith("_LampPost"):
        out["posts"].append([lab, p])
    if "_Frame" in lab and "Wall" in lab:   # doorway posts: <Building>_Wall<Side>_Frame<gap><post>
        out["frames"].append([lab, box])
    for t in tags:
        if t.startswith("interior:"):
            out["floors"].append([t[9:], box])
        if t.startswith("cut:"):
            out["cuts"][t[4:]] = out["cuts"].get(t[4:], 0) + 1
print("LAYOUT=" + json.dumps(out))
'''

PATH_PROBE = r'''
import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
res = {}
for name, (x, y) in %s.items():
    p = unreal.NavigationSystemV1.find_path_to_location_synchronously(w, unreal.Vector(-350, 0, 100), unreal.Vector(x, y, 100))
    pts = p.path_points if p else []
    end = pts[-1] if pts else None
    res[name] = [len(pts), round(((end.x - x) ** 2 + (end.y - y) ** 2) ** 0.5) if end else -1, bool(p and not p.is_partial())]
print("PATHS=" + json.dumps(res))
'''


def main():
    run = te.Run()
    # ---- B3 and doorway sizes, from the level ----
    txt = te.ue(LEVEL_PROBE, timeout=120)
    m = re.search(r"LAYOUT=(\{.*\})", txt)
    if not m:
        print(txt[-2000:])
        return 1
    L = json.loads(m.group(1))
    orphan = [lab for lab, p in L["lights"] if not any(((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5 < 120 and abs(p[2] - q[2]) < 120 for _, q in L["fixtures"])]
    run.check("B3 every light belongs to a visible fixture", not orphan and len(L["lights"]) > 0, "%d lights; orphans: %s" % (len(L["lights"]), orphan[:5]))
    # a lamp post must not stand between the camera (looking up +X) and a doorway or the well: same lane (|dy| < 100) and in front (smaller x, within 700)
    targets = [("well", (0, 0))]
    frames = {}
    for lab, b in L["frames"]:
        frames.setdefault(lab[:-1], []).append(b)
    for k, bs in frames.items():
        if len(bs) == 2:
            targets.append((k, ((bs[0][0] + bs[0][1] + bs[1][0] + bs[1][1]) / 4.0, (bs[0][2] + bs[0][3] + bs[1][2] + bs[1][3]) / 4.0)))
    blocking = [(post, t) for post, p in L["posts"] for t, q in targets if abs(p[1] - q[1]) < 100 and 0 < q[0] - p[0] < 700]
    run.check("B3 no lamp post stands between the camera and a doorway or the well", not blocking, str(blocking[:4]))
    # doorway sizes: the gap between a pair of frame posts, and their height
    small = []
    for k, bs in frames.items():
        if len(bs) != 2:
            continue
        a, b = bs
        gap_x = max(a[0], b[0]) - min(a[1], b[1])
        gap_y = max(a[2], b[2]) - min(a[3], b[3])
        gap = max(gap_x, gap_y)
        height = a[5] - a[4]
        if gap < 120 or height < 228:
            small.append("%s %dx%d" % (k, gap, height))
    run.check("B1 every doorway is at least 120 cm wide and 230 cm high", len(frames) >= 5 and not small, "%d doorways; too small: %s" % (len(frames), small))
    names = sorted(n for n, _ in L["floors"])
    run.check("B2 every building has an interior floor and cutaway pieces", names == sorted(L["cuts"]) and len(names) >= 4 and all(L["cuts"][n] >= 6 for n in names),
              "floors %s, cut pieces %s" % (names, L["cuts"]))

    # ---- A2: every sprite frame stands on its own feet ----
    out = te.ue("import sys\nsys.path.insert(0, %r)\nimport importlib, fix_sprite_pivots as f\nimportlib.reload(f)\nn, bad = f.check_all()\nprint('PIVOTS=%%d|%%s' %% (n, ' ; '.join(bad[:5])))" % os.path.dirname(os.path.abspath(__file__)), timeout=180)
    m = re.search(r"PIVOTS=(\d+)\|(.*)", out)
    run.check("A2 every character sprite frame stands on its own lowest pixel row (no floating frames)", bool(m) and int(m.group(1)) > 0 and not m.group(2).strip(),
              ("%s sprites checked; mismatches: %s" % (m.group(1), m.group(2)[:200])) if m else out[-300:])

    # ---- B1 paths and B2 cutaway, in PIE ----
    with open(os.path.join(te.ROOT, "data", "life.json"), encoding="utf-8") as f:
        places = {k: (v["x"], v["y"]) for k, v in json.load(f)["places"].items()}  # every place a villager can be sent to
    if os.path.isdir(te.BACKUP):
        shutil.rmtree(te.BACKUP)
    if os.path.isdir(te.SAVE_DIR):
        shutil.copytree(te.SAVE_DIR, te.BACKUP)
    try:
        te.ue("import unreal\nunreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        t0 = time.time()
        while "interiors:" not in run.new_log() and time.time() - t0 < 90:
            time.sleep(1)
        time.sleep(4)
        txt = te.ue(PATH_PROBE % repr(places), timeout=120)
        m = re.search(r"PATHS=(\{.*\})", txt)
        paths = json.loads(m.group(1)) if m else {}
        bad = {k: v for k, v in paths.items() if not (v[0] > 0 and v[2] and 0 <= v[1] < 60)}
        run.check("B1 the navmesh connects the plaza to every place a villager uses (beds, counter, terrace, anvil, field...)", paths and not bad, "%d places; failing: %s" % (len(paths), bad or (txt[-300:] if not paths else "")))

        def interior():
            mark = len(run.new_log())
            te.console("village.Interior")
            time.sleep(1.0)
            seg = run.new_log()[mark:]
            mm = re.search(r"\[village\.Interior\] inside=(\S+) hidden=(\d+) total=(\d+)", seg)
            return (mm.group(1), int(mm.group(2))) if mm else (None, -1)

        floors = dict(L["floors"])
        outside = interior()
        results = [("plaza", outside)]
        ok = outside == ("none", 0)
        for name in sorted(floors):
            b = floors[name]
            te.console("village.TeleportPlayer %d %d" % ((b[0] + b[1]) / 2, (b[2] + b[3]) / 2))
            time.sleep(1.2)
            r = interior()
            results.append((name, r))
            ok = ok and r == (name, L["cuts"][name])
        te.console("village.TeleportPlayer -350 0")
        time.sleep(1.2)
        back = interior()
        results.append(("back outside", back))
        ok = ok and back == ("none", 0)
        run.check("B2 inside a building exactly its roof and camera-side wall are hidden; outside, nothing is", ok, str(results))
    finally:
        te.end_pie_and_restore()
    bad = [r for r in run.results if not r[1]]
    print("\n%d/%d layout checks passed" % (len(run.results) - len(bad), len(run.results)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
