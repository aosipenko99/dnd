import sys
import random
import math
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                             QGridLayout, QFrame, QScrollArea, QDialog, QListWidget, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont, QPolygonF, QFontMetrics

# --- КОНСТАНТЫ И НАСТРОЙКИ ---
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
GRID_SIZE = 40
MAP_WIDTH = 20
MAP_HEIGHT = 15

COLORS = {
    'bg': QColor(30, 30, 30),
    'grid': QColor(50, 50, 50),
    'player1': QColor(60, 100, 255), # Синий
    'player2': QColor(255, 80, 80),  # Красный
    'enemy': QColor(200, 50, 50),    # Темно-красный
    'wall': QColor(100, 100, 100),
    'floor': QColor(40, 40, 40),
    'text': QColor(220, 220, 220),
    'highlight': QColor(255, 255, 100, 100)
}

class Character:
    def __init__(self, name, char_class, is_player=True, x=1, y=1):
        self.name = name
        self.char_class = char_class
        self.is_player = is_player
        self.x = x
        self.y = y
        self.max_hp = 100 if char_class == "Воин" else 80
        self.hp = self.max_hp
        self.mp = 50 if char_class == "Маг" else 20
        self.max_mp = self.mp
        self.strength = 16 if char_class == "Воин" else 10
        self.dexterity = 12 if char_class == "Плут" else 10
        self.intelligence = 16 if char_class == "Маг" else 10
        self.abilities = self.get_abilities()
        self.inventory = ["Зелье лечения", "Факел"]
        self.dead = False

    def get_abilities(self):
        if self.char_class == "Воин":
            return ["Атака мечом", "Щит", "Рывок", "Мощный удар"]
        elif self.char_class == "Маг":
            return ["Огненный шар", "Лечение", "Щит магии", "Молния"]
        elif self.char_class == "Плут":
            return ["Удар в спину", "Скрытность", "Отравленный клинок", "Побег"]
        else: # Жрец
            return ["Удар булавой", "Божественное лечение", "Святость", "Воскрешение"]

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.hp = 0
            self.dead = True

    def heal(self, amount):
        self.hp = min(self.hp + amount, self.max_hp)

class GameMap:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)] # 0: пол, 1: стена
        self.generate_dungeon()

    def generate_dungeon(self):
        # Простая генерация: границы - стены, внутри случайно
        for y in range(self.height):
            for x in range(self.width):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    self.grid[y][x] = 1
                else:
                    self.grid[y][x] = 1 if random.random() < 0.2 else 0
        
        # Очищаем центр для старта
        center_x, center_y = self.width // 2, self.height // 2
        for y in range(center_y - 2, center_y + 3):
            for x in range(center_x - 2, center_x + 3):
                if 0 <= y < self.height and 0 <= x < self.width:
                    self.grid[y][x] = 0

class MapWidget(QWidget):
    def __init__(self, game_map, characters, enemies, items):
        super().__init__()
        self.game_map = game_map
        self.characters = characters
        self.enemies = enemies
        self.items = items
        self.setFixedSize(MAP_WIDTH * GRID_SIZE, MAP_HEIGHT * GRID_SIZE)
        self.setStyleSheet("background-color: #1e1e1e;")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Рисуем карту
        for y in range(self.game_map.height):
            for x in range(self.game_map.width):
                rect = QRectF(x * GRID_SIZE, y * GRID_SIZE, GRID_SIZE, GRID_SIZE)
                if self.game_map.grid[y][x] == 1:
                    painter.setBrush(QBrush(COLORS['wall']))
                    painter.setPen(Qt.PenStyle.NoPen)
                else:
                    painter.setBrush(QBrush(COLORS['floor']))
                    painter.setPen(QPen(COLORS['grid'], 1))
                painter.drawRect(rect)

        # Рисуем предметы (сокровища)
        for item in self.items:
            cx = item['x'] * GRID_SIZE + GRID_SIZE // 2
            cy = item['y'] * GRID_SIZE + GRID_SIZE // 2
            painter.setBrush(QBrush(QColor(255, 215, 0))) # Золото
            painter.drawEllipse(QPointF(cx, cy), 8, 8)

        # Рисуем врагов (треугольники)
        for enemy in self.enemies:
            if enemy.dead: continue
            cx = enemy.x * GRID_SIZE + GRID_SIZE // 2
            cy = enemy.y * GRID_SIZE + GRID_SIZE // 2
            poly = QPolygonF()
            poly.append(QPointF(cx, cy - 15))
            poly.append(QPointF(cx - 12, cy + 12))
            poly.append(QPointF(cx + 12, cy + 12))
            painter.setBrush(QBrush(COLORS['enemy']))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawPolygon(poly)

        # Рисуем игроков (круги)
        for char in self.characters:
            if char.dead: continue
            cx = char.x * GRID_SIZE + GRID_SIZE // 2
            cy = char.y * GRID_SIZE + GRID_SIZE // 2
            color = COLORS['player1'] if char.name == "Игрок 1" else COLORS['player2']
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(Qt.GlobalColor.white, 2))
            painter.drawEllipse(QPointF(cx, cy), 14, 14)

class CharacterCard(QFrame):
    def __init__(self, character):
        super().__init__()
        self.character = character
        self.setStyleSheet("QFrame { background-color: #2b2b2b; border: 1px solid #555; border-radius: 5px; color: white; }")
        layout = QVBoxLayout()
        
        title = QLabel(f"<b>{character.name}</b> ({character.char_class})")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.hp_label = QLabel(f"HP: {character.hp}/{character.max_hp}")
        self.mp_label = QLabel(f"MP: {character.mp}/{character.max_mp}")
        layout.addWidget(self.hp_label)
        layout.addWidget(self.mp_label)

        self.abilities_btn = QPushButton("Способности")
        # ИСПРАВЛЕНО: Правильное подключение сигнала в PyQt6
        self.abilities_btn.clicked.connect(self.show_abilities)
        layout.addWidget(self.abilities_btn)

        self.items_btn = QPushButton("Предметы")
        self.items_btn.clicked.connect(self.show_items)
        layout.addWidget(self.items_btn)

        self.setLayout(layout)
        self.update_stats()

    def update_stats(self):
        self.hp_label.setText(f"HP: {self.character.hp}/{self.character.max_hp}")
        self.mp_label.setText(f"MP: {self.character.mp}/{self.character.max_mp}")
        if self.character.dead:
            self.hp_label.setStyleSheet("color: red; font-weight: bold;")
            self.hp_label.setText("ПОГИБ")

    def show_abilities(self):
        abilities = "\n".join([f"{i+1}. {a}" for i, a in enumerate(self.character.abilities)])
        QMessageBox.information(self, f"Способности {self.character.name}", abilities)

    def show_items(self):
        items = "\n".join([f"- {item}" for item in self.character.inventory])
        QMessageBox.information(self, f"Инвентарь {self.character.name}", items if items else "Пусто")

class DnDGame(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("D&D RPG: Подземелье")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setStyleSheet("background-color: #121212; color: white;")

        self.game_map = GameMap(MAP_WIDTH, MAP_HEIGHT)
        self.players = []
        self.enemies = []
        self.items = []
        self.turn_index = 0
        self.game_over = False

        self.init_game()
        self.initUI()

    def init_game(self):
        # Создаем игроков
        p1 = Character("Игрок 1", "Воин", x=10, y=7)
        p2 = Character("Игрок 2", "Маг", x=11, y=7)
        self.players = [p1, p2]

        # Создаем врагов
        e1 = Character("Гоблин", "Плут", is_player=False, x=5, y=5)
        e2 = Character("Орк", "Воин", is_player=False, x=15, y=10)
        self.enemies = [e1, e2]

        # Создаем предметы
        self.items = [{'x': 8, 'y': 8, 'name': 'Зелье'}, {'x': 18, 'y': 3, 'name': 'Меч'}]

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Левая панель: Карта
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.map_widget = MapWidget(self.game_map, self.players, self.enemies, self.items)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(self.map_widget)
        left_layout.addWidget(scroll)
        
        # Кнопки управления
        controls = QWidget()
        ctrl_layout = QHBoxLayout(controls)
        btn_up = QPushButton("⬆")
        btn_up.clicked.connect(lambda: self.move_player(0, -1))
        btn_down = QPushButton("⬇")
        btn_down.clicked.connect(lambda: self.move_player(0, 1))
        btn_left = QPushButton("⬅")
        btn_left.clicked.connect(lambda: self.move_player(-1, 0))
        btn_right = QPushButton("➡")
        btn_right.clicked.connect(lambda: self.move_player(1, 0))
        
        btn_attack = QPushButton("⚔ Атака")
        btn_attack.clicked.connect(self.perform_attack)
        
        ctrl_layout.addWidget(btn_up)
        ctrl_layout.addWidget(btn_left)
        ctrl_layout.addWidget(btn_down)
        ctrl_layout.addWidget(btn_right)
        ctrl_layout.addWidget(btn_attack)
        left_layout.addWidget(controls)

        main_layout.addWidget(left_panel, stretch=2)

        # Правая панель: Инфо и Лог
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Карточки персонажей
        cards_layout = QHBoxLayout()
        self.card1 = CharacterCard(self.players[0])
        self.card2 = CharacterCard(self.players[1])
        cards_layout.addWidget(self.card1)
        cards_layout.addWidget(self.card2)
        right_layout.addLayout(cards_layout)

        # Лог событий
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setStyleSheet("background-color: #000; color: #0f0; font-family: Consolas;")
        self.log_box.append("=== Добро пожаловать в подземелье! ===")
        self.log_box.append(f"Ход: {self.players[self.turn_index].name}")
        right_layout.addWidget(QLabel("Журнал приключений:"))
        right_layout.addWidget(self.log_box)

        main_layout.addWidget(right_panel, stretch=1)

    def log(self, message):
        self.log_box.append(message)
        self.log_box.verticalScrollBar().setValue(self.log_box.verticalScrollBar().maximum())

    def move_player(self, dx, dy):
        if self.game_over: return
        
        current_char = self.players[self.turn_index]
        new_x = current_char.x + dx
        new_y = current_char.y + dy

        # Проверка границ и стен
        if not (0 <= new_x < self.game_map.width and 0 <= new_y < self.game_map.height):
            self.log("Нельзя выйти за пределы карты.")
            return
        if self.game_map.grid[new_y][new_x] == 1:
            self.log("Там стена!")
            return
        
        # Проверка на других персонажей
        for p in self.players:
            if p != current_char and p.x == new_x and p.y == new_y:
                self.log("Там стоит другой игрок.")
                return
        for e in self.enemies:
            if not e.dead and e.x == new_x and e.y == new_y:
                self.log("Там враг! Используйте атаку.")
                return

        # Движение
        current_char.x = new_x
        current_char.y = new_y
        self.log(f"{current_char.name} переместился на ({new_x}, {new_y}).")
        
        # Проверка предметов
        for item in self.items[:]:
            if item['x'] == new_x and item['y'] == new_y:
                current_char.inventory.append(item['name'])
                self.items.remove(item)
                self.log(f"Подобрал предмет: {item['name']}!")

        self.next_turn()

    def perform_attack(self):
        if self.game_over: return
        current_char = self.players[self.turn_index]
        
        # Ищем врага рядом
        target = None
        for e in self.enemies:
            if e.dead: continue
            dist = abs(e.x - current_char.x) + abs(e.y - current_char.y)
            if dist <= 2: # Дистанция атаки
                target = e
                break
        
        if not target:
            self.log("Нет врагов в радиусе атаки!")
            return

        # Бросок кубика
        roll = random.randint(1, 20)
        bonus = current_char.strength if current_char.char_class == "Воин" else current_char.dexterity
        total = roll + bonus
        
        self.log(f"{current_char.name} атакует {target.name}. Бросок: {roll} + {bonus} = {total}")

        if roll == 20 or total >= 15:
            dmg = random.randint(10, 20) + (bonus // 2)
            if roll == 20:
                dmg *= 2
                self.log("КРИТИЧЕСКИЙ УДАР!")
            target.take_damage(dmg)
            self.log(f"Нанесено {dmg} урона!")
            if target.dead:
                self.log(f"{target.name} погиб!")
        else:
            self.log("Промах!")

        self.next_turn()

    def enemy_turn(self):
        for enemy in self.enemies:
            if enemy.dead: continue
            
            # Простой ИИ: идти к ближайшему игроку
            targets = [p for p in self.players if not p.dead]
            if not targets: continue
            
            nearest = min(targets, key=lambda p: abs(p.x - enemy.x) + abs(p.y - enemy.y))
            dist = abs(nearest.x - enemy.x) + abs(nearest.y - enemy.y)
            
            if dist <= 1:
                # Атака
                roll = random.randint(1, 20)
                if roll + enemy.strength >= 12:
                    dmg = random.randint(5, 12)
                    nearest.take_damage(dmg)
                    self.log(f"{enemy.name} атакует {nearest.name} и наносит {dmg} урона!")
                    if nearest.dead:
                        self.log(f"{nearest.name} ПОГИБ!")
                        self.check_game_over()
                else:
                    self.log(f"{enemy.name} промахнулся по {nearest.name}.")
            else:
                # Движение
                dx = 0 if nearest.x == enemy.x else (1 if nearest.x > enemy.x else -1)
                dy = 0 if nearest.y == enemy.y else (1 if nearest.y > enemy.y else -1)
                
                # Попытка двигаться по X или Y
                new_x, new_y = enemy.x + dx, enemy.y
                if self.game_map.grid[new_y][new_x] == 0 and not any((p.x == new_x and p.y == new_y) for p in self.players if not p.dead):
                    enemy.x = new_x
                else:
                    new_x, new_y = enemy.x, enemy.y + dy
                    if self.game_map.grid[new_y][new_x] == 0 and not any((p.x == new_x and p.y == new_y) for p in self.players if not p.dead):
                        enemy.y = new_y

    def next_turn(self):
        if self.game_over: return
        
        self.turn_index = (self.turn_index + 1) % len(self.players)
        
        # Обновляем UI
        self.card1.update_stats()
        self.card2.update_stats()
        self.map_widget.update()
        
        current_name = self.players[self.turn_index].name
        self.log(f"--- Ход: {current_name} ---")
        
        # Ход врагов после хода второго игрока
        if self.turn_index == 0:
            QTimer.singleShot(1000, self.enemy_turn) # Небольшая задержка для читаемости

    def check_game_over(self):
        alive_players = [p for p in self.players if not p.dead]
        if not alive_players:
            self.game_over = True
            QMessageBox.critical(self, "Game Over", "Все герои погибли. Приключение окончено.")
            sys.exit()

def main():
    app = QApplication(sys.argv)
    # Шрифт по умолчанию
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = DnDGame()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
