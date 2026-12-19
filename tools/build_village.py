"""
Build the HD-2D village (grey-box, true scale, enterable buildings).

    python tools/run_ue_python.py tools/build_village.py

Prerequisite: tools/build_village_assets.py has been run (textures + materials).

Everything is spawned into the outliner folder "Village/..."; re-running deletes that folder's actors first, so the script
is idempotent. All geometry is low-poly primitives (Engine/BasicShapes) textured with the nearest-neighbour pixel tiles
(world-aligned, 4 uu per texel = the sprites' pixel density).

COORDINATES ARE WORLD COORDINATES: +X is up the screen (away from the camera), +Y is screen-right. The same frame as
data/schedules.json and data/life.json, so the places there can be read straight off this file.

Scale (spec B1): characters are ~192 cm tall, so doorways are 130 x 230 cm, walls 300 cm, a cottage is about 5 x 5.6 m.
Every building is a real room: walls with a doorway, a floor, furniture, an interior lamp. Actors tagged "cut:<Building>"
(roof, gables, chimney and the camera-side wall) are hidden in game while the player stands inside; the floor tagged
"interior:<Building>" defines the inside (UVillageInteriorSubsystem, spec B2).

Lighting plan (spec B3): a lantern beside each door, four lamp posts on the plaza diagonals (never between the camera and
a door or the well), lanterns on the gate pillars, the forge fire, and one warm lamp inside each building.

Layout (world cm):
    plaza + well        (0, 0), cobbles r = 520
    tavern              x 850..1650, y -500..500, door south (toward the plaza), terrace in front
    forge (smith lives) x -50..650, y 950..1550, door west; open work yard with anvil and forge fire west of it
    elder's cottage     x 0..480, y -1400..-840, door east
    farmer's cottage    x 950..1430, y -1500..-940, door south; fields west of the village
    town gate           x -950, road south (toward the camera)
"""
import math
import random

import unreal

GROUND = 2.0          # top of the template landscape's flat area where characters stand
PLAZA_R = 520.0
FOLDER = "Village"
ROOF_PITCH = 32.0
WALL_H = 300.0
WALL_T = 20.0
BED_CLEARANCE = 20.0  # cm between a bed and any wall, so a sleeper's head is never inside one
DOOR_W = 130.0
DOOR_H = 230.0
FOUND_H = 14.0        # foundation / floor height above the ground (a small step at the door)

SHAPES = {n: unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/" + n) for n in ("Cube", "Cylinder", "Sphere", "Cone")}
_mats = {}
count = {"actors": 0}

ROOT_YAW = 0.0        # world frame (the old layout used a map frame rotated by -90)
ROOT = {"actor": None}


def make_root():
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=ROOT_YAW))
    a.set_actor_label("Village_Root")
    a.set_folder_path(FOLDER)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    ROOT["actor"] = a


def _attach(a):
    a.attach_to_actor(ROOT["actor"], "", unreal.AttachmentRule.KEEP_RELATIVE, unreal.AttachmentRule.KEEP_RELATIVE,
                      unreal.AttachmentRule.KEEP_RELATIVE, False)


def MI(name):
    if name not in _mats:
        m = unreal.load_object(None, "/Game/Art/Materials/MI_%s.MI_%s" % (name, name))
        if m is None:
            raise RuntimeError("missing material MI_%s (run tools/build_village_assets.py)" % name)
        _mats[name] = m
    return _mats[name]


def log(msg):
    unreal.log("[village] " + msg)


# ------------------------------------------------------------------------------------------------ spawning helpers
CUT = {"tag": None}   # while set, every spawned actor also gets the tag "cut:<building>"
OCCLUDER = {"tag": None}


def building_shell(fn):
    def wrapped(tag, *args, **kwargs):
        OCCLUDER["tag"] = tag
        try:
            return fn(tag, *args, **kwargs)
        finally:
            OCCLUDER["tag"] = None
    return wrapped


def _tags(a, extra):
    tags = list(extra or [])
    if CUT["tag"]:
        tags.append("cut:" + CUT["tag"])
    if tags:
        a.set_editor_property("tags", [unreal.Name(t) for t in tags])


def _spawn(shape, label, centre, size, mat, rot=(0.0, 0.0, 0.0), collide=True, shadow=True, sub="Misc", tags=None):
    """rot = (roll, pitch, yaw) degrees; size = final dimensions in uu (primitives are 100 uu)."""
    loc = unreal.Vector(*centre)
    r = unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.StaticMeshActor, loc, r)
    comp = a.static_mesh_component
    comp.set_static_mesh(SHAPES[shape])
    comp.set_material(0, MI(mat))
    a.set_actor_scale3d(unreal.Vector(size[0] / 100.0, size[1] / 100.0, size[2] / 100.0))
    a.set_actor_label(label)
    a.set_folder_path("%s/%s" % (FOLDER, sub))
    if not collide:
        comp.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION)
        # the enabled-flag alone did not stick on placed static meshes: the NoCollision PROFILE does, and it is saved
        comp.set_collision_profile_name("NoCollision")
    comp.set_cast_shadow(shadow)
    _tags(a, tags)
    if OCCLUDER["tag"] and sub == "Buildings" and not label.endswith(("_Floor", "_Foundation", "_Step")):
        a.tags = list(a.tags) + [unreal.Name("occluder:" + OCCLUDER["tag"])]
    _attach(a)
    count["actors"] += 1
    return a


def box(label, xy, size, mat, z0=GROUND, rot=(0, 0, 0), **kw):
    """Box whose BOTTOM sits at z0 (only valid for unrotated pitch/roll; use box_c for rotated parts)."""
    return _spawn("Cube", label, (xy[0], xy[1], z0 + size[2] / 2.0), size, mat, rot, **kw)


def box_c(label, centre, size, mat, rot=(0, 0, 0), **kw):
    return _spawn("Cube", label, centre, size, mat, rot, **kw)


def cyl(label, xy, dia, height, mat, z0=GROUND, **kw):
    return _spawn("Cylinder", label, (xy[0], xy[1], z0 + height / 2.0), (dia, dia, height), mat, **kw)


def sph(label, centre, size, mat, **kw):
    return _spawn("Sphere", label, centre, size, mat, **kw)


def cone(label, xy, dia, height, mat, z0=GROUND, thick=None, rot=(0, 0, 0), dia_y=None, **kw):
    return _spawn("Cone", label, (xy[0], xy[1], z0 + height / 2.0), (dia, dia_y or thick or dia, height), mat, rot, **kw)


def light(label, centre, intensity, radius, colour, sub="Lights"):
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*centre))
    c = a.get_component_by_class(unreal.PointLightComponent)
    # PointLight defaults to candelas, where 800 is blinding; the standard's "~800" is meant in lumens
    c.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("attenuation_radius", radius)
    # keyword args on purpose: unreal.Color's positional order is B,G,R,A
    c.set_editor_property("light_color", unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255))
    # MOVABLE on purpose: stationary lights lose their shadows once more than 4 overlap; movable ones use virtual shadow maps
    c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("cast_shadows", True)
    c.set_editor_property("source_radius", 6.0)
    c.set_editor_property("soft_source_radius", 6.0)
    a.set_actor_label(label)
    a.set_folder_path("%s/%s" % (FOLDER, sub))
    _attach(a)
    count["actors"] += 1
    return a


def clear_previous():
    n = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if str(a.get_folder_path()).startswith(FOLDER):
            unreal.EditorLevelLibrary.destroy_actor(a)
            n += 1
    log("cleared %d previous village actors" % n)


# ------------------------------------------------------------------------------------------------ ground
def build_ground():
    box("Ground_Grass", (0, 0), (16000, 16000, 2.0), "Grass", z0=GROUND, collide=True, shadow=False, sub="Ground")
    cyl("Plaza_Cobble", (0, 0), PLAZA_R * 2, 3.0, "Cobble", collide=True, shadow=False, sub="Ground")
    cyl("Plaza_WellRing", (0, 0), 300, 4.0, "StoneWall", collide=True, shadow=False, sub="Ground")
    # dirt paths (top a little above the grass, below the cobbles)
    paths = [
        ("Path_Gate", (-740, 0), (480, 200)),          # plaza -> gate (toward the camera)
        ("Path_Beyond", (-1450, 0), (900, 200)),       # outside the gate
        ("Path_Elder", (240, -680), (200, 330)),       # plaza -> elder's door (east side of the cottage)
        ("Path_Lane", (640, -700), (760, 160)),        # elder's path -> the farmer's lane
        ("Path_Farmer", (880, -1020), (160, 480)),     # lane -> farmer's door
        ("Path_Fields", (720, -1500), (160, 500)),     # lane -> fields, between the two cottages
    ]
    for label, xy, size in paths:
        box(label, xy, (size[0], size[1], 2.5), "Dirt", z0=GROUND, collide=True, shadow=False, sub="Ground")


# ------------------------------------------------------------------------------------------------ building shells
def gable_roof(tag, cx, cy, dx, dy, wall_top, mat="Shingles", overhang=30.0, sub="Buildings"):
    """Roof with its ridge along X (up the screen): the gable faces the camera. Slopes fall toward -Y and +Y."""
    th = math.radians(ROOF_PITCH)
    half = dy / 2.0 + overhang
    slab_len = half / math.cos(th)
    rise = half * math.tan(th)
    length_x = dx + overhang * 1.4
    for sign, name in ((-1, "L"), (1, "R")):
        centre = (cx, cy + sign * half / 2.0, wall_top + rise / 2.0 + 5.0)
        # yaw 90 turns the slab's local X onto world Y; positive pitch then raises its +Y end (the -Y slab meets the ridge there)
        pitch = ROOF_PITCH if sign < 0 else -ROOF_PITCH
        box_c("%s_Roof%s" % (tag, name), centre, (slab_len, length_x, 10.0), mat, rot=(0, pitch, 90), sub=sub)
    box_c("%s_Ridge" % tag, (cx, cy, wall_top + rise + 9.0), (length_x + 4, 18, 12), "DarkWood", sub=sub)
    for sgn in (-1, 1):  # gable ends: flattened cones read as the triangular infill
        cone("%s_Gable%s" % (tag, "N" if sgn > 0 else "S"), (cx + sgn * (dx / 2.0 - WALL_T / 2.0), cy), WALL_T, rise + 4,
             "Plaster", z0=wall_top - 1.0, dia_y=dy + 4, sub=sub)
    return wall_top + rise


def wall(tag, a0, a1, fixed, axis, mat, z0, gaps=(), windows=(), sub="Buildings"):
    """A straight wall from a0 to a1 along `axis` ("x" or "y") at the other coordinate `fixed`, with doorway gaps
    [(centre, width, height)] and windows [(centre, width, sill, height)] (glowing panes through the wall)."""
    def piece(label, c0, c1, zb, h, m=mat):
        if c1 - c0 < 1 or h < 1:
            return
        mid = (c0 + c1) / 2.0
        if axis == "x":
            box(label, (mid, fixed), (c1 - c0, WALL_T, h), m, z0=zb, sub=sub)
        else:
            box(label, (fixed, mid), (WALL_T, c1 - c0, h), m, z0=zb, sub=sub)

    cuts = sorted([(g[0] - g[1] / 2.0, g[0] + g[1] / 2.0, g[2]) for g in gaps])
    pos = a0
    for i, (g0, g1, gh) in enumerate(cuts):
        piece("%s_%d" % (tag, i), pos, g0, z0, WALL_H)
        piece("%s_Lintel%d" % (tag, i), g0, g1, z0 + gh, WALL_H - gh, "DarkWood" if WALL_H - gh < 90 else mat)
        # door frame posts
        for j, c in enumerate((g0, g1)):
            if axis == "x":
                box("%s_Frame%d%d" % (tag, i, j), (c, fixed), (10, WALL_T + 8, gh), "DarkWood", z0=z0, sub=sub)
            else:
                box("%s_Frame%d%d" % (tag, i, j), (fixed, c), (WALL_T + 8, 10, gh), "DarkWood", z0=z0, sub=sub)
        pos = g1
    piece("%s_%d" % (tag, len(cuts)), pos, a1, z0, WALL_H)
    for k, (wc, ww, sill, wh) in enumerate(windows):
        if axis == "x":
            box("%s_Win%d" % (tag, k), (wc, fixed), (ww, WALL_T + 4, wh), "GlowWindow", z0=z0 + sill, collide=False, shadow=False, sub=sub)
            box("%s_WinFrame%d" % (tag, k), (wc, fixed), (ww + 12, WALL_T + 2, wh + 12), "DarkWood", z0=z0 + sill - 6, collide=False, sub=sub)
        else:
            box("%s_Win%d" % (tag, k), (fixed, wc), (WALL_T + 4, ww, wh), "GlowWindow", z0=z0 + sill, collide=False, shadow=False, sub=sub)
            box("%s_WinFrame%d" % (tag, k), (fixed, wc), (WALL_T + 2, ww + 12, wh + 12), "DarkWood", z0=z0 + sill - 6, collide=False, sub=sub)


ROOMS = {}  # building tag -> (x0, x1, y0, y1) of its inner wall faces, filled by building()


def fits_in_room(name, x0, x1, y0, y1, clearance):
    """Furniture must stand inside a room, clear of its walls: a bed pushed into a wall hides its sleeper's head (spec PO7)."""
    for tag, (rx0, rx1, ry0, ry1) in ROOMS.items():
        overlaps = x0 < rx1 and x1 > rx0 and y0 < ry1 and y1 > ry0
        if overlaps and not (x0 >= rx0 + clearance and x1 <= rx1 - clearance and y0 >= ry0 + clearance and y1 <= ry1 - clearance):
            raise ValueError("%s (x %.0f..%.0f, y %.0f..%.0f) is not %.0f cm clear of the walls of %s (x %.0f..%.0f, y %.0f..%.0f)"
                             % (name, x0, x1, y0, y1, clearance, tag, rx0, rx1, ry0, ry1))


@building_shell
def building(tag, x0, x1, y0, y1, wall_mat, door, door_at, windows=None, chimney_at=None, door_lantern=True):
    """A real room: foundation and floor, four walls (one with the doorway), a gable roof facing the camera.
    door = "S" (-X, toward the camera), "N", "W" (-Y) or "E" (+Y); door_at = the doorway's centre along that wall.
    The roof, gables, chimney and the south (camera-side) wall are tagged cut:<tag>. Returns the door's outside point."""
    windows = windows or {}
    ROOMS[tag] = (x0 + WALL_T, x1 - WALL_T, y0 + WALL_T, y1 - WALL_T)  # the inner faces of the walls
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    dx, dy = x1 - x0, y1 - y0
    zf = GROUND + FOUND_H
    box("%s_Foundation" % tag, (cx, cy), (dx + 16, dy + 16, FOUND_H - 2), "StoneWall", sub="Buildings")
    box("%s_Floor" % tag, (cx, cy), (dx - WALL_T, dy - WALL_T, 2), "Planks", z0=zf - 2, sub="Buildings", tags=["interior:" + tag])
    h = WALL_T / 2.0
    gap = lambda side: [(door_at, DOOR_W, DOOR_H)] if door == side else []
    win = lambda side: [(c, 60, 110, 70) for c in windows.get(side, [])]
    # walls run corner to corner; the S wall (camera side) is the cutaway one
    wall("%s_WallN" % tag, y0, y1, x1 - h, "y", wall_mat, zf, gap("N"), win("N"))
    wall("%s_WallW" % tag, x0 + WALL_T, x1 - WALL_T, y0 + h, "x", wall_mat, zf, gap("W"), win("W"))
    wall("%s_WallE" % tag, x0 + WALL_T, x1 - WALL_T, y1 - h, "x", wall_mat, zf, gap("E"), win("E"))
    for sx in (x0, x1):
        for sy in (y0, y1):
            box("%s_Corner_%d_%d" % (tag, sx, sy), (sx + (8 if sx == x0 else -8), sy + (8 if sy == y0 else -8)), (18, 18, WALL_H + 6), "DarkWood", z0=zf, sub="Buildings",
                tags=["cut:" + tag] if sx == x0 else None)
    wall_top = zf + WALL_H
    CUT["tag"] = tag
    try:
        wall("%s_WallS" % tag, y0, y1, x0 + h, "y", wall_mat, zf, gap("S"), win("S"))
        box("%s_Eave" % tag, (cx, cy), (dx + 10, dy + 10, 12), "DarkWood", z0=wall_top - 4, sub="Buildings")
        gable_roof(tag, cx, cy, dx, dy, wall_top + 6)
        if chimney_at:
            box("%s_Chimney" % tag, chimney_at, (50, 50, 220), "StoneWall", z0=wall_top - 20, sub="Buildings")
            box("%s_ChimneyCap" % tag, chimney_at, (62, 62, 12), "Metal", z0=wall_top + 200, sub="Buildings")
    finally:
        CUT["tag"] = None
    # the door's outside point, a step, and a lantern beside the doorway
    out = {"S": (x0 - 70, door_at), "N": (x1 + 70, door_at), "W": (door_at, y0 - 70), "E": (door_at, y1 + 70)}[door]
    step = {"S": ((x0 - 22, door_at), (40, DOOR_W + 30)), "N": ((x1 + 22, door_at), (40, DOOR_W + 30)),
            "W": ((door_at, y0 - 22), (DOOR_W + 30, 40)), "E": ((door_at, y1 + 22), (DOOR_W + 30, 40))}[door]
    box("%s_Step" % tag, step[0], (step[1][0], step[1][1], FOUND_H - 4), "StoneWall", sub="Buildings")
    if door_lantern:
        # mounted on the wall beside the doorway, on the outside face
        off = DOOR_W / 2.0 + 45
        lp = {"S": (x0 - 18, door_at + off), "N": (x1 + 18, door_at + off), "W": (door_at + off, y0 - 18), "E": (door_at + off, y1 + 18)}[door]
        box("%s_DoorLantern" % tag, lp, (16, 16, 24), "GlowWarm", z0=zf + 200, collide=False, shadow=False, sub="Props")
        box("%s_DoorLanternCap" % tag, lp, (22, 22, 6), "Metal", z0=zf + 224, collide=False, sub="Props")
        light("%s_DoorLight" % tag, (lp[0] + (-30 if door == "S" else 30 if door == "N" else 0), lp[1] + (-30 if door == "W" else 30 if door == "E" else 0), zf + 205),
              120.0, 380.0, (255, 160, 80))
    return out


# ------------------------------------------------------------------------------------------------ props
def barrel(tag, x, y, h=55):
    cyl("%s_Barrel" % tag, (x, y), 42, h, "Planks", sub="Props")
    cyl("%s_BarrelHoopA" % tag, (x, y), 45, 4, "Metal", z0=GROUND + h * 0.2, collide=False, sub="Props")
    cyl("%s_BarrelHoopB" % tag, (x, y), 45, 4, "Metal", z0=GROUND + h * 0.72, collide=False, sub="Props")


def crate(tag, x, y, s=46, yaw=0.0, z0=GROUND):
    box("%s_Crate" % tag, (x, y), (s, s, s), "Planks", z0=z0, rot=(0, 0, yaw), sub="Props")


def bench(tag, x, y, along="y", z0=GROUND):
    """A bench along world Y (seats face +-X) or along X."""
    L = 110
    if along == "y":
        box("%s_Seat" % tag, (x, y), (30, L, 8), "Planks", z0=z0 + 40, sub="Props")
        for i, ly in enumerate((-45, 45)):
            box("%s_Leg%d" % (tag, i), (x, y + ly), (24, 8, 40), "DarkWood", z0=z0, sub="Props")
    else:
        box("%s_Seat" % tag, (x, y), (L, 30, 8), "Planks", z0=z0 + 40, sub="Props")
        for i, lx in enumerate((-45, 45)):
            box("%s_Leg%d" % (tag, i), (x + lx, y), (8, 24, 40), "DarkWood", z0=z0, sub="Props")


def lamp_post(tag, x, y):
    box("%s_LampPost" % tag, (x, y), (12, 12, 230), "DarkWood", sub="Props")
    box("%s_LampBase" % tag, (x, y), (24, 24, 12), "StoneWall", sub="Props")
    box("%s_Lantern" % tag, (x, y), (22, 22, 30), "GlowWarm", z0=GROUND + 230, collide=False, shadow=False, sub="Props")
    box("%s_LampCap" % tag, (x, y), (30, 30, 8), "Metal", z0=GROUND + 260, collide=False, sub="Props")
    light("%s_Light" % tag, (x, y, GROUND + 245), 160.0, 520.0, (255, 170, 90))


def table(tag, x, y, z0=GROUND, mug=True):
    cyl("%s_TableTop" % tag, (x, y), 90, 6, "Planks", z0=z0 + 72, sub="Props")
    cyl("%s_TableLeg" % tag, (x, y), 14, 72, "DarkWood", z0=z0, sub="Props")
    if mug:
        cyl("%s_Mug" % tag, (x + 14, y + 8), 10, 12, "Metal", z0=z0 + 78, collide=False, sub="Props")


def bed(tag, x, y, along="x", z0=GROUND + FOUND_H):
    """A plain bed (frame, blanket, pillow); its head at the +end of `along` (away from the camera: a sleeper's head is at the top
    of the screen, spec PO1; data/furniture.json)."""
    size = (200, 100) if along == "x" else (100, 200)
    fits_in_room(tag + " bed", x - size[0] / 2.0, x + size[0] / 2.0, y - size[1] / 2.0, y + size[1] / 2.0, BED_CLEARANCE)
    box("%s_BedFrame" % tag, (x, y), (size[0], size[1], 40), "DarkWood", z0=z0, sub="Furniture")
    box("%s_Blanket" % tag, (x - (15 if along == "x" else 0), y - (15 if along == "y" else 0)),
        (size[0] - 40 if along == "x" else size[0] - 6, size[1] - 6 if along == "x" else size[1] - 40, 10), "Shingles", z0=z0 + 40, sub="Furniture")
    px, py = (x + size[0] / 2.0 - 25, y) if along == "x" else (x, y + size[1] / 2.0 - 25)
    box("%s_Pillow" % tag, (px, py), (34 if along == "x" else 70, 70 if along == "x" else 34, 12), "Plaster", z0=z0 + 40, sub="Furniture")


def stool(tag, x, y, z0=GROUND + FOUND_H):
    """A round stool, 45 cm high (a seat in data/furniture.json, spec PO2)."""
    cyl("%s_Seat" % tag, (x, y), 36, 6, "Planks", z0=z0 + 39, sub="Furniture")
    cyl("%s_Leg" % tag, (x, y), 12, 39, "DarkWood", z0=z0, sub="Furniture")


def hearth(tag, x, y, z0=GROUND + FOUND_H):
    box("%s_Hearth" % tag, (x, y), (60, 110, 90), "StoneWall", z0=z0, sub="Furniture")
    box("%s_HearthFire" % tag, (x - 22, y), (20, 70, 30), "GlowFire", z0=z0 + 10, collide=False, shadow=False, sub="Furniture")
    light("%s_HearthLight" % tag, (x - 60, y, z0 + 60), 140.0, 420.0, (255, 120, 50), sub="Lights")


def ceiling_lamp(tag, x, y, z0=GROUND + FOUND_H, intensity=220.0, radius=650.0):
    box("%s_LampChain" % tag, (x, y), (4, 4, 40), "Metal", z0=z0 + WALL_H - 40, collide=False, sub="Furniture")
    box("%s_LampGlass" % tag, (x, y), (22, 22, 22), "GlowWarm", z0=z0 + WALL_H - 62, collide=False, shadow=False, sub="Furniture")
    light("%s_RoomLight" % tag, (x, y, z0 + WALL_H - 80), intensity, radius, (255, 175, 110))


def anvil(tag, x, y):
    box("%s_AnvilStump" % tag, (x, y), (40, 40, 34), "Bark", sub="Props")
    box("%s_AnvilBody" % tag, (x, y), (36, 26, 18), "Metal", z0=GROUND + 34, sub="Props")
    box("%s_AnvilTop" % tag, (x, y), (64, 24, 12), "Metal", z0=GROUND + 52, sub="Props")


def forge_fire(tag, x, y):
    box("%s_ForgeBase" % tag, (x, y), (110, 110, 70), "StoneWall", sub="Props")
    box("%s_ForgeFire" % tag, (x, y), (80, 80, 6), "GlowFire", z0=GROUND + 70, collide=False, shadow=False, sub="Props")
    box("%s_ForgeHood" % tag, (x + 30, y), (40, 110, 160), "StoneWall", z0=GROUND + 70, sub="Props")
    box("%s_ForgeFlue" % tag, (x + 30, y), (40, 40, 140), "StoneWall", z0=GROUND + 230, sub="Props")
    light("%s_ForgeLight" % tag, (x - 40, y, GROUND + 110), 320.0, 480.0, (255, 110, 40))


def weapon_rack(tag, x, y):
    for i, ly in enumerate((-55, 55)):
        box("%s_Post%d" % (tag, i), (x, y + ly), (10, 10, 120), "DarkWood", sub="Props")
    for j, z in enumerate((50, 104)):
        box("%s_Bar%d" % (tag, j), (x, y), (10, 120, 8), "DarkWood", z0=GROUND + z, sub="Props")
    for i, ly in enumerate((-36, -12, 12, 36)):
        h = 92 if i % 2 == 0 else 74
        box("%s_Blade%d" % (tag, i), (x - 8, y + ly), (5, 7, h), "Metal", z0=GROUND + 10, collide=False, sub="Props")


def gather_spots():
    """Spec I2: one visible piece per unit of stock, tagged gather:<id>:<n>; UVillageGatherSubsystem hides the ones taken."""
    import json
    import os
    with open(os.path.join(unreal.Paths.project_dir(), "data", "gather.json"), encoding="utf-8") as f:
        spots = json.load(f)["spots"]
    for sp in spots:
        x, y, n = sp["x"], sp["y"], sp["max"]
        offs = [(-40, -45), (35, -30), (-20, 40), (45, 35), (0, 0), (-55, 5)][:n]
        if sp["item"] == "iron_ore":
            # the outcrop itself stays; the ore chunks on it are the stock
            box("Gather_%s_Rock" % sp["id"], (x + 10, y), (150, 130, 60), "StoneWall", rot=(0, 0, 15), collide=True, sub="Gather")
            box("Gather_%s_Rock2" % sp["id"], (x - 50, y + 55), (80, 70, 40), "StoneWall", rot=(0, 0, -20), collide=True, sub="Gather")
            for i, (dx, dy) in enumerate(offs):
                box("Gather_%s_Ore%d" % (sp["id"], i + 1), (x + dx * 0.8, y + dy * 0.8), (22, 20, 16), "Metal", z0=GROUND + 60, rot=(0, 0, 25 * i),
                    collide=False, sub="Gather", tags=["gather:%s:%d" % (sp["id"], i + 1)])
        else:
            for i, (dx, dy) in enumerate(offs):
                cx, cy = x + dx, y + dy
                tag = ["gather:%s:%d" % (sp["id"], i + 1)]
                # a leafy bush with white flowers on top, so it reads as a herb and not as grass
                sph("Gather_%s_Herb%d" % (sp["id"], i + 1), (cx, cy, GROUND + 22), (60, 60, 46), "Leaves", collide=False, sub="Gather", tags=tag)
                for k, (fx, fy) in enumerate(((-12, -8), (10, -12), (2, 12))):
                    sph("Gather_%s_Herb%d_Flower%d" % (sp["id"], i + 1, k), (cx + fx, cy + fy, GROUND + 44), (13, 13, 11), "Plaster", collide=False, sub="Gather", tags=tag)
        log("gathering spot %s (%s x%d)" % (sp["id"], sp["item"], n))


def well():
    cyl("Well_Base", (0, 0), 170, 90, "StoneWall", sub="Landmarks")
    cyl("Well_Rim", (0, 0), 186, 12, "StoneWall", z0=GROUND + 90, sub="Landmarks")
    cyl("Well_Water", (0, 0), 130, 3, "Water", z0=GROUND + 94, collide=False, sub="Landmarks")
    # posts left and right on screen (a post on the camera axis would hang in front of the player)
    for sgn in (-1, 1):
        box("Well_Post_%d" % sgn, (0, sgn * 80), (16, 16, 190), "DarkWood", z0=GROUND + 100, sub="Landmarks")
    box("Well_Beam", (0, 0), (16, 180, 14), "DarkWood", z0=GROUND + 284, sub="Landmarks")
    th = math.radians(ROOF_PITCH)
    half = 70.0
    for sign, name in ((-1, "S"), (1, "N")):
        box_c("Well_Roof%s" % name, (sign * half / 2.0, 0, GROUND + 292 + half * math.tan(th) / 2.0 + 4),
              (half / math.cos(th) + 8, 196, 8), "Shingles", rot=(0, ROOF_PITCH if sign < 0 else -ROOF_PITCH, 0), sub="Landmarks")
    cyl("Well_Bucket", (0, 0), 24, 24, "Planks", z0=GROUND + 236, collide=False, sub="Landmarks")


def tree_oak(tag, x, y, s=1.0):
    s *= 1.5  # true scale: trees taller than the cottages
    cyl("%s_Trunk" % tag, (x, y), 30 * s, 110 * s, "Bark", sub="Trees")
    zc = GROUND + 150 * s
    for i, (dx, dy, dz, d) in enumerate(((0, 0, 40, 190), (-55, 25, 10, 140), (50, -30, 15, 150), (10, 55, -5, 130))):
        sph("%s_Leaf%d" % (tag, i), (x + dx * s, y + dy * s, zc + dz * s), (d * s, d * s, d * 0.85 * s), "Leaves", collide=False, sub="Trees")


def tree_pine(tag, x, y, s=1.0):
    s *= 1.6
    cyl("%s_Trunk" % tag, (x, y), 22 * s, 70 * s, "Bark", sub="Trees")
    z = GROUND + 40 * s
    for i, (d, h) in enumerate(((150, 100), (118, 90), (84, 80), (50, 70))):
        cone("%s_Cone%d" % (tag, i), (x, y), d * s, h * s, "PineLeaves", z0=z, collide=False, sub="Trees")
        z += h * 0.62 * s


def fence_run(tag, x0, y0, x1, y1, step=80.0):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(n + 1):
        t = i / float(n)
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        box("%s_Post%d" % (tag, i), (px, py), (12, 12, 100), "DarkWood", rot=(0, 0, ang), sub="Props")
        if i < n:
            mx, my = x0 + (x1 - x0) * (t + 0.5 / n), y0 + (y1 - y0) * (t + 0.5 / n)
            for j, z in enumerate((30, 66)):
                box("%s_Rail%d_%d" % (tag, i, j), (mx, my), (step + 2, 5, 9), "Planks", z0=GROUND + z, rot=(0, 0, ang), collide=(j == 0), sub="Props")


def gate():
    gx = -950
    for sgn in (-1, 1):
        box("Gate_Pillar_%d" % sgn, (gx, sgn * 130), (60, 60, 260), "StoneWall", sub="Landmarks")
        box("Gate_PillarCap_%d" % sgn, (gx, sgn * 130), (72, 72, 14), "Metal", z0=GROUND + 260, sub="Landmarks")
        # a lantern on each pillar, on the village side
        box("Gate_Lantern_%d" % sgn, (gx + 40, sgn * 130), (18, 18, 26), "GlowWarm", z0=GROUND + 200, collide=False, shadow=False, sub="Props")
        light("Gate_Light_%d" % sgn, (gx + 70, sgn * 130, GROUND + 210), 140.0, 420.0, (255, 160, 80))
        box("Gate_Door_%d" % sgn, (gx, sgn * 205), (5, 90, 150), "Planks", sub="Landmarks")
    box("Gate_Lintel", (gx, 0), (34, 300, 26), "DarkWood", z0=GROUND + 232, collide=False, sub="Landmarks")
    box("Gate_SignBoard", (gx - 20, 0), (5, 140, 34), "Planks", z0=GROUND + 194, collide=False, sub="Landmarks")
    # a fence around the village core (the south side carries the gate)
    fence_run("Fence_SW", gx, -260, gx, -2400)
    fence_run("Fence_SE", gx, 260, gx, 2300)


# ------------------------------------------------------------------------------------------------ the village
def build_village():
    well()

    # --- Tavern: the social hub north of the plaza. Door south toward the plaza, terrace in front.
    building("Tavern", 850, 1650, -500, 500, "Plaster", door="S", door_at=0,
             windows={"S": [-300, 300], "W": [1250], "E": [1250]}, chimney_at=(1500, 350))
    zf = GROUND + FOUND_H
    # inside: a counter across the back, tables, the hearth, and the innkeeper's room (partition, bed) at the back right
    # walkways (checked by spec B1): both ends of the counter stay open, and the tables stand apart, off the door axis
    box("Tavern_Counter", (1390, -100), (50, 320, 100), "DarkWood", z0=zf, sub="Furniture")
    box("Tavern_CounterTop", (1390, -100), (60, 330, 8), "Planks", z0=zf + 100, sub="Furniture")
    for i, yy in enumerate((-240, -120, 0)):
        barrel("Tavern_Keg%d" % i, 1595, yy, 60)
    for i, (tx, ty) in enumerate(((1020, -330), (1020, 330), (1230, -330))):
        table("Tavern_In%d" % i, tx, ty, z0=zf)
    stool("Tavern_Stool0", 1230, -250, z0=zf)   # at the table nearest the hall's middle (data/furniture.json)
    hearth("Tavern", 1610, -420)
    wall("Tavern_RoomWall", 1250, 1630, 200, "x", "Plaster", zf, gaps=[(1350, DOOR_W + 10, DOOR_H)])
    bed("Tavern_Innkeeper", 1510, 380, along="x")
    bed("Tavern_Guest", 1300, 400, along="x")   # the player's bed (data/player.json, spec Z1)
    ceiling_lamp("Tavern_Hall", 1150, -150)
    ceiling_lamp("Tavern_Room", 1450, 350, intensity=120.0, radius=380.0)
    # terrace in front (between the plaza and the door)
    box("Tavern_Terrace", (715, 0), (230, 900, 6), "Planks", z0=GROUND, sub="Buildings")
    for i, ty in enumerate((-300, 300)):
        table("Tavern_Out%d" % i, 720, ty)
        bench("Tavern_OutBench%d" % i, 650, ty)
    barrel("Tavern_A", 790, 470); barrel("Tavern_B", 790, 420, 62)

    # --- Forge: the smith's house and workshop, east of the plaza; open work yard on the plaza side
    building("Forge", -50, 650, 950, 1550, "StoneWall", door="W", door_at=400,
             windows={"N": [1250], "E": [300]}, chimney_at=(510, 1450))
    bed("Forge_Smith", 510, 1350, along="x")
    box("Forge_Workbench", (50, 1400), (60, 180, 85), "DarkWood", z0=zf, sub="Furniture")
    crate("Forge_In", 70, 1180, z0=zf)
    stool("Forge_Stool", 560, 1150, z0=zf)     # off the door's path (data/furniture.json)
    ceiling_lamp("Forge_Room", 300, 1250, intensity=140.0, radius=450.0)
    # yard: anvil, forge fire, weapon rack, barrels (the smith works outside, in view)
    box("Forge_Yard", (250, 740), (560, 400, 3), "Dirt", z0=GROUND, collide=True, shadow=False, sub="Ground")
    anvil("Forge", 200, 700)
    forge_fire("Forge", 560, 760)
    weapon_rack("Forge_Rack", 40, 880)
    barrel("Forge_A", 600, 600); barrel("Forge_B", 560, 570, 62)

    # --- Elder's cottage, west of the plaza, door east toward the plaza
    building("Elder", 0, 480, -1400, -840, "Plaster", door="E", door_at=240,
             windows={"S": [-1120], "N": [-1120]}, chimney_at=(390, -950))
    bed("Elder", 340, -1280, along="x")
    table("Elder", 120, -1150, z0=zf, mug=False)
    hearth("Elder", 440, -960)
    stool("Elder_Stool", 330, -1060, z0=zf)    # by the fire (data/furniture.json)
    ceiling_lamp("Elder_Room", 240, -1120, intensity=120.0, radius=420.0)
    bench("Elder_Porch", 90, -780, along="x")

    # --- Farmer's cottage, north-west, door south
    building("Farmer", 950, 1430, -1500, -940, "BrickWall", door="S", door_at=-1220,
             windows={"W": [1190], "E": [1190]}, chimney_at=(1340, -1000))
    bed("Farmer", 1290, -1380, along="x")
    table("Farmer", 1090, -1050, z0=zf, mug=False)
    ceiling_lamp("Farmer_Room", 1190, -1220, intensity=120.0, radius=420.0)
    crate("Farmer_A", 870, -1440); barrel("Farmer_B", 880, -1370)
    # fields west of the village: dirt rows
    for i in range(6):
        box("Field_Row%d" % i, (100 + i * 110, -2000), (70, 600, 6), "Dirt", z0=GROUND, collide=False, shadow=False, sub="Ground")
    fence_run("Field_FenceN", 760, -1700, 760, -2350)

    # --- Plaza: benches around the well, four lamp posts on the diagonals (none between the camera and the well or a door)
    for i, (bx, by, al) in enumerate(((0, 300, "x"), (0, -300, "x"), (280, 0, "y"))):
        bench("Plaza_Bench%d" % i, bx, by, along=al)
    for i, a in enumerate((45, 135, 225, 315)):
        r = math.radians(a)
        lamp_post("Plaza_Lamp%d" % i, (PLAZA_R - 60) * math.cos(r), (PLAZA_R - 60) * math.sin(r))
    crate("Plaza_CrateA", -250, -560, 44, 20); barrel("Plaza_Barrel", -300, -600)

    gate()
    gather_spots()

    # --- Trees: a ring around the village (seeded, stable between runs), fewer close to the camera side
    rnd = random.Random(7)
    keep_clear = [(0, 0, 750), (1250, 0, 800), (300, 1100, 700), (240, -1120, 500), (1190, -1220, 500), (380, -2000, 500),
                  (-950, 0, 350), (-1450, 0, 250), (640, -700, 300), (720, -1500, 200),
                  (-380, -1250, 250), (-1450, -520, 250), (-1500, 520, 300)]
    placed = attempts = 0
    while placed < 40 and attempts < 6000:
        attempts += 1
        x, y = rnd.uniform(-1500, 3600), rnd.uniform(-3600, 3600)
        if math.hypot(x, y) < 1300:
            continue
        if x < -700 and rnd.random() < 0.75:       # fewer trees between the camera and the village
            continue
        if any(math.hypot(x - cx, y - cy) < r for cx, cy, r in keep_clear):
            continue
        if abs(y) < 200 and x < -700:                # the road out of the gate
            continue
        s = rnd.uniform(0.85, 1.2)
        (tree_oak if rnd.random() < 0.55 else tree_pine)("Tree%02d" % placed, x, y, s)
        placed += 1
    log("placed %d trees" % placed)


def reposition_characters():
    spots = {"Blacksmith_NPC": (150.0, 650.0), "Village_Elder": (-150.0, 150.0)}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() in spots:
            x, y = spots[a.get_actor_label()]
            a.modify(True)    # set_actor_location alone does not dirty the actor's external file, so it would not be saved
            a.set_actor_location(unreal.Vector(x, y, 98.0), False, False)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() == "PlayerStart":
            a.modify(True)
            a.set_actor_location(unreal.Vector(-400.0, 0.0, 92.0), False, False)   # south of the well, facing up the screen


def resize_nav():
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() == "NavMeshBoundsVolume":
            a.modify(True)
            a.set_actor_location(unreal.Vector(0, -300, 100), False, False)
            a.set_actor_scale3d(unreal.Vector(32, 32, 6))     # brush 200 uu: about 6400 x 6400 around the village


def main():
    if unreal.EditorLevelLibrary.get_game_world() is not None:
        raise RuntimeError("Stop Play-In-Editor first.")
    clear_previous()
    make_root()
    build_ground()
    build_village()
    reposition_characters()
    resize_nav()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done: %d actors" % count["actors"])


main()
