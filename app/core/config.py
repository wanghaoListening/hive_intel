from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "hive-intel"
    app_env: Literal["development", "staging", "production"] = "development"
    debug: bool = True
    api_prefix: str = "/api"

    database_url: str = "postgresql+asyncpg://hive:hive@localhost:5432/hive_intel"
    redis_url: str = "redis://localhost:6379/0"

    secret_key: str = "change-me-in-production"
    api_key: str = "dev-api-key"

    llm_provider: Literal["openai", "anthropic"] = "openai"
    llm_api_key: str = ""
    llm_model: str = "gpt-4o-mini"

    ozon_client_id: str = ""
    ozon_api_key: str = ""
    vk_access_token: str = ""
    yandex_wordstat_token: str = ""
    reddit_client_id: str = ""
    reddit_client_secret: str = ""
    reddit_user_agent: str = "hive-intel/0.1"

    scheduler_enabled: bool = True
    chat_memory_max_turns: int = 20


@lru_cache
def get_settings() -> Settings:
    return Settings()
