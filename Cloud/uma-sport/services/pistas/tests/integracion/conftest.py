"""Pruebas de integración contra un MongoDB real en un contenedor desechable (testcontainers):
la misma imagen que en Docker Compose (factor X, paridad entre entornos)."""

import os

import pytest
from pymongo import AsyncMongoClient

from app.repositorio import RepositorioPistas


@pytest.fixture(scope="session")
def mongo_url():
    if url := os.environ.get("MONGO_URL_PRUEBAS"):  # p. ej. un servicio de la CI
        yield url
        return
    from testcontainers.community.mongodb import MongoDbContainer

    with MongoDbContainer("docker.io/library/mongo:7.0") as mongo:
        yield mongo.get_connection_url()


@pytest.fixture
async def repo(mongo_url):
    cliente = AsyncMongoClient(mongo_url, tz_aware=True)
    db = cliente["pistas_pruebas"]
    await db.pistas.drop()
    repo = RepositorioPistas(db)
    await repo.crear_indices()
    yield repo
    await cliente.close()
