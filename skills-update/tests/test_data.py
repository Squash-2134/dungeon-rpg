from game.combat.skills import EFFECT_HANDLERS
from game.paths import RACES_PATH, CLASSES_PATH, SKILLS_PATH
from game.data_loader import load_races, load_classes, load_skills
from game.stats import COMBAT_STATS, WORLD_STATS, MODIFIABLE_STATS

VALID_GROWTH_RATES = {"Slow", "Medium", "Fast"}
VALID_TARGETS = {"opponent", "self"}


def test_player_races_have_every_stat():
    races = load_races(RACES_PATH, "player_races")
    for race_id, race in races.items():
        for stat in COMBAT_STATS + WORLD_STATS:
            assert stat in race.base_stats, f"{race_id} is missing {stat}"


def test_enemy_races_have_every_combat_stat():
    races = load_races(RACES_PATH, "regular_enemy_races")
    for race_id, race in races.items():
        for stat in COMBAT_STATS:
            assert stat in race.base_stats, f"{race_id} is missing {stat}"


def test_classes_have_a_growth_rate_for_every_combat_stat():
    classes = load_classes(CLASSES_PATH)
    for class_id, player_class in classes.items():
        for stat in COMBAT_STATS:
            assert stat in player_class.growth_rate, f"{class_id} is missing {stat}"


def test_growth_rates_are_valid_names():
    classes = load_classes(CLASSES_PATH)
    for class_id, player_class in classes.items():
        for stat, rate in player_class.growth_rate.items():
            assert rate in VALID_GROWTH_RATES, f"{class_id}/{stat} has bad rate '{rate}'"


# ---------- skills ----------

def test_every_skill_has_sensible_basics():
    for skill_id, skill in load_skills(SKILLS_PATH).items():
        assert skill.target in VALID_TARGETS, f"{skill_id} has bad target '{skill.target}'"
        assert skill.mana_cost >= 0, f"{skill_id} has negative mana cost"
        assert skill.cooldown >= 0, f"{skill_id} has negative cooldown"
        assert skill.effects, f"{skill_id} does nothing (no effects)"


def test_every_skill_effect_is_well_formed():
    for skill_id, skill in load_skills(SKILLS_PATH).items():
        for effect in skill.effects:
            kind = effect["type"]
            assert kind in EFFECT_HANDLERS, f"{skill_id} has unknown effect type '{kind}'"
            if kind == "damage":
                assert effect["power"] > 0, f"{skill_id}: damage power must be positive"
                assert effect["attack_stat"] in COMBAT_STATS, f"{skill_id}: bad attack_stat"
                assert effect["defence_stat"] in COMBAT_STATS, f"{skill_id}: bad defence_stat"
            if kind == "heal":
                assert effect["percent_max_health"] > 0, f"{skill_id}: heal must be positive"
            if kind == "apply_status":
                assert effect["duration"] >= 1, f"{skill_id}: status duration must be at least 1"
                assert effect["modifiers"], f"{skill_id}: status changes nothing"
                for stat, multiplier in effect["modifiers"].items():
                    assert stat in MODIFIABLE_STATS, f"{skill_id}: can't modify '{stat}'"
                    assert multiplier > 0, f"{skill_id}: multiplier for {stat} must be positive"


def test_every_race_skill_exists():
    skills = load_skills(SKILLS_PATH)
    for section in ("player_races", "regular_enemy_races"):
        # load_races raises an error if a race names a skill that isn't in skills.json
        for race_id, race in load_races(RACES_PATH, section, skills).items():
            assert race.skill is not None, f"{race_id} has no skill"


def test_every_race_can_afford_its_own_skill():
    skills = load_skills(SKILLS_PATH)
    for section in ("player_races", "regular_enemy_races"):
        for race_id, race in load_races(RACES_PATH, section, skills).items():
            assert race.base_stats["mana"] >= race.skill.mana_cost, \
                f"{race_id} has {race.base_stats['mana']} mana but {race.skill.name} costs {race.skill.mana_cost}"
