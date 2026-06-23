import sys
import time
from threading import Thread
from pynput.mouse import Controller, Button
from pynput.keyboard import Listener, Key
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QPushButton, QGroupBox, QComboBox)
from PyQt6.QtCore import Qt, pyqtSignal, QObject

# --- Логика Автокликера ---
class Clicker:
    def __init__(self):
        self.running = False
        self.program_running = True
        self.mouse = Controller()
        self.interval = 0.1 # По умолчанию 100 мс

    def start_clicking(self):
        self.running = True

    def stop_clicking(self):
        self.running = False

    def exit(self):
        self.stop_clicking()
        self.program_running = False

    def run(self):
        while self.program_running:
            if self.running:
                self.mouse.click(Button.left, 1)
                time.sleep(self.interval)
            else:
                time.sleep(0.01)

# --- Сигналы для обновления интерфейса из других потоков ---
class Signaler(QObject):
    status_changed = pyqtSignal(str)

# --- Главное Окно Интерфейса ---
class TwClickerApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.clicker = Clicker()
        self.signaler = Signaler()
        self.signaler.status_changed.connect(self.update_status)

        self.initUI()
        
        # Запуск потока кликера
        self.clicker_thread = Thread(target=self.clicker.run)
        self.clicker_thread.start()

        # Запуск слушателя клавиатуры (бинды)
        self.listener = Listener(on_press=self.on_press)
        self.listener.start()

    def initUI(self):
        self.setWindowTitle("TwClicker")
        self.setFixedSize(450, 400)

        # Применяем стиль Liquid Glass / iOS
        self.setStyleSheet("""
            QMainWindow { background-color: #1c1c1e; }
            QWidget { color: #f2f2f7; font-family: -apple-system, "Segoe UI", Roboto, sans-serif; font-size: 13px; }
            QGroupBox {
                background-color: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                margin-top: 15px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 10px;
                color: #8e8e93;
            }
            QLineEdit, QComboBox {
                background-color: rgba(0, 0, 0, 0.2);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                padding: 5px;
                color: white;
            }
            QPushButton {
                background-color: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 10px;
                padding: 10px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: rgba(255, 255, 255, 0.2); }
            QPushButton:pressed { background-color: rgba(255, 255, 255, 0.05); }
            #btnStart { background-color: rgba(48, 209, 88, 0.2); border: 1px solid rgba(48, 209, 88, 0.4); color: #30d158; }
            #btnStart:hover { background-color: rgba(48, 209, 88, 0.3); }
            #btnStop { background-color: rgba(255, 69, 58, 0.2); border: 1px solid rgba(255, 69, 58, 0.4); color: #ff453a; }
            #btnStop:hover { background-color: rgba(255, 69, 58, 0.3); }
        """)

        central_widget = QWidget()
        main_layout = QVBoxLayout()
        
        # --- Верхняя панель (Язык и Тема) ---
        top_layout = QHBoxLayout()
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Русский", "English"])
        top_layout.addStretch()
        top_layout.addWidget(QLabel("Язык:"))
        top_layout.addWidget(self.lang_combo)
        main_layout.addLayout(top_layout)

        # --- Блок: Интервал ---
        interval_group = QGroupBox("Интервал кликов")
        interval_layout = QHBoxLayout()
        
        self.h_input = self.create_time_input("0", "Ч")
        self.m_input = self.create_time_input("0", "М")
        self.s_input = self.create_time_input("0", "С")
        self.ms_input = self.create_time_input("100", "МС")

        interval_layout.addLayout(self.h_input)
        interval_layout.addLayout(self.m_input)
        interval_layout.addLayout(self.s_input)
        interval_layout.addLayout(self.ms_input)
        interval_group.setLayout(interval_layout)
        main_layout.addWidget(interval_group)

        # --- Блок: Статус и Бинды ---
        status_group = QGroupBox("Управление (Бинды: F6 - Старт, F7 - Стоп)")
        status_layout = QVBoxLayout()
        
        self.status_label = QLabel("Статус: Остановлен")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #8e8e93; margin: 10px;")
        status_layout.addWidget(self.status_label)

        btn_layout = QHBoxLayout()
        self.btn_start = QPushButton("Начать (F6)")
        self.btn_start.setObjectName("btnStart")
        self.btn_start.clicked.connect(self.start_clicker)
        
        self.btn_stop = QPushButton("Остановить (F7)")
        self.btn_stop.setObjectName("btnStop")
        self.btn_stop.clicked.connect(self.stop_clicker)

        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        
        status_layout.addLayout(btn_layout)
        status_group.setLayout(status_layout)
        main_layout.addWidget(status_group)

        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)

    def create_time_input(self, default_val, label_text):
        layout = QHBoxLayout()
        input_field = QLineEdit(default_val)
        input_field.setFixedWidth(50)
        input_field.setAlignment(Qt.AlignmentFlag.AlignCenter)
        input_field.textChanged.connect(self.update_interval)
        layout.addWidget(input_field)
        layout.addWidget(QLabel(label_text))
        return layout

    def update_interval(self):
        try:
            h = int(self.h_input.itemAt(0).widget().text() or 0)
            m = int(self.m_input.itemAt(0).widget().text() or 0)
            s = int(self.s_input.itemAt(0).widget().text() or 0)
            ms = int(self.ms_input.itemAt(0).widget().text() or 0)
            
            total_seconds = (h * 3600) + (m * 60) + s + (ms / 1000.0)
            if total_seconds > 0:
                self.clicker.interval = total_seconds
        except ValueError:
            pass # Игнорируем ошибки ввода (например, если поле пустое)

    def start_clicker(self):
        self.update_interval()
        self.clicker.start_clicking()
        self.signaler.status_changed.emit("Статус: Работает")

    def stop_clicker(self):
        self.clicker.stop_clicking()
        self.signaler.status_changed.emit("Статус: Остановлен")

    def update_status(self, text):
        self.status_label.setText(text)
        if "Работает" in text:
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #30d158; margin: 10px;")
        else:
            self.status_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #ff453a; margin: 10px;")

    def on_press(self, key):
        if key == Key.f6:
            self.start_clicker()
        elif key == Key.f7:
            self.stop_clicker()

    def closeEvent(self, event):
        self.clicker.exit()
        self.listener.stop()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TwClickerApp()
    window.show()
    sys.exit(app.exec())