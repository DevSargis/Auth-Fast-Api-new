import os
from typing import ClassVar

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.base_constants import BaseConstants
from app.core.logging import configure_logging

_ENV_FILE_PATH = os.environ.get(BaseConstants.ENV_FILE.value, ".env")


class Settings(BaseSettings):
    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=_ENV_FILE_PATH,
        env_file_encoding="utf-8",
        case_sensitive=False,
        populate_by_name=True,
        extra="ignore",
        enable_decoding=False,
    )

    database_url: str = Field(alias=BaseConstants.DATABASE_URL)
    app_name: str = Field(alias=BaseConstants.APP_NAME)
    app_version: str = Field(alias=BaseConstants.APP_VERSION)
    api_prefix: str = Field(alias=BaseConstants.API_PREFIX)
    host: str = Field(alias=BaseConstants.HOST)
    port: int = Field(alias=BaseConstants.PORT)
    environment: str = Field(alias=BaseConstants.ENVIRONMENT)
    cors_allow_origins: list[str] = Field(alias=BaseConstants.CORS_ALLOW_ORIGINS)
    cors_allow_methods: list[str] = Field(alias=BaseConstants.CORS_ALLOW_METHODS)
    cors_allow_headers: list[str] = Field(alias=BaseConstants.CORS_ALLOW_HEADERS)
    cors_allow_credentials: bool = Field(default=True, alias=BaseConstants.CORS_ALLOW_CREDENTIALS)
    trusted_hosts: list[str] = Field(alias=BaseConstants.TRUSTED_HOSTS)
    max_request_size_bytes: int = Field(alias=BaseConstants.MAX_REQUEST_SIZE_BYTES)
    rate_limit_enabled: bool = Field(default=True, alias=BaseConstants.RATE_LIMIT_ENABLED)
    rate_limit_requests: int = Field(alias=BaseConstants.RATE_LIMIT_REQUESTS)
    rate_limit_window_seconds: int = Field(alias=BaseConstants.RATE_LIMIT_WINDOW_SECONDS)
    tenant_header_required: bool = Field(default=True, alias=BaseConstants.TENANT_HEADER_REQUIRED)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if not v:
            raise ValueError("DATABASE_URL cannot be empty")
        return v

    @field_validator("api_prefix")
    @classmethod
    def validate_api_prefix(cls, v: str) -> str:
        if not v.startswith("/"):
            raise ValueError("API_PREFIX must start with '/'")
        return v

    @field_validator("environment")
    @classmethod
    def validate_environment(cls, v: str) -> str:
        allowed_environments = {"dev", "stg", "prod"}
        if v not in allowed_environments:
            raise ValueError(f"ENVIRONMENT must be one of: {sorted(allowed_environments)}")
        return v

    @field_validator("cors_allow_origins", "cors_allow_methods", "cors_allow_headers", "trusted_hosts", mode="before")
    @classmethod
    def split_comma_separated_env_to_list(cls, v: str | list[str]) -> list[str]:
        if isinstance(v, list):
            return v
        return [item.strip() for item in v.split(",") if item.strip()]

    @field_validator("max_request_size_bytes", "rate_limit_requests", "rate_limit_window_seconds")
    @classmethod
    def validate_positive_ints(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Security numeric settings must be >= 1")
        return v

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.environment != "prod":
            return self
        if not self.cors_allow_origins or "*" in self.cors_allow_origins:
            raise ValueError("CORS_ALLOW_ORIGINS must be explicit in production")
        if not self.trusted_hosts or "*" in self.trusted_hosts:
            raise ValueError("TRUSTED_HOSTS must be explicit in production")
        if self.rate_limit_enabled and self.rate_limit_requests > 2000:
            raise ValueError("RATE_LIMIT_REQUESTS is too high for production")
        if "sslmode=require" not in self.database_url and "ssl=true" not in self.database_url:
            raise ValueError("DATABASE_URL must enforce TLS in production")
        return self

settings = Settings()
configure_logging(settings.environment)


def get_settings() -> Settings:
    return settings
