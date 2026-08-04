from functools import lru_cache
from pathlib import Path

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class ApplicationSettings(BaseSettings):
    app_name: str = "AI Stock Recommendation Agent"
    app_env: str = "development"
    cors_origins: list[str] | str = ["http://localhost:5173"]
    market_data_cache_ttl_seconds: int = 900
    market_data_timeout_seconds: int = 20
    model_directory: Path = Path("saved_models")
    data_cache_directory: Path = Path("data_cache")

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_cors_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return value


@lru_cache
def get_application_settings() -> ApplicationSettings:
    return ApplicationSettings()
