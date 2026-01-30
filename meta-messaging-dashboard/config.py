"""
Configuration module for Meta Messaging Dashboard
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration class"""
    
    # Flask
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///meta_messaging.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Meta/Facebook App Configuration
    META_APP_ID = os.environ.get('META_APP_ID', '')
    META_APP_SECRET = os.environ.get('META_APP_SECRET', '')
    WHATSAPP_BUSINESS_ACCOUNT_ID = os.environ.get('WHATSAPP_BUSINESS_ACCOUNT_ID', '')
    
    # OAuth Configuration
    REDIRECT_URI = os.environ.get('REDIRECT_URI', 'http://localhost:5000/auth/callback')
    
    # Meta API Endpoints
    META_AUTH_URL = 'https://www.facebook.com/v18.0/dialog/oauth'
    META_TOKEN_URL = 'https://graph.facebook.com/v18.0/oauth/access_token'
    META_GRAPH_API_URL = 'https://graph.facebook.com/v18.0'
    
    # Required OAuth Scopes for WhatsApp Business
    META_SCOPES = [
        'whatsapp_business_management',
        'whatsapp_business_messaging',
        'business_management',
    ]
    
    # Server
    HOST = os.environ.get('HOST', '0.0.0.0')
    PORT = int(os.environ.get('PORT', 5000))


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    FLASK_ENV = 'development'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    FLASK_ENV = 'production'


# Configuration mapping
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
