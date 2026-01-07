import time
import json
import os
from datetime import datetime
from data_collector import DataCollector
from feature_extractor import FeatureExtractor
from database import Database

class Calibration:
    def __init__(self, duration_minutes=30, profile_path='data/user_profile.json'):
        self.duration = duration_minutes * 60  # в секундах
        self.profile_path = profile_path
        self.collector = DataCollector()
        self.extractor = FeatureExtractor()
        self.features_list = []

    def run(self):
        """Запуск калибровки"""
        print(f"Начинаем калибровку на {self.duration/60} минут...")
        print("Пожалуйста, работайте как обычно: двигайте мышкой, печатайте")
        print("Нажмите Ctrl+C для прерывания...")

        self.collector.start()
        start_time = time.time()

        try:
            # Сбор данных каждые 5 секунд для лучшего покрытия
            while time.time() - start_time < self.duration:
                time.sleep(5)

                # Сбор последних событий и метрик
                events = self.collector.get_recent_events(seconds=5)
                metrics = self.collector.get_recent_metrics(seconds=5)

                # Извлечение признаков
                features = self.extractor.extract_all(events, metrics, window_seconds=5)

                if features and len(events) > 2:  # Минимум активности
                    self.features_list.append(features)
                    elapsed = time.time() - start_time
                    progress = (elapsed / self.duration) * 100
                    print(".1f")
                else:
                    # Если нет активности, все равно показываем прогресс
                    elapsed = time.time() - start_time
                    progress = (elapsed / self.duration) * 100
                    print(".1f")
        except KeyboardInterrupt:
            print("\nКалибровка прервана пользователем")

        self.collector.stop()
        print(f"Калибровка завершена! Собрано {len(self.features_list)} образцов")

        return self.features_list

    def save_profile(self):
        """Сохранение профиля в БД"""
        db = Database()
        profile_data = {
            'duration_minutes': int(self.duration / 60),
            'samples': len(self.features_list),
            'features': self.features_list
        }
        profile_id = db.save_user_profile(profile_data)
        print(f"Профиль сохранен в БД с ID {profile_id}")
        return profile_id

    def load_profile(self, profile_id=None):
        """Загрузка профиля из БД"""
        db = Database()
        profile = db.load_user_profile(profile_id)
        if profile:
            self.features_list = profile.get('features', [])
        return profile

    def get_statistics(self):
        """Получить статистику по собранным данным"""
        if not self.features_list:
            return {}

        stats = {}
        feature_names = set()
        for features in self.features_list:
            feature_names.update(features.keys())

        for name in feature_names:
            values = [f.get(name, 0) for f in self.features_list if name in f]
            if values:
                stats[name] = {
                    'mean': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values),
                    'count': len(values)
                }

        return stats
