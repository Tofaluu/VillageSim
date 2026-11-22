"""
Import the pose sheets made by tools/pose_sprites.py (Processed/<char>_poses.json + .png) into
/Game/Art/Characters/<Name>/Poses, with flipbooks <char>__<tag> (d-sit, d-eat, ..., lie) that AVillageCharacter loads (spec PO1-PO4).
Pixel-perfect textures, the lit sprite material, and feet pivots like the walk sheets (tools/fix_sprite_pivots.py).

    python tools/pose_sprites.py && python tools/run_ue_python.py tools/import_poses.py      (editor open, Play stopped)

Only the Poses folder is replaced: the placed villagers reference the walk sheets, not these, so nothing has to be stashed.
"""
import os
import runpy

import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "import_characters.py")
code = open(SRC, encoding="utf-8").read()
code = code[:code.rstrip().rfind("main()")]  # its helpers, without re-importing the walk sheets
g = {"__name__": "import_characters_helpers", "__file__": SRC}
exec(compile(code, SRC, "exec"), g)

if unreal.EditorLevelLibrary.get_game_world() is not None:
    raise RuntimeError("Stop Play-In-Editor first.")
requested = globals().get("POSE_CHARACTERS", ("elder", "blacksmith", "innkeeper", "farmer"))
CHARS = [c for c in requested if os.path.exists(os.path.join(g["SRC_DIR"], c + "_poses.json"))]
for char in CHARS:
    sheet = char + "_poses"
    g["SHEET_FILES"][sheet] = sheet
    json_path = os.path.join(g["SRC_DIR"], sheet + ".json")
    g["clean_frame_names"](json_path, sheet)
    dest = "%s/%s/Poses" % (g["ROOT"], char.capitalize())
    g["import_sheet"](sheet, dest)
    g["pixel_perfect"](dest)
    g["apply_sprite_material"](dest)
    data = g["load_json"](json_path)
    sprites = g["sprites_by_index"](dest, sheet)
    want = len(g["frame_list"](data))
    if len(sprites) != want:
        raise RuntimeError("%s: expected %d sprites in %s, found %d" % (char, want, dest, len(sprites)))
    # flipbooks named <char>__<tag> (not <char>_poses__<tag>), as the game looks them up
    made = g["build_flipbooks"](char, dest, data, sprites)
    g["log"]("%s poses: %d sprites, flipbooks: %s" % (char, len(sprites), ", ".join(sorted(made))))
piv = runpy.run_path(os.path.join(HERE, "fix_sprite_pivots.py"), run_name="fix_sprite_pivots_helpers")
for char in CHARS:
    piv["fix_character"](char)
print("poses imported: %s" % ", ".join(CHARS))
