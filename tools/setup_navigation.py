"""
Runs INSIDE the editor (python tools/run_ue_python.py tools/setup_navigation.py). Idempotent.

 * adds one NavMeshBoundsVolume over the village (NPCs walk on the generated navmesh),
 * makes the sun and the sky light Movable so the village clock can drive them at runtime (VillageWorldDirector),
 * saves the level.
"""
import unreal

actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
all_actors = actors.get_all_level_actors()

# --- navigation ---------------------------------------------------------------------------------------------------
vol = next((a for a in all_actors if a.get_class().get_name() == "NavMeshBoundsVolume"), None)
if vol is None:
    vol = actors.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 0))
    vol.set_actor_label("Village_NavBounds")
    unreal.log("[nav] spawned NavMeshBoundsVolume")
vol.set_actor_location(unreal.Vector(0, 0, 100), False, False)
vol.set_actor_scale3d(unreal.Vector(20, 20, 6))    # default brush is 200 uu: ~4000 x 4000 x 1200 around the village
try:
    vol.set_editor_property("is_spatially_loaded", False)   # World Partition: always loaded
except Exception as e:
    unreal.log_warning("[nav] could not mark the volume as always loaded: %s" % e)
unreal.log("[nav] bounds volume at %s scale %s" % (vol.get_actor_location(), vol.get_actor_scale3d()))

# --- movable sun and sky -----------------------------------------------------------------------------------------------
for a in all_actors:
    if a.get_actor_label() in ("HD2D_SunLight", "HD2D_SkyLight"):
        root = a.get_editor_property("root_component")
        root.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        unreal.log("[sky] %s -> movable" % a.get_actor_label())

unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
unreal.log("[nav] done")
