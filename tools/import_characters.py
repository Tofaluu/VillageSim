"""
Import blueprint-based character sheets (tools/character_sheet.lua output) into the open level.

For each character in CHARACTERS this will:
  1. import Processed/<char>.json + .png through the Paper2D sprite-sheet importer,
  2. force pixel-perfect texture settings (nearest, no mips),
  3. build one PaperFlipbook per Aseprite tag, named "<char>__<tag>" (same convention as SkeletonWhite),
  4. spawn a preview PaperFlipbookActor playing the first idle flipbook.

Run:  python tools/run_ue_python.py tools/import_characters.py
Safe to re-run: each character's output folder is wiped and re-imported (Interchange otherwise pops a
modal "re-import?" dialog that is auto-cancelled headless). Play-In-Editor must NOT be running.
"""
import json
import os
import re

import unreal

PROJECT_DIR = unreal.Paths.project_dir()
SRC_DIR = os.path.join(PROJECT_DIR, "Content", "Art", "Sprites", "Processed")
ROOT = "/Game/Art/Characters"
WORLD_SCALE = 6.0      # 32 px * 6 = 192 uu tall, same on-screen size as the old 48 px * 4 sprites
SPAWN = {              # label -> (y position); x=0, z set from the scale below
    "blacksmith": -20.0,
    "player": -170.0,
}
CHARACTERS = ["blacksmith"]  # characters (sheets in Processed/) to (re-)import; add names here to re-import more
# character name -> sheet file name in Processed/ (default: same as the character name).
# The flipbooks/sprites are always named after the CHARACTER ("player__d-walk"), which is what VillageCharacter loads.
SHEET_FILES = {"player": "player_walk"}
SPAWN_PREVIEWS = False  # the game pawn / placed VillageCharacter actors show the sprites now


def log(msg):
    unreal.log("[characters] " + msg)


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def frame_list(data):
    frames = data["frames"]
    return frames if isinstance(frames, list) else list(frames.values())


def clean_frame_names(path, char):
    """Aseprite names frames 'player 0.aseprite'; make them asset-friendly (player_0 ...)."""
    data = load_json(path)
    changed = False
    for i, fr in enumerate(frame_list(data)):
        new = "%s_%d" % (char, i)
        if fr.get("filename") != new:
            fr["filename"] = new
            changed = True
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)


def import_sheet(char, dest):
    if unreal.EditorAssetLibrary.does_directory_exist(dest):
        unreal.EditorAssetLibrary.delete_directory(dest)
        unreal.SystemLibrary.collect_garbage()  # deleted objects keep their names until GC'd
    unreal.EditorAssetLibrary.make_directory(dest)
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", os.path.join(SRC_DIR, SHEET_FILES.get(char, char) + ".json"))
    task.set_editor_property("destination_path", dest)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])


SPRITE_MATERIAL = "/Game/Art/Materials/M_HD2D_Sprite.M_HD2D_Sprite"


def apply_sprite_material(dest):
    """Paper2D sprites default to an UNLIT material (no lighting, no received shadows). Point every imported
    sprite at the lit HD-2D sprite material (created in Content/Art/Materials)."""
    mat = unreal.load_object(None, SPRITE_MATERIAL)
    if mat is None:
        log("WARNING: %s not found; sprites keep the unlit default" % SPRITE_MATERIAL)
        return
    for path in unreal.EditorAssetLibrary.list_assets(dest, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.PaperSprite):
            asset.set_editor_property("default_material", mat)
            unreal.EditorAssetLibrary.save_loaded_asset(asset)


def pixel_perfect(dest):
    n = 0
    for path in unreal.EditorAssetLibrary.list_assets(dest, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.Texture2D):
            asset.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            asset.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property("never_stream", True)
            unreal.EditorAssetLibrary.save_loaded_asset(asset)
            n += 1
    return n


def sprites_by_index(dest, char):
    found = {}
    pat = re.compile(r"^%s_(\d+)$" % re.escape(char))
    for path in unreal.EditorAssetLibrary.list_assets(dest, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.PaperSprite):
            m = pat.match(asset.get_name())
            if m:
                found[int(m.group(1))] = asset
    return found


def build_flipbooks(char, dest, data, sprites):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    frames = frame_list(data)
    made = {}
    for tag in data["meta"]["frameTags"]:
        name = "%s__%s" % (char, tag["name"])
        path = dest + "/Flipbooks/" + name
        if unreal.EditorAssetLibrary.does_asset_exist(path):
            unreal.EditorAssetLibrary.delete_asset(path)
        fb = tools.create_asset(name, dest + "/Flipbooks", unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
        if fb is None:
            # A deleted flipbook can linger in memory and block creation. Re-using it is NOT safe (it is
            # no longer a registered asset, so it cannot be saved). Restart the editor and re-run.
            raise RuntimeError("could not create flipbook %s/Flipbooks/%s; a deleted copy is still in memory, "
                               "restart the editor and run this script again" % (dest, name))
        keys = []
        for i in range(tag["from"], tag["to"] + 1):
            kf = unreal.PaperFlipbookKeyFrame()
            kf.set_editor_property("sprite", sprites[i])
            kf.set_editor_property("frame_run", 1)
            keys.append(kf)
        fb.set_editor_property("key_frames", keys)
        fb.set_editor_property("frames_per_second", 1000.0 / frames[tag["from"]]["duration"])
        unreal.EditorAssetLibrary.save_loaded_asset(fb)
        made[tag["name"]] = fb
    return made


def spawn_preview(char, flipbook):
    label = "%s_Preview" % char.capitalize()
    actor = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == label:
            actor = a
            break
    if actor is None:
        z = 16.0 * WORLD_SCALE + 2.0  # centred pivot: half the sprite height, plus a hair above the floor
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.PaperFlipbookActor, unreal.Vector(0.0, SPAWN.get(char, 0.0), z), unreal.Rotator(0.0, 0.0, 90.0))
        actor.set_actor_label(label)
        actor.set_actor_scale3d(unreal.Vector(WORLD_SCALE, WORLD_SCALE, WORLD_SCALE))
    comp = actor.get_component_by_class(unreal.PaperFlipbookComponent) or actor.render_component
    comp.set_flipbook(flipbook)
    comp.set_looping(True)
    comp.play_from_start()
    return actor


def stash_placed_characters():
    """Placed VillageCharacters hold references to the flipbooks, which blocks deleting the old assets
    (the delete silently fails and the import then trips the 're-import?' dialog). Remember them,
    remove them, and GC so the assets are free to delete."""
    stash = []
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        # only the characters being re-imported hold references to the assets about to be replaced
        if a.get_class().get_name() == "VillageCharacter" and a.get_editor_property("character_sprite_name") in CHARACTERS:
            stash.append({
                "label": a.get_actor_label(),
                "loc": a.get_actor_location(),
                "rot": a.get_actor_rotation(),
                "sprite": a.get_editor_property("character_sprite_name"),
                "entity": a.get_editor_property("entity_id"),
                "name": a.get_editor_property("display_name"),
                "persona": a.get_editor_property("persona"),  # dropping it turned Garrick into "a villager" (2026-11-14)
            })
            unreal.EditorLevelLibrary.destroy_actor(a)
    if stash:
        unreal.SystemLibrary.collect_garbage()
    return stash


# Characters that should exist in the level; spawned if missing so the scene is never left without them.
DEFAULT_PLACED = [
    {"label": "Blacksmith_NPC", "loc": unreal.Vector(300.0, 200.0, 98.0), "rot": unreal.Rotator(0.0, 0.0, 0.0),
     "sprite": "blacksmith", "entity": "blacksmith"},
    {"label": "Village_Elder", "loc": unreal.Vector(300.0, -200.0, 98.0), "rot": unreal.Rotator(0.0, 0.0, 0.0),
     "sprite": "elder", "entity": "elder"},
]


PERSONAS = load_json(os.path.join(PROJECT_DIR, "tools", "personas.json"))
LIFE = load_json(os.path.join(PROJECT_DIR, "data", "life.json"))
VILLAGERS = LIFE["villagers"]
for label in ("Innkeeper_NPC", "Farmer_NPC"):
    entity = PERSONAS[label]["entity"]
    home = LIFE["places"][VILLAGERS[entity]["home"]]
    DEFAULT_PLACED.append({
        "label": label, "entity": entity, "sprite": entity,
        "loc": unreal.Vector(home["x"], home["y"], 98.0), "rot": unreal.Rotator(0.0, 0.0, 0.0),
    })


def restore_placed_characters(stash):
    have = {s["label"] for s in stash}
    for d in DEFAULT_PLACED:
        if not VILLAGERS[d["entity"]].get("in_game", True):
            continue
        if d["label"] not in have and not any(
                a.get_actor_label() == d["label"] for a in unreal.EditorLevelLibrary.get_all_level_actors()):
            stash.append(d)
    for s in stash:
        profile = PERSONAS.get(s["label"], {})
        entity = profile.get("entity", s["entity"])
        a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.VillageCharacter, s["loc"], s["rot"])
        a.set_actor_label(s["label"])
        a.set_editor_property("character_sprite_name", s["sprite"])
        a.set_editor_property("entity_id", entity)
        a.set_editor_property("display_name", VILLAGERS.get(entity, {}).get("name", s.get("name", "")))
        a.set_editor_property("persona", s.get("persona") or profile.get("persona", ""))
        a.set_actor_location(s["loc"], False, False)  # re-runs OnConstruction with the new flipbooks
    if stash:
        log("restored %d placed VillageCharacter actor(s)" % len(stash))


def main():
    stash = stash_placed_characters()
    for char in CHARACTERS:
        json_path = os.path.join(SRC_DIR, SHEET_FILES.get(char, char) + ".json")
        if not os.path.exists(json_path):
            raise RuntimeError("Missing " + json_path)
        clean_frame_names(json_path, char)
        dest = "%s/%s" % (ROOT, char.capitalize())
        import_sheet(char, dest)
        pixel_perfect(dest)
        apply_sprite_material(dest)
        data = load_json(json_path)
        expected = len(frame_list(data))
        sprites = sprites_by_index(dest, char)
        if len(sprites) != expected:
            raise RuntimeError("%s: expected %d sprites in %s, found %d (is Play-In-Editor running?)"
                               % (char, expected, dest, len(sprites)))
        flipbooks = build_flipbooks(char, dest, data, sprites)
        if SPAWN_PREVIEWS:
            spawn_preview(char, flipbooks["d-idle"])
        log("%s: %d sprites, flipbooks: %s" % (char, len(sprites), ", ".join(sorted(flipbooks))))
    restore_placed_characters(stash)
    # feet pivots: art with empty rows under the boots would otherwise float above the ground
    import runpy
    pivots = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_sprite_pivots.py"))
    for char in CHARACTERS:
        pivots["fix_character"](char)


main()
