from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    enable_database: bool = True
    database_url: str | None = None
    rate_limit_default: str = "100/minute"
    env: str = "development"
    log_level: str = "INFO"
    log_file_path: str | None = None
    cors_origins: list[str] = ["*"]


settings = Settings()
