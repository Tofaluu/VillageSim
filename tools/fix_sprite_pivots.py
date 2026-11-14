"""
Put every character sprite's pivot at its FEET, so the sprite's feet sit on the capsule bottom regardless of how many empty
pixel rows the art has under the boots (the old centre pivot made art with padding float: player 8 uu, blacksmith 4 uu).

PER FRAME (spec A2): each sprite's pivot uses the lowest opaque row of ITS OWN cell in its own source texture. A single row
per sheet (the earlier version) left every frame whose feet sit higher than the sheet's lowest frame floating, which showed
as a gap between the boots and the shadow, worst while walking.

    python tools/run_ue_python.py tools/fix_sprite_pivots.py        (editor open, Play stopped)

For each /Game/Art/Characters/<Name>: finds the lowest opaque pixel row in Processed/<sheet>.png over all frames, then sets
each PaperSprite's custom pivot to (frame centre x, that row + 1 - 24) in texture pixels. VillageCharacter places the sprite
component at the capsule centre, 24 px * 4 uu = 96 uu above the capsule bottom, so the feet land exactly on the capsule
bottom. Re-run it after every character import (tools/import_characters.py calls it automatically).
"""
import os
import struct
import zlib

import unreal

PROJECT_DIR = unreal.Paths.project_dir()
PROCESSED = os.path.join(PROJECT_DIR, "Content", "Art", "Sprites", "Processed")
CHAR_ROOT = "/Game/Art/Characters"
SHEET_FILES = {"player": "player_walk"}          # character -> sheet file when they differ
CELL = 48


def opaque_grid(path):
    """Per-pixel opacity of a PNG (RGBA or palette+tRNS, 8-bit): list of rows of booleans."""
    d = open(path, "rb").read()
    pos, idat, plte, trns = 8, b"", None, None
    w = h = bd = ct = 0
    while pos < len(d):
        ln, = struct.unpack(">I", d[pos:pos + 4])
        t, c = d[pos + 4:pos + 8], d[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if t == b"IHDR":
            w, h, bd, ct = struct.unpack(">IIBB", c[:10])
        elif t == b"IDAT":
            idat += c
        elif t == b"PLTE":
            plte = c
        elif t == b"tRNS":
            trns = c
    if bd != 8 or ct not in (3, 6):
        raise RuntimeError("unsupported PNG (bit depth %d, colour type %d): %s" % (bd, ct, path))
    raw = zlib.decompress(idat)
    bpp = 4 if ct == 6 else 1
    stride = w * bpp
    prev = bytearray(stride)
    i = 0
    grid = []
    for y in range(h):
        f = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]
            c2 = prev[x - bpp] if x >= bpp else 0
            if f == 1:
                line[x] = (line[x] + a) & 255
            elif f == 2:
                line[x] = (line[x] + b) & 255
            elif f == 3:
                line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c2
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c2)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else (b if pb <= pc else c2))) & 255
        prev = line
        if ct == 6:
            grid.append([line[x * 4 + 3] > 0 for x in range(w)])
        else:
            grid.append([(trns[v] > 0 if (trns and v < len(trns)) else True) for v in line])
    return grid


_GRIDS = {}


def lowest_row_in(path, x0, y0, w, h):
    """Lowest opaque row (relative to y0) inside the rectangle, or -1."""
    if path not in _GRIDS:
        _GRIDS[path] = opaque_grid(path)
    g = _GRIDS[path]
    for y in range(min(y0 + h, len(g)) - 1, y0 - 1, -1):
        if any(g[y][x0:x0 + w]):
            return y - y0
    return -1


def source_png(sprite):
    tex = sprite.get_editor_property("source_texture")
    data = tex.get_editor_property("asset_import_data") if tex else None
    f = data.get_first_filename() if data else ""
    if f and not os.path.isabs(f):
        f = os.path.join(PROJECT_DIR, f)
    return f if f and os.path.isfile(f) else None


def sprite_feet(sprite):
    """(pivot to set, lowest row) for one sprite: the feet of ITS frame, 24 px below the pivot (VillageCharacter places the
    sprite component 96 uu = 24 px above the capsule bottom)."""
    uv = sprite.get_editor_property("source_uv")
    dim = sprite.get_editor_property("source_dimension")
    png = source_png(sprite)
    if not png:
        return None, -1
    low = lowest_row_in(png, int(uv.x), int(uv.y), int(dim.x), int(dim.y))
    if low < 0:
        return None, -1
    return unreal.Vector2D(uv.x + dim.x / 2.0, uv.y + (low + 1) - 24.0), low


def fix_character(name):
    folder = "%s/%s" % (CHAR_ROOT, name.capitalize())
    n = 0
    rows = {}
    for path in unreal.EditorAssetLibrary.list_assets(folder, recursive=True, include_folder=False):
        a = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(a, unreal.PaperSprite):
            continue
        pivot, low = sprite_feet(a)
        if pivot is None:
            unreal.log_warning("[pivots] %s: no source image or empty frame, pivot left alone" % path)
            continue
        a.set_editor_property("pivot_mode", unreal.SpritePivotMode.CUSTOM)
        a.set_editor_property("custom_pivot_point", pivot)
        unreal.EditorAssetLibrary.save_loaded_asset(a)
        rows[low] = rows.get(low, 0) + 1
        n += 1
    unreal.log("[pivots] %s: %d sprites, each on its own feet (lowest rows %s)" % (name, n, dict(sorted(rows.items()))))
    return n


def check_all():
    """Spec A2: every sprite's pivot is at its own feet. Returns (checked, list of mismatches)."""
    bad, n = [], 0
    for path in unreal.EditorAssetLibrary.list_assets(CHAR_ROOT, recursive=True, include_folder=False):
        a = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(a, unreal.PaperSprite):
            continue
        want, low = sprite_feet(a)
        if want is None:
            continue
        n += 1
        have = a.get_editor_property("custom_pivot_point")
        if a.get_editor_property("pivot_mode") != unreal.SpritePivotMode.CUSTOM or abs(have.y - want.y) > 0.01:
            bad.append("%s pivot y %.1f, feet want %.1f" % (path.split("/")[-1], have.y, want.y))
    return n, bad


def main():
    if unreal.EditorLevelLibrary.get_game_world() is not None:
        raise RuntimeError("Stop Play-In-Editor first.")
    names = sorted({p.split("/")[4].lower() for p in unreal.EditorAssetLibrary.list_assets(CHAR_ROOT, recursive=True, include_folder=False)})
    for name in names:
        fix_character(name)


if __name__ == "__main__":
    main()
