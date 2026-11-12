"""
Put every character sprite's pivot at its FEET, so the sprite's feet sit on the capsule bottom regardless of how many empty
pixel rows the art has under the boots (the old centre pivot made art with padding float: player 8 uu, blacksmith 4 uu).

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


def lowest_opaque_row(path):
    """Lowest opaque pixel row over all frames of a horizontal sheet (PNG: RGBA or palette+tRNS, 8-bit)."""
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
    low = -1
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
            opaque = any(line[x * 4 + 3] > 0 for x in range(w))
        else:
            opaque = any((trns[v] > 0 if (trns and v < len(trns)) else True) for v in set(line))
        if opaque:
            low = y
    return low


def fix_character(name):
    sheet = os.path.join(PROCESSED, SHEET_FILES.get(name, name) + ".png")
    low = lowest_opaque_row(sheet)
    folder = "%s/%s" % (CHAR_ROOT, name.capitalize())
    n = 0
    for path in unreal.EditorAssetLibrary.list_assets(folder, recursive=True, include_folder=False):
        a = unreal.EditorAssetLibrary.load_asset(path)
        if not isinstance(a, unreal.PaperSprite):
            continue
        uv = a.get_editor_property("source_uv")
        a.set_editor_property("pivot_mode", unreal.SpritePivotMode.CUSTOM)
        a.set_editor_property("custom_pivot_point", unreal.Vector2D(uv.x + CELL / 2.0, uv.y + (low + 1) - CELL / 2.0))
        unreal.EditorAssetLibrary.save_loaded_asset(a)
        n += 1
    unreal.log("[pivots] %s: feet at row %d (%d empty rows below), %d sprites updated" % (name, low, CELL - 1 - low, n))
    return n


def main():
    if unreal.EditorLevelLibrary.get_game_world() is not None:
        raise RuntimeError("Stop Play-In-Editor first.")
    names = sorted({p.split("/")[4].lower() for p in unreal.EditorAssetLibrary.list_assets(CHAR_ROOT, recursive=True, include_folder=False)})
    for name in names:
        fix_character(name)


if __name__ == "__main__":
    main()
