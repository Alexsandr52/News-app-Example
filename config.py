import os
from datetime import timedelta

class Config:

    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key')

    # Database URL - приоритет переменной окружения для Docker
    SQLALCHEMY_DATABASE_URI = os.environ.get('SQLALCHEMY_DATABASE_URI')

    # Если DATABASE_URL не задана, формируем из компонентов
    if not SQLALCHEMY_DATABASE_URI:
        DB_USER = os.environ.get('POSTGRES_USER', 'newsapp')
        DB_PASSWORD = os.environ.get('POSTGRES_PASSWORD', 'newsapp_password')
        DB_HOST = os.environ.get('DB_HOST', 'localhost')
        DB_PORT = os.environ.get('DB_PORT', '5432')
        DB_NAME = os.environ.get('POSTGRES_DB', 'newsapp_db')
        SQLALCHEMY_DATABASE_URI = f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Секретный ключ для подписи JWT токенов
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    
    # Алгоритм шифрования токена
    JWT_ALGORITHM = 'HS256'

    # Время жизни access токена (30 минут)
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)

    # Время жизни refresh токена (7 дней)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)

    MIN_PASSWORD_LENGTH = 6

    # Соль для хеширования паролей (bcrypt)
    BCRYPT_LOG_ROUNDS = 12

    # Количество новостей на странице по умолчанию
    NEWS_PER_PAGE = 10

    # Максимальное количество новостей на странице
    MAX_NEWS_PER_PAGE = 100


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False

    # В продакшене обязательно должны быть установлены секретные ключи
    @classmethod
    def init_app(cls, app):
        if not os.environ.get('SECRET_KEY'):
            raise ValueError("SECRET_KEY не установлен в переменных окружения!")
        if not os.environ.get('JWT_SECRET_KEY'):
            raise ValueError("JWT_SECRET_KEY не установлен в переменных окружения!")


class TestingConfig(Config):

    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'postgresql://news_user:news_pass@localhost:5050/news_app_test'
    WTF_CSRF_ENABLED = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])
