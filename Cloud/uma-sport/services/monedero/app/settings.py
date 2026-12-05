from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración externa (modelo push): cada campo se puede sobrescribir con
    una variable de entorno del mismo nombre en mayúsculas, p. ej. DB_URL."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    rabbit_url: str = "amqp://guest:guest@localhost:5672/"
    db_url: str = "postgresql+asyncpg://monedero:monedero@localhost:5432/monedero"


settings = Settings()
