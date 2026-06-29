from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["development", "staging", "production"] = "development"
    debug: bool = False
    secret_key: str = "change-me"

    database_url: str = "postgresql+asyncpg://rcpm:rcpm_secret@localhost:5432/road_construction_pm"
    database_pool_size: int = 20

    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"

    jwt_secret_key: str = "jwt-secret"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_days: int = 7

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_secure: bool = False
    storage_backend: Literal["minio", "gcs"] = "minio"
    gcs_bucket_boq: str = "boq-files"
    gcs_bucket_worklog: str = "worklog-images"

    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: str = ""

    auth_service_url: str = "http://auth-service:8001"
    boq_service_url: str = "http://boq-service:8002"
    worklog_service_url: str = "http://worklog-service:8003"
    inventory_service_url: str = "http://inventory-service:8004"
    ai_service_url: str = "http://ai-service:8005"
    analytics_service_url: str = "http://analytics-service:8006"
    openai_api_key: str = ""
    deepseek_api_key: str = ""
    qwen_api_key: str = ""
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


@lru_cache
def get_settings() -> Settings:
    return Settings()
