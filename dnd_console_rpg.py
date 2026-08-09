#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D&D Text Adventure - Console Version
A text-based RPG for 2 players with a Dungeon Master AI.
"""

import random
import time
import sys
import os

# --- ANSI Color Codes ---
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BG_BLACK = "\033[40m"
    
    @staticmethod
    def clear():
        os.system('cls' if os.name == 'nt' else 'clear')

# --- Game Data & Generators ---

LOCATIONS = [
    {"name": "Забытый Склеп", "desc": "Темный коридор с пахнущими плесенью стенами.", "danger": 15},
    {"name": "Шепчущий Лес", "desc": "Деревья здесь смотрят на вас, а туман скрывает тропы.", "danger": 12},
    {"name": "Пещера Эхо", "desc": "Глубокая пещера, где каждый шаг звучит как удар грома.", "danger": 18},
    {"name": "Руины Старого Замка", "desc": "Обломки стен и заросшие дворы хранят тайны прошлого.", "danger": 20},
]

ENEMIES = [
    {"name": "Гоблин-разведчик", "hp": 25, "ac": 12, "dmg": 4, "xp": 50},
    {"name": "Скелет-воин", "hp": 30, "ac": 13, "dmg": 6, "xp": 75},
    {"name": "Огромный Паук", "hp": 40, "ac": 14, "dmg": 8, "xp": 100},
    {"name": "Призрак", "hp": 50, "ac": 11, "dmg": 10, "xp": 150},
    {"name": "Огр", "hp": 80, "ac": 11, "dmg": 12, "xp": 200},
]

ITEMS = [
    {"name": "Зелье лечения", "type": "potion", "effect": 10},
    {"name": "Ржавый меч", "type": "weapon", "bonus": 1},
    {"name": "Кольцо защиты", "type": "armor", "bonus": 1},
    {"name": "Свиток огня", "type": "scroll", "dmg": 15},
]

CLASSES = {
    "Воин": {"hp": 12, "str": 16, "dex": 12, "int": 10, "skill": "Мощная атака"},
    "Маг": {"hp": 8, "str": 8, "dex": 14, "int": 18, "skill": "Огненный шар"},
    "Плут": {"hp": 10, "str": 12, "dex": 18, "int": 12, "skill": "Скрытая атака"},
    "Жрец": {"hp": 10, "str": 14, "dex": 10, "int": 14, "skill": "Лечение"},
}

# --- Helper Functions ---

def roll_d20():
    return random.randint(1, 20)

def roll_damage(die_count, die_size):
    total = 0
    for _ in range(die_count):
        total += random.randint(1, die_size)
    return total

def type_writer(text, speed=0.02, color=Colors.WHITE):
    """Prints text with a typing effect."""
    print(color, end="")
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(speed)
    print(Colors.RESET)
    time.sleep(0.5)

def draw_box(title, content_lines, width=60):
    """Draws a nice box around content."""
    print(Colors.CYAN + "+" + "-" * (width - 2) + "+")
    print(f"| {title.center(width - 4)} |")
    print("+" + "-" * (width - 2) + "+")
    for line in content_lines:
        # Truncate if too long
        display_line = line[:width-4].ljust(width-4)
        print(f"| {display_line} |")
    print("+" + "-" * (width - 2) + "+")

# --- Classes ---

class Character:
    def __init__(self, name, char_class):
        self.name = name
        self.char_class = char_class
        stats = CLASSES[char_class]
        
        self.max_hp = stats["hp"] + roll_damage(1, 10) # Simple HP calc
        self.current_hp = self.max_hp
        self.str_mod = (stats["str"] - 10) // 2
        self.dex_mod = (stats["dex"] - 10) // 2
        self.int_mod = (stats["int"] - 10) // 2
        
        self.ac = 10 + self.dex_mod
        self.xp = 0
        self.level = 1
        self.inventory = ["Зелье лечения"]
        self.is_dead = False

    def get_stats_str(self):
        return [
            f"Имя: {self.name} ({self.char_class})",
            f"HP: {self.current_hp}/{self.max_hp}",
            f"AC: {self.ac} | XP: {self.xp} (Ур. {self.level})",
            f"Сил: {self.str_mod:+d} | Лов: {self.dex_mod:+d} | Инт: {self.int_mod:+d}",
            f"Навык: {CLASSES[self.char_class]['skill']}",
            f"Инвентарь: {', '.join(self.inventory)}"
        ]

    def attack_roll(self):
        roll = roll_d20()
        modifier = self.str_mod if self.char_class == "Воин" else self.dex_mod
        if self.char_class == "Плут": modifier = self.dex_mod # Rogues use dex mostly
        
        total = roll + modifier
        return roll, modifier, total

    def cast_spell_or_skill(self, target=None):
        skill_name = CLASSES[self.char_class]['skill']
        if self.char_class == "Маг":
            dmg = roll_damage(2, 6) + self.int_mod
            return {"success": True, "dmg": dmg, "msg": f"кастует {skill_name}!"}
        elif self.char_class == "Жрец":
            heal = roll_damage(1, 8) + self.int_mod
            return {"success": True, "heal": heal, "msg": f"использует {skill_name}."}
        elif self.char_class == "Плут":
            roll, mod, total = self.attack_roll()
            if roll >= 15: # Crit on high roll for rogue skill
                dmg = roll_damage(2, 6) + mod
                return {"success": True, "dmg": dmg, "msg": f"наносит критический удар ({skill_name})!"}
            else:
                dmg = roll_damage(1, 6) + mod
                return {"success": True, "dmg": dmg, "msg": f"атакует исподтишка ({skill_name})."}
        else: # Warrior
            roll, mod, total = self.attack_roll()
            dmg = roll_damage(1, 8) + mod + 2 # Extra damage for warrior skill
            return {"success": True, "dmg": dmg, "msg": f"совершает {skill_name}!"}

class Enemy:
    def __init__(self, template):
        self.name = template["name"]
        self.max_hp = template["hp"]
        self.current_hp = template["hp"]
        self.ac = template["ac"]
        self.dmg = template["dmg"]
        self.xp = template["xp"]
        self.is_dead = False

    def get_status(self):
        hp_bar_len = 20
        filled = int((self.current_hp / self.max_hp) * hp_bar_len)
        bar = "[" + "#" * filled + "-" * (hp_bar_len - filled) + "]"
        return f"{self.name} {bar} {self.current_hp}/{self.max_hp} HP"

# --- Game Engine ---

class Game:
    def __init__(self):
        self.players = []
        self.current_location = None
        self.enemies = []
        self.turn_index = 0
        self.game_over = False

    def start(self):
        Colors.clear()
        print(Colors.BOLD + Colors.YELLOW + r"""
   ____  _               _       _             
  |  _ \| |             | |     (_)            
  | |_) | |_   _  __ _  | | ___  _ _ __  _   _ 
  |  _ <| | | | |/ _` | | |/ _ \| | '_ \| | | |
  | |_) | | |_| | (_| | | | (_) | | | | | |_| |
  |____/|_|\__,_|\__,_| |_|\___/|_|_| |_|\__, |
                                          __/ |
                                         |___/ 
        """)
        print(Colors.RESET)
        type_writer("Добро пожаловать в подземелье, искатели приключений...", 0.05, Colors.MAGENTA)
        time.sleep(1)
        
        self.create_players()
        self.generate_adventure()
        
        while not self.game_over:
            self.game_loop()

    def create_players(self):
        print("\n--- Создание Персонажей ---")
        classes_list = list(CLASSES.keys())
        
        for i in range(1, 3): # 2 Players
            print(f"\nИгрок {i}:")
            name = input(f"Введите имя персонажа: ").strip()
            if not name: name = f"Герой {i}"
            
            print("Выберите класс:")
            for idx, c in enumerate(classes_list):
                print(f"{idx+1}. {c}")
            
            while True:
                try:
                    choice = int(input("Номер класса: ")) - 1
                    if 0 <= choice < len(classes_list):
                        break
                except ValueError:
                    pass
                print("Неверный выбор.")
            
            p_class = classes_list[choice]
            self.players.append(Character(name, p_class))
            print(f"{Colors.GREEN}Персонаж создан!{Colors.RESET}")
            time.sleep(0.5)

    def generate_adventure(self):
        loc = random.choice(LOCATIONS)
        self.current_location = loc
        print("\n" + "="*40)
        type_writer(f"ВЫ НАХОДИТЕСЬ: {loc['name']}", 0.03, Colors.YELLOW)
        type_writer(loc['desc'], 0.03, Colors.WHITE)
        
        # Spawn enemies based on danger level
        num_enemies = random.randint(1, 3)
        possible_enemies = [e for e in ENEMIES if e['xp'] <= loc['danger'] * 10]
        if not possible_enemies: possible_enemies = [ENEMIES[0]]
        
        for _ in range(num_enemies):
            enemy_tpl = random.choice(possible_enemies)
            self.enemies.append(Enemy(enemy_tpl))
            
        print(f"\n{Colors.RED}ВНИМАНИЕ! Вы обнаружены врагами:{Colors.RESET}")
        for enemy in self.enemies:
            print(f"- {enemy.name}")
        print("="*40)
        time.sleep(2)

    def check_victory_defeat(self):
        # Check Enemies
        self.enemies = [e for e in self.enemies if not e.is_dead]
        if not self.enemies:
            type_writer("\nВсе враги повержены! Победа!", 0.05, Colors.GREEN)
            # Give XP
            xp_gain = 50
            for p in self.players:
                p.xp += xp_gain
                if p.xp >= 100 * p.level:
                    p.level += 1
                    p.max_hp += 5
                    p.current_hp = p.max_hp
                    type_writer(f"{p.name} получает новый уровень!", 0.05, Colors.YELLOW)
            time.sleep(2)
            self.generate_adventure() # Next room
            return

        # Check Players
        alive_players = [p for p in self.players if not p.is_dead]
        if not alive_players:
            type_writer("\nВСЯ КОМАНДА ПОГИБЛА. Игра окончена.", 0.1, Colors.RED)
            self.game_over = True

    def player_turn(self, player):
        if player.is_dead:
            return

        Colors.clear()
        print(f"\n--- ХОД: {player.name} ---\n")
        
        # Draw Map/Area
        print(Colors.BLUE + "Локация: " + self.current_location['name'] + Colors.RESET)
        print("Враги:")
        for i, enemy in enumerate(self.enemies):
            print(f"  [{i}] {enemy.get_status()}")
        
        print("\nВаши статы:")
        for line in player.get_stats_str():
            print(f"  {line}")
        
        print("\nДействия:")
        print("1. Атаковать оружием")
        print("2. Использовать навык/Заклинание")
        print("3. Использовать предмет")
        print("4. Защищаться (Восстановить немного HP)")
        
        while True:
            choice = input("\nВыберите действие (1-4): ")
            
            if choice == '1': # Attack
                if not self.enemies:
                    print("Нет врагов!")
                    continue
                
                print("Цели:")
                for i, enemy in enumerate(self.enemies):
                    print(f"[{i}] {enemy.name} (HP: {enemy.current_hp})")
                
                try:
                    target_idx = int(input("Номер цели: "))
                    if 0 <= target_idx < len(self.enemies):
                        target = self.enemies[target_idx]
                        
                        roll, mod, total = player.attack_roll()
                        print(f"\nБросок атаки: {roll} + {mod} = {total}")
                        
                        if total >= target.ac or roll == 20:
                            dmg = roll_damage(1, 8) + mod
                            if roll == 20:
                                dmg *= 2
                                print(f"{Colors.YELLOW}КРИТИЧЕСКИЙ УДАР!{Colors.RESET}")
                            
                            target.current_hp -= dmg
                            print(f"Попадание! Нанесено {dmg} урона.")
                            if target.current_hp <= 0:
                                target.is_dead = True
                                print(f"{Colors.RED}{target.name} погибает!{Colors.RESET}")
                        else:
                            print("Промах!")
                        break
                except ValueError:
                    print("Неверный номер.")

            elif choice == '2': # Skill
                res = player.cast_spell_or_skill()
                print(f"\n{player.name} {res['msg']}")
                
                if 'heal' in res:
                    old_hp = player.current_hp
                    player.current_hp = min(player.max_hp, player.current_hp + res['heal'])
                    print(f"Восстановлено {player.current_hp - old_hp} HP.")
                
                if 'dmg' in res and self.enemies:
                    # Auto target random or first enemy for simplicity in console
                    target = self.enemies[0] 
                    target.current_hp -= res['dmg']
                    print(f"Враг {target.name} получил {res['dmg']} урона.")
                    if target.current_hp <= 0:
                        target.is_dead = True
                        print(f"{Colors.RED}{target.name} погибает!{Colors.RESET}")
                break

            elif choice == '3': # Item
                if not player.inventory:
                    print("Инвентарь пуст!")
                    continue
                print("Инвентарь:")
                for i, item in enumerate(player.inventory):
                    print(f"[{i}] {item}")
                
                try:
                    idx = int(input("Номер предмета: "))
                    if 0 <= idx < len(player.inventory):
                        item = player.inventory.pop(idx)
                        if "Зелье" in item:
                            heal = 10
                            player.current_hp = min(player.max_hp, player.current_hp + heal)
                            print(f"Вы выпили зелье. +{heal} HP.")
                        elif "Свиток" in item:
                            if self.enemies:
                                target = self.enemies[0]
                                target.current_hp -= 15
                                print(f"Огонь со свитка обжигает {target.name} на 15 урона.")
                                if target.current_hp <= 0: target.is_dead = True
                        break
                except ValueError:
                    pass

            elif choice == '4': # Defend/Rest
                heal = 5
                player.current_hp = min(player.max_hp, player.current_hp + heal)
                print(f"Вы перевязываете раны. +{heal} HP.")
                break
            
            else:
                print("Неверный ввод.")

        time.sleep(1.5)

    def enemy_turn(self):
        for enemy in self.enemies:
            if enemy.is_dead: continue
            
            alive_targets = [p for p in self.players if not p.is_dead]
            if not alive_targets: break
            
            target = random.choice(alive_targets)
            
            print(f"\n{Colors.RED}{enemy.name} атакует {target.name}!{Colors.RESET}")
            time.sleep(1)
            
            roll = roll_d20()
            to_hit = roll + 3 # Simple enemy bonus
            
            if to_hit >= target.ac:
                dmg = max(1, enemy.dmg + random.randint(-1, 2))
                target.current_hp -= dmg
                print(f"Попадание! {target.name} получает {dmg} урона.")
                if target.current_hp <= 0:
                    target.is_dead = True
                    print(f"{Colors.RED}{target.name} падает без сознания...{Colors.RESET}")
            else:
                print(f"Атака {enemy.name} промахнулась.")
            time.sleep(1)

    def game_loop(self):
        while not self.game_over:
            # Player Phase
            for player in self.players:
                if self.game_over: break
                self.player_turn(player)
                self.check_victory_defeat()
                if self.game_over: break
            
            # Enemy Phase
            if self.enemies and not self.game_over:
                print("\n--- ХОД ВРАГОВ ---")
                time.sleep(1)
                self.enemy_turn()
                self.check_victory_defeat()

if __name__ == "__main__":
    try:
        game = Game()
        game.start()
    except KeyboardInterrupt:
        print("\n\nИгра прервана. До встречи в подземельях!")
    except Exception as e:
        print(f"\nОшибка: {e}")
        print("Убедитесь, что ваш терминал поддерживает UTF-8 и ANSI цвета.")
