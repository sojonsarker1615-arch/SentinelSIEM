from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR.parent / ".env",
        env_prefix="SENTINEL_",
        extra="ignore",
    )

    app_name: str = "SentinelSIEM"
    log_level: str = "INFO"
    database_url: str = f"sqlite:///{BACKEND_DIR / 'data' / 'sentinel.db'}"


settings = Settings()
