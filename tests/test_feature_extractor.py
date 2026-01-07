import unittest
import time
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from feature_extractor import FeatureExtractor

class TestFeatureExtractor(unittest.TestCase):
    def setUp(self):
        self.extractor = FeatureExtractor()

    def test_extract_mouse_features_empty(self):
        features = self.extractor.extract_mouse_features([])
        self.assertEqual(features, {})

    def test_extract_mouse_features(self):
        events = [
            {'type': 'mouse_move', 'x': 100, 'y': 100, 'timestamp': time.time()},
            {'type': 'mouse_move', 'x': 110, 'y': 110, 'timestamp': time.time() + 0.1},
            {'type': 'mouse_click', 'button': 'left', 'action': 'pressed', 'timestamp': time.time() + 0.2}
        ]
        features = self.extractor.extract_mouse_features(events)
        self.assertIn('mouse_speed_mean', features)
        self.assertGreater(features['mouse_clicks_per_min'], 0)

    def test_extract_keyboard_features_empty(self):
        features = self.extractor.extract_keyboard_features([])
        self.assertEqual(features, {})

    def test_extract_keyboard_features(self):
        events = [
            {'type': 'keyboard', 'event': 'press', 'key': 'a', 'timestamp': time.time()},
            {'type': 'keyboard', 'event': 'release', 'key': 'a', 'timestamp': time.time() + 0.1},
            {'type': 'keyboard', 'event': 'press', 'key': 'backspace', 'timestamp': time.time() + 0.2}
        ]
        features = self.extractor.extract_keyboard_features(events)
        self.assertIn('keyboard_keystrokes_per_min', features)
        self.assertIn('backspace_ratio', features)

    def test_extract_system_features(self):
        metrics = [
            {'cpu_percent': 10, 'memory_percent': 50},
            {'cpu_percent': 20, 'memory_percent': 60}
        ]
        features = self.extractor.extract_system_features(metrics)
        self.assertIn('cpu_mean', features)
        self.assertEqual(features['cpu_mean'], 15)

    def test_extract_all(self):
        events = [
            {'type': 'mouse_move', 'x': 100, 'y': 100, 'timestamp': time.time()},
            {'type': 'keyboard', 'event': 'press', 'key': 'a', 'timestamp': time.time()}
        ]
        metrics = [{'cpu_percent': 10, 'memory_percent': 50}]
        features = self.extractor.extract_all(events, metrics)
        self.assertIn('activity_score', features)

if __name__ == '__main__':
    unittest.main()
