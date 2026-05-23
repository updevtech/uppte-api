from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "UpPet API"
    environment: str = "local"
    debug: bool = False
    api_prefix: str = "/api/v1"
    frontend_url: str = "http://localhost:3000"

    database_url: str = Field(default="postgresql+psycopg://uppet:uppet@localhost:5432/uppet")
    jwt_secret: str = "change-this-access-secret"
    jwt_refresh_secret: str = "change-this-refresh-secret"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    global_rate_limit_per_minute: int = 600
    max_concurrent_requests: int = 100

    email_from: str = "contato@uppet.com"
    resend_api_key: str | None = None
    supabase_url: str | None = None
    supabase_service_role_key: str | None = None
    supabase_storage_bucket: str = "uppet"

    @model_validator(mode="after")
    def validate_production_security(self) -> "Settings":
        if self.environment.lower() in {"production", "prod"}:
            insecure_values = {
                "change-this-access-secret",
                "change-this-refresh-secret",
                "",
            }
            if self.jwt_secret in insecure_values or self.jwt_refresh_secret in insecure_values:
                raise ValueError("JWT secrets must be configured for production.")
            if self.debug:
                raise ValueError("DEBUG must be false in production.")
            if self.global_rate_limit_per_minute <= 0 or self.max_concurrent_requests <= 0:
                raise ValueError("Traffic protection limits must be enabled in production.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
