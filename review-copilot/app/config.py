from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_SECRET_KEY = "change-me-in-production"


class Settings(BaseSettings):
    """Env-based settings. Plan limits ar price config-driven, hardcode na."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "HOW Reviews"
    env: str = "dev"
    debug: bool = True
    database_url: str = "sqlite:///./howreviews.db"
    secret_key: str = DEFAULT_SECRET_KEY
    session_cookie_name: str = "howreviews_session"
    session_max_age_seconds: int = 60 * 60 * 24 * 14
    max_upload_bytes: int = 2 * 1024 * 1024

    # Plans
    pro_price_bdt: int = 39
    pro_duration_days: int = 30
    free_reviews_per_month: int = 100
    free_workspaces: int = 1
    free_replies_per_month: int = 20
    free_history_days: int = 30
    pro_reviews_per_month: int = 3000
    pro_workspaces: int = 5
    pro_replies_per_month: int = 500


@lru_cache
def get_settings() -> Settings:
    return Settings()
