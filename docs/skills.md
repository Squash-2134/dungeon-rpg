# Skills and perks

## Terms
- **Skill**: an active ability the character chooses as their action in a round. Costs mana and has a cooldown.
- **Perk**: a passive ability. NOT BUILT YET. Not always combat related and doesn't always use mana, which is why it is kept separate from skills.
- **Status**: a temporary buff or debuff on a character during one fight.

## How skills work (as built)
- Each round a character picks one action: Attack, Defend, or a Skill.
- A skill can be used if the character knows it, it is off cooldown, and they have enough mana.
- Skills are not only attacks. A skill is a list of effects: damage, heal, or apply a status. New effect types can be added later.
- Cooldown N: after using the skill it can be used again N rounds later.
- Status duration N: lasts N full rounds after the round it was applied (plus the rest of that round).
- Using the same status again refreshes it rather than stacking. Different statuses multiply together.
- Statuses can only change strength, fortitude, arcane, wisdom and speed (not health or mana).
- A defending target takes half damage from skills too. Self-targeted skills ignore Defend.
- Cooldowns and statuses are cleared at the start of every fight.
- Every way of getting a skill ends at `learn_skill()` on the character.

## Where skills come from
- **Race skill**: given at the start, unique to each race. Enemy races have one too.
- **Class skill tree** (NOT BUILT YET): unique to each class. Nodes can be skills, perks, stat increases or other boosts (e.g. extra belt slot).
- Open to other sources (ideas: trainers, skill books, learning from defeated enemies, gear that grants a skill, boss rewards).

## Skill data format (data/skills.json)
- `name`, `description`, `mana_cost`, `cooldown`
- `target`: `"opponent"` or `"self"`
- `effects`: list of
  - `{"type": "damage", "power": 120, "attack_stat": "strength", "defence_stat": "fortitude"}`
  - `{"type": "heal", "percent_max_health": 25}`
  - `{"type": "apply_status", "status_id": "...", "name": "...", "duration": 3, "modifiers": {"strength": 1.5}}`
  (a modifier of 1.5 means +50%, 0.75 means -25%)

## Open questions
- Are any race abilities perks rather than skills? (Human Adaptability and Elf Nature's Blessing could be passive.)
- How should race skills scale so they don't feel repetitive? (ideas: milestone upgrades that change behaviour, tree nodes that modify them)
- Should there be a cap on how many skills can be used in a fight?
