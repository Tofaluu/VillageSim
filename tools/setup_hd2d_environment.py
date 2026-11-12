"""
Setup complete HD-2D lighting, volumetric atmosphere, and tilt-shift camera
in the current Unreal Editor level.
Run via: python tools/run_ue_python.py tools/setup_hd2d_environment.py
"""

import unreal

def log(msg):
    unreal.log(f"[HD2D-Environment] {msg}")

def get_or_spawn_actor(actor_class, label, location=unreal.Vector(0, 0, 0), rotation=unreal.Rotator(0, 0, 0)):
    subsystem = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in subsystem.get_all_level_actors():
        if a.get_actor_label() == label:
            return a
    actor = subsystem.spawn_actor_from_class(actor_class, location, rotation)
    actor.set_actor_label(label)
    return actor

def setup_lighting_and_atmosphere():
    log("Setting up HD-2D Lighting and Atmosphere...")

    # 1. Directional Light (Warm Sun)
    sun = get_or_spawn_actor(unreal.DirectionalLight, "HD2D_SunLight", rotation=unreal.Rotator(-40.0, 45.0, 0.0))
    sun_comp = sun.get_component_by_class(unreal.DirectionalLightComponent)
    if sun_comp:
        sun_comp.set_intensity(6.0)
        sun_comp.set_light_color(unreal.LinearColor(1.0, 0.95, 0.85)) # Warm sunlight
        sun_comp.set_editor_property("cast_shadows", True)
        sun_comp.set_editor_property("cast_volumetric_shadow", True)
        sun_comp.set_editor_property("atmosphere_sun_light", True)

    # 2. SkyAtmosphere
    get_or_spawn_actor(unreal.SkyAtmosphere, "HD2D_SkyAtmosphere")

    # 3. SkyLight (Lumen bounce reflection)
    sky = get_or_spawn_actor(unreal.SkyLight, "HD2D_SkyLight")
    sky_comp = sky.get_component_by_class(unreal.SkyLightComponent)
    if sky_comp:
        sky_comp.set_editor_property("real_time_capture", True)
        sky_comp.set_intensity(1.5)

    # 4. Volumetric Fog (God rays & atmospheric depth)
    fog = get_or_spawn_actor(unreal.ExponentialHeightFog, "HD2D_ExponentialFog")
    fog_comp = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
    if fog_comp:
        fog_comp.set_fog_density(0.015)
        fog_comp.set_fog_height_falloff(0.05)
        fog_comp.set_volumetric_fog(True)
        fog_comp.set_volumetric_fog_scattering_distribution(0.35)

    # 5. Post Process Volume (Tilt-shift, bloom, JRPG color grading)
    ppv = get_or_spawn_actor(unreal.PostProcessVolume, "HD2D_PostProcessVolume")
    ppv.set_editor_property("unbound", True)
    pp_settings = ppv.get_editor_property("settings")

    # Enable Bloom for lantern and highlight glow
    pp_settings.set_editor_property("override_bloom_intensity", True)
    pp_settings.set_editor_property("bloom_intensity", 1.25)

    # Tilt-shift depth of field for macro "miniature world" HD-2D aesthetic
    pp_settings.set_editor_property("override_depth_of_field_focal_distance", True)
    pp_settings.set_editor_property("depth_of_field_focal_distance", 2100.0) # Matches VillageCharacter's camera boom (TargetArmLength)
    pp_settings.set_editor_property("override_depth_of_field_fstop", True)
    pp_settings.set_editor_property("depth_of_field_fstop", 2.0)

    # JRPG Color Grading (Warm contrast)
    pp_settings.set_editor_property("override_color_saturation", True)
    pp_settings.set_editor_property("color_saturation", unreal.Vector4(1.1, 1.05, 1.0, 1.0))

    ppv.set_editor_property("settings", pp_settings)
    log("HD-2D Environment lighting, volumetric fog, and tilt-shift successfully configured!")

if __name__ == "__main__":
    setup_lighting_and_atmosphere()
