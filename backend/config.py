"""Configuration and settings for DriveAssist application."""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    SECRET_KEY: str = "drivassist_secret_key_2024_super_secure_jwt_token_signing"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    VITE_SUPABASE_URL: str = ""
    VITE_SUPABASE_ANON_KEY: str = ""

    @property
    def SUPABASE_URL(self) -> str:
        return self.VITE_SUPABASE_URL

    @property
    def SUPABASE_KEY(self) -> str:
        return self.VITE_SUPABASE_ANON_KEY

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
