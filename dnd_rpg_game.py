import sys
import random
import math
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QTextEdit, 
                             QProgressBar, QGraphicsView, QGraphicsScene, 
                             QGraphicsEllipseItem, QGraphicsRectItem, 
                             QGraphicsPolygonItem, QMessageBox, QFrame)
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt6.QtGui import QFont, QColor, QPen, QBrush, QPainterPath, QPolygonF

# --- КОНСТАНТЫ И НАСТРОЙКИ ---
CELL_SIZE = 40
MAP_WIDTH = 15
MAP_HEIGHT = 10
COLORS = {
    'bg': QColor(30, 30, 30),
    'wall': QColor(100, 100, 100),
    'floor': QColor(50, 50, 50),
    'player1': QColor(52, 152, 219),  # Синий
    'player2': QColor(231, 76, 60),   # Красный
    'enemy': QColor(243, 156, 18),    # Оранжевый
    'loot': QColor(241, 196, 15),     # Желтый
    'text': QColor(236, 240, 241),
    'hp_good': QColor(46, 204, 113),
    'hp_bad': QColor(192, 57, 43),
    'mana': QColor(52, 152, 219)
}

class Character:
    def __init__(self, name, char_class, is_player=True):
        self.name = name
        self.char_class = char_class
        self.is_player = is_player
        self.max_hp = 100
        self.hp = 100
        self.max_mana = 50
        self.mana = 50
        self.strength = 10
        self.agility = 10
        self.intelligence = 10
        self.x = 1
        self.y = 1
        self.items = ["Зелье лечения"]
        self.abilities = []
        
        # Настройка классов
        if char_class == "Воин":
            self.max_hp = 120
            self.strength = 15
            self.abilities = ["Мощный удар", "Защитная стойка"]
        elif char_class == "Маг":
            self.max_mana = 80
            self.intelligence = 15
            self.abilities = ["Огненный шар", "Ледяная стрела"]
        elif char_class == "Плут":
            self.agility = 15
            self.abilities = ["Удар в спину", "Скрытность"]
        else: # Жрец
            self.max_hp = 110
            self.intelligence = 12
            self.abilities = ["Лечение", "Святой свет"]
            
        self.hp = self.max_hp
        self.mana = self.max_mana

    def roll_die(self, sides=20):
        return random.randint(1, sides)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp < 0: self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp: self.hp = self.max_hp

class GameScene(QGraphicsScene):
    def __init__(self, parent):
        super().__init__(parent)
        self.setBackgroundBrush(QBrush(COLORS['bg']))
        self.grid_items = []
        self.entity_items = {}
        self.draw_map()

    def draw_map(self):
        # Рисуем простую сетку подземелья
        for x in range(MAP_WIDTH):
            for y in range(MAP_HEIGHT):
                is_wall = (x == 0 or x == MAP_WIDTH-1 or y == 0 or y == MAP_HEIGHT-1)
                if random.random() < 0.1 and not (x==1 and y==1): # Случайные стены
                    is_wall = True
                
                rect = QGraphicsRectItem(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                rect.setPen(QPen(Qt.PenStyle.NoPen))
                rect.setBrush(QBrush(COLORS['wall'] if is_wall else COLORS['floor']))
                rect.setData(0, "wall" if is_wall else "floor")
                self.addItem(rect)
                self.grid_items.append((x, y, rect))

    def update_entities(self, players, enemies, loots):
        # Очистка старых сущностей
        for key in list(self.entity_items.keys()):
            item = self.entity_items.pop(key)
            self.removeItem(item)

        # Отрисовка игроков
        for i, p in enumerate(players):
            if p.hp > 0:
                color = COLORS['player1'] if i == 0 else COLORS['player2']
                item = QGraphicsEllipseItem(p.x * CELL_SIZE + 5, p.y * CELL_SIZE + 5, CELL_SIZE - 10, CELL_SIZE - 10)
                item.setBrush(QBrush(color))
                item.setPen(QPen(Qt.PenStyle.NoPen))
                self.addItem(item)
                self.entity_items[f"p{i}"] = item

        # Отрисовка врагов
        for i, e in enumerate(enemies):
            if e.hp > 0:
                path = QPainterPath()
                cx, cy = e.x * CELL_SIZE + CELL_SIZE/2, e.y * CELL_SIZE + CELL_SIZE/2
                path.moveTo(cx, e.y * CELL_SIZE + 5)
                path.lineTo(e.x * CELL_SIZE + 5, e.y * CELL_SIZE + CELL_SIZE - 5)
                path.lineTo(e.x * CELL_SIZE + CELL_SIZE - 5, e.y * CELL_SIZE + CELL_SIZE - 5)
                path.closeSubpath()
                item = QGraphicsPolygonItem(path.toFillPolygon())
                item.setBrush(QBrush(COLORS['enemy']))
                item.setPen(QPen(Qt.PenStyle.NoPen))
                self.addItem(item)
                self.entity_items[f"e{i}"] = item

        # Отрисовка лута
        for i, l in enumerate(loots):
            item = QGraphicsRectItem(l['x'] * CELL_SIZE + 10, l['y'] * CELL_SIZE + 10, 20, 20)
            item.setBrush(QBrush(COLORS['loot']))
            item.setPen(QPen(Qt.PenStyle.NoPen))
            self.addItem(item)
            self.entity_items[f"l{i}"] = item

class DnDGame(QMainWindow):
    def __init__(self):
        super().__init__()
        self.players = []
        self.enemies = []
        self.loots = []
        self.current_turn = 0
        self.game_state = "START" # START, PLAY, END
        self.scene = GameScene(self)
        
        self.initUI()
        self.show()

    def initUI(self):
        self.setWindowTitle("D&D RPG Adventure")
        self.setGeometry(100, 100, 1200, 800)
        self.setStyleSheet("background-color: #2c3e50; color: #ecf0f1;")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)

        # Левая панель: Карта
        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.view.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.view.setStyleSheet("border: 2px solid #7f8c8d; background-color: #2c3e50;")
        main_layout.addWidget(self.view, stretch=2)

        # Правая панель: Инфо и управление
        right_panel = QFrame()
        right_panel.setStyleSheet("background-color: #34495e; border-left: 2px solid #7f8c8d;")
        right_layout = QVBoxLayout(right_panel)
        
        # Заголовок
        title = QLabel("D&D ПРИКЛЮЧЕНИЕ")
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #f1c40f; margin: 10px;")
        right_layout.addWidget(title)

        # Статус бар
        self.status_label = QLabel("Нажмите 'Начать игру'")
        self.status_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #ecf0f1; padding: 5px;")
        right_layout.addWidget(self.status_label)

        # Карточки персонажей
        self.cards_layout = QVBoxLayout()
        right_layout.addLayout(self.cards_layout)

        # Журнал
        journal_label = QLabel("Журнал событий:")
        journal_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        right_layout.addWidget(journal_label)
        
        self.journal = QTextEdit()
        self.journal.setReadOnly(True)
        self.journal.setStyleSheet("background-color: #2c3e50; color: #ecf0f1; border: 1px solid #7f8c8d;")
        self.journal.setFont(QFont("Courier New", 10))
        right_layout.addWidget(self.journal)

        # Кнопки управления
        btn_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("Начать игру")
        self.start_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.start_btn.setStyleSheet("background-color: #27ae60; color: white; padding: 10px;")
        self.start_btn.clicked.connect(self.start_game)
        btn_layout.addWidget(self.start_btn)

        self.action_btn = QPushButton("Действие")
        self.action_btn.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.action_btn.setStyleSheet("background-color: #2980b9; color: white; padding: 10px;")
        self.action_btn.clicked.connect(self.perform_action)
        self.action_btn.setEnabled(False)
        btn_layout.addWidget(self.action_btn)

        right_layout.addLayout(btn_layout)

        main_layout.addWidget(right_panel, stretch=1)

    def log(self, message):
        self.journal.append(message)
        # Автопрокрутка вниз
        scrollbar = self.journal.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def start_game(self):
        self.log("--- НОВОЕ ПРИКЛЮЧЕНИЕ ---")
        self.players = [
            Character("Игрок 1", "Воин"),
            Character("Игрок 2", "Маг")
        ]
        # Спавн игроков в разных углах
        self.players[0].x, self.players[0].y = 2, 2
        self.players[1].x, self.players[1].y = 3, 2
        
        self.enemies = [Character("Гоблин", "Воин", is_player=False)]
        self.enemies[0].x, self.enemies[0].y = 10, 5
        self.enemies[0].hp = 60
        self.enemies[0].max_hp = 60

        self.loots = [{"x": 12, "y": 2, "type": "gold"}]

        self.scene.update_entities(self.players, self.enemies, self.loots)
        self.update_ui_cards()
        
        self.game_state = "PLAY"
        self.current_turn = 0
        self.status_label.setText(f"Ход: {self.players[self.current_turn].name}")
        self.start_btn.setEnabled(False)
        self.action_btn.setEnabled(True)
        self.log(f"Игроки готовы. Ходит {self.players[self.current_turn].name}.")

    def update_ui_cards(self):
        # Очистка старых карточек
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget(): item.widget().deleteLater()

        for i, p in enumerate(self.players):
            card = QFrame()
            card.setStyleSheet(f"background-color: {'#2c3e50' if i != self.current_turn else '#3e5871'}; border: 1px solid #7f8c8d; border-radius: 5px;")
            layout = QVBoxLayout(card)
            
            name_lbl = QLabel(f"{p.name} ({p.char_class})")
            name_lbl.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            name_lbl.setStyleSheet("color: #f1c40f;")
            layout.addWidget(name_lbl)

            # HP Bar
            hp_bar = QProgressBar()
            hp_bar.setRange(0, p.max_hp)
            hp_bar.setValue(p.hp)
            hp_bar.setStyleSheet("""
                QProgressBar {background-color: #555; border-radius: 3px; text-align: center;}
                QProgressBar::chunk {background-color: #e74c3c; border-radius: 3px;}
            """)
            if p.hp > p.max_hp * 0.5:
                hp_bar.setStyleSheet(hp_bar.styleSheet().replace("#e74c3c", "#2ecc71"))
            layout.addWidget(hp_bar)
            layout.addWidget(QLabel(f"HP: {p.hp}/{p.max_hp}"))

            # Mana Bar
            mana_bar = QProgressBar()
            mana_bar.setRange(0, p.max_mana)
            mana_bar.setValue(p.mana)
            mana_bar.setStyleSheet("""
                QProgressBar {background-color: #555; border-radius: 3px;}
                QProgressBar::chunk {background-color: #3498db; border-radius: 3px;}
            """)
            layout.addWidget(mana_bar)
            layout.addWidget(QLabel(f"MP: {p.mana}/{p.max_mana}"))

            abilities_lbl = QLabel("Навыки: " + ", ".join(p.abilities))
            abilities_lbl.setFont(QFont("Arial", 9))
            abilities_lbl.setWordWrap(True)
            layout.addWidget(abilities_lbl)

            self.cards_layout.addWidget(card)

    def perform_action(self):
        if self.game_state != "PLAY": return

        actor = self.players[self.current_turn]
        self.log(f"\n> {actor.name} совершает действие...")
        
        # Простая логика: бросок кубика
        roll = actor.roll_die()
        self.log(f"Бросок d20: {roll}")

        if roll >= 15:
            self.log("УСПЕХ! Вы наносите мощный удар.")
            if self.enemies and self.enemies[0].hp > 0:
                dmg = random.randint(10, 20) + actor.strength
                self.enemies[0].take_damage(dmg)
                self.log(f"Гоблин получил {dmg} урона.")
                if self.enemies[0].hp <= 0:
                    self.log("ВРАГ ПОВЕРЖЕН!")
                    self.enemies = []
                    self.scene.update_entities(self.players, self.enemies, self.loots)
                    self.end_game(True)
                    return
        elif roll >= 10:
            self.log("Обычный успех. Небольшой урон.")
            if self.enemies and self.enemies[0].hp > 0:
                dmg = random.randint(5, 10)
                self.enemies[0].take_damage(dmg)
                self.log(f"Гоблин получил {dmg} урона.")
        else:
            self.log("НЕУДАЧА! Вы промахнулись.")

        # Ход врага (если жив)
        if self.enemies and self.enemies[0].hp > 0:
            self.log("Ход Гоблина...")
            enemy_roll = self.enemies[0].roll_die()
            if enemy_roll >= 12:
                dmg = random.randint(5, 12)
                actor.take_damage(dmg)
                self.log(f"Гоблин атакует и наносит {dmg} урона {actor.name}!")
                if actor.hp <= 0:
                    self.log(f"{actor.name} погибает...")
                    # Проверка на поражение всех игроков упрощена
            else:
                self.log("Гоблин промахнулся.")

        self.scene.update_entities(self.players, self.enemies, self.loots)
        self.update_ui_cards()

        # Передача хода
        self.current_turn = (self.current_turn + 1) % len(self.players)
        self.status_label.setText(f"Ход: {self.players[self.current_turn].name}")
        self.update_ui_cards() # Обновить подсветку активного игрока

    def end_game(self, victory):
        self.game_state = "END"
        self.action_btn.setEnabled(False)
        msg = "ПОБЕДА! Подземелье зачищено." if victory else "ПОРАЖЕНИЕ..."
        self.status_label.setText(msg)
        self.status_label.setStyleSheet("color: #f1c40f; font-weight: bold; font-size: 14px;")
        QMessageBox.information(self, "Конец игры", msg)

def main():
    app = QApplication(sys.argv)
    # Шрифт по умолчанию
    font = QFont("Arial", 10)
    app.setFont(font)
    
    game = DnDGame()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
