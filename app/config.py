from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///ignisfer_leads.db"
    
    # Email Configuration
    email_adapter: str = "smtp"
    smtp_host: Optional[str] = None
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from_email: Optional[str] = None
    smtp_from_name: str = "Ignisfer Ekibi"
    
    # Resend
    resend_api_key: Optional[str] = None
    
    # Google Places API
    google_places_api_key: Optional[str] = None
    
    # Rate Limiting
    rate_limit_per_minute: int = 5
    rate_limit_per_hour: int = 100
    
    # Unsubscribe
    base_url: str = "http://localhost:8000"
    unsubscribe_secret: str = "default_secret"
    
    # OpenAI
    openai_api_key: Optional[str] = None
    
    class Config:
        env_file = ".env"


settings = Settings()