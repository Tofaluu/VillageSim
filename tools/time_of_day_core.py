"""
Runs INSIDE the editor (via tools/run_ue_python.py). Sets the time of day by moving the single sun, HD2D_SunLight.
Normally invoked through the wrapper:   python tools/set_time_of_day.py 17.5      (hour 0-24, decimals allowed)

Model: the sun's elevation follows a sine over the day (0 deg at 06:00 and 18:00, 70 deg at noon, negative at night);
yaw keeps the sun in the back half of the sky (so sprite shadows face the camera); intensity, colour and the sky light fade near the horizon and at night.
Stationary-light/atmosphere changes are editor-world actors, so the level is saved afterwards.
"""
import math
import os

import unreal

HOUR_FILE = os.path.join(unreal.Paths.project_saved_dir(), "time_of_day.txt")
NOON_ELEVATION = 70.0
DAY_SUN = 6.0
NIGHT_SUN = 0.0       # the atmosphere sun is switched off below the horizon
DAY_SKY, NIGHT_SKY = 1.5, 0.12
DAY_EXPOSURE_BIAS, NIGHT_EXPOSURE_BIAS = 1.0, -2.8   # auto-exposure would otherwise re-brighten the night to daylight levels


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def lerp(a, b, t):
    return a + (b - a) * t


def main():
    hour = float(open(HOUR_FILE).read().strip()) % 24.0
    elev = NOON_ELEVATION * math.sin(math.pi * (hour - 6.0) / 12.0)
    yaw = 180.0 - max(-60.0, min(60.0, (hour - 12.0) * 10.0))  # back half of the sky: shadows fall toward the camera (VillageWorldDirector::YawForHour)

    sun = sky = None
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == "HD2D_SunLight":
            sun = a
        elif a.get_actor_label() == "HD2D_SkyLight":
            sky = a
    if sun is None:
        raise RuntimeError("HD2D_SunLight not found (run tools/setup_hd2d_environment.py)")

    night = elev < -3.0
    if night:
        # below the horizon the "sun" becomes a dim blue moon on the opposite side of the sky, so the village
        # is not pitch black outside the lamp pools; it is not an atmosphere sun, so the sky itself stays dark
        pitch, yaw_used = -clamp(-elev, 15.0, 60.0), yaw + 180.0
        intensity, colour = 0.25, unreal.LinearColor(0.5, 0.6, 1.0, 1.0)
    else:
        day = clamp((elev + 3.0) / 15.0, 0.0, 1.0)         # ~0.2 at the horizon (golden hour), 1.0 above ~12 deg
        warm = clamp(1.0 - elev / 25.0, 0.0, 1.0)         # 1 at the horizon, 0 high in the sky
        pitch, yaw_used = -elev, yaw
        intensity = lerp(2.0, DAY_SUN, day) if elev < 12.0 else DAY_SUN
        colour = unreal.LinearColor(1.0, lerp(0.95, 0.55, warm), lerp(0.85, 0.30, warm), 1.0)

    sun.modify(True)
    sun.set_actor_rotation(unreal.Rotator(roll=0.0, pitch=pitch, yaw=yaw_used), False)
    sc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    sc.set_editor_property("intensity", intensity)
    sc.set_editor_property("light_color", unreal.Color(r=int(colour.r * 255), g=int(colour.g * 255), b=int(colour.b * 255), a=255))
    sc.set_editor_property("atmosphere_sun_light", not night)
    if sky is not None:
        sky.modify(True)
        sky.get_component_by_class(unreal.SkyLightComponent).set_editor_property("intensity", lerp(NIGHT_SKY, DAY_SKY, clamp(0.25 + elev / 30.0, 0.0, 1.0)))
        sky.get_component_by_class(unreal.SkyLightComponent).recapture_sky()
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if a.get_actor_label() == "HD2D_PostProcessVolume":
            a.modify(True)
            ps = a.get_editor_property("settings")
            ps.set_editor_property("override_auto_exposure_bias", True)
            ps.set_editor_property("auto_exposure_bias", lerp(NIGHT_EXPOSURE_BIAS, DAY_EXPOSURE_BIAS, clamp((elev + 6.0) / 20.0, 0.0, 1.0)))
            a.set_editor_property("settings", ps)
    unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
    unreal.log("[time-of-day] %05.2f h -> %s elevation %.1f deg, yaw %.0f, intensity %.2f" % (hour, "moon" if night else "sun", elev, yaw_used, intensity))


main()
