from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Operation SENTINEL"
    database_url: str = "postgresql+asyncpg://sentinel:sentinel@postgres:5432/sentinel"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: str = "http://localhost:5173,http://localhost:3000,http://localhost"
    log_level: str = "INFO"
    simulator_enabled: bool = False
    simulator_interval_seconds: float = 3.0
    alert_severities: str = Field(default="medium,high,critical")

    model_config = SettingsConfigDict(env_file=(".env", "../.env"), extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def alert_severity_set(self) -> set[str]:
        return {severity.strip().lower() for severity in self.alert_severities.split(",") if severity.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
