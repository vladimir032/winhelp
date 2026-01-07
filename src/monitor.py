import time
import threading
import ctypes
import winsound
import os
from data_collector import DataCollector
from feature_extractor import FeatureExtractor
from ml_model import BehaviorModel
from database import Database

class BehaviorMonitor:
    def __init__(self, model_path='models/behavior_model.pkl', log_path='data/logs.json'):
        self.collector = DataCollector()
        self.extractor = FeatureExtractor()
        self.model = BehaviorModel(model_path)
        self.is_monitoring = False
        self.risk_threshold_silent = 0.7  # Тихий режим
        self.risk_threshold_active = 0.85  # Активный режим
        self.check_interval = 5  # Проверка каждые 5 секунд
        self.log_path = log_path
        self.logs = []

        # Загрузить модель при инициализации
        if self.model.load():
            print("Модель поведения загружена")
        else:
            print("Предупреждение: модель поведения не найдена")

    def start(self):
        """Запуск мониторинга"""
        if not self.model.is_trained:
            print("Ошибка: модель не обучена! Сначала выполните калибровку.")
            return False

        self.is_monitoring = True
        self.collector.start()

        # Запуск потока анализа
        self.analysis_thread = threading.Thread(target=self._analysis_loop, daemon=True)
        self.analysis_thread.start()

        print("Мониторинг поведения запущен")
        return True

    def _analysis_loop(self):
        """Цикл анализа поведения"""
        while self.is_monitoring:
            time.sleep(self.check_interval)

            # Сбор событий за последние 30 секунд
            events = self.collector.get_recent_events(seconds=30)
            metrics = self.collector.get_recent_metrics(seconds=30)

            if len(events) < 10:  # Мало событий
                continue

            # Извлечение признаков
            features = self.extractor.extract_all(events, metrics, window_seconds=30)

            if not features:
                continue

            # Предсказание
            risk_score = self.model.predict(features)

            # Логирование
            self._log_risk_score(risk_score, features)

            # Реакция на риск
            if risk_score > self.risk_threshold_active:
                self._trigger_active_mode()
            elif risk_score > self.risk_threshold_silent:
                self._trigger_silent_mode()

    def _trigger_silent_mode(self):
        """Тихий режим (риск 70-85%)"""
        print("⚠️  Тихий режим: подозрительная активность")

        # 1. Скрытие критичных папок
        self._hide_sensitive_folders()

        # 2. Сделать фото (если есть камера)
        self._take_photo()

        # 3. Отправить уведомление (заглушка)
        self._send_notification("Подозрительная активность")

        # 4. Запись логов
        self._log_event("silent_mode_triggered")

    def _trigger_active_mode(self):
        """Активный режим (риск >85%)"""
        print("🚨 Активный режим: ВТОРЖЕНИЕ!")

        # 1. Блокировка системы
        self._lock_workstation()

        # 2. Звуковая сигнализация
        self._play_alarm()

        # 3. Отправка уведомления
        self._send_alert("Вторжение в систему!")

        # 4. Остановка мониторинга
        self.stop()

    def _lock_workstation(self):
        """Блокировка Windows"""
        try:
            ctypes.windll.user32.LockWorkStation()
            print("Система заблокирована")
        except Exception as e:
            print(f"Ошибка блокировки: {e}")

    def _play_alarm(self):
        """Звуковая сигнализация"""
        try:
            for _ in range(3):
                winsound.Beep(1000, 500)
                time.sleep(0.2)
            print("Звуковая сигнализация активирована")
        except Exception as e:
            print(f"Ошибка сигнализации: {e}")

    def _hide_sensitive_folders(self):
        """Скрытие папок"""
        folders = self._get_sensitive_folders()
        for folder in folders:
            if os.path.exists(folder):
                try:
                    # Установка атрибута "скрытый"
                    os.system(f'attrib +h "{folder}"')
                    print(f"Папка скрыта: {folder}")
                except Exception as e:
                    print(f"Ошибка скрытия папки {folder}: {e}")

    def _take_photo(self):
        """Сделать фото через веб-камеру"""
        try:
            import cv2
            camera = cv2.VideoCapture(0)
            ret, frame = camera.read()
            if ret:
                os.makedirs('photos', exist_ok=True)
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                filename = f"photos/intruder_{timestamp}.jpg"
                cv2.imwrite(filename, frame)
                print(f"Фото сохранено: {filename}")
            else:
                print("Не удалось получить изображение с камеры")
            camera.release()
        except Exception as e:
            print(f"Ошибка камеры: {e}")

    def _send_notification(self, message):
        """Отправка уведомления (заглушка)"""
        print(f"Уведомление: {message}")
        # Здесь можно добавить email, Telegram и т.д.

    def _send_alert(self, message):
        """Отправка тревожного сигнала"""
        print(f"Тревога: {message}")
        # Здесь можно добавить SMS, email и т.д.

    def _log_risk_score(self, score, features):
        """Логирование скора риска в БД"""
        db = Database()
        db.save_log_entry('risk_assessment', risk_score=score, features=features)

    def _log_event(self, event_type):
        """Логирование события в БД"""
        db = Database()
        db.save_log_entry(event_type)

    def _save_logs(self):
        """Сохранение логов в файл"""
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)

        # Загрузить существующие логи
        existing_logs = []
        if os.path.exists(self.log_path):
            try:
                with open(self.log_path, 'r') as f:
                    existing_logs = json.load(f)
            except:
                pass

        # Добавить новые
        existing_logs.extend(self.logs)

        # Сохранить
        with open(self.log_path, 'w') as f:
            json.dump(existing_logs, f, indent=2)

        self.logs.clear()

    def _get_sensitive_folders(self):
        """Получить список чувствительных папок"""
        # Заглушка - можно расширить
        return [
            os.path.join(os.path.expanduser('~'), 'Documents', 'Secret'),
            os.path.join(os.path.expanduser('~'), 'Desktop', 'Important')
        ]

    def stop(self):
        """Остановка мониторинга"""
        self.is_monitoring = False
        self.collector.stop()
        print("Мониторинг остановлен")

    def get_current_risk(self):
        """Получить текущий уровень риска"""
        events = self.collector.get_recent_events(seconds=30)
        metrics = self.collector.get_recent_metrics(seconds=30)
        features = self.extractor.extract_all(events, metrics, window_seconds=30)
        if features:
            return self.model.predict(features)
        return 0.0
