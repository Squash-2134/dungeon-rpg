import random

from game.combat.actions import available_actions


def choose_enemy_action(enemy, player, rng=random):
    """Pick the enemy's action for this round.

    For now it picks randomly from everything it is allowed to do right now
    (Attack, Defend, and any skill that is off cooldown and affordable).
    Later this is where the scoring formula goes.
    Notice that it is given the player's STATE (health, mana, skills...) but
    NOT the action the player picked this round, because enemies can't see that.
    rng can be swapped for a fake in tests so the result is predictable.
    """
    return rng.choice(available_actions(enemy))
