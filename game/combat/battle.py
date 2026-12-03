from game.combat.actions import Action, ATTACK, DEFEND
from game.combat.balance import (
    BASIC_ATTACK_POWER, DEFEND_DAMAGE_MULTIPLIER, DEFEND_MANA_PERCENT,
)
from game.combat.damage import calculate_damage
from game.combat.events import Attack, Defend, Defeated, StatusExpired
from game.combat.skills import resolve_skill, skill_unavailable_reason
from game.mathutil import round_half_up


def start_battle(player, enemy):
    """Call once at the start of every fight: clears leftover cooldowns and effects."""
    player.reset_battle_state()
    enemy.reset_battle_state()


def resolve_attack(attacker, defender, defending=False):
    """One basic attack. Returns the events it caused.
    defending=True means the defender chose Defend this round."""
    modifier = DEFEND_DAMAGE_MULTIPLIER if defending else 1.0
    damage = calculate_damage(
        attacker.level,
        BASIC_ATTACK_POWER,
        attacker.get_battle_stat("strength"),
        defender.get_battle_stat("fortitude"),
        modifier=modifier,
    )
    defender.take_damage(damage)

    events = [Attack(attacker, defender, damage,
                     defender.current_health, defender.get_stat("health"),
                     defended=defending)]
    if not defender.is_alive():
        events.append(Defeated(defender))
    return events


def resolve_defend(character):
    """Defend: restore a percentage of max mana. (The damage reduction is
    applied when someone attacks, since it only matters then.)"""
    max_mana = character.get_stat("mana")
    amount = round_half_up(max_mana * DEFEND_MANA_PERCENT)

    mana_before = character.current_mana
    character.restore_mana(amount)
    gained = character.current_mana - mana_before

    return [Defend(character, gained, character.current_mana, max_mana)]


def _check_action(actor, action):
    """Raise ValueError if this action can't be done. Runs BEFORE anyone acts,
    so a bad choice never leaves the round half-played."""
    if not isinstance(action, Action) or action.kind not in ("attack", "defend", "skill"):
        raise ValueError(f"Unknown action: {action}")
    if action.kind == "skill":
        skill = actor.skills.get(action.skill_id)
        if skill is None:
            raise ValueError(f"{actor.name} doesn't know the skill: {action.skill_id}")
        reason = skill_unavailable_reason(actor, skill)
        if reason:
            raise ValueError(f"{actor.name} can't use {skill.name}: {reason}")


def run_round(player, enemy, player_action, enemy_action):
    """Play ONE round. Both sides have already chosen an action.
    Returns the list of events from this round."""
    _check_action(player, player_action)
    _check_action(enemy, enemy_action)

    # Each turn is (who acts, who they're facing, their action, the other's action)
    player_turn = (player, enemy, player_action, enemy_action)
    enemy_turn = (enemy, player, enemy_action, player_action)

    # Faster combatant acts first; a tie goes to the player
    if player.get_battle_stat("speed") >= enemy.get_battle_stat("speed"):
        turns = [player_turn, enemy_turn]
    else:
        turns = [enemy_turn, player_turn]

    events = []
    for actor, target, actor_action, target_action in turns:
        if not actor.is_alive():
            continue    # knocked out earlier this round, so they don't get to act

        # Defend counts for the WHOLE round, even if the actor is faster
        target_defending = (target_action == DEFEND)

        if actor_action == ATTACK:
            events += resolve_attack(actor, target, defending=target_defending)
        elif actor_action == DEFEND:
            events += resolve_defend(actor)
        else:
            skill = actor.skills[actor_action.skill_id]
            events += resolve_skill(actor, target, skill, target_defending)

    # End of round: cooldowns and effects tick down (only if the fight goes on)
    if player.is_alive() and enemy.is_alive():
        for fighter in (player, enemy):
            for status in fighter.end_round():
                events.append(StatusExpired(fighter, status.name))
    return events
