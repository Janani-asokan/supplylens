from functools import lru_cache
from typing import Annotated

from pydantic import BeforeValidator, Field, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


def _split_origins(value: object) -> list[str]:
    if isinstance(value, str):
        return [origin.strip() for origin in value.split(",") if origin.strip()]
    if isinstance(value, list):
        return value
    return []


Origins = Annotated[list[str], NoDecode, BeforeValidator(_split_origins)]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"), env_file_encoding="utf-8", extra="ignore"
    )

    app_name: str = "SupplyLens API"
    app_env: str = "development"
    api_prefix: str = "/api/v1"
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "cognodb"
    neo4j_password: str = ""
    neo4j_database: str | None = None
    cors_origins: Origins = Field(default_factory=lambda: ["http://localhost:5173"])
    allowed_hosts: Origins = Field(default_factory=lambda: ["localhost", "127.0.0.1", "testserver"])
    query_timeout_seconds: float = Field(default=15.0, ge=1, le=120)
    dashboard_cache_seconds: int = Field(default=30, ge=0, le=3600)
    rate_limit_requests: int = Field(default=120, ge=10, le=10000)
    rate_limit_window_seconds: int = Field(default=60, ge=1, le=3600)
    basic_auth_username: str = ""
    basic_auth_password: str = ""
    basic_auth_enabled: bool = False

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @model_validator(mode="after")
    def validate_production_safety(self) -> "Settings":
        if not self.is_production:
            return self
        if not self.neo4j_uri.startswith("bolt+s://"):
            raise ValueError("Production NEO4J_URI must use encrypted bolt+s://.")
        if not self.neo4j_password:
            raise ValueError("NEO4J_PASSWORD is required in production.")
        if self.basic_auth_enabled and (not self.basic_auth_username or not self.basic_auth_password):
            raise ValueError("BASIC_AUTH_USERNAME and BASIC_AUTH_PASSWORD are required in production.")
        if "*" in self.cors_origins:
            raise ValueError("Wildcard CORS origins are not permitted in production.")
        if not self.allowed_hosts or "*" in self.allowed_hosts:
            raise ValueError("Production ALLOWED_HOSTS must contain explicit hostnames.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
