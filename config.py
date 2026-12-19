class DevelopmentConfig:
    TESTING = False
    DEBUG = True


class TestingConfig:
    TESTING = True
    DEBUG = False


class ProductionConfig:
    TESTING = False
    DEBUG = False
    SESSION_COOKIE_SECURE = True