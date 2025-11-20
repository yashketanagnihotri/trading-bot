from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    PROJECT_NAME: str = "Groww FnO Trading Bot"
    
    # Groww API Credentials
    GROWW_API_KEY: Optional[str] = None
    GROWW_API_SECRET: Optional[str] = None
    GROWW_ACCESS_TOKEN: Optional[str] = None
    
    # Email Settings
    EMAIL_SENDER: Optional[str] = None
    EMAIL_PASSWORD: Optional[str] = None
    EMAIL_RECEIVER: Optional[str] = None
    
    # Trading Settings
    TRADING_MODE: str = "PAPER"  # PAPER or LIVE
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
