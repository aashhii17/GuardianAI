from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    app_name: str = "My Python Website"
    admin_email: str = "admin@example.com"
    items_per_page: int = 10
    database_url: str = "sqlite:///./test.db"
    secret_key: str = "your_secret_key"
    algorithm: str = "HS256"
    access_token_expires_minutes: int = 30

    @property
    def DATABASE_URL(self) -> str:
        return self.database_url

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()
