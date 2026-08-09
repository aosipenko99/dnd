import sys
import random
import math
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                             QFrame, QScrollArea, QSizePolicy, QMessageBox)
from PyQt6.QtGui import (QPainter, QColor, QPen, QBrush, QFont, QPolygon, 
                         QFontDatabase, QFontMetrics, QIcon)
from PyQt6.QtCore import Qt, QPointF, QRect, QTimer

# --- КОНСТАНТЫ И НАСТРОЙКИ ---
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
CELL_SIZE = 40
MAP_WIDTH = 20
MAP_HEIGHT = 15
GRID_COLOR = QColor(50, 50, 50)
WALL_COLOR = QColor(30, 30, 40)
FLOOR_COLOR = QColor(20, 20, 25)
PLAYER1_COLOR = QColor(50, 100, 255) # Синий
PLAYER2_COLOR = QColor(255, 80, 80)  # Красный
ENEMY_COLOR = QColor(200, 50, 50)    # Темно-красный
GOLD_COLOR = QColor(255, 215, 0)     # Золотой
TEXT_COLOR = QColor(220, 220, 220)

class Character:
    def __init__(self, name, char_class, is_player=True):
        self.name = name
        self.char_class = char_class
        self.is_player = is_player
        self.max_hp = 100
        self.hp = 100
        self.max_mp = 50
        self.mp = 50
        self.strength = 10
        self.agility = 10
        self.intelligence = 10
        self.level = 1
        self.exp = 0
        self.x = 1
        self.y = 1
        self.inventory = ["Зелье лечения"]
        self.abilities = []
        
        # Настройка классов
        if char_class == "Воин":
            self.max_hp = 120
            self.strength = 15
            self.abilities = ["Мощный удар", "Защитная стойка"]
        elif char_class == "Маг":
            self.max_mp = 80
            self.intelligence = 15
            self.abilities = ["Огненный шар", "Ледяная стрела"]
        elif char_class == "Плут":
            self.agility = 15
            self.abilities = ["Скрытая атака", "Уворот"]
        elif char_class == "Жрец":
            self.max_mp = 70
            self.intelligence = 12
            self.strength = 12
            self.abilities = ["Лечение", "Святой свет"]
            
        self.hp = self.max_hp
        self.mp = self.max_mp

    def roll_die(self, sides=20):
        return random.randint(1, sides)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp < 0: self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp: self.hp = self.max_hp

class GameMap:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)] # 0 - пол, 1 - стена
        self.entities = []
        self.enemies = []
        self.loot = []
        self.generate_dungeon()

    def generate_dungeon(self):
        # Простая генерация комнат и коридоров
        for y in range(self.height):
            for x in range(self.width):
                if x == 0 or x == self.width - 1 or y == 0 or y == self.height - 1:
                    self.grid[y][x] = 1
                elif random.random() < 0.2:
                    self.grid[y][x] = 1
        
        # Очистка центра для старта
        for y in range(1, 5):
            for x in range(1, 5):
                self.grid[y][x] = 0
                
        # Добавление врагов и лута
        for _ in range(5):
            ex, ey = random.randint(2, self.width-3), random.randint(2, self.height-3)
            if self.grid[ey][ex] == 0:
                self.enemies.append({"x": ex, "y": ey, "hp": 50, "name": "Гоблин"})
        
        for _ in range(3):
            lx, ly = random.randint(2, self.width-3), random.randint(2, self.height-3)
            if self.grid[ly][lx] == 0:
                self.loot.append({"x": lx, "y": ly, "type": "gold", "value": 50})

    def is_walkable(self, x, y):
        if x < 0 or x >= self.width or y < 0 or y >= self.height:
            return False
        if self.grid[y][x] == 1:
            return False
        # Проверка на столкновение с другими сущностями можно добавить здесь
        return True

class MapWidget(QWidget):
    def __init__(self, game_map, players, enemies):
        super().__init__()
        self.game_map = game_map
        self.players = players
        self.enemies = enemies
        self.setMinimumSize(MAP_WIDTH * CELL_SIZE, MAP_HEIGHT * CELL_SIZE)
        self.setMaximumSize(MAP_WIDTH * CELL_SIZE, MAP_HEIGHT * CELL_SIZE)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Рисуем карту
        for y in range(self.game_map.height):
            for x in range(self.game_map.width):
                rect = QRect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                if self.game_map.grid[y][x] == 1:
                    painter.setBrush(QBrush(WALL_COLOR))
                    painter.setPen(QPen(WALL_COLOR.darker(120)))
                else:
                    painter.setBrush(QBrush(FLOOR_COLOR))
                    painter.setPen(QPen(GRID_COLOR))
                painter.drawRect(rect)

        # Рисуем лут
        for item in self.game_map.loot:
            cx = item["x"] * CELL_SIZE + CELL_SIZE // 2
            cy = item["y"] * CELL_SIZE + CELL_SIZE // 2
            painter.setBrush(QBrush(GOLD_COLOR))
            painter.setPen(QPen(GOLD_COLOR))
            painter.drawEllipse(QPointF(cx, cy), 8, 8)

        # Рисуем врагов (треугольники)
        for enemy in self.enemies:
            if enemy["hp"] > 0:
                cx = enemy["x"] * CELL_SIZE + CELL_SIZE // 2
                cy = enemy["y"] * CELL_SIZE + CELL_SIZE // 2
                poly = QPolygon()
                poly.append(QPointF(cx, cy - 15))
                poly.append(QPointF(cx - 12, cy + 12))
                poly.append(QPointF(cx + 12, cy + 12))
                painter.setBrush(QBrush(ENEMY_COLOR))
                painter.setPen(QPen(ENEMY_COLOR.darker()))
                painter.drawPolygon(poly)

        # Рисуем игроков (круги)
        for i, player in enumerate(self.players):
            if player.hp > 0:
                cx = player.x * CELL_SIZE + CELL_SIZE // 2
                cy = player.y * CELL_SIZE + CELL_SIZE // 2
                color = PLAYER1_COLOR if i == 0 else PLAYER2_COLOR
                painter.setBrush(QBrush(color))
                painter.setPen(QPen(color.darker(), 2))
                painter.drawEllipse(QPointF(cx, cy), 15, 15)
                
                # Полоска здоровья над игроком
                hp_percent = player.hp / player.max_hp
                bar_width = 30
                bar_height = 4
                bar_x = cx - bar_width // 2
                bar_y = cy - 25
                
                # Фон полоски
                painter.setBrush(QBrush(Qt.GlobalColor.black))
                painter.drawRect(int(bar_x), int(bar_y), bar_width, bar_height)
                
                # Здоровье
                painter.setBrush(QBrush(QColor(0, 255, 0) if hp_percent > 0.5 else QColor(255, 0, 0)))
                painter.drawRect(int(bar_x), int(bar_y), int(bar_width * hp_percent), bar_height)

class CharacterCard(QFrame):
    def __init__(self, character, color):
        super().__init__()
        self.character = character
        self.setStyleSheet(f"background-color: #333; border: 2px solid {color.name()}; border-radius: 10px; color: white;")
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        title = QLabel(f"<h3>{self.character.name}</h3>")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        info = QLabel(f"Класс: {self.character.char_class}<br>Уровень: {self.character.level}")
        info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(info)
        
        self.hp_label = QLabel(f"HP: {self.character.hp}/{self.character.max_hp}")
        layout.addWidget(self.hp_label)
        
        self.mp_label = QLabel(f"MP: {self.character.mp}/{self.character.max_mp}")
        layout.addWidget(self.mp_label)
        
        stats = QLabel(f"Сила: {self.character.strength}<br>Ловкость: {self.character.agility}<br>Инт: {self.character.intelligence}")
        layout.addWidget(stats)
        
        abilities = ", ".join(self.character.abilities)
        abil_label = QLabel(f"<b>Навыки:</b><br>{abilities}")
        abil_label.setWordWrap(True)
        layout.addWidget(abil_label)
        
        items = ", ".join(self.character.inventory)
        inv_label = QLabel(f"<b>Инвентарь:</b><br>{items}")
        inv_label.setWordWrap(True)
        layout.addWidget(inv_label)
        
        self.setLayout(layout)
        self.update_stats()

    def update_stats(self):
        self.hp_label.setText(f"HP: {self.character.hp}/{self.character.max_hp}")
        self.mp_label.setText(f"MP: {self.character.mp}/{self.character.max_mp}")
        items = ", ".join(self.character.inventory)
        self.findChild(QLabel, None) # Хак для обновления, в реальном проекте лучше использовать сигналы
        # Простое обновление текста инвентаря (находим последний QLabel)
        widgets = self.findChildren(QLabel)
        if len(widgets) > 5:
             widgets[-1].setText(f"<b>Инвентарь:</b><br>{items}")

class DnDGame(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("D&D RPG Adventure")
        self.setGeometry(100, 100, WINDOW_WIDTH, WINDOW_HEIGHT)
        
        self.players = [
            Character("Игрок 1", "Воин"),
            Character("Игрок 2", "Маг")
        ]
        self.game_map = GameMap(MAP_WIDTH, MAP_HEIGHT)
        self.current_player_idx = 0
        self.log_messages = ["Добро пожаловать в подземелье!", "Ход игрока 1."]
        
        self.initUI()
        self.update_map()

    def initUI(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        # Левая панель: Карта
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.map_widget = MapWidget(self.game_map, self.players, self.game_map.enemies)
        self.map_widget.setStyleSheet("background-color: #1a1a1a; border: 1px solid #555;")
        left_layout.addWidget(self.map_widget)
        
        # Кнопки управления
        controls = QWidget()
        ctrl_layout = QHBoxLayout(controls)
        btn_up = QPushButton("⬆")
        btn_down = QPushButton("⬇")
        btn_left = QPushButton("⬅")
        btn_right = QPushButton("➡")
        btn_act = QPushButton("Действие (Space)")
        
        btn_up.clicked.connect(lambda: self.move_player(0, -1))
        btn_down.clicked.connect(lambda: self.move_player(0, 1))
        btn_left.connect(lambda: self.move_player(-1, 0)) # Ошибка в lambda ниже, исправим
        btn_left.clicked.connect(lambda: self.move_player(-1, 0))
        btn_right.clicked.connect(lambda: self.move_player(1, 0))
        btn_act.clicked.connect(self.perform_action)
        
        btn_up.setFixedSize(50, 50)
        btn_down.setFixedSize(50, 50)
        btn_left.setFixedSize(50, 50)
        btn_right.setFixedSize(50, 50)
        btn_act.setFixedHeight(50)
        
        ctrl_layout.addStretch()
        ctrl_layout.addWidget(btn_up)
        ctrl_layout.addStretch()
        ctrl_layout.addWidget(btn_left)
        ctrl_layout.addWidget(btn_act)
        ctrl_layout.addWidget(btn_right)
        ctrl_layout.addStretch()
        ctrl_layout.addWidget(btn_down)
        ctrl_layout.addStretch()
        
        left_layout.addWidget(controls)
        
        # Центральная панель: Лог
        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setStyleSheet("background-color: #222; color: #ddd; font-family: Consolas;")
        self.update_log()
        center_layout.addWidget(self.log_display)
        
        instruction = QLabel("Управление: Стрелки - движение, Space - действие/атака, Tab - пропуск хода")
        instruction.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instruction.setStyleSheet("color: #aaa; padding: 5px;")
        center_layout.addWidget(instruction)

        # Правая панель: Персонажи
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.addWidget(QLabel("<h2>Персонажи</h2>"))
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        self.cards_layout = QVBoxLayout(scroll_content)
        
        self.card1 = CharacterCard(self.players[0], PLAYER1_COLOR)
        self.card2 = CharacterCard(self.players[1], PLAYER2_COLOR)
        
        self.cards_layout.addWidget(self.card1)
        self.cards_layout.addWidget(self.card2)
        self.cards_layout.addStretch()
        
        scroll.setWidget(scroll_content)
        right_layout.addWidget(scroll)
        
        # Сборка главного лейаута
        main_layout.addWidget(left_panel, 3)
        main_layout.addWidget(center_panel, 2)
        main_layout.addWidget(right_panel, 2)
        
        self.setStyleSheet("background-color: #121212;")

    def update_map(self):
        self.map_widget.update()

    def update_log(self):
        self.log_display.clear()
        for msg in self.log_messages[-20:]:
            self.log_display.append(msg)
        self.log_display.verticalScrollBar().setValue(self.log_display.verticalScrollBar().maximum())

    def add_log(self, message):
        self.log_messages.append(message)
        self.update_log()

    def move_player(self, dx, dy):
        player = self.players[self.current_player_idx]
        new_x = player.x + dx
        new_y = player.y + dy
        
        if self.game_map.is_walkable(new_x, new_y):
            # Проверка на врага
            enemy_hit = None
            for enemy in self.game_map.enemies:
                if enemy["hp"] > 0 and enemy["x"] == new_x and enemy["y"] == new_y:
                    enemy_hit = enemy
                    break
            
            if enemy_hit:
                self.add_log(f"{player.name} пытается атаковать {enemy_hit['name']}!")
                self.combat_round(player, enemy_hit)
            else:
                player.x = new_x
                player.y = new_y
                self.add_log(f"{player.name} переместился.")
                self.check_loot(player)
            
            self.switch_turn()
            self.update_map()
            self.update_cards()
        else:
            self.add_log("Нельзя пройти сквозь стены!")

    def check_loot(self, player):
        for i, item in enumerate(self.game_map.loot):
            if item["x"] == player.x and item["y"] == player.y:
                if item["type"] == "gold":
                    player.inventory.append(f"Золото ({item['value']})")
                    self.add_log(f"{player.name} нашел золото: {item['value']}!")
                self.game_map.loot.pop(i)
                self.update_map()
                break

    def combat_round(self, player, enemy):
        roll = player.roll_die()
        damage = 0
        if roll >= 10:
            damage = max(5, player.strength + player.roll_die(6))
            enemy["hp"] -= damage
            self.add_log(f"Атака успешна! Нанесено {damage} урона.")
            if enemy["hp"] <= 0:
                self.add_log(f"{enemy['name']} повержен!")
                player.exp += 50
        else:
            self.add_log(f"Атака промахнулась (выпало {roll}).")
        
        # Ответный удар врага если он жив
        if enemy["hp"] > 0:
            enemy_roll = enemy.get("roll", 10) # Упрощенно
            if enemy_roll >= 8:
                dmg_taken = max(2, 5 + random.randint(0, 4))
                player.take_damage(dmg_taken)
                self.add_log(f"{enemy['name']} контратакует! Вы получили {dmg_taken} урона.")
                if player.hp <= 0:
                    self.add_log(f"{player.name} погиб!")
                    QMessageBox.critical(self, "Game Over", f"{player.name} погиб в бою.")
        
        self.update_cards()

    def perform_action(self):
        player = self.players[self.current_player_idx]
        self.add_log(f"{player.name} использует способность или ждет...")
        # Здесь можно добавить логику выбора способности
        self.switch_turn()

    def switch_turn(self):
        self.current_player_idx = 1 - self.current_player_idx
        next_p = self.players[self.current_player_idx]
        self.add_log(f"--- Ход игрока: {next_p.name} ---")
        self.update_cards() # Чтобы подсветить текущего игрока можно добавить визуальный эффект

    def update_cards(self):
        self.card1.update_stats()
        self.card2.update_stats()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Up:
            self.move_player(0, -1)
        elif event.key() == Qt.Key.Key_Down:
            self.move_player(0, 1)
        elif event.key() == Qt.Key.Key_Left:
            self.move_player(-1, 0)
        elif event.key() == Qt.Key.Key_Right:
            self.move_player(1, 0)
        elif event.key() == Qt.Key.Key_Space:
            self.perform_action()
        elif event.key() == Qt.Key.Key_Tab:
            self.switch_turn()

def main():
    app = QApplication(sys.argv)
    
    # Шрифт (опционально)
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    window = DnDGame()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
