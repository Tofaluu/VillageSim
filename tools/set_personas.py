"""
Sets the LLM persona text on the placed NPCs (Persona property of VillageCharacter) and saves the level.
    python tools/run_ue_python.py tools/set_personas.py
"""
import unreal

import json
import os

# Single source of truth shared with tools/eval_npc.py
with open(os.path.join(unreal.Paths.project_dir(), "tools", "personas.json"), encoding="utf-8") as f:
    _P = json.load(f)
with open(os.path.join(unreal.Paths.project_dir(), "data", "life.json"), encoding="utf-8") as f:
    _V = json.load(f)["villagers"]
PERSONAS = {k: (v["entity"], _V[v["entity"]]["name"], v["persona"]) for k, v in _P.items()}

for a in unreal.EditorLevelLibrary.get_all_level_actors():
    label = a.get_actor_label()
    if label in PERSONAS and a.get_class().get_name() == "VillageCharacter":
        entity, name, persona = PERSONAS[label]
        a.modify(True)
        a.set_editor_property("entity_id", entity)
        a.set_editor_property("display_name", name)
        a.set_editor_property("persona", persona)
        unreal.log("[personas] set %s -> %s" % (label, name))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
