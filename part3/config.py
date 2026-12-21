import os


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY',
                           'default_secret_key_change_it_in_production')
    DEBUG = False
    # lets flask-jwt-extended answer 401 (and not a 500) when the token
    # is missing or wrong
    PROPAGATE_EXCEPTIONS = True


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///development.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class TestingConfig(Config):
    TESTING = True
    BCRYPT_LOG_ROUNDS = 4  # faster tests
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class ProductionConfig(Config):
    # needs: pip install pymysql
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://hbnb_user:hbnb_password@localhost/hbnb_prod')
    SQLALCHEMY_TRACK_MODIFICATIONS = False


config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
