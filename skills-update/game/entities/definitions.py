from dataclasses import dataclass


@dataclass
class Skill:
    """An active ability a character can choose to use in combat."""
    skill_id: str
    name: str
    description: str
    mana_cost: int
    cooldown: int       # rounds before it can be used again
    target: str         # "opponent" or "self"
    effects: list       # list of effect dicts (see game/combat/skills.py)


@dataclass
class Race:
    race_id: str
    name: str
    base_stats: dict
    skill_id: str
    skill: Skill = None     # the actual Skill; filled in by load_races when skills are loaded

# Named PlayerClass to avoid confusion with Python's own "class" keyword
@dataclass
class PlayerClass:
    class_id: str
    name: str
    growth_rate: dict  # stat name -> rate name (e.g. "Fast")
    skill_tree: str
