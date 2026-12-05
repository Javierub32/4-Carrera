from pymongo import AsyncMongoClient

from app.settings import settings

# tz_aware=True: las fechas vuelven de MongoDB con zona horaria (UTC)
cliente = AsyncMongoClient(settings.mongo_url, tz_aware=True)
db = cliente[settings.mongo_db]


def get_db():
    """Dependencia de FastAPI: permite sustituir la BD en las pruebas."""
    return db
