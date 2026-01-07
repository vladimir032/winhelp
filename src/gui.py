import sys
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QPushButton, QVBoxLayout,
                             QWidget, QLabel, QProgressBar, QTextEdit, QHBoxLayout,
                             QListWidget, QTabWidget, QGroupBox, QMessageBox)
from PyQt5.QtCore import QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon

from monitor import BehaviorMonitor
from calibration import Calibration
from database import Database

class CalibrationThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(list)

    def __init__(self, duration_minutes):
        super().__init__()
        self.duration = duration_minutes

    def run(self):
        cal = Calibration(duration_minutes=self.duration)
        features = cal.run()
        self.finished.emit(features)

class MonitorThread(QThread):
    risk_updated = pyqtSignal(float)
    status_updated = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.monitor = BehaviorMonitor()
        self.running = True

    def run(self):
        if self.monitor.start():
            while self.running:
                risk = self.monitor.get_current_risk()
                self.risk_updated.emit(risk)
                time.sleep(2)
        else:
            self.status_updated.emit("Ошибка запуска мониторинга")

    def stop(self):
        self.running = False
        self.monitor.stop()

class BehaviorGuardGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.monitor_thread = None
        self.db = Database()
        self.initUI()

    def initUI(self):
        self.setWindowTitle('BehaviorGuard - Защита ПК')
        self.setGeometry(300, 300, 600, 500)

        # Создание виджетов
        self.create_widgets()
        self.setup_layout()

        # Таймер для обновления статуса
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(5000)  # Каждые 5 секунд

        self.update_status()

    def create_widgets(self):
        # Кнопки управления
        self.calibrate_btn = QPushButton('Калибровка (5 мин)')
        self.calibrate_btn.clicked.connect(self.start_calibration)

        self.protect_btn = QPushButton('Запустить защиту')
        self.protect_btn.clicked.connect(self.toggle_protection)
        self.protect_btn.setCheckable(True)

        # Прогресс калибровки
        self.progress_label = QLabel('Статус: Готов')
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Уровень риска
        self.risk_label = QLabel('Текущий риск: 0.00')
        self.risk_label.setFont(QFont('Arial', 12, QFont.Bold))

        # Вкладки
        self.tabs = QTabWidget()

        # Вкладка логов
        self.logs_tab = QWidget()
        self.logs_list = QListWidget()
        logs_layout = QVBoxLayout()
        logs_layout.addWidget(QLabel('Последние события:'))
        logs_layout.addWidget(self.logs_list)
        self.logs_tab.setLayout(logs_layout)

        # Вкладка статистики
        self.stats_tab = QWidget()
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout = QVBoxLayout()
        stats_layout.addWidget(QLabel('Статистика системы:'))
        stats_layout.addWidget(self.stats_text)
        self.stats_tab.setLayout(stats_layout)

        self.tabs.addTab(self.logs_tab, "Логи")
        self.tabs.addTab(self.stats_tab, "Статистика")

    def setup_layout(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        # Группа управления
        control_group = QGroupBox("Управление")
        control_layout = QHBoxLayout()
        control_layout.addWidget(self.calibrate_btn)
        control_layout.addWidget(self.protect_btn)
        control_group.setLayout(control_layout)

        layout.addWidget(control_group)

        # Статус
        status_group = QGroupBox("Статус")
        status_layout = QVBoxLayout()
        status_layout.addWidget(self.progress_label)
        status_layout.addWidget(self.progress_bar)
        status_layout.addWidget(self.risk_label)
        status_group.setLayout(status_layout)

        layout.addWidget(status_group)

        # Вкладки
        layout.addWidget(self.tabs)

        central_widget.setLayout(layout)

    def start_calibration(self):
        duration = 5  # Можно сделать выбором
        self.progress_label.setText(f'Калибровка на {duration} минут...')
        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, duration * 60)

        self.calibration_thread = CalibrationThread(duration)
        self.calibration_thread.progress.connect(self.update_progress)
        self.calibration_thread.finished.connect(self.calibration_finished)
        self.calibration_thread.start()

        self.calibrate_btn.setEnabled(False)

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def calibration_finished(self, features):
        self.progress_bar.setVisible(False)
        self.progress_label.setText('Калибровка завершена!')
        self.calibrate_btn.setEnabled(True)

        if len(features) >= 10:
            # Сохранить профиль и обучить модель
            cal = Calibration()
            profile_id = cal.save_profile()

            profile = cal.load_profile(profile_id)
            if profile and 'features' in profile:
                from ml_model import BehaviorModel
                model = BehaviorModel()
                model.train(profile['features'])
                QMessageBox.information(self, 'Успех', 'Модель обучена!')
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось обучить модель')
        else:
            QMessageBox.warning(self, 'Ошибка', 'Недостаточно данных для обучения')

    def toggle_protection(self):
        if self.protect_btn.isChecked():
            self.start_protection()
        else:
            self.stop_protection()

    def start_protection(self):
        self.monitor_thread = MonitorThread()
        self.monitor_thread.risk_updated.connect(self.update_risk)
        self.monitor_thread.status_updated.connect(self.update_status_message)
        self.monitor_thread.start()
        self.protect_btn.setText('Остановить защиту')

    def stop_protection(self):
        if self.monitor_thread:
            self.monitor_thread.stop()
            self.monitor_thread = None
        self.protect_btn.setText('Запустить защиту')
        self.protect_btn.setChecked(False)

    def update_risk(self, risk):
        self.risk_label.setText(f'Текущий риск: {int(risk * 100)}%')
        if risk > 0.85:
            self.risk_label.setStyleSheet("color: red; font-weight: bold;")
        elif risk > 0.7:
            self.risk_label.setStyleSheet("color: orange; font-weight: bold;")
        else:
            self.risk_label.setStyleSheet("color: green; font-weight: bold;")

    def update_status_message(self, message):
        self.progress_label.setText(message)

    def update_status(self):
        # Обновить логи
        self.logs_list.clear()
        logs = self.db.get_logs(limit=20)
        for log in logs:
            self.logs_list.addItem(f"{log['timestamp'][:19]} - {log['event_type']} - Risk: {log.get('risk_score', 'N/A'):.2f}")

        # Обновить статистику
        stats = self.db.get_statistics()
        stats_text = f"""Профилей: {stats['profiles_count']}
Логов: {stats['logs_count']}
Средний риск: {stats['average_risk']:.2f}
"""
        self.stats_text.setText(stats_text)

    def closeEvent(self, event):
        if self.monitor_thread:
            self.monitor_thread.stop()
        event.accept()

def main():
    app = QApplication(sys.argv)
    gui = BehaviorGuardGUI()
    gui.show()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
