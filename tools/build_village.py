"""
Build the HD-2D village slice from the layout standard in CLAUDE.md (Section 2B).

    python tools/run_ue_python.py tools/build_village.py

Prerequisite: tools/build_village_assets.py has been run (textures + materials).

Everything is spawned into the outliner folder "Village/..."; re-running deletes that folder's actors first, so the script
is idempotent. All geometry is low-poly primitives (Engine/BasicShapes) textured with the nearest-neighbour pixel tiles
(world-aligned, 4 uu per texel = the sprites' pixel density).

Coordinates (Unreal): +X is "up the screen" for the game camera, +Y is screen-right. Layout standard:
    Well (0,0)   Forge anvil (+400,+200)   Tavern hub (-400,+200)   Town gate (0,-600)
Buildings' doors face the plaza.
"""
import math
import random

import unreal

GROUND = 2.0          # top of the template landscape's flat area where characters stand
PLAZA_R = 450.0
FOLDER = "Village"
ROOF_PITCH = 32.0

SHAPES = {n: unreal.EditorAssetLibrary.load_asset("/Engine/BasicShapes/" + n) for n in ("Cube", "Cylinder", "Sphere", "Cone")}
_mats = {}
count = {"actors": 0}

# The layout standard is written in a "map" frame: +Y = north, south gate at (0,-600). The game camera looks along +X
# (up the screen) with +Y to the right, so the whole village hangs off a root actor rotated by -90 deg about Z:
# map north (+Y) -> world +X (up the screen), the south gate -> the bottom of the screen, nearest the camera.
# All coordinates in this file are MAP coordinates; the root maps them into the world.
ROOT_YAW = -90.0
ROOT = {"actor": None}


def map_to_world(x, y):
    r = math.radians(ROOT_YAW)
    return (x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r))


def make_root():
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.Actor, unreal.Vector(0, 0, 0), unreal.Rotator(roll=0, pitch=0, yaw=ROOT_YAW))
    a.set_actor_label("Village_Root")
    a.set_folder_path(FOLDER)
    a.root_component.set_mobility(unreal.ComponentMobility.STATIC)
    ROOT["actor"] = a


def _attach(a):
    """Parent to the village root, keeping the map-frame transform as the RELATIVE transform."""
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
def _spawn(shape, label, centre, size, mat, rot=(0.0, 0.0, 0.0), collide=True, shadow=True, sub="Misc"):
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
        # the enabled-flag alone did not stick on placed static meshes (the player was blocked by the gate sign board):
        # the NoCollision PROFILE does, and it is what gets saved with the actor
        comp.set_collision_profile_name("NoCollision")
    comp.set_cast_shadow(shadow)
    _attach(a)
    count["actors"] += 1
    return a


def box(label, xy, size, mat, z0=GROUND, rot=(0, 0, 0), **kw):
    """Box whose BOTTOM sits at z0 (only valid for unrotated pitch/roll; use centre= for rotated parts)."""
    return _spawn("Cube", label, (xy[0], xy[1], z0 + size[2] / 2.0), size, mat, rot, **kw)


def box_c(label, centre, size, mat, rot=(0, 0, 0), **kw):
    return _spawn("Cube", label, centre, size, mat, rot, **kw)


def cyl(label, xy, dia, height, mat, z0=GROUND, **kw):
    return _spawn("Cylinder", label, (xy[0], xy[1], z0 + height / 2.0), (dia, dia, height), mat, **kw)


def sph(label, centre, size, mat, **kw):
    return _spawn("Sphere", label, centre, size, mat, **kw)


def cone(label, xy, dia, height, mat, z0=GROUND, thick=None, rot=(0, 0, 0), **kw):
    return _spawn("Cone", label, (xy[0], xy[1], z0 + height / 2.0), (dia, thick or dia, height), mat, rot, **kw)


def light(label, centre, intensity, radius, colour, shadows=False, sub="Lights"):
    a = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*centre))
    c = a.get_component_by_class(unreal.PointLightComponent)
    # PointLight defaults to candelas, where 800 is blinding; the standard's "~800" is meant in lumens
    c.set_editor_property("intensity_units", unreal.LightUnits.LUMENS)
    c.set_editor_property("intensity", intensity)
    c.set_editor_property("attenuation_radius", radius)
    # keyword args on purpose: unreal.Color's positional order is B,G,R,A, which swapped red and blue (teal "fire")
    c.set_editor_property("light_color", unreal.Color(r=colour[0], g=colour[1], b=colour[2], a=255))
    # every light casts shadows. MOVABLE on purpose: stationary lights lose their shadows once more than 4 overlap
    # (the plaza has many), whereas movable lights use virtual shadow maps. A small source radius gives crisp but
    # slightly soft contact shadows.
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
    cyl("Plaza_WellRing", (0, 0), 260, 4.0, "StoneWall", z0=GROUND + 0.0, collide=True, shadow=False, sub="Ground")
    # dirt paths (top 4.5, between the grass at 4.0 and the plaza at 5.0)
    paths = [
        ("Path_Gate", (0, -620), (190, 520)),         # plaza -> town gate (south, -Y)
        ("Path_Lane", (60, 760), (170, 720)),         # plaza -> houses (+Y)
        ("Path_ForgeApron", (445, 215), (130, 310)),
        ("Path_TavernApron", (-445, 215), (130, 310)),
        ("Path_Beyond", (-40, -1050), (170, 700)),    # outside the gate
    ]
    for label, xy, size in paths:
        box(label, xy, (size[0], size[1], 2.5), "Dirt", z0=GROUND, collide=True, shadow=False, sub="Ground")


# ------------------------------------------------------------------------------------------------ buildings
def gable_roof(tag, cx, cy, sx, sy, wall_top, mat="Shingles", overhang=26.0, sub="Buildings"):
    """Roof with its ridge along Y (slopes fall toward +/-X). Returns ridge height."""
    th = math.radians(ROOF_PITCH)
    half = sx / 2.0 + overhang
    slab_len = half / math.cos(th)
    rise = half * math.tan(th)
    length_y = sy + overhang * 1.4
    for sign, name in ((-1, "L"), (1, "R")):
        centre = (cx + sign * half / 2.0, cy, wall_top + rise / 2.0 + 5.0)
        # the +X slab slopes down toward +X (negative pitch); the -X slab is the mirror image
        pitch = ROOF_PITCH if sign < 0 else -ROOF_PITCH
        box_c("%s_Roof%s" % (tag, name), centre, (slab_len, length_y, 9.0), mat, rot=(0, pitch, 0), sub=sub)
    box_c("%s_Ridge" % tag, (cx, cy, wall_top + rise + 9.0), (16, length_y + 4, 10), "DarkWood", sub=sub)
    # gable ends: flattened cones read as the triangular infill
    for sgn in (-1, 1):
        cone("%s_Gable%s" % (tag, "N" if sgn > 0 else "S"), (cx, cy + sgn * (sy / 2.0 - 3.0)), sx + 6, rise + 4,
             "Plaster", z0=wall_top - 1.0, thick=8.0, sub=sub)
    return wall_top + rise


def building(tag, cx, cy, sx, sy, wall_h, wall_mat, front, door_y=0.0, windows=2, sub="Buildings"):
    """Box house with a gable roof along Y. front = -1: door on the -X face; +1: door on the +X face. door_y shifts the
    door along the face; windows = 2 puts a window either side of it."""
    # foundation + body
    box("%s_Foundation" % tag, (cx, cy), (sx + 14, sy + 14, 16), "StoneWall", sub=sub)
    z_wall = GROUND + 16
    box("%s_Walls" % tag, (cx, cy), (sx, sy, wall_h), wall_mat, z0=z_wall, sub=sub)
    for ix in (-1, 1):
        for iy in (-1, 1):
            box("%s_Corner_%d%d" % (tag, ix, iy), (cx + ix * sx / 2.0, cy + iy * sy / 2.0), (16, 16, wall_h + 6), "DarkWood", z0=z_wall, sub=sub)
    wall_top = z_wall + wall_h
    box("%s_Eave" % tag, (cx, cy), (sx + 8, sy + 8, 10), "DarkWood", z0=wall_top - 4, sub=sub)
    ridge = gable_roof(tag, cx, cy, sx, sy, wall_top + 4, sub=sub)

    fx = cx + front * (sx / 2.0)       # x of the front face
    # door (dark planks) + frame + step
    box("%s_Door" % tag, (fx + front * 2, cy + door_y), (6, 54, 92), "DarkWood", z0=z_wall, sub=sub)
    box("%s_DoorFrame" % tag, (fx + front * 1, cy + door_y), (4, 66, 104), "Planks", z0=z_wall, sub=sub)
    box("%s_Step" % tag, (fx + front * 20, cy + door_y), (34, 80, 10), "StoneWall", z0=GROUND, sub=sub)
    # windows on the front and the gable ends
    ys = [door_y - sy * 0.3, door_y + sy * 0.3] if windows >= 2 else []
    for i, wy in enumerate(ys):
        box("%s_Win%d" % (tag, i), (fx + front * 2, cy + wy), (5, 34, 32), "GlowWindow", z0=z_wall + 46, collide=False, sub=sub)
        box("%s_WinFrame%d" % (tag, i), (fx + front * 1, cy + wy), (4, 44, 42), "DarkWood", z0=z_wall + 41, sub=sub)
    for sgn in (-1, 1):
        gy = cy + sgn * (sy / 2.0)
        box("%s_GWin%d" % (tag, sgn), (cx, gy + sgn * 2), (34, 5, 32), "GlowWindow", z0=z_wall + 46, collide=False, sub=sub)
        box("%s_GWinFrame%d" % (tag, sgn), (cx, gy + sgn * 1), (44, 4, 42), "DarkWood", z0=z_wall + 41, sub=sub)
    return {"wall_top": wall_top, "ridge": ridge, "front_x": fx, "z_wall": z_wall}


def chimney(tag, x, y, base_z, height=120):
    box("%s_Chimney" % tag, (x, y), (44, 44, height), "StoneWall", z0=base_z, sub="Buildings")
    box("%s_ChimneyCap" % tag, (x, y), (56, 56, 10), "Metal", z0=base_z + height, sub="Buildings")


def hanging_sign(tag, front_x, front, y, z, w=76):
    box("%s_SignArm" % tag, (front_x + front * 22, y), (44, 5, 5), "DarkWood", z0=z + 36, sub="Props")
    box("%s_SignBoard" % tag, (front_x + front * 42, y), (5, w, 40), "Planks", z0=z, sub="Props")


# ------------------------------------------------------------------------------------------------ props
def barrel(tag, x, y, h=50):
    cyl("%s_Barrel" % tag, (x, y), 38, h, "Planks", sub="Props")
    cyl("%s_BarrelHoopA" % tag, (x, y), 41, 4, "Metal", z0=GROUND + h * 0.2, collide=False, sub="Props")
    cyl("%s_BarrelHoopB" % tag, (x, y), 41, 4, "Metal", z0=GROUND + h * 0.72, collide=False, sub="Props")


def crate(tag, x, y, s=42, yaw=0.0):
    box("%s_Crate" % tag, (x, y), (s, s, s), "Planks", rot=(0, 0, yaw), sub="Props")


def bench(tag, x, y, yaw=0.0):
    # a bench is built along its local Y; place pieces in world space for the given yaw
    r = math.radians(yaw)
    def w(lx, ly):   # local -> world
        return (x + lx * math.cos(r) - ly * math.sin(r), y + lx * math.sin(r) + ly * math.cos(r))
    box("%s_Seat" % tag, w(0, 0), (22, 84, 7), "Planks", z0=GROUND + 22, rot=(0, 0, yaw), sub="Props")
    for i, ly in enumerate((-34, 34)):
        box("%s_Leg%d" % (tag, i), w(0, ly), (18, 7, 22), "DarkWood", z0=GROUND, rot=(0, 0, yaw), sub="Props")
    box("%s_Back" % tag, w(-9, 0), (5, 84, 18), "Planks", z0=GROUND + 30, rot=(0, 0, yaw), sub="Props")


def lamp(tag, x, y):
    box("%s_LampPost" % tag, (x, y), (9, 9, 150), "DarkWood", sub="Props")
    box("%s_LampBase" % tag, (x, y), (18, 18, 10), "StoneWall", sub="Props")
    box("%s_LampArm" % tag, (x, y), (22, 5, 5), "Metal", z0=GROUND + 138, collide=False, sub="Props")
    box("%s_Lantern" % tag, (x, y), (17, 17, 24), "GlowWarm", z0=GROUND + 150, collide=False, shadow=False, sub="Props")
    box("%s_LampCap" % tag, (x, y), (22, 22, 6), "Metal", z0=GROUND + 174, collide=False, sub="Props")
    light("%s_Light" % tag, (x, y, GROUND + 162), 110.0, 260.0, (255, 170, 90))


def weapon_rack(tag, x, y, yaw=0.0):
    r = math.radians(yaw)
    def w(lx, ly):
        return (x + lx * math.cos(r) - ly * math.sin(r), y + lx * math.sin(r) + ly * math.cos(r))
    for i, ly in enumerate((-46, 46)):
        box("%s_Post%d" % (tag, i), w(0, ly), (8, 8, 90), "DarkWood", rot=(0, 0, yaw), sub="Props")
    box("%s_Bar" % tag, w(0, 0), (8, 100, 7), "DarkWood", z0=GROUND + 78, rot=(0, 0, yaw), sub="Props")
    box("%s_Bar2" % tag, w(0, 0), (8, 100, 7), "DarkWood", z0=GROUND + 40, rot=(0, 0, yaw), sub="Props")
    for i, ly in enumerate((-30, -10, 12, 32)):
        h = 70 if i % 2 == 0 else 56
        box("%s_Blade%d" % (tag, i), w(-6, ly), (4, 6, h), "Metal", z0=GROUND + 8, rot=(0, 0, yaw), collide=False, sub="Props")
        box("%s_Hilt%d" % (tag, i), w(-6, ly), (4, 18, 5), "DarkWood", z0=GROUND + 8 + h, rot=(0, 0, yaw), collide=False, sub="Props")


def anvil(tag, x, y):
    box("%s_AnvilStump" % tag, (x, y), (34, 34, 26), "Bark", sub="Props")
    box("%s_AnvilBody" % tag, (x, y), (30, 22, 14), "Metal", z0=GROUND + 26, sub="Props")
    box("%s_AnvilTop" % tag, (x, y), (52, 20, 10), "Metal", z0=GROUND + 40, sub="Props")
    cone("%s_AnvilHorn" % tag, (x + 34, y), 16, 24, "Metal", z0=GROUND + 42, rot=(0, 90, 0), sub="Props")


def forge_pit(tag, x, y):
    box("%s_ForgeBase" % tag, (x, y), (84, 84, 44), "StoneWall", sub="Props")
    box("%s_ForgeFire" % tag, (x, y), (60, 60, 6), "GlowFire", z0=GROUND + 44, collide=False, shadow=False, sub="Props")
    box("%s_ForgeHood" % tag, (x + 26, y), (26, 84, 90), "StoneWall", z0=GROUND + 44, sub="Props")
    light("%s_ForgeLight" % tag, (x, y, GROUND + 70), 300.0, 300.0, (255, 110, 40), shadows=True)


def table(tag, x, y):
    cyl("%s_TableTop" % tag, (x, y), 64, 6, "Planks", z0=GROUND + 34, sub="Props")
    cyl("%s_TableLeg" % tag, (x, y), 10, 34, "DarkWood", sub="Props")
    cyl("%s_Mug" % tag, (x + 12, y + 6), 8, 9, "Metal", z0=GROUND + 40, collide=False, sub="Props")


def well():
    cyl("Well_Base", (0, 0), 150, 78, "StoneWall", sub="Landmarks")
    cyl("Well_Rim", (0, 0), 164, 12, "StoneWall", z0=GROUND + 78, sub="Landmarks")
    cyl("Well_Water", (0, 0), 112, 3, "Water", z0=GROUND + 82, collide=False, sub="Landmarks")
    # posts on the map's X axis = screen left/right (a post on the camera axis would hang in front of the player)
    for sgn in (-1, 1):
        box("Well_Post_%d" % sgn, (sgn * 68, 0), (14, 14, 150), "DarkWood", z0=GROUND + 88, sub="Landmarks")
    box("Well_Beam", (0, 0), (150, 14, 12), "DarkWood", z0=GROUND + 230, sub="Landmarks")
    th = math.radians(ROOF_PITCH)
    half = 60.0
    for sign, name in ((-1, "S"), (1, "N")):
        # ridge along X; the slab is yawed 90 deg so its slope runs along Y
        box_c("Well_Roof%s" % name, (0, sign * half / 2.0, GROUND + 238 + half * math.tan(th) / 2.0 + 4),
              (half / math.cos(th) + 6, 168, 7), "Shingles",
              rot=(0, ROOF_PITCH if sign < 0 else -ROOF_PITCH, 90), sub="Landmarks")
    cyl("Well_Bucket", (0, 0), 20, 20, "Planks", z0=GROUND + 196, collide=False, sub="Landmarks")
    box("Well_Rope", (0, 0), (3, 3, 36), "Bark", z0=GROUND + 214, collide=False, sub="Landmarks")


def tree_oak(tag, x, y, s=1.0):
    cyl("%s_Trunk" % tag, (x, y), 30 * s, 110 * s, "Bark", sub="Trees")
    zc = GROUND + 150 * s
    for i, (dx, dy, dz, d) in enumerate(((0, 0, 40, 190), (-55, 25, 10, 140), (50, -30, 15, 150), (10, 55, -5, 130))):
        sph("%s_Leaf%d" % (tag, i), (x + dx * s, y + dy * s, zc + dz * s), (d * s, d * s, d * 0.85 * s), "Leaves", collide=False, sub="Trees")


def tree_pine(tag, x, y, s=1.0):
    cyl("%s_Trunk" % tag, (x, y), 22 * s, 70 * s, "Bark", sub="Trees")
    z = GROUND + 40 * s
    for i, (d, h) in enumerate(((150, 100), (118, 90), (84, 80), (50, 70))):
        cone("%s_Cone%d" % (tag, i), (x, y), d * s, h * s, "PineLeaves", z0=z, collide=False, sub="Trees")
        z += h * 0.62 * s


def fence_run(tag, x0, y0, x1, y1, step=64.0):
    n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for i in range(n + 1):
        t = i / float(n)
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        box("%s_Post%d" % (tag, i), (px, py), (11, 11, 66), "DarkWood", rot=(0, 0, ang), sub="Props")
        if i < n:
            mx, my = x0 + (x1 - x0) * (t + 0.5 / n), y0 + (y1 - y0) * (t + 0.5 / n)
            for j, z in enumerate((20, 44)):
                box("%s_Rail%d_%d" % (tag, i, j), (mx, my), (step + 2, 4, 8), "Planks", z0=GROUND + z, rot=(0, 0, ang), collide=(j == 0), sub="Props")


def gate():
    for sgn in (-1, 1):
        box("Gate_Pillar_%d" % sgn, (sgn * 100, -600), (52, 52, 170), "StoneWall", sub="Landmarks")
        box("Gate_PillarCap_%d" % sgn, (sgn * 100, -600), (64, 64, 14), "Metal", z0=GROUND + 170, sub="Landmarks")
        # open doors swung back along the fence line
        box("Gate_Door_%d" % sgn, (sgn * 158, -600), (70, 5, 112), "Planks", z0=GROUND, rot=(0, 0, 0), collide=True, sub="Landmarks")
    box("Gate_Lintel", (0, -600), (210, 30, 22), "DarkWood", z0=GROUND + 150, collide=False, sub="Landmarks")
    box("Gate_SignBoard", (0, -600 + 18), (110, 5, 28), "Planks", z0=GROUND + 122, collide=False, sub="Landmarks")
    lamp("Gate_LampL", -150, -560)
    lamp("Gate_LampR", 150, -560)
    fence_run("Fence_W", -640, -600, -190, -600)
    fence_run("Fence_E", 190, -600, 640, -600)


# ------------------------------------------------------------------------------------------------ the village
def build_village():
    well()

    # --- The Forge: anvil anchor (+400,+200), building behind it (+X), door faces the plaza (-X)
    forge = building("Forge", 600, 230, 300, 260, 130, "StoneWall", front=-1, door_y=-20)
    chimney("Forge", 600 + 90, 230 + 80, forge["wall_top"] - 10, 150)
    hanging_sign("Forge", forge["front_x"], -1, 230 + 80, GROUND + 125)
    anvil("Forge", 400, 200)
    forge_pit("Forge", 480, 330)
    weapon_rack("Forge", 436, 90, yaw=0)
    barrel("Forge_A", 470, 120); barrel("Forge_B", 500, 140, 56); crate("Forge_A", 440, 360, 40, 20)
    light("Forge_DoorLight", (forge["front_x"] - 30, 210, GROUND + 120), 90.0, 240.0, (255, 160, 80))

    # --- The Tavern / Apothecary: hub anchor (-400,+200), building behind it (-X), door faces the plaza (+X)
    tavern = building("Tavern", -600, 230, 340, 300, 150, "Plaster", front=1, door_y=0)
    chimney("Tavern", -600 - 100, 230 - 100, tavern["wall_top"] - 10, 150)
    hanging_sign("Tavern", tavern["front_x"], 1, 230 + 110, GROUND + 128, 84)
    box("Tavern_Terrace", (-360, 230), (170, 300, 6), "Planks", z0=GROUND, sub="Buildings")
    for i, (tx, ty) in enumerate(((-345, 160), (-345, 300), (-300, 230))):
        table("Tavern_T%d" % i, tx, ty)
    bench("Tavern_BA", -375, 105, 90.0); bench("Tavern_BB", -375, 355, 90.0)
    barrel("Tavern_A", -440, 360); barrel("Tavern_B", -470, 375, 56); barrel("Tavern_C", -445, 390)
    lamp("Tavern_Lamp", -330, 100)
    light("Tavern_DoorLight", (tavern["front_x"] + 30, 230, GROUND + 130), 90.0, 240.0, (255, 150, 70))

    # --- Houses along the lane (+Y)
    h1 = building("HouseA", 90, 900, 210, 190, 110, "Plaster", front=-1, door_y=0, windows=2)
    chimney("HouseA", 90 + 60, 900 + 50, h1["wall_top"] - 10, 110)
    h2 = building("HouseB", -250, 820, 190, 200, 105, "BrickWall", front=1, door_y=0, windows=2)
    chimney("HouseB", -250 - 50, 820 - 50, h2["wall_top"] - 10, 110)
    barrel("HouseA", 10, 850); crate("HouseB", -170, 880, 38, 10)

    # --- Plaza furniture
    for i, a in enumerate((20, 110, 200, 290)):
        r = math.radians(a)
        bench("Plaza_Bench%d" % i, 250 * math.cos(r), 250 * math.sin(r), a + 90.0)
    for i, a in enumerate(range(0, 360, 60)):
        # offset by 15 deg so no lamp post stands exactly on the camera axis (map south) in front of the player
        r = math.radians(a + 15)
        lamp("Plaza_Lamp%d" % i, (PLAZA_R - 25) * math.cos(r), (PLAZA_R - 25) * math.sin(r))
    crate("Plaza_CrateA", 300, -190, 40, 25); crate("Plaza_CrateB", 330, -170, 32, 5); barrel("Plaza_Barrel", 300, -150)

    gate()

    # --- Trees: ring around the village (seeded, so the layout is stable between runs), biased toward +X (screen-up)
    rnd = random.Random(7)
    keep_clear = [(0, 0, 640), (600, 230, 330), (-600, 230, 360), (90, 900, 220), (-250, 820, 220), (0, -700, 150)]
    placed = 0
    attempts = 0
    while placed < 34 and attempts < 4000:
        attempts += 1
        ang = rnd.uniform(0, 2 * math.pi)
        rad = rnd.uniform(850, 3000)
        x, y = rad * math.cos(ang) * 1.0, rad * math.sin(ang)
        if x < -1200 and rnd.random() < 0.7:      # fewer trees behind the camera
            continue
        if any(math.hypot(x - cx, y - cy) < r for cx, cy, r in keep_clear):
            continue
        on_gate_path = abs(x + 20) < 130 and y < -380
        on_lane = abs(x - 60) < 120 and 380 < y < 1200
        if on_gate_path or on_lane:                # keep the paths clear
            continue
        s = rnd.uniform(0.85, 1.25)
        (tree_oak if rnd.random() < 0.55 else tree_pine)("Tree%02d" % placed, x, y, s)
        placed += 1
    log("placed %d trees" % placed)


def reposition_characters():
    # MAP coordinates: the blacksmith stands by his anvil, the elder near the well; the player spawns on the plaza
    spots = {"Blacksmith_NPC": (350.0, 140.0), "Village_Elder": (120.0, -150.0)}
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() in spots:
            x, y = map_to_world(*spots[a.get_actor_label()])
            a.modify(True)    # set_actor_location alone does not dirty the actor's external file, so it would not be saved
            a.set_actor_location(unreal.Vector(x, y, 98.0), False, False)
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_class().get_name() == "PlayerStart":
            x, y = map_to_world(0.0, -300.0)      # south side of the plaza, looking north toward the well
            a.modify(True)
            a.set_actor_location(unreal.Vector(x, y, 92.0), False, False)


def main():
    if unreal.EditorLevelLibrary.get_game_world() is not None:
        raise RuntimeError("Stop Play-In-Editor first.")
    clear_previous()
    make_root()
    build_ground()
    build_village()
    reposition_characters()
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    log("done: %d actors" % count["actors"])


main()
