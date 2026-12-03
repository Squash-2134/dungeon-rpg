from dataclasses import dataclass

from game.combat.skills import skill_unavailable_reason


@dataclass(frozen=True)
class Action:
    """One choice a character makes in a round.
    kind is "attack", "defend" or "skill". For a skill, skill_id says which one.
    (frozen=True means it can't be changed after creation, so it is safe to
    compare with == and keep in sets.)"""
    kind: str
    skill_id: str = None


ATTACK = Action("attack")
DEFEND = Action("defend")
BASIC_ACTIONS = (ATTACK, DEFEND)


def use_skill(skill_id):
    return Action("skill", skill_id)


def available_actions(character):
    """Every action this character could legally pick right now."""
    actions = list(BASIC_ACTIONS)
    for skill in character.skills.values():
        if skill_unavailable_reason(character, skill) is None:
            actions.append(use_skill(skill.skill_id))
    return actions
