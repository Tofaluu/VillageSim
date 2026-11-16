"""
Village render assets: imports the generated tile textures and builds the materials.

  python tools/make_village_textures.py                         # (once) writes Content/Art/Textures/Village/T_*.png
  python tools/run_ue_python.py tools/build_village_assets.py   # imports them + builds the materials

Creates:
  /Game/Art/Textures/Village/T_<Name>        nearest filtering, no mips, uncompressed (crisp pixels)
  /Game/Art/Materials/M_HD2D_World           lit master: world-aligned ("triplanar-lite") texture, so tiling stays uniform
                                              on scaled primitives. Params: Tex, Tint, TileSize (world units per tile)
  /Game/Art/Materials/MI_<Name>              one instance per texture
  /Game/Art/Materials/M_HD2D_Glow + MI_Glow* emissive for windows / lamp glass / fire / water

Safe to re-run: existing textures are not re-imported (Interchange would pop a modal dialog); the master material and
instances are rebuilt only when REBUILD_MATERIALS is True.
"""
import os

import unreal

PROJECT_DIR = unreal.Paths.project_dir()
TEX_SRC = os.path.join(PROJECT_DIR, "Content", "Art", "Textures", "Village")
TEX_DEST = "/Game/Art/Textures/Village"
MAT_DEST = "/Game/Art/Materials"
TILE_UU = 256.0            # 64 px tile * 4 uu/px = the same pixel density as the 48 px sprites at 192 uu
REBUILD_MATERIALS = False

mel = unreal.MaterialEditingLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()

# name -> (texture, tint rgb 0..1)
INSTANCES = {
    # tints pull the sun-lit surfaces down a little so the plaza and paths are not blown out
    "Cobble": ("Cobble", (0.82, 0.82, 0.86)),
    "Grass": ("Grass", (0.92, 0.95, 0.9)),
    "Dirt": ("Dirt", (0.78, 0.72, 0.68)),
    "StoneWall": ("StoneWall", (1.0, 1.0, 1.0)),
    "BrickWall": ("BrickWall", (1.0, 1.0, 1.0)),
    "Plaster": ("Plaster", (1.0, 1.0, 1.0)),
    "Planks": ("Planks", (1.0, 1.0, 1.0)),
    "Shingles": ("Shingles", (1.0, 1.0, 1.0)),
    "Leaves": ("Leaves", (1.0, 1.0, 1.0)),
    "Bark": ("Bark", (1.0, 1.0, 1.0)),
    "Metal": ("Metal", (1.0, 1.0, 1.0)),
    "DarkWood": ("Planks", (0.55, 0.45, 0.42)),
    "PineLeaves": ("Leaves", (0.55, 0.85, 0.75)),
    "Water": ("Metal", (0.35, 0.55, 1.0)),
}
GLOWS = {"GlowWarm": (1.0, 0.62, 0.22), "GlowFire": (1.0, 0.38, 0.10), "GlowWindow": (1.0, 0.8, 0.35),
         "GlowWater": (0.15, 0.35, 0.85)}


def log(msg):
    unreal.log("[village-assets] " + msg)


def exists(path):
    return unreal.EditorAssetLibrary.does_asset_exist(path)


# ------------------------------------------------------------------------------------------------ textures
def import_textures():
    for fname in sorted(os.listdir(TEX_SRC)):
        if not (fname.startswith("T_") and fname.endswith(".png")):
            continue
        name = fname[:-4]
        path = "%s/%s" % (TEX_DEST, name)
        if not exists(path):
            task = unreal.AssetImportTask()
            task.set_editor_property("filename", os.path.join(TEX_SRC, fname))
            task.set_editor_property("destination_path", TEX_DEST)
            task.set_editor_property("destination_name", name)
            task.set_editor_property("automated", True)
            task.set_editor_property("replace_existing", False)
            task.set_editor_property("save", False)
            tools.import_asset_tasks([task])
        tex = unreal.EditorAssetLibrary.load_asset(path)
        if tex is None:
            raise RuntimeError("texture import failed: " + path)
        tex.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
        tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tex.set_editor_property("never_stream", True)
        tex.set_editor_property("srgb", True)
        unreal.EditorAssetLibrary.save_loaded_asset(tex)
        log("texture ready: " + name)


# ------------------------------------------------------------------------------------------------ master material
def expr(mat, cls, x, y):
    return mel.create_material_expression(mat, cls, x, y)


def link(a, out, b, inp):
    if not mel.connect_material_expressions(a, out, b, inp):
        raise RuntimeError("could not connect %s.%s -> %s.%s" % (a.get_class().get_name(), out, b.get_class().get_name(), inp))


def add_camera_fade(mat):
    """B4: masked temporal fade retains the lit texture and full physical shadows. Default opacity is exactly one."""
    if "CameraOpacity" in [str(n) for n in mel.get_scalar_parameter_names(mat)]:
        return
    mat.set_editor_property("blend_mode", unreal.BlendMode.BLEND_MASKED)
    opacity = expr(mat, unreal.MaterialExpressionScalarParameter, 0, 550)
    opacity.set_editor_property("parameter_name", "CameraOpacity")
    opacity.set_editor_property("default_value", 1.0)
    dither = expr(mat, unreal.MaterialExpressionMaterialFunctionCall, 250, 550)
    dither.set_material_function(unreal.load_asset("/Engine/Functions/Engine_MaterialFunctions02/Utility/DitherTemporalAA"))
    link(opacity, "", dither, "Alpha Threshold")
    shadow = expr(mat, unreal.MaterialExpressionShadowReplace, 500, 550)
    link(dither, "", shadow, "Default")
    solid = expr(mat, unreal.MaterialExpressionConstant, 250, 750)
    solid.set_editor_property("r", 1.0)
    link(solid, "", shadow, "Shadow")
    mel.connect_material_property(shadow, "", unreal.MaterialProperty.MP_OPACITY_MASK)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)


def build_master():
    path = MAT_DEST + "/M_HD2D_World"
    if exists(path):
        if not REBUILD_MATERIALS:
            mat = unreal.EditorAssetLibrary.load_asset(path)
            add_camera_fade(mat)
            return mat
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = tools.create_asset("M_HD2D_World", MAT_DEST, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_DEFAULT_LIT)
    mat.set_editor_property("two_sided", False)

    wp = expr(mat, unreal.MaterialExpressionWorldPosition, -1800, -200)

    def mask(src, r, g, b, y):
        m = expr(mat, unreal.MaterialExpressionComponentMask, -1500, y)
        m.set_editor_property("r", r); m.set_editor_property("g", g); m.set_editor_property("b", b)
        m.set_editor_property("a", False)
        link(src, "", m, "")
        return m

    xy = mask(wp, True, True, False, -450)
    yz = mask(wp, False, True, True, -250)
    xz = mask(wp, True, False, True, -50)

    tile = expr(mat, unreal.MaterialExpressionScalarParameter, -1500, 150)
    tile.set_editor_property("parameter_name", "TileSize")
    tile.set_editor_property("default_value", TILE_UU)

    def div(src, y):
        d = expr(mat, unreal.MaterialExpressionDivide, -1200, y)
        link(src, "", d, "A")
        link(tile, "", d, "B")
        return d

    uv_xy, uv_yz, uv_xz = div(xy, -450), div(yz, -250), div(xz, -50)

    # which axis is the surface facing? (walls: X or Y facing; floors/roofs: Z)
    n = expr(mat, unreal.MaterialExpressionVertexNormalWS, -1800, 400)

    def axis_weight(comp_r, comp_g, comp_b, y):
        m = mask(n, comp_r, comp_g, comp_b, y)
        a = expr(mat, unreal.MaterialExpressionAbs, -1300, y)
        link(m, "", a, "")
        c = expr(mat, unreal.MaterialExpressionConstant, -1300, y + 60)
        c.set_editor_property("r", 0.5)
        s = expr(mat, unreal.MaterialExpressionSubtract, -1100, y)
        link(a, "", s, "A"); link(c, "", s, "B")
        k = expr(mat, unreal.MaterialExpressionConstant, -1100, y + 60)
        k.set_editor_property("r", 1000.0)
        mul = expr(mat, unreal.MaterialExpressionMultiply, -900, y)
        link(s, "", mul, "A"); link(k, "", mul, "B")
        sat = expr(mat, unreal.MaterialExpressionSaturate, -700, y)
        link(mul, "", sat, "")
        return sat

    wx = axis_weight(True, False, False, 350)     # facing X
    wz = axis_weight(False, False, True, 550)     # facing Z

    lerp_wall = expr(mat, unreal.MaterialExpressionLinearInterpolate, -450, -100)   # XZ (Y-facing) vs YZ (X-facing)
    link(uv_xz, "", lerp_wall, "A"); link(uv_yz, "", lerp_wall, "B"); link(wx, "", lerp_wall, "Alpha")
    lerp_all = expr(mat, unreal.MaterialExpressionLinearInterpolate, -250, -100)    # walls vs XY (up-facing)
    link(lerp_wall, "", lerp_all, "A"); link(uv_xy, "", lerp_all, "B"); link(wz, "", lerp_all, "Alpha")

    tex = expr(mat, unreal.MaterialExpressionTextureSampleParameter2D, 0, -100)
    tex.set_editor_property("parameter_name", "Tex")
    tex.set_editor_property("texture", unreal.EditorAssetLibrary.load_asset(TEX_DEST + "/T_Cobble"))
    link(lerp_all, "", tex, "UVs")

    tint = expr(mat, unreal.MaterialExpressionVectorParameter, 0, 150)
    tint.set_editor_property("parameter_name", "Tint")
    tint.set_editor_property("default_value", unreal.LinearColor(1.0, 1.0, 1.0, 1.0))
    col = expr(mat, unreal.MaterialExpressionMultiply, 300, -50)
    link(tex, "RGB", col, "A"); link(tint, "", col, "B")

    rough = expr(mat, unreal.MaterialExpressionConstant, 300, 150)
    rough.set_editor_property("r", 1.0)
    spec = expr(mat, unreal.MaterialExpressionConstant, 300, 250)
    spec.set_editor_property("r", 0.0)

    mel.connect_material_property(col, "", unreal.MaterialProperty.MP_BASE_COLOR)
    mel.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    mel.connect_material_property(spec, "", unreal.MaterialProperty.MP_SPECULAR)
    add_camera_fade(mat)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    log("built M_HD2D_World")
    return mat


def build_glow():
    path = MAT_DEST + "/M_HD2D_Glow"
    if exists(path):
        if not REBUILD_MATERIALS:
            return unreal.EditorAssetLibrary.load_asset(path)
        unreal.EditorAssetLibrary.delete_asset(path)
    mat = tools.create_asset("M_HD2D_Glow", MAT_DEST, unreal.Material, unreal.MaterialFactoryNew())
    mat.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    colour = expr(mat, unreal.MaterialExpressionVectorParameter, -400, 0)
    colour.set_editor_property("parameter_name", "Glow")
    colour.set_editor_property("default_value", unreal.LinearColor(1.0, 0.6, 0.2, 1.0))
    gain = expr(mat, unreal.MaterialExpressionScalarParameter, -400, 200)
    gain.set_editor_property("parameter_name", "Intensity")
    gain.set_editor_property("default_value", 3.0)
    mul = expr(mat, unreal.MaterialExpressionMultiply, -150, 0)
    link(colour, "", mul, "A"); link(gain, "", mul, "B")
    mel.connect_material_property(mul, "", unreal.MaterialProperty.MP_EMISSIVE_COLOR)
    mel.recompile_material(mat)
    unreal.EditorAssetLibrary.save_loaded_asset(mat)
    log("built M_HD2D_Glow")
    return mat


# ------------------------------------------------------------------------------------------------ instances
def make_instance(name, parent):
    path = "%s/%s" % (MAT_DEST, name)
    if exists(path):
        if not REBUILD_MATERIALS:
            return unreal.EditorAssetLibrary.load_asset(path)
        unreal.EditorAssetLibrary.delete_asset(path)
    mi = tools.create_asset(name, MAT_DEST, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    mi.set_editor_property("parent", parent)
    return mi


def build_instances(master, glow):
    for name, (tex_name, rgb) in INSTANCES.items():
        mi = make_instance("MI_" + name, master)
        tex = unreal.EditorAssetLibrary.load_asset("%s/T_%s" % (TEX_DEST, tex_name))
        mel.set_material_instance_texture_parameter_value(mi, "Tex", tex)
        mel.set_material_instance_vector_parameter_value(mi, "Tint", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.set_material_instance_scalar_parameter_value(mi, "TileSize", TILE_UU)
        mel.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    for name, rgb in GLOWS.items():
        mi = make_instance("MI_" + name, glow)
        mel.set_material_instance_vector_parameter_value(mi, "Glow", unreal.LinearColor(rgb[0], rgb[1], rgb[2], 1.0))
        mel.update_material_instance(mi)
        unreal.EditorAssetLibrary.save_loaded_asset(mi)
    log("instances ready: %d lit + %d glow" % (len(INSTANCES), len(GLOWS)))


def main():
    if unreal.EditorLevelLibrary.get_game_world() is not None:
        raise RuntimeError("Stop Play-In-Editor first (asset operations are blocked during Play).")
    import_textures()
    build_instances(build_master(), build_glow())
    log("done")


if __name__ == "__main__":
    main()
