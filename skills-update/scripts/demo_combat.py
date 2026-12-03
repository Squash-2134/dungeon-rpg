import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))   # project root

from game.paths import RACES_PATH, CLASSES_PATH, SKILLS_PATH
from game.data_loader import load_races, load_classes, load_skills
from game.entities import Player, Enemy
from ui.terminal.combat_screen import play_battle

skills = load_skills(SKILLS_PATH)
player_races = load_races(RACES_PATH, "player_races", skills)
enemy_races = load_races(RACES_PATH, "regular_enemy_races", skills)
classes = load_classes(CLASSES_PATH)

player = Player("Hero", "they", player_races["human"], classes["knight"])
enemy = Enemy(enemy_races["goblin"], 1)

play_battle(player, enemy)
