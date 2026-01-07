import numpy as np
from collections import defaultdict
import statistics
import time

class FeatureExtractor:
    @staticmethod
    def extract_mouse_features(events):
        """Извлечение признаков мыши"""
        mouse_events = [e for e in events if 'mouse' in e['type']]

        if len(mouse_events) < 2:
            return {}

        # Скорость и ускорение
        velocities = []
        for i in range(1, len(mouse_events)):
            if 'x' in mouse_events[i] and 'x' in mouse_events[i-1]:
                dt = mouse_events[i]['timestamp'] - mouse_events[i-1]['timestamp']
                if dt > 0:
                    dx = mouse_events[i]['x'] - mouse_events[i-1]['x']
                    dy = mouse_events[i]['y'] - mouse_events[i-1]['y']
                    distance = np.sqrt(dx**2 + dy**2)
                    velocities.append(distance / dt)

        features = {
            'mouse_speed_mean': np.mean(velocities) if velocities else 0,
            'mouse_speed_std': np.std(velocities) if velocities else 0,
            'mouse_clicks_per_min': len([e for e in mouse_events
                                       if 'click' in e['type']]) * 6,
            'mouse_move_events': len([e for e in mouse_events
                                     if 'move' in e['type']]),
        }
        return features

    @staticmethod
    def extract_keyboard_features(events):
        """Извлечение признаков клавиатуры"""
        key_events = [e for e in events if e['type'] == 'keyboard']

        if len(key_events) < 2:
            return {}

        # Время между нажатиями
        flight_times = []
        press_times = {}

        for event in key_events:
            key = event['key']
            if event['event'] == 'press':
                press_times[key] = event['timestamp']
            elif event['event'] == 'release' and key in press_times:
                # Время удержания
                flight_times.append(event['timestamp'] - press_times[key])

        features = {
            'keyboard_keystrokes_per_min': len(key_events) * 3,
            'key_hold_time_mean': np.mean(flight_times) if flight_times else 0,
            'key_hold_time_std': np.std(flight_times) if flight_times else 0,
            'backspace_ratio': len([e for e in key_events
                                   if e['key'] == 'backspace']) / len(key_events),
        }
        return features

    @staticmethod
    def extract_system_features(metrics):
        """Извлечение признаков системных метрик"""
        if not metrics:
            return {}

        cpu_percents = [m['cpu_percent'] for m in metrics]
        memory_percents = [m['memory_percent'] for m in metrics]

        features = {
            'cpu_mean': np.mean(cpu_percents),
            'cpu_std': np.std(cpu_percents),
            'memory_mean': np.mean(memory_percents),
            'memory_std': np.std(memory_percents),
        }
        return features

    def extract_all(self, events, metrics=None, window_seconds=30):
        """Извлечение всех признаков"""
        recent = [e for e in events
                 if e['timestamp'] > (time.time() - window_seconds)]

        features = {}
        features.update(self.extract_mouse_features(recent))
        features.update(self.extract_keyboard_features(recent))
        if metrics:
            features.update(self.extract_system_features(metrics))

        # Комбинированные признаки
        if features:
            features['activity_score'] = (
                features.get('mouse_move_events', 0) * 0.3 +
                features.get('keyboard_keystrokes_per_min', 0) * 0.7
            )

        return features
