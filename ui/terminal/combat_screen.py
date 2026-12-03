from game.combat.actions import ATTACK, DEFEND, use_skill
from game.combat.battle import run_round, start_battle
from game.combat.enemy_ai import choose_enemy_action
from game.combat.events import (
    Attack, Defend, SkillUsed, Damaged, Healed, StatusApplied, StatusExpired, Defeated,
)
from game.combat.skills import skill_unavailable_reason
from ui.terminal.prompts import ask_choice


def describe_modifiers(modifiers):
    """{"strength": 1.5, "fortitude": 0.75} -> "+50% strength, -25% fortitude" """
    parts = []
    for stat, multiplier in modifiers.items():
        percent = round((multiplier - 1) * 100)
        parts.append(f"{percent:+d}% {stat}")
    return ", ".join(parts)


def print_event(event):
    if isinstance(event, Attack):
        note = f" ({event.defender.name} defended, damage halved)" if event.defended else ""
        print(f"{event.attacker.name} attacks {event.defender.name} for {event.damage} damage{note}. "
              f"{event.defender.name}: {event.defender_health}/{event.defender_max_health} HP")
    elif isinstance(event, Defend):
        if event.mana_restored > 0:
            print(f"{event.character.name} braces for impact and restores {event.mana_restored} mana. "
                  f"{event.character.name}: {event.mana_after}/{event.max_mana} MP")
        else:
            print(f"{event.character.name} braces for impact.")
    elif isinstance(event, SkillUsed):
        print(f"{event.user.name} uses {event.skill_name}! "
              f"{event.user.name}: {event.mana_after}/{event.max_mana} MP")
    elif isinstance(event, Damaged):
        note = f" ({event.target.name} defended, damage halved)" if event.defended else ""
        print(f"  {event.target.name} takes {event.damage} damage{note}. "
              f"{event.target.name}: {event.health_after}/{event.max_health} HP")
    elif isinstance(event, Healed):
        print(f"  {event.target.name} recovers {event.amount} HP. "
              f"{event.target.name}: {event.health_after}/{event.max_health} HP")
    elif isinstance(event, StatusApplied):
        print(f"  {event.target.name} is affected by {event.status_name} for {event.duration} rounds "
              f"({describe_modifiers(event.modifiers)})")
    elif isinstance(event, StatusExpired):
        print(f"{event.status_name} wears off {event.target.name}.")
    elif isinstance(event, Defeated):
        print(f"{event.character.name} has been defeated!")


def print_status(player, enemy):
    for fighter in (player, enemy):
        line = (f"  {fighter.name}: {fighter.current_health}/{fighter.get_stat('health')} HP, "
                f"{fighter.current_mana}/{fighter.get_stat('mana')} MP")
        if fighter.statuses:
            line += "  [" + ", ".join(f"{s.name}: {s.remaining}" for s in fighter.statuses) + "]"
        print(line)


def ask_player_action(player):
    """Show the action menu. Skills that can't be used right now are still listed
    (so you can see why), but choosing one just asks again."""
    entries = [("Attack", ATTACK, None), ("Defend", DEFEND, None)]
    for skill in player.skills.values():
        reason = skill_unavailable_reason(player, skill)
        label = f"{skill.name} ({skill.mana_cost} MP)"
        if reason:
            label += f"  [{reason}]"
        entries.append((label, use_skill(skill.skill_id), reason))

    while True:
        index = ask_choice("Choose your action:", [label for label, _, _ in entries])
        _, action, reason = entries[index]
        if reason is None:
            return action
        print(f"You can't use that right now: {reason}.")


def play_battle(player, enemy):
    """Run a whole fight, asking the player for an action every round.
    Returns True if the player won, False if they lost."""
    start_battle(player, enemy)
    print(f"\nCombat Start: {player.name} vs {enemy.name}")

    round_number = 1
    while player.is_alive() and enemy.is_alive():
        print(f"\n--- Round {round_number} ---")
        print_status(player, enemy)

        player_action = ask_player_action(player)
        enemy_action = choose_enemy_action(enemy, player)

        print()
        for event in run_round(player, enemy, player_action, enemy_action):
            print_event(event)
        round_number += 1

    won = player.is_alive()
    print(f"\n{'Victory!' if won else 'Game over...'}")
    return won
