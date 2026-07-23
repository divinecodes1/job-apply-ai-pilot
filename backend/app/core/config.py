from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

    environment: str = "development"

    database_url: str = "sqlite:///./applypilot.db"
    redis_url: str = "redis://localhost:6379/0"

    storage_backend: str = "local"
    storage_local_path: str = "./storage"
    storage_bucket: str = ""
    storage_access_key: str = ""
    storage_secret_key: str = ""

    llm_api_key: str = ""
    llm_model: str = "claude-opus-4-8"

    gmail_client_id: str = ""
    gmail_client_secret: str = ""

    jwt_secret: str = "change-me-to-a-long-random-string"
    jwt_algorithm: str = "HS256"
    session_ttl_minutes: int = 60

    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
