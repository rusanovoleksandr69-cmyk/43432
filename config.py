import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Основна конфігурація програми"""
    
    # Flask конфіг
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = True
    
    # SQLite конфіг - окремий файл у папці database
    SQLALCHEMY_DATABASE_URI = 'sqlite:///database/diary.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Email конфіг
    MAIL_SERVER = os.getenv('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.getenv('MAIL_PORT', 587))
    MAIL_USE_TLS = os.getenv('MAIL_USE_TLS', 'True').lower() in ('true', '1', 'yes')
    MAIL_USERNAME = os.getenv('MAIL_USERNAME', 'your_email@gmail.com')
    MAIL_PASSWORD = os.getenv('MAIL_PASSWORD', 'your_app_password')
    
    # Gemini AI (fallback — основний ключ береться з профілю юзера в БД)
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    
    # Додатки
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024