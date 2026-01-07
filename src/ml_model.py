import pickle
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.svm import OneClassSVM
import json
import os

class BehaviorModel:
    def __init__(self, model_path='models/behavior_model.pkl'):
        self.model_path = model_path
        self.model = None
        self.scaler = StandardScaler()
        self.is_trained = False

    def prepare_training_data(self, features_list):
        """Подготовка данных для обучения"""
        # Преобразуем список словарей в массив
        X = []
        feature_names = None

        for features in features_list:
            if feature_names is None:
                feature_names = sorted(list(features.keys()))  # Сортировка для консистентности

            row = [features.get(name, 0) for name in feature_names]
            X.append(row)

        return np.array(X), feature_names

    def train(self, normal_behavior_features):
        """Обучение ансамбля моделей на нормальном поведении"""
        X, feature_names = self.prepare_training_data(normal_behavior_features)

        if len(X) < 5:
            raise ValueError("Недостаточно данных для обучения (минимум 5 образцов)")

        # Масштабирование
        X_scaled = self.scaler.fit_transform(X)

        # Обучение ансамбля: IsolationForest + OneClassSVM
        self.models = {}

        # Isolation Forest - более чувствительный
        self.models['iforest'] = IsolationForest(
            n_estimators=100,
            contamination=0.05,  # Снижено с 0.1 для большей чувствительности
            random_state=42
        )
        self.models['iforest'].fit(X_scaled)

        # One-Class SVM - более чувствительный
        self.models['ocsvm'] = OneClassSVM(
            kernel='rbf',
            gamma='auto',
            nu=0.05  # Снижено с 0.1 для большей чувствительности
        )
        self.models['ocsvm'].fit(X_scaled)

        self.is_trained = True
        self.feature_names = feature_names

        # Сохранение модели
        self.save()

        print(f"Ансамбль моделей обучен на {len(X)} образцах с {len(feature_names)} признаками")

    def predict(self, features):
        """Предсказание аномалии с использованием ансамбля"""
        if not self.is_trained:
            print("Модель не обучена")
            return 0.5  # Нейтральный скор если модель не обучена

        # Проверка данных
        print(f"Признаки: {len(features)} значений")
        # print(f"Ключи: {list(features.keys())}")  # Раскомментировать для детального просмотра

        # Подготовка данных
        row = [features.get(name, 0) for name in self.feature_names]
        if len(row) != len(self.feature_names):
            print(f"Несоответствие признаков: ожидается {len(self.feature_names)}, получено {len(row)}")
            return 0.5
        X = np.array([row])
        X_scaled = self.scaler.transform(X)

        # Предсказания от каждой модели
        scores = []

        # Isolation Forest
        if_score = self.models['iforest'].decision_function(X_scaled)[0]
        # Преобразование в вероятность (более высокие значения = более нормальные)
        if_prob = 1 / (1 + np.exp(-if_score))
        scores.append(if_prob)

        # One-Class SVM
        ocsvm_score = self.models['ocsvm'].decision_function(X_scaled)[0]
        # Для OCSVM положительные значения = нормальные
        ocsvm_prob = 1 / (1 + np.exp(-ocsvm_score))
        scores.append(ocsvm_prob)

        # Среднее предсказание ансамбля
        ensemble_score = np.mean(scores)

        # Инвертирование: низкий скор = нормальное поведение, высокий = аномалия
        risk_score = 1 - ensemble_score

        # Детальная отладка
        print(".3f")
        print(".3f")

        return risk_score

    def save(self):
        """Сохранение модели"""
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)

        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'models': self.models,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'is_trained': self.is_trained
            }, f)

    def load(self):
        """Загрузка модели"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, 'rb') as f:
                    data = pickle.load(f)
                    self.models = data.get('models', data.get('model'))  # Для совместимости
                    self.scaler = data['scaler']
                    self.feature_names = data['feature_names']
                    self.is_trained = data['is_trained']
                print(f"Модель загружена: {len(self.feature_names)} признаков")
                return True
            except Exception as e:
                print(f"Ошибка загрузки модели: {e}")
                return False
        else:
            print("Файл модели не найден")
            return False

    def get_feature_names(self):
        """Получить список признаков"""
        return self.feature_names if self.is_trained else []
