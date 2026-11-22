"""Import the generated pixel UI from Saved/VillageUI with PIE stopped."""
from pathlib import Path

import unreal

project = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()))
target = "/Game/Art/UI"
source = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())) / "VillageUI"
textures = sorted(source.glob("*.png"))
if not (source / "Frame.png").exists():
    raise RuntimeError("Run tools/generate_village_ui.py first")

factory = unreal.FontFileImportFactory()
factory.set_editor_property("batch_create_font_asset", unreal.BatchCreateFontAsset.NO)
files = textures + [project / "Content/Art/UI/PixelOperator8.ttf"]
tasks = []
for path in files:
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(path))
    task.set_editor_property("destination_path", target)
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    if path.suffix == ".ttf":
        task.set_editor_property("factory", factory)
    tasks.append(task)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

for task in tasks:
    assets = task.get_objects()
    if not assets:
        raise RuntimeError("Import returned no assets: " + task.get_editor_property("filename"))
    for asset in assets:
        if isinstance(asset, unreal.Texture2D):
            asset.set_editor_property("filter", unreal.TextureFilter.TF_NEAREST)
            asset.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
            asset.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
            asset.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
            asset.set_editor_property("never_stream", True)
        if isinstance(asset, unreal.FontFace):
            asset.set_editor_property("hinting", unreal.FontHinting.MONOCHROME)
            asset.set_editor_property("loading_policy", unreal.FontLoadingPolicy.INLINE)
        unreal.EditorAssetLibrary.save_loaded_asset(asset)
        print(asset.get_class().get_name(), asset.get_path_name())
