import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    PROJECT_NAME: str = "Banking Risk Analytics & Financial Intelligence"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'data' / 'banking_risk.db'}"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"
    DATA_RAW_DIR: str = str(BASE_DIR / "data" / "raw")
    DATA_PROCESSED_DIR: str = str(BASE_DIR / "data" / "processed")
    SQL_DIR: str = str(BASE_DIR / "sql")
    POWERBI_DIR: str = str(BASE_DIR / "powerbi")

    class Config:
        env_file = str(BASE_DIR / ".env")
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
