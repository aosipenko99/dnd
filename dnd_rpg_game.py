#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
D&D Style Text RPG - Desktop Application
Master of Dungeons game for 2 players with PyQt6 GUI
"""

import sys
import random
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QTextEdit, QLineEdit, QPushButton, 
                             QLabel, QGroupBox, QGridLayout, QScrollArea, 
                             QSplitter, QFrame, QTabWidget)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor, QPalette


class Character:
    """Character class with stats and inventory"""
    
    def __init__(self, name, race, archetype, strength, dexterity, intelligence, charisma, item, flaw):
        self.name = name
        self.race = race
        self.archetype = archetype
        self.stats = {
            'Сила': strength,
            'Ловкость': dexterity,
            'Интеллект': intelligence,
            'Харизма': charisma
        }
        self.item = item
        self.flaw = flaw
        self.assigned = False
        
    def get_modifier(self, stat_value):
        """Get modifier based on stat value"""
        if stat_value <= 8:
            return -1
        elif stat_value <= 14:
            return 1
        else:
            return 3
    
    def roll_stat(self):
        """Roll d20 for all stats"""
        for stat in self.stats:
            self.stats[stat] = random.randint(1, 20)
    
    def get_total(self, stat_name):
        """Get total roll result with modifier"""
        base_roll = random.randint(1, 20)
        modifier = self.get_modifier(self.stats[stat_name])
        return base_roll, modifier, base_roll + modifier


class AdventureGame:
    """Main game logic controller"""
    
    def __init__(self):
        self.stage = 1  # 1: Intro, 2: Character Selection, 3: Rules, 4: Game
        self.players_count = 2
        self.characters = []
        self.player_characters = {}  # player_name -> character
        self.current_turn = 0
        self.adventure_title = ""
        self.adventure_genre = ""
        self.adventure_hook = ""
        self.game_log = []
        self.generate_adventure()
        self.generate_characters()
    
    def generate_adventure(self):
        """Generate adventure introduction"""
        adventures = [
            {
                'title': "Тень над Штормградом",
                'genre': "Тёмное фэнтези",
                'hook': """Грозовые тучи нависли над древним городом Штормград, скрывая луну в своей мрачной пелене. 
Вы стоите у ворот таверны «Последний Привал», где тёплый свет очага пробивается сквозь закопчённые стёкла. 
В воздухе витает запах сырой древесины и жареного мяса, смешанный с тревожным шёпотом горожан.

Неделю назад из городской тюрьмы сбежал опасный преступник — колдун Малacor, обвиняемый в ритуальных убийствах. 
Сегодня утром нашли первое тело с странными рунами, вырезанными на груди жертвы. Городская стража бессильна, 
и магистрат тайно обратился за помощью к искателям приключений.

Ваша первая цель — выяснить, что связывает убийства с беглым колдуном, и остановить его прежде, 
чем он завершит свой тёмный ритуал."""
            },
            {
                'title': "Последний Рейс «Икара»",
                'genre': "Научная фантастика",
                'hook': """Аварийные огни мигают красным в коридорах космического freighter'а «Икар». 
Вы приходите в себя в крио-камерах сектора 7, когда искусственный интеллект корабля объявляет тревогу. 
За па́нелью иллюминатора проносятся обломки астероидного поля, а где-то в глубине судна слышны металлические скрипы.

Три дня назад «Икар» получил сигнал бедствия с исследовательской станции «Прометей» на орбите газового гиганта. 
Ваша команда должна была провести эвакуацию, но что-то пошло не так. Системы жизнеобеспечения работают на 40%, 
связь с центром управления потеряна.

Ваша первая цель — добраться до мостика, восстановить управление и понять, что случилось с экипажем станции."""
            },
            {
                'title': "Дело о Пропавшем Скрипаче",
                'genre': "Нуарный детектив",
                'hook': """Дождь барабанит по мокрому асфальту Чикаго 1920-х годов. Вы сидите в офисе детективного агентства 
«Тень и Партнёры», попивая остывший кофе из дешёвой кружки. На столе лежит папка с фотографией молодого человека 
со скрипкой — Джейкоб Вайнштейн, талантливый музыкант, исчезнувший три дня назад.

Его невеста, элегантная дама в траурном платье, рассказала, что Джейкоб должен был выступить в джаз-клубе «Голубая Нота», 
но так и не появился. Последним местом, где его видели, был склад на набережной, где часто собираются подозрительные типы.

Ваша первая цель — найти线索, ведущие к скрипачу, и раскрыть правду о его исчезновении."""
            }
        ]
        
        selected = random.choice(adventures)
        self.adventure_title = selected['title']
        self.adventure_genre = selected['genre']
        self.adventure_hook = selected['hook']
    
    def generate_characters(self):
        """Generate pre-generated characters"""
        character_templates = [
            ("Барен Камнедробитель", "Дворф-изгнанник", "Воин", 
             "Молот предков с гравировкой клана", "Жаден до золота"),
            ("Лиара Тенистый Ветер", "Эльфийка-следопыт", "Разведчик",
             "Кинжал с лезвием из метеоритного железа", "Боится пауков"),
            ("Торион Пламенный Язык", "Человек-учёный", "Маг",
             "Фолиант с запретными заклинаниями", "Любопытен до опасности"),
            ("Гримлок Железная Борода", "Гном-инженер", "Техник",
             "Механический паук-разведчик", "Упрям как скала"),
            ("Серафина Златогласая", "Полурослик-бард", "Дипломат",
             "Лютня с зачарованными струнами", "Не может молчать о секретах"),
            ("Каин Тёмный Клинок", "Человек-наёмник", "Убийца",
             "Кольцо невидимости (одноразовое)", "Мстителен"),
        ]
        
        self.characters = []
        used = set()
        
        for i in range(self.players_count * 2):  # Generate double the players count
            template = random.choice([t for t in character_templates if t[0] not in used])
            used.add(template[0])
            
            char = Character(
                name=template[0],
                race=template[1],
                archetype=template[2],
                strength=random.randint(1, 20),
                dexterity=random.randint(1, 20),
                intelligence=random.randint(1, 20),
                charisma=random.randint(1, 20),
                item=template[3],
                flaw=template[4]
            )
            self.characters.append(char)
    
    def get_intro_text(self):
        """Return formatted adventure introduction"""
        return f"""
═══════════════════════════════════════════════════
         {self.adventure_title}
         Жанр: {self.adventure_genre}
═══════════════════════════════════════════════════

{self.adventure_hook}

───────────────────────────────────────────────────
📜 Приключение рассчитано на 1–4 часа игры
🎯 Разделено на 3 ключевые сцены/акта
───────────────────────────────────────────────────
"""
    
    def get_character_selection_text(self):
        """Return formatted character selection"""
        text = "\n═══════════════════════════════════════════════════\n"
        text += "              🎭 ВЫБОР ПЕРСОНАЖЕЙ\n"
        text += "═══════════════════════════════════════════════════\n\n"
        
        for i, char in enumerate(self.characters):
            text += f"┌─────────────────────────────────────────────┐\n"
            text += f"│ {i+1}. {char.name} ({char.race})              │\n"
            text += f"│   Архетип: {char.archetype:<25}│\n"
            text += f"├─────────────────────────────────────────────┤\n"
            text += f"│ Характеристики:                              │\n"
            for stat, value in char.stats.items():
                mod = char.get_modifier(value)
                mod_str = f"+{mod}" if mod >= 0 else str(mod)
                text += f"│   {stat}: {value:2d} ({mod_str:>3})                          │\n"
            text += f"├─────────────────────────────────────────────┤\n"
            text += f"│ 🎒 Особый предмет: {char.item:<22}│\n"
            text += f"│ ⚠️  Слабость: {char.flaw:<28}│\n"
            text += f"└─────────────────────────────────────────────┘\n\n"
        
        text += "\nИгроки, выберите себе персонажа. Напишите его имя, чтобы подтвердить выбор!\n"
        return text
    
    def get_rules_text(self):
        """Return game rules"""
        return """
═══════════════════════════════════════════════════
              📖 КАК ИГРАТЬ
═══════════════════════════════════════════════════

Как играть:
Вы пишете действие от лица своего персонажа.
Пример: "Я хочу подкрасться к стражнику со спины и оглушить его"
или "Пытаюсь вспомнить древнюю легенду об этом месте".

Механика проверки:
• Вы описываете намерение
• Мастер определяет подходящую характеристику
• Мастер бросает виртуальный кубик d20
• Результат броска + ваш модификатор определяют исход

Сложность (DC):
🔴 1–8  (Провал): Всё идет не по плану, появляется угроза
🟡 9–14 (Успех с ценой): Вы добиваетесь цели, но не идеально
🟢 15–20 (Полный успех): Блестящее выполнение, вы получаете преимущество

───────────────────────────────────────────────────
Один бросок — одно действие.
Ждите своей очереди для хода!
═══════════════════════════════════════════════════
"""
    
    def process_action(self, player_name, action_text):
        """Process player action and return result"""
        if player_name not in self.player_characters:
            return "❌ Сначала выберите персонажа!"
        
        character = self.player_characters[player_name]
        
        # Determine which stat to use based on action
        action_lower = action_text.lower()
        
        stat_mapping = {
            'сил': 'Сила', 'атак': 'Сила', 'удар': 'Сила', 'поднять': 'Сила', 'толкнуть': 'Сила',
            'ловк': 'Ловкость', 'скрыт': 'Ловкость', 'тихо': 'Ловкость', 'украсть': 'Ловкость', 
            'прыг': 'Ловкость', 'уклон': 'Ловкость',
            'интел': 'Интеллект', 'знани': 'Интеллект', 'вспомн': 'Интеллект', 'анализ': 'Интеллект',
            'понять': 'Интеллект', 'изуч': 'Интеллект',
            'хариз': 'Харизма', 'убед': 'Харизма', 'обман': 'Харизма', 'запуг': 'Харизма',
            'договор': 'Харизма', 'впечатл': 'Харизма'
        }
        
        selected_stat = 'Ловкость'  # Default
        for keyword, stat in stat_mapping.items():
            if keyword in action_lower:
                selected_stat = stat
                break
        
        # Roll dice
        base_roll, modifier, total = character.get_total(selected_stat)
        
        # Determine outcome
        if total <= 8:
            outcome = "🔴 ПРОВАЛ"
            outcome_desc = "Всё идет не по плану, появляется угроза!"
        elif total <= 14:
            outcome = "🟡 УСПЕХ С ЦЕНОЙ"
            outcome_desc = "Вы добиваетесь цели, но не идеально."
        else:
            outcome = "🟢 ПОЛНЫЙ УСПЕХ"
            outcome_desc = "Блестящее выполнение!"
        
        result = {
            'character': character,
            'stat': selected_stat,
            'base_roll': base_roll,
            'modifier': modifier,
            'total': total,
            'outcome': outcome,
            'outcome_desc': outcome_desc,
            'action': action_text
        }
        
        return result
    
    def assign_character(self, player_name, character_name):
        """Assign character to player"""
        for char in self.characters:
            if char.name.lower() == character_name.lower() and not char.assigned:
                char.assigned = True
                self.player_characters[player_name] = char
                return True, char
        return False, None


class GameWindow(QMainWindow):
    """Main game window"""
    
    def __init__(self):
        super().__init__()
        self.game = AdventureGame()
        self.current_player = "Игрок 1"
        self.initUI()
        self.showIntro()
    
    def initUI(self):
        """Initialize user interface"""
        self.setWindowTitle('🎲 Мастер Подземелий — D&D RPG')
        self.setMinimumSize(1400, 900)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        
        # Create splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)
        
        # Left panel - Game log and input
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        # Game log area
        log_group = QGroupBox("📜 Журнал Приключения")
        log_layout = QVBoxLayout(log_group)
        
        self.log_display = QTextEdit()
        self.log_display.setReadOnly(True)
        self.log_display.setFont(QFont("Consolas", 11))
        self.log_display.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a2e;
                color: #eaeaea;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                padding: 10px;
            }
        """)
        log_layout.addWidget(self.log_display)
        
        left_layout.addWidget(log_group, stretch=3)
        
        # Input area
        input_group = QGroupBox("💬 Действие")
        input_layout = QVBoxLayout(input_group)
        
        self.player_label = QLabel(f"Ход: {self.current_player}")
        self.player_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.player_label.setStyleSheet("color: #ffd700; padding: 5px;")
        input_layout.addWidget(self.player_label)
        
        self.action_input = QLineEdit()
        self.action_input.setPlaceholderText("Опишите ваше действие...")
        self.action_input.setFont(QFont("Arial", 11))
        self.action_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                background-color: #16213e;
                color: #ffffff;
            }
        """)
        self.action_input.returnPressed.connect(self.submitAction)
        input_layout.addWidget(self.action_input)
        
        self.submit_button = QPushButton("▶ Отправить действие")
        self.submit_button.setFont(QFont("Arial", 11, QFont.Bold))
        self.submit_button.setStyleSheet("""
            QPushButton {
                background-color: #0f3460;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1a5c9c;
            }
            QPushButton:pressed {
                background-color: #0a2647;
            }
        """)
        self.submit_button.clicked.connect(self.submitAction)
        input_layout.addWidget(self.submit_button)
        
        left_layout.addWidget(input_group, stretch=1)
        splitter.addWidget(left_panel)
        
        # Right panel - Character info and map
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Tab widget for character info and map
        tabs = QTabWidget()
        
        # Characters tab
        chars_scroll = QScrollArea()
        chars_scroll.setWidgetResizable(True)
        chars_content = QWidget()
        self.chars_layout = QGridLayout(chars_content)
        chars_scroll.setWidget(chars_content)
        tabs.addTab(chars_scroll, "👥 Персонажи")
        
        # Map tab
        map_widget = QWidget()
        map_layout = QVBoxLayout(map_widget)
        self.map_display = QLabel()
        self.map_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.map_display.setStyleSheet("""
            QLabel {
                background-color: #0d1b2a;
                color: #74c69d;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                padding: 20px;
                font-family: monospace;
                font-size: 14px;
            }
        """)
        self.map_display.setText(self.generate_map())
        map_layout.addWidget(self.map_display)
        tabs.addTab(map_widget, "🗺️ Карта")
        
        right_layout.addWidget(tabs)
        splitter.addWidget(right_panel)
        
        # Set splitter sizes
        splitter.setSizes([800, 600])
        
        # Style the main window
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f0f1a;
            }
            QGroupBox {
                font-weight: bold;
                margin-top: 10px;
                padding-top: 10px;
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                color: #ffd700;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QTabWidget::pane {
                border: 2px solid #4a4a6a;
                border-radius: 5px;
                background-color: #1a1a2e;
            }
            QTabBar::tab {
                background-color: #16213e;
                color: #eaeaea;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #0f3460;
            }
        """)
    
    def generate_map(self):
        """Generate simple ASCII map"""
        map_text = """
╔═══════════════════════════════════════════════════════════════╗
║                    🗺️ КАРТА ПРИКЛЮЧЕНИЯ                      ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║         🏰                                                    ║
║       ШТОРМГРАД                                               ║
║          │                                                    ║
║          │  🛤️                                                ║
║          ├───────🌲───────────🏚️                              ║
║          │        Лес           Старый                        ║
║          │                    Склад                           ║
║          │                                                    ║
║      🌊   │                                            🏔️     ║
║     Река  │                                          Горы     ║
║          │                                                    ║
║          └────────🌉───────────⛪                              ║
║                   Мост         Собор                          ║
║                                                               ║
║  📍 Текущая локация: Таверна «Последний Привал»               ║
║                                                               ║
║  🟢 Игрок 1  🔵 Игрок 2                                       ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
        return map_text
    
    def updateCharacterPanels(self):
        """Update character display panels"""
        # Clear existing widgets
        while self.chars_layout.count():
            item = self.chars_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Add character cards
        for i, char in enumerate(self.game.characters):
            card = QFrame()
            card.setStyleSheet("""
                QFrame {
                    background-color: #16213e;
                    border: 2px solid #4a4a6a;
                    border-radius: 8px;
                    padding: 10px;
                }
            """)
            card_layout = QVBoxLayout(card)
            
            name_label = QLabel(f"{char.name}")
            name_label.setFont(QFont("Arial", 12, QFont.Bold))
            name_label.setStyleSheet("color: #ffd700;")
            card_layout.addWidget(name_label)
            
            race_label = QLabel(f"{char.race} • {char.archetype}")
            race_label.setStyleSheet("color: #94a3b8;")
            card_layout.addWidget(race_label)
            
            stats_text = ""
            for stat, value in char.stats.items():
                mod = char.get_modifier(value)
                mod_str = f"+{mod}" if mod >= 0 else str(mod)
                stats_text += f"{stat}: {value} ({mod_str})  "
            
            stats_label = QLabel(stats_text)
            stats_label.setFont(QFont("Consolas", 10))
            stats_label.setStyleSheet("color: #e2e8f0;")
            stats_label.setWordWrap(True)
            card_layout.addWidget(stats_label)
            
            item_label = QLabel(f"🎒 {char.item}")
            item_label.setStyleSheet("color: #74c69d;")
            card_layout.addWidget(item_label)
            
            flaw_label = QLabel(f"⚠️ {char.flaw}")
            flaw_label.setStyleSheet("color: #f87171;")
            card_layout.addWidget(flaw_label)
            
            if char.assigned:
                assigned_label = QLabel("✅ ЗАНЯТ")
                assigned_label.setFont(QFont("Arial", 10, QFont.Bold))
                assigned_label.setStyleSheet("color: #22c55e;")
                card_layout.addWidget(assigned_label)
            
            self.chars_layout.addWidget(card, i // 2, i % 2)
    
    def addLogMessage(self, message, color="#eaeaea"):
        """Add message to game log"""
        self.log_display.append(f'<span style="color: {color};">{message}</span>')
        self.log_display.verticalScrollBar().setValue(
            self.log_display.verticalScrollBar().maximum()
        )
    
    def showIntro(self):
        """Show adventure introduction"""
        self.log_display.clear()
        intro_text = self.game.get_intro_text()
        self.addLogMessage(intro_text.replace('\n', '<br>'), "#ffd700")
        
        # Auto-advance to character selection after delay
        QTimer.singleShot(3000, self.showCharacterSelection)
    
    def showCharacterSelection(self):
        """Show character selection"""
        self.addLogMessage("\n" + "="*50, "#94a3b8")
        char_text = self.game.get_character_selection_text()
        self.addLogMessage(char_text.replace('\n', '<br>'), "#eaeaea")
        self.updateCharacterPanels()
        self.game.stage = 2
    
    def submitAction(self):
        """Handle action submission"""
        action = self.action_input.text().strip()
        if not action:
            return
        
        self.action_input.clear()
        
        # Check if character selection phase
        if self.game.stage == 2:
            success, char = self.game.assign_character(self.current_player, action)
            if success:
                self.addLogMessage(f"\n✅ {self.current_player} выбрал персонажа: {char.name}", "#22c55e")
                
                # Switch to next player or start game
                if self.current_player == "Игрок 1":
                    self.current_player = "Игрок 2"
                    self.player_label.setText(f"Ход: {self.current_player}")
                    self.addLogMessage(f"\n{self.current_player}, выберите вашего персонажа!", "#ffd700")
                else:
                    self.startGame()
            else:
                self.addLogMessage(f"\n❌ Персонаж '{action}' не найден или уже выбран. Попробуйте ещё раз!", "#f87171")
            return
        
        # Process game action
        if self.game.stage >= 4:
            result = self.game.process_action(self.current_player, action)
            
            if isinstance(result, str):
                self.addLogMessage(result, "#f87171")
                return
            
            # Display result
            self.displayActionResult(result)
            
            # Switch turn
            if self.current_player == "Игрок 1":
                self.current_player = "Игрок 2"
            else:
                self.current_player = "Игрок 1"
            
            self.player_label.setText(f"Ход: {self.current_player}")
    
    def displayActionResult(self, result):
        """Display action result in log"""
        char = result['character']
        
        result_text = f"""
<br>{'='*60}<br>
<b>🎭 {char.name}</b> пытается: <i>{result['action']}</i><br>
<br>
<b>Проверка:</b> {result['stat']}<br>
<b>Бросок d20:</b> {result['base_roll']} + Модификатор ({result['modifier']}) = <b>{result['total']}</b><br>
<b>Результат:</b> {result['outcome']} - {result['outcome_desc']}<br>
{'='*60}<br>
"""
        
        # Generate narrative based on outcome
        narratives = {
            'Сила': {
                'fail': "Вы напрягаете мышцы, но сила оказывается недостаточной. Что-то идёт не так...",
                'partial': "Вам удаётся выполнить задуманное, но с заметным усилием и шумом.",
                'success': "С впечатляющей силой вы выполняете действие безупречно!"
            },
            'Ловкость': {
                'fail': "Ваши движения оказываются неуклюжими. Вы привлекаете внимание!",
                'partial': "Вы справляетесь, но создаёте небольшой шум или теряете время.",
                'success': "Как тень, вы бесшумно и элегантно выполняете задуманное!"
            },
            'Интеллект': {
                'fail': "Ваши знания подводят вас в критический момент. Вывод неверен.",
                'partial': "Вы вспоминаете часть информации, но некоторые детали ускользают.",
                'success': "Ваш острый ум мгновенно анализирует ситуацию. Полное понимание!"
            },
            'Харизма': {
                'fail': "Ваши слова звучат неуверенно. Собеседник не впечатлён.",
                'partial': "Вам удаётся убедить, но остаётся лёгкое недоверие.",
                'success': "Ваши слова льются как мёд. Полный успех в убеждении!"
            }
        }
        
        stat_narratives = narratives.get(result['stat'], narratives['Ловкость'])
        
        if result['total'] <= 8:
            narrative = stat_narratives['fail']
            color = "#f87171"
        elif result['total'] <= 14:
            narrative = stat_narratives['partial']
            color = "#fbbf24"
        else:
            narrative = stat_narratives['success']
            color = "#22c55e"
        
        self.addLogMessage(result_text, "#eaeaea")
        self.addLogMessage(f"📖 <i>{narrative}</i>", color)
        self.addLogMessage("<br>Что вы будете делать дальше?<br>", "#94a3b8")
    
    def startGame(self):
        """Start the actual game"""
        self.game.stage = 4
        self.addLogMessage("\n" + "="*60, "#ffd700")
        self.addLogMessage("🎮 НАЧАЛО ИГРЫ", "#22c55e")
        self.addLogMessage("="*60, "#ffd700")
        
        rules_text = self.game.get_rules_text()
        self.addLogMessage(rules_text.replace('\n', '<br>'), "#eaeaea")
        
        self.addLogMessage("\n📍 Вы находитесь в таверне «Последний Привал». За окном бушует гроза.<br>", "#94a3b8")
        self.addLogMessage("Трактирщик нервно протирает стаканы, а в углу двое посетителей<br>", "#94a3b8")
        self.addLogMessage("что-то тихо обсуждают, постоянно оглядываясь.<br><br>", "#94a3b8")
        self.addLogMessage("🎲 Игрок 1, начните своё расследование!<br>", "#ffd700")
        
        self.current_player = "Игрок 1"
        self.player_label.setText(f"Ход: {self.current_player}")
        self.updateCharacterPanels()


def main():
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    window = GameWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
