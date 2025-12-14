"""
Database Configuration
MySQL холболтын тохиргоо
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Flask application configuration"""
    
    # Flask secret key
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'asterisk-billing-secret-key-change-this-in-production'
    
    # MySQL Database configuration
    MYSQL_HOST = os.environ.get('DB_HOST') or 'localhost'
    MYSQL_PORT = int(os.environ.get('DB_PORT') or 3306)
    MYSQL_USER = os.environ.get('DB_USER') or 'root'
    MYSQL_PASSWORD = os.environ.get('DB_PASSWORD') or '1234'
    MYSQL_DB = os.environ.get('DB_NAME') or 'billing_db'
    
    # SQLAlchemy configuration
    SQLALCHEMY_DATABASE_URI = (
        f'mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@'
        f'{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}'
        f'?charset=utf8mb4'
    )
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False  # True болговол бүх SQL query хэвлэгдэнэ (debug)
    
    # Session configuration
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = int(os.environ.get('SESSION_PERMANENT_LIFETIME') or 3600)  # 1 цаг
    
    # Bcrypt configuration
    BCRYPT_LOG_ROUNDS = 12  # Password hashing strength
    
    # Google OAuth 2.0 Configuration
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID')
    GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET')
    GOOGLE_DISCOVERY_URL = "https://accounts.google.com/.well-known/openid-configuration"


class DevelopmentConfig(Config):
    """Development тохиргоо"""
    DEBUG = True
    SQLALCHEMY_ECHO = True  # SQL queries харуулах


class ProductionConfig(Config):
    """Production тохиргоо"""
    DEBUG = False
    SQLALCHEMY_ECHO = False


# Default config
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}