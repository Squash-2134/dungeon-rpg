import pytest

from game.entities import Player, Enemy, Race, PlayerClass, Skill, StatusEffect


def make_race(**overrides):
    stats = {"health": 100, "mana": 50, "strength": 10, "fortitude": 10,
             "arcane": 5, "wisdom": 5, "speed": 5, "luck": 5, "reputation": 5}
    stats.update(overrides)
    return Race("test", "Test", stats, "none")


def make_player(**overrides):
    return Player("Hero", "they", make_race(**overrides),
                  PlayerClass("knight", "Knight", {}, "tree"))


def make_status(status_id="rage", modifiers=None, remaining=3):
    return StatusEffect(status_id, status_id.title(), modifiers or {"strength": 1.5}, remaining)


def test_race_skill_is_known_from_the_start():
    skill = Skill("zap", "Zap", "", 1, 0, "opponent", [])
    race = make_race()
    race.skill = skill
    assert "zap" in Player("Hero", "they", race, PlayerClass("k", "K", {}, "t")).skills
    assert "zap" in Enemy(race, 1).skills


def test_no_race_skill_means_no_skills():
    assert make_player().skills == {}


def test_heal_never_exceeds_max_and_reports_real_amount():
    player = make_player()
    player.current_health = 90
    assert player.heal(25) == 10
    assert player.current_health == 100


def test_spend_mana_rejects_overspending():
    player = make_player()
    player.spend_mana(30)
    assert player.current_mana == 20
    with pytest.raises(ValueError):
        player.spend_mana(21)


def test_buff_raises_battle_stat_but_not_the_real_stat():
    player = make_player()
    player.add_status(make_status(modifiers={"strength": 1.5}))
    assert player.get_battle_stat("strength") == 15
    assert player.get_stat("strength") == 10


def test_debuff_lowers_battle_stat():
    player = make_player()
    player.add_status(make_status(modifiers={"fortitude": 0.75}))
    assert player.get_battle_stat("fortitude") == 8     # 7.5 rounds half up


def test_several_statuses_multiply_together():
    player = make_player()
    player.add_status(make_status("a", {"strength": 2.0}))
    player.add_status(make_status("b", {"strength": 0.5}))
    assert player.get_battle_stat("strength") == 10


def test_battle_stat_never_drops_below_one():
    player = make_player()
    player.add_status(make_status(modifiers={"fortitude": 0.001}))
    assert player.get_battle_stat("fortitude") == 1


def test_same_status_refreshes_instead_of_stacking():
    player = make_player()
    player.add_status(make_status(remaining=1))
    player.add_status(make_status(remaining=3))
    assert len(player.statuses) == 1
    assert player.get_battle_stat("strength") == 15     # 1.5x once, not 2.25x
    assert player.statuses[0].remaining == 3


def test_status_lasts_duration_rounds_after_the_round_it_was_applied():
    player = make_player()
    player.add_status(make_status(remaining=2))
    assert player.end_round() == []                 # end of round 1 (applied): not counted
    assert player.end_round() == []                 # end of round 2: 2 -> 1
    assert [s.name for s in player.end_round()] == ["Rage"]    # end of round 3: wears off
    assert player.statuses == []


def test_cooldown_counts_down_and_clears():
    player = make_player()
    player.start_cooldown("zap", 3)
    player.end_round()
    assert player.cooldowns["zap"] == 2
    player.end_round()
    player.end_round()
    assert "zap" not in player.cooldowns


def test_zero_cooldown_is_never_recorded():
    player = make_player()
    player.start_cooldown("zap", 0)
    assert player.cooldowns == {}


def test_reset_battle_state_clears_everything_temporary():
    player = make_player()
    player.add_status(make_status())
    player.start_cooldown("zap", 3)
    player.reset_battle_state()
    assert player.statuses == [] and player.cooldowns == {}
