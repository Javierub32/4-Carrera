"""Las pruebas usan un PostgreSQL real en un contenedor desechable (testcontainers), con el
esquema que crean las migraciones de Alembic: la misma base de datos que en producción
(factor X, paridad entre entornos) y, de paso, se prueban las migraciones."""

import os

if "DB_URL_PRUEBAS" in os.environ:  # p. ej. un servicio de PostgreSQL de la CI
    os.environ["DB_URL"] = os.environ["DB_URL_PRUEBAS"]
else:
    import atexit

    from testcontainers.community.postgres import PostgresContainer

    _postgres = PostgresContainer("docker.io/library/postgres:17", driver="asyncpg").start()
    atexit.register(_postgres.stop)
    # Hay que fijarlo antes de importar app.*, que lee la configuración al cargarse
    os.environ["DB_URL"] = _postgres.get_connection_url()

import httpx2  # noqa: E402
import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from faststream.rabbit import RabbitQueue, TestRabbitBroker  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.db import engine  # noqa: E402
from app.main import app  # noqa: E402
from app.messaging import EVENTOS, broker  # noqa: E402

command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture(autouse=True)
async def bd_limpia():
    yield
    async with engine.begin() as conexion:
        await conexion.execute(text("TRUNCATE monederos, movimientos CASCADE"))
    await engine.dispose()  # cada prueba tiene su bucle de eventos: no se reutilizan conexiones


# Suscriptor de prueba a todos los eventos del monedero (como haría cualquier interesado)
@broker.subscriber(RabbitQueue("pruebas.monedero.eventos", routing_key="#"), EVENTOS)
async def eventos_publicados(evento: dict) -> None: ...


@pytest.fixture
async def broker_de_prueba():
    """RabbitMQ en memoria: los mensajes publicados llegan a los suscriptores sin red."""
    async with TestRabbitBroker(broker) as b:
        eventos_publicados.mock.reset_mock()
        yield b


@pytest.fixture
async def cliente(broker_de_prueba):
    transporte = httpx2.ASGITransport(app=app)  # no ejecuta el lifespan
    async with httpx2.AsyncClient(transport=transporte, base_url="http://test") as c:
        yield c


ANA = {"X-Usuario-Id": "ana"}
