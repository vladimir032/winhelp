import unittest
import time
import os
import sys

# Добавить src в путь
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_collector import DataCollector

class TestDataCollector(unittest.TestCase):
    def setUp(self):
        self.collector = DataCollector(buffer_size=100)

    def test_initialization(self):
        self.assertFalse(self.collector.is_recording)
        self.assertEqual(len(self.collector.events), 0)

    def test_start_stop(self):
        self.collector.start()
        self.assertTrue(self.collector.is_recording)
        time.sleep(0.1)  # Дать время на сбор
        self.collector.stop()
        self.assertFalse(self.collector.is_recording)

    def test_event_collection(self):
        self.collector.start()
        time.sleep(0.5)  # Симулировать активность
        events = self.collector.get_recent_events(seconds=1)
        self.assertIsInstance(events, list)
        self.collector.stop()

    def test_system_metrics(self):
        self.collector.start()
        time.sleep(2)  # Собрать метрики
        metrics = self.collector.get_recent_metrics(seconds=3)
        self.assertGreater(len(metrics), 0)
        for m in metrics:
            self.assertIn('cpu_percent', m)
            self.assertIn('memory_percent', m)
        self.collector.stop()

if __name__ == '__main__':
    unittest.main()
