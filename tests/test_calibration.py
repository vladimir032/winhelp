import unittest
import os
import tempfile
import shutil
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from calibration import Calibration

class TestCalibration(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.profile_path = os.path.join(self.temp_dir, 'user_profile.json')
        self.calibration = Calibration(duration_minutes=0.1, profile_path=self.profile_path)  # 6 секунд для теста

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        self.assertEqual(len(self.calibration.features_list), 0)
        self.assertEqual(self.calibration.duration, 6)  # 0.1 * 60

    def test_run_short_calibration(self):
        # Запуск короткой калибровки
        features = self.calibration.run()
        self.assertIsInstance(features, list)
        # В коротком тесте может быть мало данных, но список должен быть

    def test_save_and_load_profile(self):
        # Создать тестовые данные
        self.calibration.features_list = [
            {'feature1': 1, 'feature2': 2},
            {'feature1': 3, 'feature2': 4}
        ]

        # Сохранить
        profile = self.calibration.save_profile()
        self.assertTrue(os.path.exists(self.profile_path))
        self.assertEqual(profile['samples'], 2)

        # Загрузить в новый объект
        new_calibration = Calibration(profile_path=self.profile_path)
        loaded_profile = new_calibration.load_profile()
        self.assertIsNotNone(loaded_profile)
        self.assertEqual(loaded_profile['samples'], 2)
        self.assertEqual(len(new_calibration.features_list), 2)

    def test_get_statistics(self):
        self.calibration.features_list = [
            {'a': 1, 'b': 10},
            {'a': 2, 'b': 20},
            {'a': 3, 'b': 30}
        ]
        stats = self.calibration.get_statistics()
        self.assertIn('a', stats)
        self.assertIn('b', stats)
        self.assertEqual(stats['a']['mean'], 2)
        self.assertEqual(stats['a']['min'], 1)
        self.assertEqual(stats['a']['max'], 3)

    def test_get_statistics_empty(self):
        stats = self.calibration.get_statistics()
        self.assertEqual(stats, {})

if __name__ == '__main__':
    unittest.main()
