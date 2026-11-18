"""
Bring an existing level up to tools/build_village.py's furniture for spec PO1-PO6 without rebuilding the village: every bed is
re-made with its head (pillow) at the +X end, away from the camera, and the tavern stool is added. Idempotent.

    python tools/run_ue_python.py tools/furnish_poses.py        (editor open, Play stopped)

It runs the builder's own helpers (bed, stool) so the result is what a full rebuild would make.
"""
import os

import unreal

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_village.py")
code = open(SRC, encoding="utf-8").read()
code = code[:code.rstrip().rfind("main()")]  # the helpers, without building the village
g = {"__name__": "build_village_helpers", "__file__": SRC}
exec(compile(code, SRC, "exec"), g)

if unreal.EditorLevelLibrary.get_game_world() is not None:
    raise RuntimeError("Stop Play-In-Editor first.")
actors = unreal.EditorLevelLibrary.get_all_level_actors()
root = next((a for a in actors if a.get_actor_label() == "Village_Root"), None)
if root is None:
    raise RuntimeError("no Village_Root in the level: run tools/build_village.py")
g["ROOT"]["actor"] = root

BEDS = [("Tavern_Innkeeper", 1530, 380), ("Tavern_Guest", 1320, 420), ("Forge_Smith", 510, 1350), ("Elder", 390, -1280), ("Farmer", 1340, -1380)]
STOOLS = [("Tavern_Stool0", 1230, -250), ("Elder_Stool", 330, -1060), ("Forge_Stool", 560, 1150)]
parts = tuple("%s_%s" % (t, p) for t, _, _ in BEDS for p in ("BedFrame", "Blanket", "Pillow")) + \
    tuple("%s_%s" % (t, p) for t, _, _ in STOOLS for p in ("Seat", "Leg"))
removed = 0
for a in actors:
    if a.get_actor_label() in parts:
        unreal.EditorLevelLibrary.destroy_actor(a)
        removed += 1
for t, x, y in BEDS:
    g["bed"](t, x, y, along="x")
zf = g["GROUND"] + g["FOUND_H"]
for t, x, y in STOOLS:
    g["stool"](t, x, y, z0=zf)
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log("[furnish] removed %d, made %d beds (head away from the camera) and %d stool(s)" % (removed, len(BEDS), len(STOOLS)))
print("furnished: removed %d actors, %d beds, %d stools" % (removed, len(BEDS), len(STOOLS)))
