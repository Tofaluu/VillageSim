"""Import the generated WAVs with tools/run_ue_python.py while PIE is stopped."""
from pathlib import Path

import unreal


source = Path(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir())) / "DialogueAudio"
files = [source / (name + ".wav") for name in ("TextBlip", "Grunt", "Chuckle", "Sigh", "Gasp")]
if not all(path.is_file() for path in files):
    raise RuntimeError("Run tools/synth_dialogue_audio.py first")

tasks = []
for path in files:
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(path))
    task.set_editor_property("destination_path", "/Game/Audio")
    task.set_editor_property("automated", True)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("save", True)
    tasks.append(task)

unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for task in tasks:
    if not any(isinstance(asset, unreal.SoundWave) for asset in task.get_objects()):
        raise RuntimeError("Failed to import " + task.get_editor_property("filename"))
print("Imported and saved all five dialogue sounds")
