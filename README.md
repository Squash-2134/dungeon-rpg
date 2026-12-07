# dungeon-rpg

A solo, turn-based dungeon RPG written in Python. The player creates a character (race, class, spent stat points), then fights through a tower of dungeon floors, returning to a town between runs. It is being built in small steps, **terminal first**, with a graphical version planned once the terminal game is complete.

<!-- Add: setting / story / lore, and the game's name if it differs from the repo name. -->

## Status

| Area | State |
|---|---|
| Character creation (name, pronouns, race, class, 10 stat points, profile + confirm) | Built (terminal) |
| Combat: attack, defend, skills, cooldowns, mana, buffs/debuffs, speed order | Built, playable in the terminal |
| Enemy decisions | Placeholder: picks randomly from what it is allowed to do |
| Skills and statuses, data-driven | Built (`data/skills.json`) |
| Level-ups and class growth rates | Not built (growth rates are stored but unused) |
| Class skill trees, perks | Not built |
| Starting loadout, gear, items, consumables | Not built |
| Enemy level scaling, ranks, bosses | Not built (designed, see below) |
| Town, dungeon floors and rooms | Not built |
| Save / load | Not built |
| Graphical UI | Not started |
| `main.py` (game entry point) | Stub. Use the scripts below to try things. |

## Running it

Developed on Python 3.13. The only dependency is `pytest` (for tests); there is no `requirements.txt` yet. Run everything from the project root.

```
python scripts/demo_character_creation.py   # create a character in the terminal
python scripts/demo_combat.py               # play a fight (Hero the Knight vs a Goblin)
python scripts/demo_class_race.py           # print the loaded races and classes
python -m pytest                            # run the tests
```

If `pip.exe` is blocked on your machine, use `python -m pip install pytest` and `python -m pytest`.

## Game design

### Characters and stats

- **Combat stats** (players and enemies): Health, Mana, Strength, Fortitude, Arcane, Wisdom, Speed.
  Strength and Fortitude are physical attack and defence; Arcane and Wisdom are their magical equivalents.
- **World stats** (player only): Luck and Reputation, which don't affect combat directly. Reputation is earned in play, so it can't be spent on.
- A **race** gives base stats and one race skill. A **class** gives a growth rate per combat stat and a skill tree.
- At creation the player gets **10 stat points** to spend (before gear) and picks pronouns (He / She / Neutral, stored as `he` / `she` / `they`, used only for text).
- The creation flow in full: name, pronouns, race (details shown, confirm), class (growth rates and skill tree shown, confirm), spend points, view the full profile (`stat: value (+gear)`, skills, loadout), confirm or start again.

### Progression (designed, not built)

- Each class gives every combat stat a growth rate: fast, medium or slow. The rate decides how much a point put into that stat is worth.
- The player earns stat points each level to spend. Every 5 or 10 levels (undecided) all stats also rise by a fixed amount (likely 2 to 5) as general growth.
- The points spent in each stat are tracked, so returns can **diminish** at set ranges.
- The **class skill tree** starts with its first node unlocked, as an initial boost. Nodes are not only skills: they can be passive or active skills, stat increases, or other boosts such as an extra belt slot, and not all are combat related.
- Each class also assigns a **starting loadout** (gear and items) from three options.

### Combat (as built)

Full details of skills, statuses and the skill data format are in [`docs/skills.md`](docs/skills.md).

- Each round, both sides pick one action: **Attack**, **Defend** or a **Skill**.
- The faster combatant acts first. A speed tie goes to the player. Anyone knocked out earlier in the round doesn't act.
- **Defend** halves the damage taken that round (including from skills) and restores 10% of max mana.
- A **skill** is a list of effects: damage, heal, or apply a status. It costs mana and has a cooldown. New effect types can be added later.
- A **status** is a temporary buff or debuff that multiplies strength, fortitude, arcane, wisdom or speed. Reapplying refreshes rather than stacks.
- Damage uses a Pokemon-inspired formula (level, skill power, attack against defence, random variance of 0.85 to 1.00, and a modifier slot reserved for crits and type effectiveness). Basic attacks have power 50.
- Cooldowns and statuses reset at the start of every fight.
- Enemies can see the player's state, but never the action the player chose this round.

### Enemies (designed, mostly not built)

Full rules are in [`docs/enemies.md`](docs/enemies.md). In short:

- Every enemy has race base stats that scale with level, at least one skill, and a scoring formula that weighs things like both sides' HP. The weights vary by floor, rank and race. (The scoring formula is not built; enemies currently choose randomly.)
- **Regular enemies** appear on every floor in their rooms, have the lowest stats, one skill and the simplest scoring.
- **Mini bosses** appear every 5th floor that isn't a multiple of 10, in a room that must be cleared to advance. They are upgraded regular enemies (for example "Chief Orc"), with 2 to 4 skills depending on floor.
- **Zone bosses** guard the final floor of each zone and must be cleared to advance. They are their own named races with the highest stats and 3 to 6 skills.
- **Secret bosses** (secondary goal) are optional, unlocked through side quests, and introduce combat concepts the player meets nowhere else.
- Higher-ranked enemies learn the player's skills and loadout earlier: regular enemies from floor 70, mini bosses from floor 55, zone bosses from the start. Mini and zone bosses carry a consumable from floor 35 and floor 30 respectively.
- A **zone** is every 10 floors. Each has a theme and adds more rooms per floor.

### The world (planned)

- **Town:** several buildings the player can visit in any order, each with its own purpose.
- **Dungeon:** the player enters a specific floor, clears its rooms, and finds the room leading to the next floor.

<!-- Add: the town buildings and what each does, room types, items and economy, quests. -->

## Project structure

```
data/        Game content as JSON: races, classes, skills (enemies, items, floors later)
docs/        Design notes: class_and_race, enemies, player, skills
game/        Game rules and data. Never prints and never asks for input.
  entities/    definitions.py (Race, PlayerClass), combatant.py (shared base), player.py, enemy.py, status.py
  combat/      battle.py (rounds), actions.py, skills.py, damage.py, enemy_ai.py, events.py, balance.py
  data_loader.py, paths.py, stats.py (stat name groups), mathutil.py
ui/terminal/ Everything the player sees and types: prompts, creation flow, combat screen
scripts/     Runnable demos
tests/       pytest tests, mirroring game/
```

### Design rules

- **Dependencies go one way:** `ui` imports `game`, never the reverse. `game/` has no `print()` or `input()`. Combat returns a list of **events** (Attack, Defend, Defeated, and so on) and the UI decides how to show them. This is what makes the move to a graphical UI cheap.
- **Content lives in data, not code.** Races, classes and skills are JSON, and balance numbers are collected in `game/combat/balance.py`, so tuning rarely needs code changes.
- **Rules belong to the objects they act on** (for example `player.spend_points`), and shared behaviour lives in `Combatant`.
- **Tests don't depend on the real data**, so rebalancing can't break them.

### Planned growth

Added one step at a time, only when needed: `progression/` (level-ups, growth formulas), `items/`, `world/` (`town/` and `dungeon/`), `state/` (a single game-state object plus save/load), `ui/gui/` after the terminal game is complete, and `data/` files for enemies, items and floors. `main.py` will become the game entry point.

## Open questions

- How often do all stats get the general growth boost: every 5 or 10 levels?
- Are any race abilities really perks (passive) rather than skills? (Human Adaptability and Elf Nature's Blessing are candidates.)
- How should race skills scale so they don't feel repetitive? (Ideas: milestone upgrades that change behaviour, skill tree nodes that modify them.)
- Should there be a cap on how many skills can be used in one fight?
- Where else can skills come from? (Ideas: trainers, skill books, learning from defeated enemies, gear, boss rewards.)

<!-- Add: current roadmap / next step. -->