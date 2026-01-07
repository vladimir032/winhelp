import keyboard
import mouse
import time
import json
import psutil  # Для системных метрик
from datetime import datetime
from collections import deque

class DataCollector:
    def __init__(self, buffer_size=10000):
        self.events = deque(maxlen=buffer_size)
        self.is_recording = False
        self.system_metrics = deque(maxlen=100)  # Буфер для системных метрик

    def start(self):
        """Запуск сбора данных"""
        self.is_recording = True

        # Хук клавиатуры
        keyboard.on_press(self._on_keyboard)

        # Хук мыши
        mouse.hook(self._on_mouse)

        # Сбор системных метрик каждую секунду
        self._start_metrics_collection()

    def _on_keyboard(self, event):
        if not self.is_recording:
            return
        event_data = {
            'type': 'keyboard',
            'event': 'press' if event.event_type == 'down' else 'release',
            'key': event.name,
            'scan_code': event.scan_code,
            'timestamp': time.time(),
            'time_ms': event.time
        }
        self.events.append(event_data)

    def _on_mouse(self, event):
        if not self.is_recording:
            return
        if isinstance(event, mouse.MoveEvent):
            event_data = {
                'type': 'mouse_move',
                'x': event.x,
                'y': event.y,
                'timestamp': time.time()
            }
        elif isinstance(event, mouse.ButtonEvent):
            event_data = {
                'type': 'mouse_click',
                'button': str(event.button),
                'action': 'pressed' if event.event_type == 'down' else 'released',
                'timestamp': time.time()
            }
        else:
            return
        self.events.append(event_data)

    def _start_metrics_collection(self):
        """Сбор системных метрик в фоне"""
        import threading
        def collect_metrics():
            while self.is_recording:
                metrics = {
                    'timestamp': time.time(),
                    'cpu_percent': psutil.cpu_percent(interval=None),
                    'memory_percent': psutil.virtual_memory().percent
                }
                self.system_metrics.append(metrics)
                time.sleep(1)
        thread = threading.Thread(target=collect_metrics, daemon=True)
        thread.start()

    def get_recent_events(self, seconds=10):
        """Получить события за последние N секунд"""
        cutoff = time.time() - seconds
        return [e for e in self.events if e['timestamp'] > cutoff]

    def get_recent_metrics(self, seconds=30):
        """Получить системные метрики за последние N секунд"""
        cutoff = time.time() - seconds
        return [m for m in self.system_metrics if m['timestamp'] > cutoff]

    def stop(self):
        """Остановка сбора"""
        self.is_recording = False
        keyboard.unhook_all()
        mouse.unhook_all()

    def save_events_to_file(self, filename='data/events_log.json'):
        """Сохранить события в файл для отладки"""
        with open(filename, 'w') as f:
            json.dump(list(self.events), f, indent=2)
