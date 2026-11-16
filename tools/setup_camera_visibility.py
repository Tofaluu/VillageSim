"""B4: upgrade the world master and tag existing structural actors without rebuilding the village."""
import os
import sys
import unreal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_village_assets import add_camera_fade

if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world() is not None:
    raise RuntimeError("End PIE before updating rendering assets")
add_camera_fade(unreal.load_asset('/Game/Art/Materials/M_HD2D_World'))
actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
names = [str(t)[9:] for a in actors for t in a.tags if str(t).startswith('interior:')]
count = 0
for a in actors:
    label = a.get_actor_label()
    if not str(a.get_folder_path()).startswith('Village/Buildings') or label.endswith(('_Floor','_Foundation','_Step')):
        continue
    name = next((n for n in names if label.startswith(n + '_')), None)
    if name:
        tag = unreal.Name('occluder:' + name)
        if tag not in a.tags:
            a.modify()
            a.set_editor_property('tags', list(a.tags) + [tag])
        count += 1
unreal.EditorLoadingAndSavingUtils.save_current_level()
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print('B4 tagged %d shell actors across %d buildings' % (count,len(names)))
