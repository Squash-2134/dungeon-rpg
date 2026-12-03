from dataclasses import dataclass


@dataclass
class Attack:
    attacker: object
    defender: object
    damage: int
    defender_health: int # health left AFTER the hit
    defender_max_health: int
    defended: bool = False  # True if the defender was defending (damage halved)


@dataclass
class Defend:
    character: object
    mana_restored: int  # how much mana was ACTUALLY gained (0 if already full)
    mana_after: int
    max_mana: int


@dataclass
class SkillUsed:
    user: object
    skill_name: str
    mana_cost: int
    mana_after: int
    max_mana: int


@dataclass
class Damaged:
    """Damage dealt by a skill's damage effect (basic attacks use Attack)."""
    target: object
    damage: int
    health_after: int
    max_health: int
    defended: bool = False


@dataclass
class Healed:
    target: object
    amount: int         # how much was ACTUALLY restored
    health_after: int
    max_health: int


@dataclass
class StatusApplied:
    target: object
    status_name: str
    modifiers: dict
    duration: int


@dataclass
class StatusExpired:
    target: object
    status_name: str


@dataclass
class Defeated:
    character: object
