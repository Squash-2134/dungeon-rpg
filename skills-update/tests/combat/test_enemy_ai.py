from game.combat.actions import BASIC_ACTIONS, ATTACK, DEFEND, use_skill
from game.entities import Enemy, Race, Skill


class FakeRandom:
    """Stands in for the random module and always picks the LAST option."""
    def choice(self, options):
        return options[-1]


def make_enemy(skill=None, mana=10):
    stats = {"health": 30, "mana": mana, "strength": 5, "fortitude": 5,
             "arcane": 3, "wisdom": 2, "speed": 8}
    enemy = Enemy(Race("test", "Test", stats, "none"), 1)
    if skill:
        enemy.learn_skill(skill)
    return enemy


def make_skill(mana_cost=4):
    return Skill("poke", "Poke", "A poke.", mana_cost, 3, "opponent",
                 [{"type": "damage", "power": 50,
                   "attack_stat": "strength", "defence_stat": "fortitude"}])


def test_enemy_always_picks_a_valid_action():
    enemy = make_enemy(make_skill())
    for _ in range(100):
        assert choose(enemy) in [ATTACK, DEFEND, use_skill("poke")]


def test_enemy_uses_the_random_source_it_is_given():
    assert choose(make_enemy(), rng=FakeRandom()) == DEFEND


def test_enemy_picks_both_basic_actions_over_many_tries():
    picked = {choose(make_enemy()) for _ in range(200)}
    assert picked == set(BASIC_ACTIONS)


def test_enemy_can_pick_its_skill_when_it_is_available():
    # FakeRandom picks the last option, and the skill is listed last
    assert choose(make_enemy(make_skill()), rng=FakeRandom()) == use_skill("poke")


def test_enemy_never_picks_a_skill_it_cannot_afford():
    enemy = make_enemy(make_skill(mana_cost=99))
    for _ in range(100):
        assert choose(enemy) in BASIC_ACTIONS


def test_enemy_never_picks_a_skill_on_cooldown():
    enemy = make_enemy(make_skill())
    enemy.start_cooldown("poke", 2)
    for _ in range(100):
        assert choose(enemy) in BASIC_ACTIONS


def choose(enemy, **kwargs):
    from game.combat.enemy_ai import choose_enemy_action
    return choose_enemy_action(enemy, None, **kwargs)
