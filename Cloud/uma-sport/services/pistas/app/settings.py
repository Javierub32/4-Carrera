from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración externa (modelo push): cada campo se puede sobrescribir con
    una variable de entorno del mismo nombre en mayúsculas, p. ej. MONGO_URL."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    rabbit_url: str = "amqp://guest:guest@localhost:5672/"
    mongo_url: str = "mongodb://localhost:27017"
    mongo_db: str = "pistas"


settings = Settings()
