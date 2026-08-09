#!/usr/bin/env python3
"""
D&D Text RPG - Desktop Visual Version
A 2-player D&D style RPG with visual interface, map, characters, abilities and items.
Built with Pygame for smooth graphics and interactive gameplay.
"""

import pygame
import random
import sys
import math
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Tuple

# Initialize Pygame
pygame.init()
pygame.font.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
FPS = 60

# Colors
COLOR_BG = (20, 20, 30)
COLOR_PANEL = (40, 40, 55)
COLOR_BORDER = (80, 80, 100)
COLOR_TEXT = (220, 220, 230)
COLOR_TEXT_DIM = (150, 150, 160)
COLOR_HIGHLIGHT = (255, 215, 0)
COLOR_HEALTH_HIGH = (50, 200, 50)
COLOR_HEALTH_MED = (200, 200, 50)
COLOR_HEALTH_LOW = (200, 50, 50)
COLOR_MANA = (50, 100, 255)
COLOR_PLAYER_1 = (100, 150, 255)
COLOR_PLAYER_2 = (255, 100, 100)
COLOR_ENEMY = (200, 50, 50)
COLOR_FLOOR = (60, 60, 70)
COLOR_WALL = (100, 80, 60)
COLOR_DOOR = (180, 140, 100)
COLOR_SUCCESS = (50, 255, 50)
COLOR_FAILURE = (255, 50, 50)
COLOR_CRITICAL = (255, 215, 0)

# Fonts
FONT_LARGE = pygame.font.Font(None, 36)
FONT_MEDIUM = pygame.font.Font(None, 28)
FONT_SMALL = pygame.font.Font(None, 22)
FONT_TINY = pygame.font.Font(None, 18)

class GameState(Enum):
    START = 1
    CHARACTER_CREATION = 2
    PLAYING = 3
    COMBAT = 4
    EXPLORATION = 5
    GAME_OVER = 6
    VICTORY = 7

class CharacterClass(Enum):
    WARRIOR = "Воин"
    MAGE = "Маг"
    ROGUE = "Плут"
    CLERIC = "Жрец"

@dataclass
class Ability:
    name: str
    description: str
    damage: int
    mana_cost: int
    min_roll: int = 10
    critical_min: int = 18

@dataclass
class Item:
    name: str
    description: str
    item_type: str
    bonus: int = 0

@dataclass
class Character:
    name: str
    char_class: CharacterClass
    level: int = 1
    max_health: int = 100
    current_health: int = 100
    max_mana: int = 50
    current_mana: int = 50
    strength: int = 10
    dexterity: int = 10
    intelligence: int = 10
    abilities: List[Ability] = field(default_factory=list)
    items: List[Item] = field(default_factory=list)
    x: int = 1
    y: int = 1
    is_player: bool = True
    gold: int = 0
    exp: int = 0
    
    def get_modifier(self, stat: int) -> int:
        return (stat - 10) // 2
    
    def get_attack_bonus(self) -> int:
        if self.char_class == CharacterClass.WARRIOR:
            return self.get_modifier(self.strength) + 2
        elif self.char_class == CharacterClass.ROGUE:
            return self.get_modifier(self.dexterity) + 2
        else:
            return self.get_modifier(self.strength)
    
    def get_ac(self) -> int:
        base = 10
        if self.char_class == CharacterClass.ROGUE:
            base += self.get_modifier(self.dexterity) + 2
        elif self.char_class == CharacterClass.WARRIOR:
            base += self.get_modifier(self.strength) + 1
        else:
            base += self.get_modifier(self.dexterity)
        return base
    
    def roll_die(self, sides: int = 20) -> int:
        return random.randint(1, sides)
    
    def make_check(self, dc: int, modifier: int = 0) -> Tuple[int, str]:
        roll = self.roll_die(20)
        total = roll + modifier
        
        if roll == 20:
            return total, "critical_success"
        elif roll == 1:
            return total, "critical_failure"
        elif total >= dc:
            return total, "success"
        else:
            return total, "failure"
    
    def add_ability(self, ability: Ability):
        self.abilities.append(ability)
    
    def add_item(self, item: Item):
        self.items.append(item)
    
    def take_damage(self, damage: int):
        self.current_health = max(0, self.current_health - damage)
    
    def heal(self, amount: int):
        self.current_health = min(self.max_health, self.current_health + amount)
    
    def use_mana(self, amount: int):
        self.current_mana = max(0, self.current_mana - amount)
    
    def restore_mana(self, amount: int):
        self.current_mana = min(self.max_mana, self.current_mana + amount)
    
    def is_alive(self) -> bool:
        return self.current_health > 0

class TileType(Enum):
    FLOOR = 0
    WALL = 1
    DOOR = 2
    ENEMY = 3
    TREASURE = 4
    EXIT = 5

@dataclass
class Tile:
    tile_type: TileType
    visible: bool = False
    explored: bool = False
    enemy: Optional[Character] = None
    treasure: Optional[Item] = None

class Map:
    def __init__(self, width: int = 20, height: int = 15):
        self.width = width
        self.height = height
        self.tiles: List[List[Tile]] = []
        self.generate_dungeon()
    
    def generate_dungeon(self):
        # Initialize with walls
        self.tiles = [[Tile(TileType.WALL) for _ in range(self.width)] for _ in range(self.height)]
        
        # Simple room generation
        rooms = []
        num_rooms = random.randint(4, 7)
        
        for _ in range(num_rooms):
            room_w = random.randint(4, 8)
            room_h = random.randint(3, 6)
            room_x = random.randint(1, self.width - room_w - 1)
            room_y = random.randint(1, self.height - room_h - 1)
            
            # Carve room
            for y in range(room_y, room_y + room_h):
                for x in range(room_x, room_x + room_w):
                    self.tiles[y][x] = Tile(TileType.FLOOR)
            
            rooms.append((room_x, room_y, room_w, room_h))
        
        # Connect rooms with corridors
        for i in range(len(rooms) - 1):
            x1, y1, _, _ = rooms[i]
            x2, y2, _, _ = rooms[i + 1]
            
            # Horizontal corridor
            for x in range(min(x1, x2), max(x1, x2) + 1):
                if self.tiles[y1][x].tile_type == TileType.WALL:
                    self.tiles[y1][x] = Tile(TileType.FLOOR)
            
            # Vertical corridor
            for y in range(min(y1, y2), max(y1, y2) + 1):
                if self.tiles[y][x2].tile_type == TileType.WALL:
                    self.tiles[y][x2] = Tile(TileType.FLOOR)
        
        # Add some enemies
        num_enemies = random.randint(3, 6)
        for _ in range(num_enemies):
            placed = False
            while not placed:
                x = random.randint(1, self.width - 2)
                y = random.randint(1, self.height - 2)
                if self.tiles[y][x].tile_type == TileType.FLOOR and self.tiles[y][x].enemy is None:
                    enemy = self.create_enemy()
                    enemy.x = x
                    enemy.y = y
                    self.tiles[y][x].tile_type = TileType.ENEMY
                    self.tiles[y][x].enemy = enemy
                    placed = True
        
        # Add treasures
        num_treasures = random.randint(2, 4)
        for _ in range(num_treasures):
            placed = False
            while not placed:
                x = random.randint(1, self.width - 2)
                y = random.randint(1, self.height - 2)
                if self.tiles[y][x].tile_type == TileType.FLOOR and self.tiles[y][x].treasure is None:
                    treasure = Item(f"Зелье {random.choice(['Лечения', 'Маны', 'Силы'])}", 
                                   "Восстанавливает ресурсы", "consumable", random.randint(1, 3))
                    self.tiles[y][x].tile_type = TileType.TREASURE
                    self.tiles[y][x].treasure = treasure
                    placed = True
        
        # Set exit
        last_room = rooms[-1]
        exit_x = last_room[0] + last_room[2] // 2
        exit_y = last_room[1] + last_room[3] // 2
        self.tiles[exit_y][exit_x] = Tile(TileType.EXIT)
    
    def create_enemy(self) -> Character:
        enemy_types = [
            ("Гоблин", 30, 8, 6, 4),
            ("Орк", 50, 12, 10, 6),
            ("Скелет", 25, 10, 12, 5),
            ("Тролль", 80, 15, 8, 8),
        ]
        name, hp, dmg, ac, exp = random.choice(enemy_types)
        enemy = Character(name, CharacterClass.WARRIOR, is_player=False)
        enemy.max_health = hp
        enemy.current_health = hp
        enemy.strength = 14
        enemy.exp = exp
        enemy.add_ability(Ability("Удар", "Базовая атака", dmg, 0, 8))
        return enemy
    
    def update_visibility(self, player_x: int, player_y: int, vision_range: int = 5):
        for y in range(self.height):
            for x in range(self.width):
                distance = math.sqrt((x - player_x)**2 + (y - player_y)**2)
                if distance <= vision_range:
                    self.tiles[y][x].visible = True
                    self.tiles[y][x].explored = True
                else:
                    self.tiles[y][x].visible = False
    
    def is_walkable(self, x: int, y: int) -> bool:
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        tile = self.tiles[y][x]
        return tile.tile_type in [TileType.FLOOR, TileType.DOOR, TileType.TREASURE, TileType.EXIT]

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("D&D RPG - Приключение двух героев")
        self.clock = pygame.time.Clock()
        self.state = GameState.START
        self.players: List[Character] = []
        self.current_player_index = 0
        self.map: Optional[Map] = None
        self.log_messages: List[str] = []
        self.combat_target: Optional[Character] = None
        self.selected_action: int = 0
        self.name_inputs = ["", ""]
        self.class_selections = [0, 0]
        self.creating_player = 0
        self.turn_log: List[str] = []
        self.game_over_reason = ""
        
        self.add_log("Добро пожаловать в D&D RPG!")
        self.add_log("Создайте своих персонажей, чтобы начать приключение.")
    
    def add_log(self, message: str):
        self.log_messages.append(message)
        if len(self.log_messages) > 100:
            self.log_messages.pop(0)
    
    def create_default_abilities(self, char: Character):
        if char.char_class == CharacterClass.WARRIOR:
            char.add_ability(Ability("Мощный удар", "Наносит урон с бонусом силы", 15, 0, 12, 17))
            char.add_ability(Ability("Защитная стойка", "Повышает защиту на 2 хода", 0, 10, 0))
            char.add_ability(Ability("Крик воина", "Пугает врагов, снижая их атаку", 5, 15, 14))
        elif char.char_class == CharacterClass.MAGE:
            char.add_ability(Ability("Огненный шар", "Наносит урон огнём по области", 20, 15, 14, 18))
            char.add_ability(Ability("Ледяная стрела", "Замедляет врага и наносит урон", 12, 10, 11))
            char.add_ability(Ability("Магический щит", "Поглощает следующий удар", 0, 20, 0))
        elif char.char_class == CharacterClass.ROGUE:
            char.add_ability(Ability("Удар в спину", "Критический удар сзади", 18, 0, 16, 19))
            char.add_ability(Ability("Скрытность", "Становится невидимым на 1 ход", 0, 15, 0))
            char.add_ability(Ability("Яд", "Отравляет врага на 3 хода", 8, 10, 13))
        elif char.char_class == CharacterClass.CLERIC:
            char.add_ability(Ability("Святой свет", "Наносит урон нежити и лечит союзников", 14, 12, 12))
            char.add_ability(Ability("Исцеление", "Восстанавливает здоровье", 0, 20, 0))
            char.add_ability(Ability("Божественная защита", "Даёт временные хиты", 0, 15, 0))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.START:
                    if event.key == pygame.K_RETURN:
                        self.state = GameState.CHARACTER_CREATION
                        self.creating_player = 0
                
                elif self.state == GameState.CHARACTER_CREATION:
                    if event.key == pygame.K_BACKSPACE:
                        if self.name_inputs[self.creating_player]:
                            self.name_inputs[self.creating_player] = self.name_inputs[self.creating_player][:-1]
                    elif event.key == pygame.K_RETURN:
                        if self.name_inputs[self.creating_player]:
                            if self.creating_player == 0:
                                self.creating_player = 1
                            else:
                                self.finish_character_creation()
                    elif event.key == pygame.K_UP:
                        self.class_selections[self.creating_player] = (self.class_selections[self.creating_player] - 1) % 4
                    elif event.key == pygame.K_DOWN:
                        self.class_selections[self.creating_player] = (self.class_selections[self.creating_player] + 1) % 4
                    elif 97 <= event.key <= 122 or 48 <= event.key <= 57 or event.key == pygame.K_SPACE:
                        if len(self.name_inputs[self.creating_player]) < 15:
                            self.name_inputs[self.creating_player] += chr(event.key)
                
                elif self.state in [GameState.PLAYING, GameState.EXPLORATION]:
                    if event.key == pygame.K_UP:
                        self.move_player(0, -1)
                    elif event.key == pygame.K_DOWN:
                        self.move_player(0, 1)
                    elif event.key == pygame.K_LEFT:
                        self.move_player(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        self.move_player(1, 0)
                    elif event.key == pygame.K_SPACE:
                        self.interact_with_tile()
                    elif event.key == pygame.K_TAB:
                        self.switch_player()
                
                elif self.state == GameState.COMBAT:
                    if event.key == pygame.K_UP:
                        self.selected_action = (self.selected_action - 1) % 4
                    elif event.key == pygame.K_DOWN:
                        self.selected_action = (self.selected_action + 1) % 4
                    elif event.key == pygame.K_RETURN:
                        self.execute_combat_action()
                    elif event.key == pygame.K_ESCAPE:
                        self.try_flee()
                
                elif self.state in [GameState.GAME_OVER, GameState.VICTORY]:
                    if event.key == pygame.K_RETURN:
                        self.__init__()
        
        return True
    
    def finish_character_creation(self):
        classes = list(CharacterClass)
        for i in range(2):
            char = Character(
                name=self.name_inputs[i],
                char_class=classes[self.class_selections[i]]
            )
            char.x = 1
            char.y = 1
            self.create_default_abilities(char)
            
            # Set class-specific stats
            if char.char_class == CharacterClass.WARRIOR:
                char.max_health = 120
                char.strength = 16
                char.dexterity = 12
            elif char.char_class == CharacterClass.MAGE:
                char.max_health = 80
                char.max_mana = 80
                char.intelligence = 18
                char.dexterity = 10
            elif char.char_class == CharacterClass.ROGUE:
                char.max_health = 90
                char.dexterity = 18
                char.strength = 12
            elif char.char_class == CharacterClass.CLERIC:
                char.max_health = 100
                char.max_mana = 60
                char.intelligence = 14
                char.wisdom = 16
            
            char.current_health = char.max_health
            char.current_mana = char.max_mana
            char.add_item(Item("Зелье лечения", "Восстанавливает 30 HP", "consumable", 30))
            char.add_item(Item("Зелье маны", "Восстанавливает 20 MP", "consumable", 20))
            
            self.players.append(char)
        
        self.map = Map()
        self.map.update_visibility(self.players[0].x, self.players[0].y)
        self.state = GameState.EXPLORATION
        self.add_log(f"{self.players[0].name} и {self.players[1].name} начинают своё приключение!")
    
    def move_player(self, dx: int, dy: int):
        player = self.players[self.current_player_index]
        new_x = player.x + dx
        new_y = player.y + dy
        
        if self.map.is_walkable(new_x, new_y):
            tile = self.map.tiles[new_y][new_x]
            
            if tile.tile_type == TileType.ENEMY and tile.enemy:
                self.start_combat(tile.enemy)
                return
            
            player.x = new_x
            player.y = new_y
            
            if tile.tile_type == TileType.TREASURE and tile.treasure:
                self.add_log(f"{player.name} нашёл: {tile.treasure.name}!")
                player.add_item(tile.treasure)
                tile.tile_type = TileType.FLOOR
                tile.treasure = None
            
            elif tile.tile_type == TileType.EXIT:
                self.add_log("Вы нашли выход! Переход на следующий уровень...")
                self.map = Map()
                player.x = 1
                player.y = 1
                self.map.update_visibility(player.x, player.y)
        
        self.map.update_visibility(player.x, player.y)
        self.switch_player()
    
    def switch_player(self):
        self.current_player_index = (self.current_player_index + 1) % len(self.players)
    
    def interact_with_tile(self):
        player = self.players[self.current_player_index]
        self.add_log(f"{player.name} осматривается...")
        self.map.update_visibility(player.x, player.y)
    
    def start_combat(self, enemy: Character):
        self.state = GameState.COMBAT
        self.combat_target = enemy
        self.selected_action = 0
        self.turn_log = []
        self.add_log(f"БОЙ! {enemy.name} преграждает путь!")
    
    def execute_combat_action(self):
        player = self.players[self.current_player_index]
        enemy = self.combat_target
        
        if self.selected_action == 0:  # Attack
            roll, result = player.make_check(enemy.get_ac(), player.get_attack_bonus())
            damage = player.roll_die(8) + player.get_attack_bonus()
            
            if result == "critical_success":
                damage *= 2
                self.add_log(f"КРИТИЧЕСКИЙ УДАР! {player.name} наносит {damage} урона!")
            elif result == "success":
                self.add_log(f"{player.name} попадает и наносит {damage} урона.")
            elif result == "critical_failure":
                self.add_log(f"КРИТИЧЕСКИЙ ПРОМАХ! {player.name} спотыкается.")
                damage = 0
            else:
                self.add_log(f"{player.name} промахивается.")
                damage = 0
            
            enemy.take_damage(damage)
        
        elif self.selected_action == 1:  # Ability
            if player.abilities:
                ability = player.abilities[player.selected_action % len(player.abilities)]
                if player.current_mana >= ability.mana_cost:
                    player.use_mana(ability.mana_cost)
                    roll, result = player.make_check(ability.min_roll, player.get_attack_bonus())
                    
                    if result in ["success", "critical_success"]:
                        damage = ability.damage
                        if result == "critical_success":
                            damage = int(damage * 1.5)
                        enemy.take_damage(damage)
                        self.add_log(f"{player.name} использует {ability.name} и наносит {damage} урона!")
                    else:
                        self.add_log(f"{player.name} пытается использовать {ability.name}, но терпит неудачу.")
                else:
                    self.add_log(f"Недостаточно маны для {ability.name}!")
        
        elif self.selected_action == 2:  # Item
            if player.items:
                item = player.items[0]
                if item.item_type == "consumable":
                    if "лечения" in item.name.lower():
                        player.heal(item.bonus)
                        self.add_log(f"{player.name} использует {item.name} и восстанавливает {item.bonus} HP.")
                    elif "маны" in item.name.lower():
                        player.restore_mana(item.bonus * 10)
                        self.add_log(f"{player.name} использует {item.name} и восстанавливает {item.bonus * 10} MP.")
                    player.items.pop(0)
        
        elif self.selected_action == 3:  # Defend
            self.add_log(f"{player.name} занимает оборонительную позицию.")
        
        # Enemy turn
        if enemy.is_alive():
            enemy_roll, enemy_result = enemy.make_check(player.get_ac(), enemy.get_attack_bonus())
            enemy_damage = enemy.roll_die(6) + enemy.get_attack_bonus()
            
            if enemy_result in ["success", "critical_success"]:
                if enemy_result == "critical_success":
                    enemy_damage *= 2
                    self.add_log(f"КРИТИЧЕСКИЙ УДАР от {enemy.name}! {enemy_damage} урона!")
                else:
                    self.add_log(f"{enemy.name} атакует и наносит {enemy_damage} урона.")
                player.take_damage(enemy_damage)
            else:
                self.add_log(f"{enemy.name} промахивается по {player.name}.")
        
        # Check combat end
        if not enemy.is_alive():
            self.add_log(f"{enemy.name} повержен! +{enemy.exp} опыта.")
            player.exp += enemy.exp
            tile = self.map.tiles[enemy.y][enemy.x]
            tile.tile_type = TileType.FLOOR
            tile.enemy = None
            self.state = GameState.EXPLORATION
            self.combat_target = None
        elif not player.is_alive():
            self.check_game_over()
        
        self.switch_player()
    
    def try_flee(self):
        player = self.players[self.current_player_index]
        roll, result = player.make_check(15, player.get_modifier(player.dexterity))
        
        if result in ["success", "critical_success"]:
            self.add_log(f"{player.name} успешно сбегает из боя!")
            self.state = GameState.EXPLORATION
            self.combat_target = None
        else:
            self.add_log(f"{player.name} пытается сбежать, но не может!")
            # Enemy gets free attack
            enemy = self.combat_target
            if enemy.is_alive():
                enemy_damage = enemy.roll_die(6) + enemy.get_attack_bonus()
                player.take_damage(enemy_damage)
                self.add_log(f"{enemy.name} наносит {enemy_damage} урона при попытке побега.")
    
    def check_game_over(self):
        alive_players = [p for p in self.players if p.is_alive()]
        if len(alive_players) == 0:
            self.state = GameState.GAME_OVER
            self.game_over_reason = "Все герои погибли..."
            self.add_log(self.game_over_reason)
        elif len(alive_players) == 1:
            self.current_player_index = self.players.index(alive_players[0])
    
    def draw_start_screen(self):
        self.screen.fill(COLOR_BG)
        
        title = FONT_LARGE.render("D&D RPG - Приключение двух героев", True, COLOR_HIGHLIGHT)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 150))
        
        subtitle = FONT_MEDIUM.render("Нажмите ENTER чтобы начать", True, COLOR_TEXT)
        self.screen.blit(subtitle, (SCREEN_WIDTH//2 - subtitle.get_width()//2, 300))
        
        instructions = [
            "Создайте двух персонажей",
            "Исследуйте подземелье",
            "Сражайтесь с монстрами",
            "Найдите выход!",
            "",
            "Управление:",
            "Стрелки - движение/выбор",
            "ENTER - подтверждение",
            "TAB - смена персонажа",
            "SPACE - взаимодействие"
        ]
        
        for i, line in enumerate(instructions):
            text = FONT_SMALL.render(line, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (SCREEN_WIDTH//2 - text.get_width()//2, 400 + i * 25))
    
    def draw_character_creation(self):
        self.screen.fill(COLOR_BG)
        
        title = FONT_LARGE.render(f"Создание персонажа {self.creating_player + 1}", True, COLOR_HIGHLIGHT)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 100))
        
        name_label = FONT_MEDIUM.render("Имя персонажа:", True, COLOR_TEXT)
        self.screen.blit(name_label, (SCREEN_WIDTH//2 - name_label.get_width()//2, 200))
        
        name_box = pygame.Rect(SCREEN_WIDTH//2 - 150, 240, 300, 40)
        pygame.draw.rect(self.screen, COLOR_PANEL, name_box)
        pygame.draw.rect(self.screen, COLOR_BORDER, name_box, 2)
        
        name_text = FONT_MEDIUM.render(self.name_inputs[self.creating_player] + "_", True, COLOR_TEXT)
        self.screen.blit(name_text, (name_box.x + 10, name_box.y + 8))
        
        class_label = FONT_MEDIUM.render("Выберите класс (Вверх/Вниз):", True, COLOR_TEXT)
        self.screen.blit(class_label, (SCREEN_WIDTH//2 - class_label.get_width()//2, 320))
        
        classes = list(CharacterClass)
        for i, char_class in enumerate(classes):
            color = COLOR_HIGHLIGHT if i == self.class_selections[self.creating_player] else COLOR_TEXT
            class_text = FONT_MEDIUM.render(f"> {char_class.value} <" if i == self.class_selections[self.creating_player] else f"  {char_class.value}  ", True, color)
            self.screen.blit(class_text, (SCREEN_WIDTH//2 - class_text.get_width()//2, 380 + i * 35))
        
        hint = FONT_SMALL.render("Нажмите ENTER чтобы продолжить", True, COLOR_TEXT_DIM)
        self.screen.blit(hint, (SCREEN_WIDTH//2 - hint.get_width()//2, 550))
    
    def draw_map(self):
        map_width = 600
        map_height = 450
        map_x = 50
        map_y = 50
        tile_w = map_width // self.map.width
        tile_h = map_height // self.map.height
        
        # Draw map background
        pygame.draw.rect(self.screen, COLOR_BG, (map_x - 5, map_y - 5, map_width + 10, map_height + 10))
        pygame.draw.rect(self.screen, COLOR_BORDER, (map_x - 5, map_y - 5, map_width + 10, map_height + 10), 2)
        
        for y in range(self.map.height):
            for x in range(self.map.width):
                tile = self.map.tiles[y][x]
                
                rect = pygame.Rect(map_x + x * tile_w, map_y + y * tile_h, tile_w, tile_h)
                
                if not tile.visible and not tile.explored:
                    color = COLOR_BG
                elif not tile.visible:
                    color = (30, 30, 40)
                else:
                    if tile.tile_type == TileType.WALL:
                        color = COLOR_WALL
                    elif tile.tile_type == TileType.FLOOR:
                        color = COLOR_FLOOR
                    elif tile.tile_type == TileType.DOOR:
                        color = COLOR_DOOR
                    elif tile.tile_type == TileType.ENEMY:
                        color = COLOR_ENEMY
                    elif tile.tile_type == TileType.TREASURE:
                        color = COLOR_HIGHLIGHT
                    elif tile.tile_type == TileType.EXIT:
                        color = COLOR_SUCCESS
                    else:
                        color = COLOR_FLOOR
                
                pygame.draw.rect(self.screen, color, rect)
                
                # Draw entities
                if tile.visible:
                    # Draw players
                    for i, player in enumerate(self.players):
                        if player.x == x and player.y == y:
                            player_color = COLOR_PLAYER_1 if i == 0 else COLOR_PLAYER_2
                            center_x = rect.centerx
                            center_y = rect.centery
                            pygame.draw.circle(self.screen, player_color, (center_x, center_y), min(tile_w, tile_h) // 3)
                    
                    # Draw enemy
                    if tile.enemy and tile.enemy.is_alive():
                        center_x = rect.centerx
                        center_y = rect.centery
                        pygame.draw.polygon(self.screen, COLOR_ENEMY, [
                            (center_x, center_y - min(tile_w, tile_h) // 3),
                            (center_x - min(tile_w, tile_h) // 3, center_y + min(tile_w, tile_h) // 3),
                            (center_x + min(tile_w, tile_h) // 3, center_y + min(tile_w, tile_h) // 3)
                        ])
    
    def draw_character_panel(self, player: Character, x: int, y: int, width: int, is_active: bool):
        panel_rect = pygame.Rect(x, y, width, 200)
        color = COLOR_HIGHLIGHT if is_active else COLOR_BORDER
        pygame.draw.rect(self.screen, COLOR_PANEL, panel_rect)
        pygame.draw.rect(self.screen, color, panel_rect, 3 if is_active else 1)
        
        # Name and class
        name_text = FONT_MEDIUM.render(f"{player.name} ({player.char_class.value})", True, COLOR_TEXT)
        self.screen.blit(name_text, (x + 10, y + 10))
        
        # Health bar
        health_ratio = player.current_health / player.max_health
        health_color = COLOR_HEALTH_HIGH if health_ratio > 0.6 else (COLOR_HEALTH_MED if health_ratio > 0.3 else COLOR_HEALTH_LOW)
        health_bar_rect = pygame.Rect(x + 10, y + 45, 200, 15)
        pygame.draw.rect(self.screen, (60, 60, 60), health_bar_rect)
        pygame.draw.rect(self.screen, health_color, (x + 10, y + 45, int(200 * health_ratio), 15))
        health_text = FONT_SMALL.render(f"HP: {player.current_health}/{player.max_health}", True, COLOR_TEXT)
        self.screen.blit(health_text, (x + 10, y + 35))
        
        # Mana bar
        mana_ratio = player.current_mana / player.max_mana
        mana_bar_rect = pygame.Rect(x + 10, y + 75, 200, 15)
        pygame.draw.rect(self.screen, (60, 60, 60), mana_bar_rect)
        pygame.draw.rect(self.screen, COLOR_MANA, (x + 10, y + 75, int(200 * mana_ratio), 15))
        mana_text = FONT_SMALL.render(f"MP: {player.current_mana}/{player.max_mana}", True, COLOR_TEXT)
        self.screen.blit(mana_text, (x + 10, y + 65))
        
        # Stats
        stats = [
            f"Сила: {player.strength}",
            f"Ловкость: {player.dexterity}",
            f"Интеллект: {player.intelligence}",
            f"AC: {player.get_ac()}",
            f"Опыт: {player.exp}"
        ]
        for i, stat in enumerate(stats):
            stat_text = FONT_TINY.render(stat, True, COLOR_TEXT_DIM)
            self.screen.blit(stat_text, (x + 10, y + 100 + i * 18))
        
        # Items count
        items_text = FONT_TINY.render(f"Предметы: {len(player.items)}", True, COLOR_TEXT)
        self.screen.blit(items_text, (x + 10, y + 180))
    
    def draw_log(self):
        log_rect = pygame.Rect(50, 520, 1100, 150)
        pygame.draw.rect(self.screen, COLOR_PANEL, log_rect)
        pygame.draw.rect(self.screen, COLOR_BORDER, log_rect, 2)
        
        start_y = 650
        for i, msg in enumerate(self.log_messages[-10:]):
            color = COLOR_TEXT
            if "КРИТИЧЕСКИЙ" in msg:
                color = COLOR_CRITICAL
            elif "повержен" in msg or "нашёл" in msg:
                color = COLOR_SUCCESS
            elif "погиб" in msg or "урона" in msg:
                color = COLOR_FAILURE
            
            text = FONT_SMALL.render(msg, True, color)
            self.screen.blit(text, (60, start_y - (9 - i) * 15))
    
    def draw_combat_screen(self):
        player = self.players[self.current_player_index]
        enemy = self.combat_target
        
        self.screen.fill(COLOR_BG)
        
        # Draw enemy info
        enemy_rect = pygame.Rect(400, 50, 400, 150)
        pygame.draw.rect(self.screen, COLOR_PANEL, enemy_rect)
        pygame.draw.rect(self.screen, COLOR_ENEMY, enemy_rect, 3)
        
        enemy_name = FONT_LARGE.render(f"{enemy.name}", True, COLOR_ENEMY)
        self.screen.blit(enemy_name, (420, 70))
        
        enemy_health_ratio = enemy.current_health / enemy.max_health
        enemy_health_bar = pygame.Rect(420, 110, 360, 20)
        pygame.draw.rect(self.screen, (60, 60, 60), enemy_health_bar)
        pygame.draw.rect(self.screen, COLOR_HEALTH_LOW, (420, 110, int(360 * enemy_health_ratio), 20))
        enemy_hp_text = FONT_MEDIUM.render(f"HP: {enemy.current_health}/{enemy.max_health}", True, COLOR_TEXT)
        self.screen.blit(enemy_hp_text, (420, 135))
        
        # Draw combat menu
        menu_rect = pygame.Rect(400, 250, 400, 200)
        pygame.draw.rect(self.screen, COLOR_PANEL, menu_rect)
        pygame.draw.rect(self.screen, COLOR_BORDER, menu_rect, 2)
        
        menu_title = FONT_MEDIUM.render("Действия в бою:", True, COLOR_HIGHLIGHT)
        self.screen.blit(menu_title, (420, 270))
        
        actions = [
            "Атака оружием",
            "Способность",
            "Использовать предмет",
            "Защищаться / Сбежать (ESC)"
        ]
        
        for i, action in enumerate(actions):
            color = COLOR_HIGHLIGHT if i == self.selected_action else COLOR_TEXT
            prefix = "> " if i == self.selected_action else "  "
            action_text = FONT_MEDIUM.render(f"{prefix}{action}", True, color)
            self.screen.blit(action_text, (420, 310 + i * 35))
        
        # Draw turn log
        turn_log_rect = pygame.Rect(400, 480, 400, 150)
        pygame.draw.rect(self.screen, COLOR_PANEL, turn_log_rect)
        pygame.draw.rect(self.screen, COLOR_BORDER, turn_log_rect, 2)
        
        log_title = FONT_MEDIUM.render("Журнал боя:", True, COLOR_TEXT)
        self.screen.blit(log_title, (420, 495))
        
        for i, msg in enumerate(self.turn_log[-5:]):
            msg_text = FONT_SMALL.render(msg, True, COLOR_TEXT)
            self.screen.blit(msg_text, (420, 530 + i * 20))
        
        self.turn_log.append(self.log_messages[-1] if self.log_messages else "")
    
    def draw(self):
        if self.state == GameState.START:
            self.draw_start_screen()
        
        elif self.state == GameState.CHARACTER_CREATION:
            self.draw_character_creation()
        
        elif self.state in [GameState.PLAYING, GameState.EXPLORATION, GameState.COMBAT]:
            self.screen.fill(COLOR_BG)
            
            # Draw map
            if self.map:
                self.draw_map()
            
            # Draw character panels
            for i, player in enumerate(self.players):
                is_active = (i == self.current_player_index)
                self.draw_character_panel(player, 700, 50 + i * 220, 450, is_active)
            
            # Draw log
            self.draw_log()
            
            # Draw current player indicator
            player = self.players[self.current_player_index]
            turn_text = FONT_MEDIUM.render(f"Ход: {player.name}", True, COLOR_HIGHLIGHT)
            self.screen.blit(turn_text, (700, 480))
            
            # Draw controls hint
            controls = "Стрелки: Движение | SPACE: Осмотр | TAB: Смена героя"
            controls_text = FONT_TINY.render(controls, True, COLOR_TEXT_DIM)
            self.screen.blit(controls_text, (700, 510))
            
            # Draw combat overlay
            if self.state == GameState.COMBAT:
                self.draw_combat_screen()
        
        elif self.state == GameState.GAME_OVER:
            self.screen.fill(COLOR_BG)
            game_over_text = FONT_LARGE.render("ИГРА ОКОНЧЕНА", True, COLOR_FAILURE)
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, 200))
            reason_text = FONT_MEDIUM.render(self.game_over_reason, True, COLOR_TEXT)
            self.screen.blit(reason_text, (SCREEN_WIDTH//2 - reason_text.get_width()//2, 300))
            restart_text = FONT_MEDIUM.render("Нажмите ENTER для рестарта", True, COLOR_TEXT_DIM)
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 400))
        
        elif self.state == GameState.VICTORY:
            self.screen.fill(COLOR_BG)
            victory_text = FONT_LARGE.render("ПОБЕДА!", True, COLOR_SUCCESS)
            self.screen.blit(victory_text, (SCREEN_WIDTH//2 - victory_text.get_width()//2, 200))
            restart_text = FONT_MEDIUM.render("Нажмите ENTER для новой игры", True, COLOR_TEXT_DIM)
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, 300))
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

def main():
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
