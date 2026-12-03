# imports
import json
from game.entities import Race, PlayerClass, Skill

def load_skills(filepath):
    """
    function to load skill data from a JSON file
    returns a dict of skill_id -> Skill
    """
    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)

    skills = {}
    for skill_id, info in data.items():
        skills[skill_id] = Skill(
            skill_id = skill_id,
            name = info["name"],
            description = info["description"],
            mana_cost = info["mana_cost"],
            cooldown = info["cooldown"],
            target = info["target"],
            effects = info["effects"]
        )
    return skills

def load_races(filepath, section, skills=None):
    """
    function to load race data from a JSON file
    section means which category of race to load, e.g. "player_races" or "regular_enemy_races"
    skills is the dict from load_skills. If given, each race is linked to its actual Skill
    """
    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)

    races = {}
    for race_id, info in data[section].items():
        skill = None
        if skills is not None:
            if info["skill"] not in skills:
                raise ValueError(f"Race '{race_id}' uses unknown skill '{info['skill']}'")
            skill = skills[info["skill"]]

        races[race_id] = Race(
            race_id = race_id,
            name = info["name"],
            base_stats = info["stats"],
            skill_id = info["skill"],
            skill = skill
        )
    return races

def load_classes(filepath):
    """
    function to load class data from a JSON file
    returns a dict of class_id -> PlayerClass
    """
    with open(filepath, "r", encoding="utf-8") as file:
        data = json.load(file)

    classes = {}
    for class_id, info in data.items():
        classes[class_id] = PlayerClass(
            class_id = class_id,
            name = info["name"],
            growth_rate = info["growth_rate"],
            skill_tree = info["skill_tree"]
        )
    return classes
