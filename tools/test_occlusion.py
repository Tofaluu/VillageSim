"""B4: behind/front/beside every house, observed through rendered-component state in PIE. Protects the owner's save."""
import json
import os
import re
import sys
import time

import test_in_engine as te


def probe():
    text = te.ue('''import unreal, json
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_game_world()
out = {}
for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.StaticMeshActor):
    tags = [str(t) for t in a.tags]
    for t in tags:
        if t.startswith('occluder:'):
            c = a.static_mesh_component
            values = []
            for i in range(c.get_num_materials()):
                m = c.get_material(i)
                values.append(m.get_scalar_parameter_value('CameraOpacity') if isinstance(m, unreal.MaterialInstanceDynamic) else 1.0)
            out.setdefault(t[9:], []).append([values, str(c.get_collision_enabled()), c.cast_shadow])
print('OCCLUSION=' + json.dumps(out))
''')
    m = re.search(r'OCCLUSION=(\{.*\})', text)
    return json.loads(m.group(1)) if m else {}


@te.locked_suite
def main():
    text = te.ue('''import unreal, json
out = {}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    for t in a.tags:
        if str(t).startswith('interior:'):
            o,e = a.get_actor_bounds(False)
            out[str(t)[9:]] = [o.x-e.x,o.x+e.x,o.y-e.y,o.y+e.y]
print('FLOORS=' + json.dumps(out))
''')
    m = re.search(r'FLOORS=(\{.*\})', text)
    floors = json.loads(m.group(1)) if m else {}
    run = te.Run()
    te.backup_user_save()
    try:
        te.ue("import unreal; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_begin_play()")
        time.sleep(7)
        initial = probe()
        run.check('B4 every building has fadeable shell geometry', len(floors) >= 4 and set(initial) == set(floors), str(sorted(initial)))
        for name, (x0,x1,y0,y1) in sorted(floors.items()):
            for position, x, y in [('behind',x1+100,(y0+y1)/2), ('beside',(x0+x1)/2,y1+250), ('front',x0-160,(y0+y1)/2)]:
                te.console('village.TeleportPlayer %s %s' % (x,y))
                time.sleep(2)
                now = probe()
                values = [v for row in now.get(name, []) for v in row[0]]
                faded = bool(values) and max(values) <= 0.2
                opaque = bool(values) and min(values) >= 0.999
                unchanged = all([row[1:] for row in now.get(n, [])] == [row[1:] for row in rows] for n,rows in initial.items())
                run.check('B4 %s %s: visibility and physical walls' % (name,position),
                          (faded if position == 'behind' else opaque) and unchanged,
                          'opacity %s; collision/shadows unchanged %s' % (sorted(set(values)),unchanged))
                if '--screenshots' in sys.argv and position == 'behind':
                    path = os.path.join(te.ROOT, 'Saved', 'eval', 'b4_behind_%s.png' % name)
                    te.ue("import unreal; unreal.AutomationLibrary.take_high_res_screenshot(1280,720,%r)" % path)
                    time.sleep(2)
    finally:
        te.end_pie_and_restore()
    bad = [r for r in run.results if not r[1]]
    print('%d/%d occlusion checks passed' % (len(run.results)-len(bad),len(run.results)))
    return int(bool(bad))


if __name__ == '__main__':
    raise SystemExit(main())
