import os
import json
import sqlite3
from datetime import datetime
from cryptography.fernet import Fernet
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Float, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class UserProfile(Base):
    __tablename__ = 'user_profiles'
    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime, default=datetime.now)
    duration_minutes = Column(Integer)
    samples_count = Column(Integer)
    features_data = Column(Text)  # Зашифрованные признаки

class LogEntry(Base):
    __tablename__ = 'logs'
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.now)
    event_type = Column(String(50))
    risk_score = Column(Float, nullable=True)
    features = Column(JSON, nullable=True)
    message = Column(Text, nullable=True)

class Settings(Base):
    __tablename__ = 'settings'
    id = Column(Integer, primary_key=True)
    key = Column(String(50), unique=True)
    value = Column(Text)

class Database:
    def __init__(self, db_path='data/behavior_guard.db', key_path='data/encryption_key.key'):
        self.db_path = db_path
        self.key_path = key_path
        self.engine = create_engine(f'sqlite:///{db_path}')
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.cipher = self._load_or_create_key()

    def _load_or_create_key(self):
        """Загрузка или создание ключа шифрования"""
        if os.path.exists(self.key_path):
            with open(self.key_path, 'rb') as f:
                key = f.read()
        else:
            os.makedirs(os.path.dirname(self.key_path), exist_ok=True)
            key = Fernet.generate_key()
            with open(self.key_path, 'wb') as f:
                f.write(key)
        return Fernet(key)

    def encrypt_data(self, data):
        """Шифрование данных"""
        json_data = json.dumps(data)
        return self.cipher.encrypt(json_data.encode()).decode()

    def decrypt_data(self, encrypted_data):
        """Расшифровка данных"""
        try:
            decrypted = self.cipher.decrypt(encrypted_data.encode())
            return json.loads(decrypted.decode())
        except:
            return None

    def save_user_profile(self, profile_data):
        """Сохранение профиля пользователя"""
        session = self.SessionLocal()
        try:
            # Шифруем данные признаков
            encrypted_features = self.encrypt_data(profile_data['features'])

            profile = UserProfile(
                duration_minutes=profile_data['duration_minutes'],
                samples_count=profile_data['samples'],
                features_data=encrypted_features
            )
            session.add(profile)
            session.commit()
            return profile.id
        finally:
            session.close()

    def load_user_profile(self, profile_id=None):
        """Загрузка профиля пользователя"""
        session = self.SessionLocal()
        try:
            if profile_id:
                profile = session.query(UserProfile).filter(UserProfile.id == profile_id).first()
            else:
                # Последний профиль
                profile = session.query(UserProfile).order_by(UserProfile.created_at.desc()).first()

            if profile:
                features = self.decrypt_data(profile.features_data)
                return {
                    'id': profile.id,
                    'created_at': profile.created_at.isoformat(),
                    'duration_minutes': profile.duration_minutes,
                    'samples': profile.samples_count,
                    'features': features or []
                }
        finally:
            session.close()
        return None

    def save_log_entry(self, event_type, risk_score=None, features=None, message=None):
        """Сохранение записи лога"""
        session = self.SessionLocal()
        try:
            log = LogEntry(
                event_type=event_type,
                risk_score=risk_score,
                features=features,
                message=message
            )
            session.add(log)
            session.commit()
            return log.id
        finally:
            session.close()

    def get_logs(self, limit=100, event_type=None):
        """Получение логов"""
        session = self.SessionLocal()
        try:
            query = session.query(LogEntry).order_by(LogEntry.timestamp.desc())
            if event_type:
                query = query.filter(LogEntry.event_type == event_type)
            logs = query.limit(limit).all()

            return [{
                'id': log.id,
                'timestamp': log.timestamp.isoformat(),
                'event_type': log.event_type,
                'risk_score': log.risk_score,
                'features': log.features,
                'message': log.message
            } for log in logs]
        finally:
            session.close()

    def save_setting(self, key, value):
        """Сохранение настройки"""
        session = self.SessionLocal()
        try:
            # Проверяем, существует ли настройка
            setting = session.query(Settings).filter(Settings.key == key).first()
            if setting:
                setting.value = json.dumps(value)
            else:
                setting = Settings(key=key, value=json.dumps(value))
                session.add(setting)
            session.commit()
        finally:
            session.close()

    def load_setting(self, key, default=None):
        """Загрузка настройки"""
        session = self.SessionLocal()
        try:
            setting = session.query(Settings).filter(Settings.key == key).first()
            if setting:
                return json.loads(setting.value)
        finally:
            session.close()
        return default

    def get_statistics(self):
        """Получение статистики"""
        session = self.SessionLocal()
        try:
            # Количество профилей
            profiles_count = session.query(UserProfile).count()

            # Количество логов
            logs_count = session.query(LogEntry).count()

            # Средний риск
            from sqlalchemy import func
            avg_risk = session.query(func.avg(LogEntry.risk_score)).filter(LogEntry.risk_score.isnot(None)).scalar()

            return {
                'profiles_count': profiles_count,
                'logs_count': logs_count,
                'average_risk': avg_risk or 0.0
            }
        finally:
            session.close()
