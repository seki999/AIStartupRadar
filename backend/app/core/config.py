from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_DIR = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "AIStartupRadar"
    database_url: str = f"sqlite:///{(PROJECT_DIR / 'data' / 'startup_radar.db').as_posix()}"
    lm_studio_base_url: str = "http://localhost:1234/v1"
    lm_studio_api_key: str = "lm-studio"
    llm_model: str = ""
    agent_enabled: bool = True
    agent_interval_hours: int = 6
    search_provider: str = "none"
    brave_search_api_key: str = ""
    http_concurrency: int = 4
    max_article_chars: int = 30_000


@lru_cache
def get_settings() -> Settings:
    return Settings()


def load_yaml(name: str) -> dict[str, Any]:
    with (PROJECT_DIR / "config" / name).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}

