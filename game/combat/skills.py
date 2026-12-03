"""Using skills in combat.

A skill is a list of EFFECTS. Each effect is a small dict with a "type", and
every type has a handler function below. To invent a brand new kind of effect
(drain mana, poison, cleanse...), write one handler and add it to
EFFECT_HANDLERS. Nothing else has to change.

Effect types:
  damage        {"type": "damage", "power": 120,
                 "attack_stat": "strength", "defence_stat": "fortitude"}
  heal          {"type": "heal", "percent_max_health": 25}
  apply_status  {"type": "apply_status", "status_id": "berserk", "name": "Berserk",
                 "duration": 3, "modifiers": {"strength": 1.5}}
"""
from game.combat.balance import DEFEND_DAMAGE_MULTIPLIER
from game.combat.damage import calculate_damage
from game.combat.events import SkillUsed, Damaged, Healed, StatusApplied, Defeated
from game.entities.status import StatusEffect
from game.mathutil import round_half_up


def skill_unavailable_reason(user, skill):
    """Return None if the skill can be used right now, otherwise a short reason."""
    if skill.skill_id not in user.skills:
        return "not known"
    remaining = user.cooldowns.get(skill.skill_id, 0)
    if remaining > 0:
        return f"{remaining} round{'s' if remaining != 1 else ''} of cooldown left"
    if user.current_mana < skill.mana_cost:
        return f"needs {skill.mana_cost} MP"
    return None


# ---------- effect handlers ----------
# Each one receives the effect dict, who used the skill, who is on the receiving
# end, and whether that receiver is defending. Each returns a list of events.

def _damage_effect(effect, user, target, target_defending):
    modifier = DEFEND_DAMAGE_MULTIPLIER if target_defending else 1.0
    damage = calculate_damage(
        user.level,
        effect["power"],
        user.get_battle_stat(effect["attack_stat"]),
        target.get_battle_stat(effect["defence_stat"]),
        modifier=modifier,
    )
    target.take_damage(damage)
    return [Damaged(target, damage, target.current_health,
                    target.get_stat("health"), defended=target_defending)]


def _heal_effect(effect, user, target, target_defending):
    max_health = target.get_stat("health")
    amount = round_half_up(max_health * effect["percent_max_health"] / 100)
    restored = target.heal(amount)
    return [Healed(target, restored, target.current_health, max_health)]


def _status_effect(effect, user, target, target_defending):
    status = StatusEffect(
        status_id=effect["status_id"],
        name=effect["name"],
        modifiers=dict(effect["modifiers"]),
        remaining=effect["duration"],
    )
    target.add_status(status)
    return [StatusApplied(target, status.name, status.modifiers, effect["duration"])]


EFFECT_HANDLERS = {
    "damage": _damage_effect,
    "heal": _heal_effect,
    "apply_status": _status_effect,
}


def resolve_skill(user, target, skill, target_defending=False):
    """Use a skill: pay the mana, start the cooldown, run every effect.
    `target` is the other fighter. Returns the list of events."""
    reason = skill_unavailable_reason(user, skill)
    if reason:
        raise ValueError(f"{user.name} can't use {skill.name}: {reason}")

    user.spend_mana(skill.mana_cost)
    user.start_cooldown(skill.skill_id, skill.cooldown)
    events = [SkillUsed(user, skill.name, skill.mana_cost,
                        user.current_mana, user.get_stat("mana"))]

    recipient = user if skill.target == "self" else target
    for effect in skill.effects:
        handler = EFFECT_HANDLERS.get(effect["type"])
        if handler is None:
            raise ValueError(f"Skill {skill.skill_id} has unknown effect type: {effect['type']}")
        events += handler(effect, user, recipient,
                          target_defending and recipient is target)
        if not recipient.is_alive():
            break               # no point applying more effects to someone who is down

    if recipient is not user and not recipient.is_alive():
        events.append(Defeated(recipient))
    return events
