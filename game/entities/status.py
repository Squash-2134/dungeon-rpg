from dataclasses import dataclass


@dataclass
class StatusEffect:
    """A temporary buff or debuff sitting on a combatant."""
    status_id: str
    name: str
    modifiers: dict         # stat name -> multiplier, e.g. {"strength": 1.5} = +50%
    remaining: int          # rounds left
    fresh: bool = True      # True during the round it was applied

    # "fresh" means the round it was applied in doesn't count against the
    # duration. A status with duration 3 cast in round 1 is active for the rest
    # of round 1, then all of rounds 2, 3 and 4, and wears off at the end of round 4.
