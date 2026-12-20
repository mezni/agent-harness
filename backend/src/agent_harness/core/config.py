from functools import lru_cache
from pathlib import Path
from typing import Annotated

from pydantic import AliasChoices, Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPOSITORY_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = "Agent Harness"
    app_env: str = "local"
    app_debug: bool = False
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: str = "INFO"

    api_v1_prefix: str = "/api/v1"

    cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:5173"]
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            # Support JSON-style list strings and simple comma-separated values.
            if stripped.startswith("["):
                import json

                return json.loads(stripped)
            return [origin.strip() for origin in stripped.split(",") if origin.strip()]
        return value

    database_url: str = Field(
        default="postgresql+asyncpg://agent_harness:local_dev_postgres_password"
        "@localhost:5433/agent_harness"
    )

    redis_url: str = "redis://:local_dev_redis_password@localhost:6379/0"

    rabbitmq_url: str = "amqp://agent_harness:local_dev_rabbitmq_password@localhost:5672/"

    redis_key_prefix: str = "agent-harness"
    rabbitmq_exchange_name: str = "agent-harness.events"

    agent_definitions_directory: Path = (
        REPOSITORY_ROOT / "backend" / "src" / "agent_harness" / "agent_definitions"
    )

    s3_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = Field(
        default="local_dev_rustfs_access",
        validation_alias=AliasChoices("S3_ACCESS_KEY", "RUSTFS_ACCESS_KEY"),
    )
    s3_secret_key: str = Field(
        default="local_dev_rustfs_secret_please_change",
        validation_alias=AliasChoices("S3_SECRET_KEY", "RUSTFS_SECRET_KEY"),
    )
    s3_region: str = "us-east-1"
    s3_bucket_name: str = Field(
        default="agent-harness-artifacts",
        validation_alias=AliasChoices("S3_BUCKET_NAME", "S3_BUCKET"),
    )
    s3_max_upload_size_bytes: int = 50 * 1024 * 1024
    s3_presigned_url_expiry_seconds: int = 900

    oidc_issuer: str = ""
    oidc_audience: str = ""
    oidc_jwks_url: str = ""
    oidc_allowed_algorithms: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["RS256"]
    )
    authentication_enabled: bool = True

    @field_validator("oidc_allowed_algorithms", mode="before")
    @classmethod
    def parse_oidc_allowed_algorithms(cls, value: object) -> object:
        if value is None:
            return []
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            if stripped.startswith("["):
                import json

                return json.loads(stripped)
            return [item.strip() for item in stripped.split(",") if item.strip()]
        return value

    @property
    def s3_bucket(self) -> str:
        # Backward-compatible alias for older code paths.
        return self.s3_bucket_name

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
