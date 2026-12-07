# dungeon-rpg

A solo, turn-based dungeon RPG written in Python. The player creates a character (race, class, spent stat points), then fights through a tower of dungeon floors, returning to a town between runs. It is being built in small steps, **terminal first**, with a graphical version planned once the terminal game is complete.

> **Early development.** Character creation and combat are playable in the terminal. Everything else (levelling, skill trees, items, the town and the dungeon itself) is designed or planned but not built. See [Status](#status).

## Contents

- [What it looks like](#what-it-looks-like)
- [Status](#status)
- [Getting started](#getting-started)
- [The game](#the-game)
- [Design](#design)
- [Code structure](#code-structure)
- [Known issues](#known-issues)
- [Roadmap](#roadmap)
- [Open questions](#open-questions)
- [Not yet designed](#not-yet-designed)
- [Documentation](#documentation)

## What it looks like

Part of a real fight from `python scripts/demo_combat.py` (trimmed). Each round the player picks an action, and skills show their cost and cooldown.

```text
--- Round 1 ---
  Hero: 100/100 HP, 50/50 MP
  Goblin: 30/30 HP, 10/10 MP
Choose your action:
  1. Attack
  2. Defend
  3. Adaptability (10 MP)
> 3

Goblin uses Sneak Attack! Goblin: 6/10 MP
  Hero takes 4 damage. Hero: 96/100 HP
Hero uses Adaptability! Hero: 40/50 MP
  Goblin is affected by Outread for 3 rounds (-25% strength)

--- Round 2 ---
  Hero: 96/100 HP, 40/50 MP
  Goblin: 30/30 HP, 6/10 MP  [Outread: 3]
Choose your action:
  1. Attack
  2. Defend
  3. Adaptability (10 MP)  [3 rounds of cooldown left]
> 2

Goblin attacks Hero for 1 damage (Hero defended, damage halved). Hero: 95/100 HP
Hero braces for impact and restores 5 mana. Hero: 45/50 MP
```

## Status

| Area | State |
|---|---|
| Character creation (name, pronouns, race, class, 10 stat points, profile + confirm) | Built (terminal) |
| Combat: rounds, speed order, Attack / Defend / Skills, cooldowns, mana, buffs and debuffs | Built, playable in the terminal |
| Skills and statuses, data-driven | Built (`data/skills.json`), race skills only |
| Enemy decisions | Placeholder: picks randomly from what it is allowed to do |
| Level-ups and class growth rates | Not built (growth rates are stored but unused; the player is always level 1) |
| Enemy level scaling | Not built (enemy stats ignore level) |
| Class skill trees and perks | Not built |
| Starting loadout, gear, items, consumables | Not built |
| Enemy ranks, bosses, scoring AI | Not built (designed, see [Enemies](#enemies)) |
| Town, dungeon floors and rooms | Not built (partly designed, see [The game](#the-game)) |
| Save / load | Not built |
| Graphical UI | Not started |
| `main.py` (game entry point) | Stub. Use the scripts below to try things. |

**Content in the game right now** (all numbers are placeholders for balancing later):

| Kind | Entries |
|---|---|
| Player races | Human (skill: Adaptability), Elf (skill: Nature's Blessing) |
| Enemy races | Goblin (skill: Sneak Attack), Orc (skill: Berserk) |
| Classes | Knight, Mage (the skill tree each names does not exist yet) |

## Getting started

Developed on Python 3.13 (other versions are untested). The only dependency is `pytest`, for the tests; there is no `requirements.txt` yet.

```
git clone https://github.com/Squash-2134/dungeon-rpg
cd dungeon-rpg
python -m pip install pytest
```

(`python -m pip` works even on Windows machines where plain `pip` isn't recognised.)

```
python scripts/demo_character_creation.py   # create a character in the terminal
python scripts/demo_combat.py               # play a fight (Hero, a Human Knight, vs a Goblin)
python scripts/demo_class_race.py           # print the loaded races and classes
python -m pytest                            # run the tests
```

## The game

The intended loop. Only the first two steps exist so far.

1. **Create a character**: name, pronouns, race, class, 10 stat points. *(built)*
2. **Fight**: turn-based, each side picks one action per round. *(built, one fight at a time)*
3. **Town**: several buildings the player can visit in any order, each with its own purpose. *(planned)*
4. **Dungeon**: the player enters a specific floor, clears its rooms, and finds the room leading to the next floor. *(planned)*

How the dungeon is laid out *(designed, not built)*:

- Floors are grouped into **zones** of 10 floors. Each zone has its own theme and adds more rooms per floor.
- **Regular enemies** live in their rooms on every floor.
- A **mini boss room** appears on every 5th floor that isn't a multiple of 10 and must be cleared to reach the next floor.
- A **zone boss room** sits on the final floor of each zone and must also be cleared.
- **Secret bosses** are optional, late-game, and unlocked through side quests.
- Lore reaches the player mostly in small pieces through boss fights and rare rooms. Secret bosses reveal more.

## Design

### Settled decisions

- **Terminal first, graphical UI later.** Game rules never print or ask for input, so the UI can be swapped without touching them.
- **Luck and Reputation are world stats.** They don't affect combat directly and have no growth rates. Reputation is earned in play, so it can't be spent on.
- **Skills and perks are separate things.** A skill is an active ability the player chooses in combat (costs mana, has a cooldown). A perk is passive, isn't always combat related, and doesn't always use mana.
- **A skill is a list of effects** (damage, heal, apply a status), so a new kind of skill is data and a new kind of effect is one small function.
- **Defend** halves the damage taken that round and restores 10% of max mana. These numbers are tunable in `game/combat/balance.py`.
- **No enemy can naturally see the action the player chose this round.** Enemies decide from the state of the fight, never from the player's pick.
- **Pronouns are text only** (stored as `he` / `she` / `they`).
- **Content lives in JSON**, and balance numbers in one file, so tuning rarely needs code changes.

### Characters and stats

- **Combat stats** (players and enemies): Health, Mana, Strength, Fortitude, Arcane, Wisdom, Speed.
  Strength and Fortitude are physical attack and defence. Arcane and Wisdom are their magical equivalents.
- **World stats** (player only): Luck and Reputation.
- A **race** gives base stats and one race skill. A **class** gives a growth rate per combat stat and a skill tree.

### Character creation *(built)*

1. Name, then pronouns (He / She / Neutral).
2. Pick a race. Its base stats and race skill are shown, then the player confirms or goes back.
3. Pick a class. Its growth rates and skill tree name are shown, then the player confirms or goes back.
4. Spend **10 stat points** (before gear).
5. View the full profile (`stat: value (+gear)`, skills, loadout), then confirm or start again.

Still to come: each class assigns a **starting loadout** (gear and items) from three options, and the player starts with the first node of their skill tree unlocked as an initial boost.

### Progression *(designed, not built)*

- Each class gives every combat stat a growth rate: fast, medium or slow. The rate decides how much a point put into that stat is worth.
- The player earns stat points each level to spend. Every 5 or 10 levels (undecided) all stats also rise by a fixed amount (likely 2 to 5) as general growth.
- Points spent in each stat are tracked, so returns **diminish** at set ranges.

### Skills, perks and where they come from

Details and the skill data format are in [`docs/skills.md`](docs/skills.md).

| Source | State |
|---|---|
| **Race skill**: given at the start and unique to each race. Enemy races have one too. | Built |
| **Class skill tree**: unique to each class. Nodes can be skills, perks, stat increases or other boosts (for example an extra belt slot), and not all of them are combat related. | Not built |
| **Other sources**: ideas are trainers, skill books, learning from defeated enemies, gear that grants a skill, and boss rewards. | Open |

Every route ends at `Combatant.learn_skill()`, so a new source doesn't need engine changes. Perks are not built yet.

### Combat *(as built)*

- Each round, both sides pick one action: **Attack**, **Defend** or a **Skill**. The player chooses from a menu; the enemy picks randomly for now.
- The faster combatant acts first (using current, buffed speed). A speed tie goes to the player. Anyone knocked out earlier in the round doesn't act.
- **Defend** halves the damage taken that round, including from skills, and restores 10% of max mana (rounded half up). It doesn't affect skills a character uses on themselves.
- A **skill** needs enough mana and no cooldown. A cooldown of N means it can be used again N rounds later.
- A **status** is a temporary buff or debuff that multiplies strength, fortitude, arcane, wisdom or speed. Reapplying the same one refreshes it rather than stacking. A duration of N means N full rounds after the round it was applied.
- Cooldowns and statuses reset at the start of every fight.
- Damage uses a Pokemon-inspired formula. Basic attacks use Strength against Fortitude with a power of 50:

```
damage = ((((2 * level / 5 + 2) * power * attack / defence) / 50) + 2) * variance * modifier
```

  `variance` is random between 0.85 and 1.00, `modifier` is where Defend's 0.5 goes (and later crits and type effectiveness), and damage is rounded down with a minimum of 1.

### Enemies

Full rules are in [`docs/enemies.md`](docs/enemies.md). Every enemy has race base stats that scale with level, at least one skill, and a scoring formula that weighs the deciding factors (both sides' HP and so on). The weights vary by floor, rank and race. The scoring formula is not built.

| | Regular | Mini boss | Zone boss | Secret boss (secondary goal) |
|---|---|---|---|---|
| **Found** | Every floor, in their rooms | Every 5th floor that isn't a multiple of 10 | Final floor of each zone | Optional, unlocked by side quests, late game |
| **Stats** | Lowest | Above regular, below zone boss | Highest | Rival zone bosses |
| **Skills** | 1 | 2 below floor 25, 3 below floor 75, 4 after | 3 to 6 | 4, more complex than usual |
| **Identity** | Race | Upgraded regular enemy (e.g. "Chief Orc", "Alpha Werewolf") | Its own named race | Unique, introduces combat concepts seen nowhere else |
| **Scoring** | Simplest: base formula plus the race's valuations | Refined version of its regular counterpart | Own additions and valuations | Own unique version, the hardest |
| **Knows the player's skills and loadout from** | Floor 70 | Floor 55 | The start | Always |
| **Consumable** | None | From floor 35 | From floor 30 | High-level |

Mini boss and zone boss consumables start simple and get stronger deeper in the dungeon.

## Code structure

```
data/        Game content as JSON: races, classes, skills (enemies, items, floors later)
docs/        Design notes: class_and_race, enemies, player, skills
game/        Game rules and data. Never prints and never asks for input.
  entities/    definitions.py (Race, PlayerClass, Skill), combatant.py (shared base),
               player.py, enemy.py, status.py
  combat/      battle.py (rounds), actions.py, skills.py (effects), damage.py,
               enemy_ai.py, events.py, balance.py
  data_loader.py, paths.py, stats.py (stat name groups), mathutil.py
ui/terminal/ Everything the player sees and types: prompts, creation flow, combat screen, display
scripts/     Runnable demos
tests/       pytest tests (combat/ for combat rules, plus entity and data checks)
```

### Design rules

- **Dependencies go one way:** `ui` imports `game`, never the reverse. `game/` has no `print()` or `input()`. Combat returns a list of **events** (Attack, Defend, SkillUsed, Defeated and so on) and the UI decides how to show them. This is what makes the move to a graphical UI cheap.
- **Content lives in data, not code.** Races, classes and skills are JSON, and combat balance numbers are in `game/combat/balance.py`.
- **Rules belong to the objects they act on** (for example `player.spend_points`), and behaviour shared by players and enemies lives in `Combatant`.

### Testing

- **Rule tests** (`tests/combat/`, `tests/test_combatant.py`) build their own small fake races and skills, so rebalancing the real data doesn't break them.
- **Data tests** (`tests/test_data.py`) deliberately read the real JSON files. They catch mistakes such as a race missing a stat, a bad effect type, or a race that can't afford its own skill's mana cost. A rebalance can legitimately fail one of these, and that is their job.

### Adding a skill

1. Add an entry to `data/skills.json` (fields and effect types are in [`docs/skills.md`](docs/skills.md)).
2. To give it to a race, put its id in that race's `skill` field in `data/races.json`.
3. Run `python -m pytest`. The data tests check the new entry.

A new kind of effect needs one handler function added to `EFFECT_HANDLERS` in `game/combat/skills.py`.

### Planned growth

Added one step at a time, only when needed: `progression/` (level-ups, growth formulas), `items/`, `world/` (`town/` and `dungeon/`), `state/` (a single game-state object plus save/load), `ui/gui/` after the terminal game is complete, and `data/` files for enemies, items and floors. `main.py` will become the game entry point.

## Known issues

- **Skill power barely matters yet.** The formula's flat `+2` dominates at low stats, so Sneak Attack does about 4 damage against a basic attack's 2 to 3.
- **Fights are lopsided.** A Human needs 5 to 6 basic attacks to beat a Goblin, while a Goblin needs 34 to 50 to beat a Human. HP is on a much larger scale than damage.
- **Enemies don't use skills well.** They pick randomly, so a Berserk Orc will often defend while buffed. This stays until the scoring AI exists.
- **Enemy stats ignore level**, and the player never levels up.
- **A race loaded without skills has none.** `load_races` only links skills if they are passed in. The demos do this. A test would catch a race naming a skill that doesn't exist.
- **Healing at full health is allowed** and just wastes the mana.
- **No licence, requirements file or automated test run yet.** Without a licence, the code is all rights reserved by default.

## Roadmap

Proposed order. It isn't committed, and playing each step will change the next.

1. **Minimal dungeon loop:** create a character, fight a few enemies, game over, all wired into `main.py`. This makes the game playable end to end.
2. **Levelling and growth:** growth rates, level-up points, enemy level scaling, and a balance pass.
3. **Class skill trees and perks.**
4. **Starting loadout, gear and consumables.**
5. **Enemy ranks, bosses and the scoring AI.**
6. **Town and the wider dungeon:** buildings, room types, zones.
7. **Save / load.**
8. **Graphical UI.**

## Open questions

- How often do all stats get the general growth boost: every 5 or 10 levels?
- Are any race abilities really perks (passive) rather than skills? Human's Adaptability and Elf's Nature's Blessing are candidates.
- How should race skills scale so they don't feel repetitive? Ideas: milestone upgrades that change behaviour, skill tree nodes that modify them.
- Should there be a cap on how many skills can be used in one fight?
- Is "N full rounds after the round it was cast" the right way to count status duration?
- Should the player be stopped from using a heal at full health?

## Not yet designed

These are needed but have no design yet.

- The game's name, setting and story.
- What happens when the player dies, and what carries over between runs. This decides the town's purpose, saving, and how progression feels.
- The town: which buildings exist and what each one does.
- Items, gear, the economy and quests.
- How many floors and zones there are, and the theme of each zone.

## Documentation

| File | Covers |
|---|---|
| [`docs/player.md`](docs/player.md) | How a player is put together (creation flow) |
| [`docs/class_and_race.md`](docs/class_and_race.md) | Classes, races and how stats grow |
| [`docs/skills.md`](docs/skills.md) | Skills, perks, statuses and the skill data format |
| [`docs/enemies.md`](docs/enemies.md) | Enemy ranks and rules |

If this README and a doc disagree, treat the doc as the more detailed source and fix the README.
