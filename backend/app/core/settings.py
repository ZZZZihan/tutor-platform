import os
from functools import lru_cache

from pydantic import BaseModel, Field


class Settings(BaseModel):
    app_name: str = "Tutor Backend"
    database_url: str = "sqlite:///./tutor.db"
    secret_key: str = "change-me"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])


@lru_cache
def get_settings() -> Settings:
    cors_origins = os.getenv("CORS_ORIGINS", "*")
    return Settings(
        app_name=os.getenv("APP_NAME", "Tutor Backend"),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./tutor.db"),
        secret_key=os.getenv("SECRET_KEY", "change-me"),
        algorithm=os.getenv("ALGORITHM", "HS256"),
        access_token_expire_minutes=int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440")),
        cors_origins=[item.strip() for item in cors_origins.split(",") if item.strip()],
    )
