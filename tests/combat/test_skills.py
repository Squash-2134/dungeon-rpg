import pytest

from game.combat.actions import ATTACK, DEFEND, use_skill
from game.combat.battle import run_round, start_battle
from game.combat.events import (
    SkillUsed, Damaged, Healed, StatusApplied, StatusExpired, Defeated, Attack,
)
from game.combat.skills import resolve_skill, skill_unavailable_reason
from game.entities import Player, Enemy, Race, PlayerClass, Skill, StatusEffect


# ---------- helpers ----------

def make_race(**overrides):
    stats = {"health": 100, "mana": 50, "strength": 10, "fortitude": 10,
             "arcane": 5, "wisdom": 5, "speed": 5, "luck": 5, "reputation": 5}
    stats.update(overrides)
    return Race("test", "Test", stats, "none")


def make_player(**overrides):
    return Player("Hero", "they", make_race(**overrides),
                  PlayerClass("knight", "Knight", {}, "tree"))


def make_enemy(**overrides):
    return Enemy(make_race(**overrides), 1)


def skill(skill_id="zap", mana_cost=5, cooldown=3, target="opponent", effects=None):
    return Skill(skill_id, skill_id.title(), "", mana_cost, cooldown, target, effects or [])


DAMAGE = {"type": "damage", "power": 200, "attack_stat": "strength", "defence_stat": "fortitude"}
HEAL = {"type": "heal", "percent_max_health": 25}


def status_effect(status_id="rage", duration=3, **modifiers):
    return {"type": "apply_status", "status_id": status_id, "name": status_id.title(),
            "duration": duration, "modifiers": modifiers}


def with_skill(character, **kwargs):
    s = skill(**kwargs)
    character.learn_skill(s)
    return s


# ---------- mana and cooldowns ----------

def test_using_a_skill_spends_mana_and_starts_the_cooldown():
    player, enemy = make_player(), make_enemy()
    with_skill(player, mana_cost=12, cooldown=3, effects=[DAMAGE])
    events = run_round(player, enemy, use_skill("zap"), DEFEND)
    assert isinstance(events[0], SkillUsed)
    assert player.current_mana == 38
    assert player.cooldowns["zap"] == 2         # 3, then ticked once at the end of the round


def test_cannot_use_a_skill_without_enough_mana():
    player = make_player()
    zap = with_skill(player, mana_cost=60)
    assert skill_unavailable_reason(player, zap) == "needs 60 MP"
    with pytest.raises(ValueError):
        run_round(player, make_enemy(), use_skill("zap"), ATTACK)


def test_cooldown_blocks_the_skill_then_releases_it():
    player, enemy = make_player(), make_enemy()
    zap = with_skill(player, mana_cost=1, cooldown=3, effects=[DAMAGE])
    run_round(player, enemy, use_skill("zap"), DEFEND)              # round 1: used
    assert skill_unavailable_reason(player, zap) is not None        # round 2: blocked
    run_round(player, enemy, DEFEND, DEFEND)
    assert skill_unavailable_reason(player, zap) is not None        # round 3: blocked
    run_round(player, enemy, DEFEND, DEFEND)
    assert skill_unavailable_reason(player, zap) is None            # round 4: ready again


def test_using_a_skill_on_cooldown_is_rejected():
    player, enemy = make_player(), make_enemy()
    with_skill(player, mana_cost=1, cooldown=3, effects=[DAMAGE])
    run_round(player, enemy, use_skill("zap"), DEFEND)
    with pytest.raises(ValueError):
        run_round(player, enemy, use_skill("zap"), DEFEND)


def test_unknown_skill_is_rejected():
    with pytest.raises(ValueError):
        run_round(make_player(), make_enemy(), use_skill("fireball"), ATTACK)


def test_a_bad_action_means_nobody_acts():
    player, enemy = make_player(), make_enemy()
    with_skill(player, mana_cost=5, effects=[DAMAGE])
    with pytest.raises(ValueError):
        run_round(player, enemy, use_skill("zap"), "dance")     # enemy's choice is invalid
    assert player.current_mana == 50                            # player's skill was NOT used
    assert enemy.current_health == 100


def test_new_battle_clears_cooldowns_and_statuses():
    player, enemy = make_player(), make_enemy()
    with_skill(player, mana_cost=1, cooldown=5, effects=[status_effect(strength=2.0)])
    run_round(player, enemy, use_skill("zap"), DEFEND)
    start_battle(player, enemy)
    assert player.cooldowns == {} and enemy.statuses == [] and player.statuses == []


# ---------- damage skills ----------

def test_damage_skill_hurts_the_target():
    player, enemy = make_player(speed=10), make_enemy()
    with_skill(player, effects=[DAMAGE])
    events = run_round(player, enemy, use_skill("zap"), DEFEND)
    damaged = [e for e in events if isinstance(e, Damaged)][0]
    assert damaged.target is enemy
    assert enemy.current_health == 100 - damaged.damage
    assert damaged.damage >= 4                                  # power 200 hits hard


def test_defending_halves_skill_damage():
    player, enemy = make_player(), make_enemy()
    zap = with_skill(player, effects=[DAMAGE])
    full = resolve_skill(player, enemy, zap, target_defending=False)[1].damage
    player.cooldowns.clear()
    player.current_mana = 50
    half = resolve_skill(player, enemy, zap, target_defending=True)[1].damage
    assert 9 <= full <= 11          # 11.6 * (0.85 to 1.00), floored
    assert 4 <= half <= 5           # the same, halved
    assert half < full


def test_killing_blow_from_a_skill_adds_defeated():
    player, enemy = make_player(), make_enemy(health=1)
    zap = with_skill(player, effects=[DAMAGE])
    events = resolve_skill(player, enemy, zap)
    assert isinstance(events[-1], Defeated)
    assert enemy.current_health == 0


def test_effects_stop_once_the_target_is_defeated():
    player, enemy = make_player(), make_enemy(health=1)
    zap = with_skill(player, effects=[DAMAGE, status_effect(strength=0.5)])
    events = resolve_skill(player, enemy, zap)
    assert not any(isinstance(e, StatusApplied) for e in events)


# ---------- heals ----------

def test_heal_restores_a_percentage_of_max_health():
    player, enemy = make_player(), make_enemy()
    with_skill(player, target="self", effects=[HEAL])
    player.current_health = 40
    events = run_round(player, enemy, use_skill("zap"), DEFEND)
    healed = [e for e in events if isinstance(e, Healed)][0]
    assert healed.amount == 25
    assert player.current_health == 65


def test_heal_reports_only_what_was_really_restored():
    player = make_player()
    heal_skill = with_skill(player, target="self", effects=[HEAL])
    player.current_health = 90
    healed = resolve_skill(player, make_enemy(), heal_skill)[1]
    assert healed.amount == 10
    assert player.current_health == 100


def test_self_skills_ignore_the_opponent_defending():
    player, enemy = make_player(), make_enemy()
    with_skill(player, target="self", effects=[status_effect(strength=1.5)])
    events = run_round(player, enemy, use_skill("zap"), DEFEND)
    applied = [e for e in events if isinstance(e, StatusApplied)][0]
    assert applied.target is player


# ---------- buffs and debuffs ----------

def test_buff_skill_changes_the_users_battle_stat():
    player, enemy = make_player(), make_enemy()
    with_skill(player, target="self", effects=[status_effect(strength=1.5)])
    run_round(player, enemy, use_skill("zap"), DEFEND)
    assert player.get_battle_stat("strength") == 15
    assert enemy.get_battle_stat("strength") == 10


def test_debuff_skill_changes_the_opponents_battle_stat():
    player, enemy = make_player(), make_enemy()
    with_skill(player, target="opponent", effects=[status_effect(strength=0.5)])
    run_round(player, enemy, use_skill("zap"), DEFEND)
    assert enemy.get_battle_stat("strength") == 5
    assert player.get_battle_stat("strength") == 10


def test_status_wears_off_after_its_duration_with_an_event():
    player, enemy = make_player(), make_enemy()
    with_skill(player, target="self", cooldown=9, effects=[status_effect(duration=2, strength=1.5)])
    run_round(player, enemy, use_skill("zap"), DEFEND)                # round 1: applied
    run_round(player, enemy, DEFEND, DEFEND)                          # round 2
    assert player.get_battle_stat("strength") == 15
    events = run_round(player, enemy, DEFEND, DEFEND)                 # round 3: wears off
    assert any(isinstance(e, StatusExpired) for e in events)
    assert player.get_battle_stat("strength") == 10


def test_speed_buff_changes_who_goes_first():
    player, enemy = make_player(speed=5), make_enemy(speed=8)
    assert run_round(player, enemy, ATTACK, ATTACK)[0].attacker is enemy    # enemy is faster

    player.add_status(StatusEffect("haste", "Haste", {"speed": 2.0}, 3))     # 5 -> 10
    assert run_round(player, enemy, ATTACK, ATTACK)[0].attacker is player   # now the player is


def test_buffed_strength_raises_basic_attack_damage():
    # Equal speed means the player acts first, so events[0] is the player's attack.
    # 10 strength vs 10 fortitude does 3-4 damage. 30 strength does 7-9.
    normal = run_round(make_player(), make_enemy(), ATTACK, ATTACK)[0]
    assert 3 <= normal.damage <= 4

    buffed_player = make_player()
    buffed_player.add_status(StatusEffect("rage", "Rage", {"strength": 3.0}, 3))
    buffed = run_round(buffed_player, make_enemy(), ATTACK, ATTACK)[0]
    assert 7 <= buffed.damage <= 9


def test_unknown_effect_type_is_reported_clearly():
    player = make_player()
    broken = with_skill(player, effects=[{"type": "explode"}])
    with pytest.raises(ValueError, match="unknown effect type"):
        resolve_skill(player, make_enemy(), broken)
