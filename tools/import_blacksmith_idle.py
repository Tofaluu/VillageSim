"""
Import the processed blacksmith idle spritesheet into the running Unreal Editor,
build a flipbook from it, and drop it into the open level so it can be viewed.

Run inside the editor:  Tools > Execute Python Script...  (pick this file)
or in the Output Log (switch the console to Python):
    py "<project>/tools/import_blacksmith_idle.py"

Safe to re-run: existing assets are replaced and the previously spawned actor is reused.
"""
import json
import os

import unreal

PROJECT_DIR = unreal.Paths.project_dir()
SRC_DIR = os.path.join(PROJECT_DIR, "Content", "Art", "Sprites", "Processed")
SRC_JSON = os.path.join(SRC_DIR, "blacksmith_idle.json")
DEST = "/Game/Art/Sprites/Imported"
FLIPBOOK_NAME = "FB_Blacksmith_Idle"
ACTOR_LABEL = "Blacksmith_Idle_Preview"
FPS = 5.0          # overwritten from the sheet JSON in main()
WORLD_SCALE = 4.0  # 48 px at 1 px/uu is 48 uu; x4 gives a ~190 uu tall character


def log(msg):
    unreal.log("[blacksmith] " + msg)


def clean_frame_names(path):
    """Aseprite names frames 'blacksmith_idle 0.aseprite'; make them asset-friendly."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    frames = data["frames"]
    items = frames if isinstance(frames, list) else list(frames.values())
    changed = False
    for i, fr in enumerate(items):
        new = "blacksmith_idle_%d" % i
        if fr.get("filename") != new:
            fr["filename"] = new
            changed = True
    if changed:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
    return changed


def sheet_timing(path):
    """Frame count and FPS taken from the Aseprite JSON (uniform frame duration assumed)."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    frames = data["frames"]
    items = frames if isinstance(frames, list) else list(frames.values())
    return len(items), 1000.0 / items[0]["duration"]


def clear_generated():
    """Interchange pops a modal 're-import?' dialog (auto-cancelled when run headless) if the
    texture already exists, so wipe this script's own output folder and import fresh."""
    if unreal.EditorAssetLibrary.does_directory_exist(DEST):
        unreal.EditorAssetLibrary.delete_directory(DEST)
    unreal.EditorAssetLibrary.make_directory(DEST)


def import_sheet():
    clear_generated()
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", SRC_JSON)
    task.set_editor_property("destination_path", DEST)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    return list(task.get_editor_property("imported_object_paths"))


def pixel_perfect_texture():
    """Nearest filtering, no mips: required so the pixels stay crisp."""
    for path in unreal.EditorAssetLibrary.list_assets(DEST, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.Texture2D):
            asset.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            asset.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property("never_stream", True)
            unreal.EditorAssetLibrary.save_loaded_asset(asset)
            log("texture set to nearest/no-mips: " + path)
            return True
    log("WARNING: no Texture2D found under " + DEST)
    return False


def collect_sprites():
    sprites = []
    for path in unreal.EditorAssetLibrary.list_assets(DEST, recursive=True, include_folder=False):
        asset = unreal.EditorAssetLibrary.load_asset(path)
        if isinstance(asset, unreal.PaperSprite):
            sprites.append(asset)
    sprites.sort(key=lambda a: a.get_name())
    return sprites


def build_flipbook(sprites):
    tools = unreal.AssetToolsHelpers.get_asset_tools()
    path = DEST + "/" + FLIPBOOK_NAME
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.EditorAssetLibrary.delete_asset(path)
    fb = tools.create_asset(FLIPBOOK_NAME, DEST, unreal.PaperFlipbook, unreal.PaperFlipbookFactory())
    keyframes = []
    for s in sprites:
        kf = unreal.PaperFlipbookKeyFrame()
        kf.set_editor_property("sprite", s)
        kf.set_editor_property("frame_run", 1)
        keyframes.append(kf)
    fb.set_editor_property("key_frames", keyframes)
    fb.set_editor_property("frames_per_second", FPS)
    unreal.EditorAssetLibrary.save_loaded_asset(fb)
    return fb


def spawn_preview(flipbook):
    # Re-use an existing preview actor if the script is re-run.
    actor = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == ACTOR_LABEL:
            actor = a
            break
    if actor is None:
        # Paper2D sprites live in the XZ plane; yaw 90 turns them to face a camera looking down +X.
        actor = unreal.EditorLevelLibrary.spawn_actor_from_class(
            unreal.PaperFlipbookActor, unreal.Vector(0.0, 0.0, 100.0), unreal.Rotator(0.0, 0.0, 90.0)
        )
        actor.set_actor_label(ACTOR_LABEL)
        actor.set_actor_scale3d(unreal.Vector(WORLD_SCALE, WORLD_SCALE, WORLD_SCALE))
    comp = actor.get_component_by_class(unreal.PaperFlipbookComponent)
    if not comp:
        comp = actor.render_component
    comp.set_flipbook(flipbook)
    comp.set_looping(True)
    comp.play_from_start()
    unreal.EditorLevelLibrary.set_selected_level_actors([actor])
    return actor


def main():
    if not os.path.exists(SRC_JSON):
        raise RuntimeError("Missing " + SRC_JSON)
    if clean_frame_names(SRC_JSON):
        log("renamed frames in JSON to blacksmith_idle_N")
    imported = import_sheet()
    log("imported %d objects" % len(imported))
    pixel_perfect_texture()
    sprites = collect_sprites()
    expected, fps = sheet_timing(SRC_JSON)
    if len(sprites) != expected:
        raise RuntimeError("Expected %d PaperSprites under %s, found %d" % (expected, DEST, len(sprites)))
    global FPS
    FPS = fps
    log("sprites: " + ", ".join(s.get_name() for s in sprites))
    try:
        fb = build_flipbook(sprites)
    except Exception as exc:  # flipbook properties may not be exposed to Python on every build
        log("Could not build the flipbook from Python: %s" % exc)
        log("Manual step: select the 4 blacksmith_idle_* sprites in %s, right-click > Create Flipbook." % DEST)
        return
    actor = spawn_preview(fb)
    log("Spawned '%s'. Select it and press F in the viewport to focus." % actor.get_actor_label())


main()
