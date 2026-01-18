from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import field_validator
from typing import List

class Settings(BaseSettings):
    BOT_TOKEN: str
    GEMINI_API_KEY: str
    ADMIN_IDS: str  # Use str to avoid automatic JSON decoding by pydantic-settings
    TARGET_USER_ID: int
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/bot.db"

    @field_validator("ADMIN_IDS", mode="after")
    @classmethod
    def parse_admin_ids(cls, v):
        if isinstance(v, str):
            # Split comma-separated string
            return [int(i.strip()) for i in v.split(",") if i.strip()]
        return v

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

config = Settings()
# config.ADMIN_IDS will be List[int] after validation
