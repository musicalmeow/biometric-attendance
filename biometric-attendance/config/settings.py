import os
from datetime import timedelta

class BaseConfig:
    """Base configuration class with default settings."""
    
    # Security keys (loaded from environment)
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    
    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES_HOURS', 1)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.environ.get('JWT_REFRESH_TOKEN_EXPIRES_DAYS', 30)))
    
    # Database Configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///biometric_attendance.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Security Settings
    ENCRYPTION_ALGORITHM = "AES-256"
    TOKEN_EXPIRY_SECONDS = int(os.environ.get('TOKEN_EXPIRY_SECONDS', 3600))  # 1 hour
    MAX_ATTEMPTS_PER_MINUTE = int(os.environ.get('MAX_ATTEMPTS_PER_MINUTE', 5))
    PASSWORD_SALT_ROUNDS = int(os.environ.get('PASSWORD_SALT_ROUNDS', 12))
    
    # Biometric Configuration
    FINGERPRINT_CONFIDENCE_THRESHOLD = float(os.environ.get('FINGERPRINT_CONFIDENCE_THRESHOLD', 0.85))
    FACE_CONFIDENCE_THRESHOLD = float(os.environ.get('FACE_CONFIDENCE_THRESHOLD', 0.90))
    FACE_LIVENESS_REQUIRED = os.environ.get('FACE_LIVENESS_REQUIRED', 'True').lower() == 'true'
    
    # File Upload Settings
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))  # 16MB
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'uploads')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    
    # Session Configuration
    SESSION_TIMEOUT_MINUTES = int(os.environ.get('SESSION_TIMEOUT_MINUTES', 30))
    MAX_CONCURRENT_SESSIONS = int(os.environ.get('MAX_CONCURRENT_SESSIONS', 3))
    
    # API Rate Limiting
    RATE_LIMIT_PER_MINUTE = os.environ.get('RATE_LIMIT_PER_MINUTE', '100')
    RATE_LIMIT_PER_HOUR = os.environ.get('RATE_LIMIT_PER_HOUR', '1000')
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE_MAX_SIZE = int(os.environ.get('LOG_FILE_MAX_SIZE', 10485760))  # 10MB
    LOG_FILE_BACKUP_COUNT = int(os.environ.get('LOG_FILE_BACKUP_COUNT', 10))
    
    # Email Configuration (for notifications)
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER')
    
    # CORS Configuration
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
    
    # Application Settings
    APP_NAME = 'Hybrid Biometric Attendance System'
    APP_VERSION = '1.0.0'
    API_VERSION = 'v1'
    
    @staticmethod
    def init_app(app):
        """Initialize app with configuration."""
        pass


class DevelopmentConfig(BaseConfig):
    """Development configuration."""
    
    DEBUG = True
    TESTING = False
    
    # Development-specific settings
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DEV_DATABASE_URL', 
        'sqlite:///dev_biometric_attendance.db'
    )
    
    # More lenient settings for development
    FINGERPRINT_CONFIDENCE_THRESHOLD = 0.75
    FACE_CONFIDENCE_THRESHOLD = 0.80
    FACE_LIVENESS_REQUIRED = False
    
    # Higher rate limits for development
    RATE_LIMIT_PER_MINUTE = '1000'
    RATE_LIMIT_PER_HOUR = '10000'
    
    # Development logging
    LOG_LEVEL = 'DEBUG'
    
    @classmethod
    def init_app(cls, app):
        """Initialize development app."""
        BaseConfig.init_app(app)
        
        # Development-specific initialization
        import logging
        logging.basicConfig(level=logging.DEBUG)


class TestingConfig(BaseConfig):
    """Testing configuration."""
    
    TESTING = True
    DEBUG = True
    
    # In-memory database for testing
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # Disabled security for testing
    WTF_CSRF_ENABLED = False
    
    # Minimal thresholds for testing
    FINGERPRINT_CONFIDENCE_THRESHOLD = 0.5
    FACE_CONFIDENCE_THRESHOLD = 0.5
    FACE_LIVENESS_REQUIRED = False
    
    # No rate limiting for tests
    RATE_LIMIT_PER_MINUTE = '10000'
    RATE_LIMIT_PER_HOUR = '100000'
    
    # Short token expiry for tests
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=5)
    TOKEN_EXPIRY_SECONDS = 300
    
    @classmethod
    def init_app(cls, app):
        """Initialize testing app."""
        BaseConfig.init_app(app)
        
        # Testing-specific initialization
        import logging
        logging.disable(logging.CRITICAL)


class ProductionConfig(BaseConfig):
    """Production configuration."""
    
    DEBUG = False
    TESTING = False
    
    # Production database
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'postgresql://user:password@localhost/biometric_attendance'
    )
    
    # Strict security settings for production
    FINGERPRINT_CONFIDENCE_THRESHOLD = 0.90
    FACE_CONFIDENCE_THRESHOLD = 0.95
    FACE_LIVENESS_REQUIRED = True
    
    # Strict rate limiting
    RATE_LIMIT_PER_MINUTE = '60'
    RATE_LIMIT_PER_HOUR = '500'
    
    # Production logging
    LOG_LEVEL = 'WARNING'
    
    # Session security
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # SSL/TLS requirements
    PREFERRED_URL_SCHEME = 'https'
    
    @classmethod
    def init_app(cls, app):
        """Initialize production app."""
        BaseConfig.init_app(app)
        
        # Production-specific initialization
        import logging
        from logging.handlers import RotatingFileHandler
        
        if not app.debug and not app.testing:
            if not os.path.exists('logs'):
                os.mkdir('logs')
            
            file_handler = RotatingFileHandler(
                'logs/biometric_attendance.log',
                maxBytes=cls.LOG_FILE_MAX_SIZE,
                backupCount=cls.LOG_FILE_BACKUP_COUNT
            )
            
            file_handler.setFormatter(logging.Formatter(
                '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
            ))
            file_handler.setLevel(logging.INFO)
            app.logger.addHandler(file_handler)
            app.logger.setLevel(logging.INFO)
            app.logger.info('Biometric Attendance System startup')


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}


def get_config(config_name=None):
    """
    Get configuration class based on environment.
    
    Args:
        config_name: Configuration name (development, testing, production)
    
    Returns:
        Configuration class
    """
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    return config.get(config_name, config['default'])