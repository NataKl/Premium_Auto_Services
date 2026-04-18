from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Параметры из переменных окружения (в Docker — из compose)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://admin:admin12345!@localhost:5432/app_db"
    app_host: str = "0.0.0.0"
    app_port: int = 8000


settings = Settings()
