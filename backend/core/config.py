"""
Core configuration settings for the application
"""
from pydantic_settings import BaseSettings
from typing import Optional
from pathlib import Path

# Get the path to the .env file in the project root
ENV_FILE_PATH = Path(__file__).resolve().parent.parent.parent / ".env"


class Settings(BaseSettings):
    """Application settings"""
    
    # App Info
    APP_NAME: str = "Scan & Pay System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://scanpay_user:scanpay_pass@localhost:5432/scanpay_db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    EXIT_TOKEN_EXPIRE_SECONDS: int = 60
    
    # UPI Gateway (Mock for now)
    UPI_GATEWAY_URL: str = "https://api.upi-gateway.example.com"
    UPI_MERCHANT_ID: str = "MERCHANT123"
    
    # n8n Configuration
    N8N_WEBHOOK_URL: str = "http://localhost:5678/webhook"
    N8N_PAYMENT_SUCCESS_WEBHOOK: str = "http://localhost:5678/webhook/payment-success"
    N8N_EXIT_VERIFICATION_WEBHOOK: str = "http://localhost:5678/webhook/exit-verification"
    
    # AI Service Configuration (Optional)
    AI_SERVICE_ENABLED: bool = False
    AI_SERVICE_URL: str = "http://localhost:8001"
    
    # CORS
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173"
    ]
    
    class Config:
        env_file = ENV_FILE_PATH
        case_sensitive = True


settings = Settings()