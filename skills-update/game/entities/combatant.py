from game.mathutil import round_half_up


class Combatant:
    """Everything a Player and an Enemy have in common: health, mana, skills,
    cooldowns and temporary effects. Player and Enemy build on top of this."""

    def __init__(self, race):
        self.race = race
        self.skills = {}        # skill_id -> Skill
        self.cooldowns = {}     # skill_id -> rounds still blocked
        self.statuses = []      # active buffs/debuffs (StatusEffect objects)

        if race.skill is not None:      # every race starts with its race skill
            self.learn_skill(race.skill)

    # ----- stats -----
    def get_stat(self, stat_name):
        """The 'real' stat. Player and Enemy each work this out their own way."""
        raise NotImplementedError

    def get_battle_stat(self, stat_name):
        """The stat as it is RIGHT NOW in a fight: the normal stat with every
        active buff and debuff applied. Never drops below 1."""
        value = self.get_stat(stat_name)
        for status in self.statuses:
            value *= status.modifiers.get(stat_name, 1.0)
        return max(1, round_half_up(value))

    # ----- health and mana -----
    def is_alive(self):
        return self.current_health > 0

    def take_damage(self, amount):
        self.current_health = max(0, self.current_health - amount)

    def heal(self, amount):
        """Restore health (never above max). Returns how much was ACTUALLY restored."""
        before = self.current_health
        self.current_health = min(self.get_stat("health"), self.current_health + amount)
        return self.current_health - before

    def restore_mana(self, amount):
        self.current_mana = min(self.get_stat("mana"), self.current_mana + amount)

    def spend_mana(self, amount):
        if amount > self.current_mana:
            raise ValueError(f"{self.name} doesn't have enough mana")
        self.current_mana -= amount

    # ----- skills -----
    def learn_skill(self, skill):
        """The ONE way a skill gets added. Race, skill tree, books, rewards...
        will all come through here."""
        self.skills[skill.skill_id] = skill

    def start_cooldown(self, skill_id, rounds):
        if rounds > 0:
            self.cooldowns[skill_id] = rounds

    # ----- statuses -----
    def add_status(self, status):
        """Add a buff/debuff. Getting the same one again REFRESHES it instead of stacking."""
        self.statuses = [s for s in self.statuses if s.status_id != status.status_id]
        self.statuses.append(status)

    # ----- the fight's clock -----
    def reset_battle_state(self):
        """Called at the start of every fight so nothing carries over."""
        self.cooldowns = {}
        self.statuses = []

    def end_round(self):
        """Tick cooldowns and statuses down by one round.
        Returns the list of statuses that just wore off."""
        for skill_id in list(self.cooldowns):
            self.cooldowns[skill_id] -= 1
            if self.cooldowns[skill_id] <= 0:
                del self.cooldowns[skill_id]

        expired = []
        for status in list(self.statuses):
            if status.fresh:
                status.fresh = False
            else:
                status.remaining -= 1
                if status.remaining <= 0:
                    self.statuses.remove(status)
                    expired.append(status)
        return expired
