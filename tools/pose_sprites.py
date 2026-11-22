"""
Pose sheets (spec PO1-PO4): sitting, eating and sleeping frames for each villager, drawn from the villager's OWN processed
idle frames (Content/Art/Sprites/Processed/<char>.png), so the pixels, palette (Endesga 32) and density are the same as the
walk and idle animations. No generated art: every pixel is either moved from the idle frame or drawn here from the palette.

    python tools/pose_sprites.py            writes Processed/<char>_poses.png + .json (Aseprite-style: frames + frameTags)
    python tools/run_ue_python.py tools/import_poses.py     imports them as /Game/Art/Characters/<Name>/Poses/...

Tags: <d|u|l|r>-sit (2-frame breathing loop), <d|u|l|r>-eat (a nod while chewing), lie (2-frame breathing, one view).

How each pose is made (rows are 48-px frame rows; hip and knee rows are measured per character in BODY below):
  sit, front (d): the thighs point at the camera, so most of their length is hidden: the band between the lap and the knees
                  is cut out and everything above drops into its place; shins and feet stay on the floor.
  sit, back (u):  seen from behind, the legs are in front of the body: everything below the seat is dropped and the body
                  sits with its seat SEAT_PX above the floor (the bench's 3D seat is in front of it).
  sit, side (l/r): the thigh block turns 90 degrees to point forward, the shins move forward under the knee, the body drops
                  onto the thigh.
  lie:            the full body with closed eyes and no walking staff, sized to fit the bed. The game lays the sprite flat
                  over the 3D bedding, so the camera supplies the foreshortening.
"""
import json
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROCESSED = os.path.join(ROOT, "Content", "Art", "Sprites", "Processed")
CELL = 48
SEAT_PX = 12  # a bench seat is 48 cm high, at 4 cm per pixel

E32 = ["be4a2f", "d77643", "ead4aa", "e4a672", "b86f50", "733e39", "3e2731", "a22633", "e43b44", "f77622", "feae34", "fee761",
       "63c74d", "3e8948", "265c42", "193c3e", "124e89", "0099db", "2ce8f5", "ffffff", "c0cbdc", "8b9bb4", "5a6988", "3a4466",
       "262b44", "181425", "ff0044", "68386c", "b55088", "f6757a", "e8b796", "c28569"]


def rgb(h):
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# measured on the idle frames (tools/pose_sprites.py --grid writes enlarged frames with row numbers)
BODY = {
    "elder": {"hip": 31, "knee": 38, "sleep_left": 13, "eyelids": ((20, 22), (26, 28))},
    "blacksmith": {"hip": 31, "knee": 38, "sleep_left": 11, "eyelids": ((21, 23), (25, 27))},
    "innkeeper": {"hip": 29, "knee": 39, "sleep_left": 11, "eyelids": ((21, 23), (25, 27)), "eyes_y": 8},
    "farmer": {"hip": 29, "knee": 37, "sleep_left": 11, "eyelids": ((22, 23), (25, 26)), "eyes_y": 8},
}
OUTLINE = rgb("181425")
SKIN = {rgb(h) for h in ("e4a672", "d77643", "e8b796", "c28569", "ead4aa", "f77622", "be4a2f")}


def frames_of(char):
    data = json.load(open(os.path.join(PROCESSED, char + ".json"), encoding="utf-8"))
    sheet = Image.open(os.path.join(PROCESSED, char + ".png")).convert("RGBA")
    frames = data["frames"] if isinstance(data["frames"], list) else list(data["frames"].values())
    tags = {t["name"]: t["from"] for t in data["meta"]["frameTags"]}
    out = {}
    for d in "dulr":
        f = frames[tags[d + "-idle"]]["frame"]
        out[d] = sheet.crop((f["x"], f["y"], f["x"] + CELL, f["y"] + CELL))
    return out


def blank():
    return Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))


def band(img, y0, y1):
    return img.crop((0, y0, CELL, y1))


def sit_front(img, b):
    lap = b["hip"] + 2  # two rows of thigh stay as the lap and knees
    drop = b["knee"] - lap
    out = blank()
    out.alpha_composite(band(img, b["knee"], CELL), (0, b["knee"]))
    out.alpha_composite(band(img, 0, lap), (0, drop))
    return out


def sit_back(img, b):
    seat = b["hip"] + 2
    drop = (CELL - SEAT_PX) - seat
    out = blank()
    out.alpha_composite(band(img, 0, seat), (0, drop))
    close_bottom(out, seat + drop - 1)
    return out


def close_bottom(img, y):
    """Outline the cut edge at row y so the body does not end in open colour."""
    px = img.load()
    for x in range(CELL):
        if px[x, y][3]:
            px[x, y] = OUTLINE


def sit_side(img, b, forward):
    """The front cut (sit_front), then the lap is drawn on forward as the thigh and the shins move under the knee."""
    T = b.get("thigh_px", 6)  # how far the knees come forward of the body
    lap = b["hip"] + 2
    drop = b["knee"] - lap
    out = blank()
    out.alpha_composite(band(img, b["knee"], CELL), (forward * T, b["knee"]))
    out.alpha_composite(band(img, 0, lap), (0, drop))
    px = out.load()
    thick = 4  # rows of thigh, ending on the knee row
    rows = range(b["knee"] - thick, b["knee"])
    # the body's front edge over those rows (the lap); legs only: ignore what sticks out further (a staff)
    fronts = []
    for y in rows:
        xs = [x for x in range(CELL) if px[x, y][3]]
        if xs:
            fronts.append(max(xs) if forward > 0 else min(xs))
    if not fronts:
        return out
    edge = sorted(fronts)[len(fronts) // 2]
    for i, y in enumerate(rows):
        near = [px[edge - forward * j, y] for j in range(1, 6) if 0 <= edge - forward * j < CELL]
        near = [c for c in near if c[3] and sum(c[:3]) > 3 * 50 and c not in SKIN]  # cloth: not the outline, not a hand
        src = max(set(near), key=near.count) if near else OUTLINE
        for t in range(1, T + 1):
            x = edge + forward * t
            if 0 <= x < CELL:
                top_or_bottom = i == 0 or i == thick - 1
                px[x, y] = OUTLINE if (top_or_bottom or t == T) else src
    return out


def bob(img, rows, dy=1):
    """The upper `rows` rows moved down by dy (breathing, nodding); the rest unchanged."""
    out = img.copy()
    px = out.load()
    for y in range(rows - 1, -1, -1):
        for x in range(CELL):
            px[x, y + dy] = px[x, y] if px[x, y][3] or y + dy >= rows else px[x, y + dy]
    for y in range(dy):
        for x in range(CELL):
            px[x, y] = (0, 0, 0, 0)
    return out


def top_row(img):
    px = img.load()
    for y in range(CELL):
        if any(px[x, y][3] for x in range(CELL)):
            return y
    return 0


def lie(img, b, breath):
    """Draw the closed lids at sprite resolution and fit the body to the 100 cm wide bed."""
    body = img.copy()
    eyes_y = b.get("eyes_y", 10)
    for left, right in b["eyelids"]:
        for x in range(left, right + 1):
            body.putpixel((x, eyes_y), rgb("733e39"))
            body.putpixel((x, eyes_y + 1), rgb("c28569"))

    if breath:
        # Expand the chest by a pixel while keeping the head and feet fixed.
        chest = band(body, 17, 24).resize((CELL, 8), Image.Resampling.NEAREST)
        body.paste(chest, (0, 17))

    body = body.crop((b["sleep_left"], 0, CELL, CELL))
    body = body.crop(body.getbbox()).resize((23, 44), Image.Resampling.NEAREST)
    out = blank()
    out.alpha_composite(body, ((CELL - body.width) // 2, CELL - body.height))
    return out


def build(char):
    b = BODY[char]
    idle = frames_of(char)
    sit = {"d": sit_front(idle["d"], b), "u": sit_back(idle["u"], b),
           "r": sit_side(idle["r"], b, +1), "l": sit_side(idle["l"], b, -1)}
    cells, tags = [], []

    def tag(name, imgs, ms):
        tags.append({"name": name, "from": len(cells), "to": len(cells) + len(imgs) - 1, "direction": "forward"})
        cells.extend((im, ms) for im in imgs)

    for d in "dulr":
        s = sit[d]
        head_rows = top_row(s) + 14  # head and shoulders breathe / nod
        tag(d + "-sit", [s, bob(s, head_rows)], 450)
        tag(d + "-eat", [s, bob(s, top_row(s) + 9), bob(s, top_row(s) + 9, 2), bob(s, top_row(s) + 9)], 160)
    tag("lie", [lie(idle["d"], b, False), lie(idle["d"], b, True)], 900)

    sheet = Image.new("RGBA", (CELL * len(cells), CELL), (0, 0, 0, 0))
    frames = []
    for i, (im, ms) in enumerate(cells):
        sheet.alpha_composite(im, (i * CELL, 0))
        frames.append({"filename": "%s_poses_%d" % (char, i), "frame": {"x": i * CELL, "y": 0, "w": CELL, "h": CELL},
                       "rotated": False, "trimmed": False, "spriteSourceSize": {"x": 0, "y": 0, "w": CELL, "h": CELL},
                       "sourceSize": {"w": CELL, "h": CELL}, "duration": ms})
    check_palette(sheet, char)
    sheet.save(os.path.join(PROCESSED, char + "_poses.png"))
    meta = {"app": "tools/pose_sprites.py", "image": char + "_poses.png", "format": "RGBA8888",
            "size": {"w": sheet.width, "h": CELL}, "scale": "1", "frameTags": tags}
    with open(os.path.join(PROCESSED, char + "_poses.json"), "w", encoding="utf-8") as f:
        json.dump({"frames": frames, "meta": meta}, f, indent=1)
    return sheet


def check_palette(sheet, char):
    allowed = {rgb(h)[:3] for h in E32}
    bad = {p[:3] for p in sheet.get_flattened_data() if p[3] and p[:3] not in allowed}
    if bad:
        raise SystemExit("%s poses use colours outside Endesga 32: %s" % (char, sorted(bad)[:8]))


if __name__ == "__main__":
    import sys
    for c in BODY:
        s = build(c)
        print("%s_poses.png: %d frames" % (c, s.width // CELL))
        if "--preview" in sys.argv:
            s.resize((s.width * 6, CELL * 6), Image.NEAREST).save(sys.argv[-1].replace("{c}", c))
