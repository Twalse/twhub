import sys
import os
import json
import winreg
from PyQt5.QtWidgets import (QApplication, QWidget, QMenu, QPushButton, 
                             QVBoxLayout, QHBoxLayout, QDialog, QCheckBox, 
                             QColorDialog, QFontDialog, QLabel, QComboBox, 
                             QSystemTrayIcon, QSlider)
from PyQt5.QtCore import QTimer, Qt, QTime, QDate, QPoint
from PyQt5.QtGui import QFont, QColor, QPainter, QFontMetrics, QIcon, QPixmap

CONFIG_FILE = "clock_cfg.json"

class AdvancedClock(QWidget):
    def __init__(self):
        super().__init__()
        # Базовые настройки по умолчанию (добавлены новые фишки)
        self.settings = {
            'font_family': 'Arial Black',
            'text_color': '#c4c4c4',
            'bg_color': '#0a0a0a',
            'show_bg': True,
            'show_seconds': False,
            'show_date': False,
            'window_level': 'top',
            'width': 400,
            'height': 150,
            'pos_x': 100,
            'pos_y': 100,
            'opacity': 100,          # Прозрачность окна (0-100)
            'click_through': False,  # Кликать насквозь
            'shadow_effect': True,   # Тень для текста
            'format_12h': False      # Формат 12 часов
        }
        self.load_settings()
        self.old_pos = None

        # Инициализация интерфейса
        self.initUI()
        self.initTray()

    def initUI(self):
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.update_window_flags()
        self.setWindowOpacity(self.settings.get('opacity', 100) / 100.0)
        
        self.resize(self.settings['width'], self.settings['height'])
        self.move(self.settings['pos_x'], self.settings['pos_y'])

        # Кнопка выпадающего меню (▼) на самом окне
        self.menu_btn = QPushButton("▼", self)
        self.menu_btn.setFixedSize(24, 24)
        self.menu_btn.setStyleSheet("""
            QPushButton { background-color: rgba(0, 0, 0, 100); color: #888; border-radius: 12px; font-weight: bold; }
            QPushButton:hover { background-color: rgba(255, 255, 255, 50); color: white; }
            QPushButton::menu-indicator { image: none; }
        """)
        
        self.dropdown = QMenu(self)
        self.dropdown.setStyleSheet("QMenu { background-color: #1e1e1e; color: white; border: 1px solid #444; } QMenu::item:selected { background-color: #3a3a3a; }")
        self.dropdown.addAction("⚙ Настройки", self.open_settings)
        self.dropdown.addSeparator()
        self.dropdown.addAction("✖ Закрыть", self.close_app)
        self.menu_btn.setMenu(self.dropdown)

        # Если включен режим "Кликать насквозь", прячем кнопку меню, так как ее нельзя будет нажать
        self.menu_btn.setVisible(not self.settings.get('click_through', False))

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update)
        self.timer.start(1000)

    def initTray(self):
        # Создаем иконку для трея (рисуем прямо в памяти)
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#2b2b2b"))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(4, 4, 56, 56)
        painter.setPen(Qt.white)
        painter.setFont(QFont("Arial", 24, QFont.Bold))
        painter.drawText(pixmap.rect(), Qt.AlignCenter, "T") # T - Time
        painter.end()

        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(QIcon(pixmap))
        
        # Меню трея
        tray_menu = QMenu()
        tray_menu.setStyleSheet("QMenu { background-color: #1e1e1e; color: white; } QMenu::item:selected { background-color: #3a3a3a; }")
        tray_menu.addAction("Показать / Скрыть", self.toggle_visibility)
        tray_menu.addAction("Размер +", lambda: self.change_size(20, 20))
        tray_menu.addAction("Размер -", lambda: self.change_size(-20, -20))
        tray_menu.addSeparator()
        tray_menu.addAction("⚙ Настройки", self.open_settings)
        tray_menu.addAction("✖ Выход", self.close_app)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def toggle_visibility(self):
        if self.isVisible(): self.hide()
        else: self.show()

    def change_size(self, dw, dh):
        new_w = max(100, self.width() + dw)
        new_h = max(50, self.height() + dh)
        self.resize(new_w, new_h)
        self.save_settings()

    def update_window_flags(self):
        # Qt.Tool скрывает окно из панели задач и Alt+Tab
        flags = Qt.FramelessWindowHint | Qt.Tool 
        
        if self.settings['window_level'] == 'top': flags |= Qt.WindowStaysOnTopHint
        elif self.settings['window_level'] == 'bottom': flags |= Qt.WindowStaysOnBottomHint
        
        # Фишка: Кликать сквозь окно
        if self.settings.get('click_through', False):
            flags |= Qt.WindowTransparentForInput
            
        self.setWindowFlags(flags)
        self.show()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect()

        if self.settings['show_bg']:
            painter.setBrush(QColor(self.settings['bg_color']))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(rect, 15, 15)

        time_fmt = "hh:mm:ss" if self.settings['show_seconds'] else "hh:mm"
        if self.settings.get('format_12h', False): time_fmt += " ap"
        else: time_fmt = time_fmt.replace("hh", "HH") # 24 часа

        text = QTime.currentTime().toString(time_fmt)
        if self.settings['show_date']:
            text += f"\n{QDate.currentDate().toString('dd.MM.yyyy')}"

        font = QFont(self.settings['font_family'], QFont.Bold)
        test_size = rect.height()
        font.setPixelSize(test_size)
        fm = QFontMetrics(font)
        
        while (fm.horizontalAdvance(text) > rect.width() - 20 or fm.height() > rect.height() - 20) and test_size > 10:
            test_size -= 2
            font.setPixelSize(test_size)
            fm = QFontMetrics(font)

        painter.setFont(font)
        
        # Рисуем эффект тени
        if self.settings.get('shadow_effect', True):
            painter.setPen(QColor(0, 0, 0, 150)) # Полупрозрачный черный
            painter.drawText(rect.translated(3, 3), Qt.AlignCenter, text)

        painter.setPen(QColor(self.settings['text_color']))
        painter.drawText(rect, Qt.AlignCenter, text)

    def resizeEvent(self, event):
        # Исправление ошибки с кнопкой
        if hasattr(self, 'menu_btn'):
            self.menu_btn.move(self.width() - 30, 5)
        super().resizeEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and not self.settings.get('click_through', False):
            self.old_pos = event.globalPos()

    def mouseMoveEvent(self, event):
        if self.old_pos and not self.settings.get('click_through', False):
            delta = QPoint(event.globalPos() - self.old_pos)
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPos()

    def mouseReleaseEvent(self, event):
        self.old_pos = None
        self.save_settings()

    def open_settings(self):
        dialog = SettingsDialog(self.settings, self)
        if dialog.exec_():
            self.settings = dialog.get_settings()
            self.setWindowOpacity(self.settings['opacity'] / 100.0)
            self.menu_btn.setVisible(not self.settings['click_through'])
            self.update_window_flags()
            self.save_settings()
            self.update()

    def close_app(self):
        self.save_settings()
        QApplication.quit()

    def load_settings(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r') as f:
                    self.settings.update(json.load(f))
            except: pass

    def save_settings(self):
        self.settings['width'] = self.width()
        self.settings['height'] = self.height()
        self.settings['pos_x'] = self.x()
        self.settings['pos_y'] = self.y()
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.settings, f)


# --- ОКНО НАСТРОЕК ---
class SettingsDialog(QDialog):
    def __init__(self, current_settings, parent=None):
        super().__init__(parent)
        self.settings = current_settings.copy()
        self.setWindowTitle("Настройки ProClock")
        self.setFixedSize(350, 500)
        self.setWindowFlags(Qt.Tool | Qt.WindowStaysOnTopHint)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; color: #ffffff; }
            QPushButton { background-color: #333; color: white; border: 1px solid #555; padding: 6px; border-radius: 4px; }
            QPushButton:hover { background-color: #444; }
            QCheckBox { color: white; }
            QComboBox { background-color: #333; color: white; border: 1px solid #555; padding: 4px; }
            QSlider::groove:horizontal { border: 1px solid #999; height: 8px; background: #333; margin: 2px 0; }
            QSlider::handle:horizontal { background: #4CAF50; border: 1px solid #5c5c5c; width: 18px; margin: -2px 0; border-radius: 3px; }
        """)
        self.initUI()

    def initUI(self):
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Позиция окна:", styleSheet="color: #aaa;"))
        self.combo_level = QComboBox()
        self.combo_level.addItems(["Поверх всех окон", "Обычное окно", "На рабочем столе"])
        self.combo_level.setCurrentIndex({'top': 0, 'normal': 1, 'bottom': 2}.get(self.settings['window_level'], 0))
        layout.addWidget(self.combo_level)

        layout.addWidget(QLabel("Прозрачность окна:", styleSheet="color: #aaa;"))
        self.slider_opacity = QSlider(Qt.Horizontal)
        self.slider_opacity.setRange(10, 100)
        self.slider_opacity.setValue(self.settings.get('opacity', 100))
        layout.addWidget(self.slider_opacity)

        row_colors = QHBoxLayout()
        self.btn_text = QPushButton("Цвет текста")
        self.btn_text.setStyleSheet(f"background-color: {self.settings['text_color']}; color: black;")
        self.btn_text.clicked.connect(self.pick_text_color)
        
        self.btn_bg = QPushButton("Цвет фона")
        self.btn_bg.setStyleSheet(f"background-color: {self.settings['bg_color']}; color: black;")
        self.btn_bg.clicked.connect(self.pick_bg_color)
        row_colors.addWidget(self.btn_text)
        row_colors.addWidget(self.btn_bg)
        layout.addLayout(row_colors)

        self.btn_font = QPushButton(f"Шрифт: {self.settings['font_family']}")
        self.btn_font.clicked.connect(self.pick_font)
        layout.addWidget(self.btn_font)

        layout.addWidget(QLabel("Стиль и функции:", styleSheet="color: #aaa;"))
        self.cb_bg = QCheckBox("Показывать фон")
        self.cb_bg.setChecked(self.settings['show_bg'])
        self.cb_shadow = QCheckBox("Тень текста (эффект объема)")
        self.cb_shadow.setChecked(self.settings.get('shadow_effect', True))
        self.cb_sec = QCheckBox("Показывать секунды")
        self.cb_sec.setChecked(self.settings['show_seconds'])
        self.cb_date = QCheckBox("Показывать дату")
        self.cb_date.setChecked(self.settings['show_date'])
        self.cb_12h = QCheckBox("Формат 12 часов (AM/PM)")
        self.cb_12h.setChecked(self.settings.get('format_12h', False))
        
        layout.addWidget(QLabel("Гейминг (Осторожно):", styleSheet="color: #FF5722; margin-top: 5px;"))
        self.cb_click_through = QCheckBox("Кликать насквозь (Настройка только через трей!)")
        self.cb_click_through.setChecked(self.settings.get('click_through', False))
        self.cb_click_through.setStyleSheet("color: #FFcc80;")

        self.cb_startup = QCheckBox("Автозагрузка с Windows")
        self.cb_startup.setChecked(self.check_startup())

        for cb in [self.cb_bg, self.cb_shadow, self.cb_sec, self.cb_date, self.cb_12h, self.cb_click_through, self.cb_startup]:
            layout.addWidget(cb)

        layout.addStretch()
        btn_save = QPushButton("Сохранить и применить")
        btn_save.setStyleSheet("background-color: #4CAF50; font-weight: bold; border: none; padding: 10px;")
        btn_save.clicked.connect(self.accept)
        layout.addWidget(btn_save)
        self.setLayout(layout)

    def pick_text_color(self):
        c = QColorDialog.getColor(QColor(self.settings['text_color']), self)
        if c.isValid():
            self.settings['text_color'] = c.name()
            self.btn_text.setStyleSheet(f"background-color: {c.name()}; color: black;")

    def pick_bg_color(self):
        c = QColorDialog.getColor(QColor(self.settings['bg_color']), self)
        if c.isValid():
            self.settings['bg_color'] = c.name()
            self.btn_bg.setStyleSheet(f"background-color: {c.name()}; color: black;")

    def pick_font(self):
        f, ok = QFontDialog.getFont(QFont(self.settings['font_family']), self)
        if ok:
            self.settings['font_family'] = f.family()
            self.btn_font.setText(f"Шрифт: {f.family()}")

    def check_startup(self):
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_READ)
            winreg.QueryValueEx(key, "ProClock")
            return True
        except: return False

    def toggle_startup(self, enable):
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            if enable:
                cmd = f'"{sys.executable.replace("python.exe", "pythonw.exe")}" "{os.path.abspath(sys.argv[0])}"'
                winreg.SetValueEx(key, "ProClock", 0, winreg.REG_SZ, cmd)
            else: winreg.DeleteValue(key, "ProClock")
        except: pass

    def get_settings(self):
        self.settings['show_bg'] = self.cb_bg.isChecked()
        self.settings['shadow_effect'] = self.cb_shadow.isChecked()
        self.settings['show_seconds'] = self.cb_sec.isChecked()
        self.settings['show_date'] = self.cb_date.isChecked()
        self.settings['format_12h'] = self.cb_12h.isChecked()
        self.settings['click_through'] = self.cb_click_through.isChecked()
        self.settings['opacity'] = self.slider_opacity.value()
        self.settings['window_level'] = {0: 'top', 1: 'normal', 2: 'bottom'}[self.combo_level.currentIndex()]
        self.toggle_startup(self.cb_startup.isChecked())
        return self.settings

if __name__ == '__main__':
    app = QApplication(sys.argv)
    # Это предотвращает закрытие приложения, если закрыто главное окно (чтобы трей работал)
    app.setQuitOnLastWindowClosed(False) 
    clock = AdvancedClock()
    sys.exit(app.exec_())