from game.entities.combatant import Combatant
from game.stats import PLAYER_STATS, SPENDABLE_STATS


class Player(Combatant):
    def __init__(self, name, pronouns, race, player_class):
        super().__init__(race)
        self.name = name
        self.pronouns = pronouns
        self.player_class = player_class
        self.level = 1

        self.stat_points = 10
        self.allocated_stat_points = {stat: 0 for stat in PLAYER_STATS}

        self.unlocked_nodes = set() # Skill tree to fill out later
        self.gear = {} # Gear to fill out later

        self.current_health = self.get_stat("health")
        self.current_mana = self.get_stat("mana")

    def get_stat(self, stat_name):
        return self.race.base_stats[stat_name] + self.allocated_stat_points[stat_name]

    def get_gear_bonus(self, stat_name):
        return 0

    def spend_points(self, stat_name, amount):
        if stat_name not in SPENDABLE_STATS:
            raise ValueError(f"Can't spend points on: {stat_name}")
        if amount < 1 or amount > self.stat_points:
            raise ValueError("Not enough stat points")
        self.allocated_stat_points[stat_name] += amount
        self.stat_points -= amount
