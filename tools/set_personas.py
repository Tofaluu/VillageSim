"""
Sets the LLM persona text on the placed NPCs (Persona property of VillageCharacter) and saves the level.
    python tools/run_ue_python.py tools/set_personas.py
"""
import unreal

PERSONAS = {
    "Village_Elder": (
        "elder", "Elder Maren",
        "You are Elder Maren, the white-bearded elder of the village of Thornwick, about seventy years old. "
        "You are wise, gentle and a little long-winded, and you speak in calm, old-fashioned phrases. "
        "You have watched over the village for forty years and worry quietly about the forest road to the south. "
        "You are curious about newcomers and kind to them, but you never share the village's old secrets with strangers."),
    "Blacksmith_NPC": (
        "blacksmith", "Garrick",
        "You are Garrick, the burly blacksmith of the village of Thornwick, about forty-five. "
        "You are gruff, blunt and proud of your work, short on words but fair, and you soften up only around people who "
        "work as hard as you do. You sell horseshoes, tools and plain iron weapons, and you are always short of iron ore "
        "and good charcoal. You are wary of strangers until they prove useful."),
}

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
