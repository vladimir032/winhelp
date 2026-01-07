#!/usr/bin/env python3
"""
BehaviorGuard - Система поведенческой защиты ПК

Точка входа для запуска калибровки и мониторинга.
"""

import sys
import asyncio
import time

# Добавить src в путь
sys.path.insert(0, 'src')

from monitor import BehaviorMonitor
from calibration import Calibration
from ml_model import BehaviorModel

def main():
    if len(sys.argv) > 1:
        command = sys.argv[1]

        if command == "--calibrate":
            # Калибровка
            duration = 5  # минут по умолчанию, или из аргумента
            if len(sys.argv) > 2:
                try:
                    duration = float(sys.argv[2])
                except ValueError:
                    print("Ошибка: длительность должна быть числом")
                    return

            print(f"Запуск калибровки на {duration} минут...")
            cal = Calibration(duration_minutes=duration)
            features = cal.run()
            profile_id = cal.save_profile()

            # Обучение модели на данных из БД
            if profile_id and len(features) >= 5:  # Минимум 5 образцов для тестирования
                # Загрузить профиль из БД для обучения
                profile = cal.load_profile(profile_id)
                if profile and 'features' in profile:
                    model = BehaviorModel()
                    model.train(profile['features'])
                    print("Модель обучена и сохранена")
                else:
                    print("Ошибка загрузки профиля из БД")
            else:
                print("Недостаточно данных для обучения модели")

        elif command == "--protect":
            # Защита
            monitor = BehaviorMonitor()
            if monitor.start():
                print("Защита активна. Нажмите Ctrl+C для остановки.")
                try:
                    # Бесконечный цикл
                    while True:
                        asyncio.sleep(1)
                except KeyboardInterrupt:
                    print("\nОстановка защиты...")
                    monitor.stop()
            else:
                print("Не удалось запустить защиту")

        elif command == "--test":
            # Тестовый режим
            monitor = BehaviorMonitor()
            print("Тестовый режим. Текущий риск будет отображаться каждые 5 секунд.")
            monitor.start()
            try:
                while True:
                    risk = monitor.get_current_risk()
                    print(f"Уровень риска: {int(risk * 100)}%")
                    time.sleep(5)
            except KeyboardInterrupt:
                monitor.stop()

        elif command == "--gui":
            # Графический интерфейс
            from gui import main as gui_main
            gui_main()

        else:
            print("Неизвестная команда")

    else:
        print("BehaviorGuard - Система поведенческой защиты ПК")
        print("Использование:")
        print("  python main.py --calibrate [минуты]  # Калибровка поведения")
        print("  python main.py --protect              # Запуск защиты")
        print("  python main.py --test                 # Тестовый режим")
        print("")
        print("Примеры:")
        print("  python main.py --calibrate 30         # Калибровка 30 минут")
        print("  python main.py --protect              # Старт защиты")

if __name__ == "__main__":
    main()
