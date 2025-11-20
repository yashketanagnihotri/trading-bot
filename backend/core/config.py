from pydantic_settings import BaseSettings
from pydantic import EmailStr
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Groww FnO Trading Bot"
    
    # Groww API Credentials
    GROWW_API_KEY: str
    GROWW_API_SECRET: str
    
    # Email Settings
    EMAIL_SENDER: EmailStr
    EMAIL_RECEIVER: EmailStr
    EMAIL_PASSWORD: str = ""
    TRADING_MODE: str = "PAPER"
    
    # News API Configuration
    NEWSAPI_KEY: str = ""
    ENABLE_NEWS_MONITORING: bool = True
    NEWS_CHECK_INTERVAL: int = 300  # 5 minutes
    NEWS_PAUSE_DURATION: int = 600  # 10 minutes
    
    # Execution Configuration
    BOT_LOOP_INTERVAL: float = 1.0  # 1 second
    API_RATE_LIMIT: int = 30  # 30 seconds between API calls

    class Config:
        env_file = ".env"

settings = Settings()
