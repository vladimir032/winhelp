import unittest
import os
import tempfile
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from ml_model import BehaviorModel

class TestBehaviorModel(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.model_path = os.path.join(self.temp_dir, 'test_model.pkl')
        self.model = BehaviorModel(model_path=self.model_path)

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_initialization(self):
        self.assertFalse(self.model.is_trained)
        self.assertIsNone(self.model.model)
        self.assertEqual(self.model.get_feature_names(), [])

    def test_prepare_training_data(self):
        features_list = [
            {'feature1': 1, 'feature2': 2},
            {'feature1': 3, 'feature2': 4}
        ]
        X, feature_names = self.model.prepare_training_data(features_list)
        self.assertEqual(X.shape, (2, 2))
        self.assertIn('feature1', feature_names)

    def test_train_insufficient_data(self):
        features_list = [{'feature1': 1}]
        with self.assertRaises(ValueError):
            self.model.train(features_list)

    def test_train_and_predict(self):
        # Создать синтетические данные нормального поведения
        features_list = []
        for i in range(20):
            features = {
                'mouse_speed_mean': 100 + i,
                'keyboard_keystrokes_per_min': 50 + i,
                'activity_score': 30 + i
            }
            features_list.append(features)

        self.model.train(features_list)
        self.assertTrue(self.model.is_trained)
        self.assertIsNotNone(self.model.model)

        # Предсказание на нормальных данных
        normal_features = {'mouse_speed_mean': 110, 'keyboard_keystrokes_per_min': 55, 'activity_score': 35}
        risk = self.model.predict(normal_features)
        self.assertGreaterEqual(risk, 0)
        self.assertLessEqual(risk, 1)

        # Предсказание на аномальных данных
        anomaly_features = {'mouse_speed_mean': 1000, 'keyboard_keystrokes_per_min': 500, 'activity_score': 300}
        risk_anomaly = self.model.predict(anomaly_features)
        # Аномалия должна иметь более высокий риск
        self.assertGreaterEqual(risk_anomaly, risk)

    def test_save_and_load(self):
        features_list = [
            {'feature1': 1, 'feature2': 2},
            {'feature1': 3, 'feature2': 4},
            {'feature1': 5, 'feature2': 6},
            {'feature1': 7, 'feature2': 8},
            {'feature1': 9, 'feature2': 10},
            {'feature1': 11, 'feature2': 12},
            {'feature1': 13, 'feature2': 14},
            {'feature1': 15, 'feature2': 16},
            {'feature1': 17, 'feature2': 18},
            {'feature1': 19, 'feature2': 20}
        ]
        self.model.train(features_list)

        # Сохранить и загрузить
        self.assertTrue(os.path.exists(self.model_path))
        new_model = BehaviorModel(model_path=self.model_path)
        self.assertTrue(new_model.load())
        self.assertTrue(new_model.is_trained)

        # Проверить предсказания
        test_features = {'feature1': 10, 'feature2': 11}
        risk1 = self.model.predict(test_features)
        risk2 = new_model.predict(test_features)
        self.assertAlmostEqual(risk1, risk2)

    def test_predict_untrained(self):
        risk = self.model.predict({'feature1': 1})
        self.assertEqual(risk, 0.5)

if __name__ == '__main__':
    unittest.main()
