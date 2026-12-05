from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health, id_peticion, monedero, problemas
from app.db import engine
from app.messaging import EVENTOS, broker


@asynccontextmanager
async def lifespan(app: FastAPI):
    await broker.start()  # conecta con RabbitMQ y arranca los suscriptores
    await broker.declare_exchange(EVENTOS)
    yield
    # Apagado ordenado (factor IX): deja de consumir mensajes y cierra las conexiones
    await broker.stop()
    await engine.dispose()


# Traefik publica la API en /api/v1/monedero y quita /api antes de reenviar. El contenedor
# arranca con --root-path /api para que /api/monedero/docs funcione a través del gateway
app = FastAPI(
    title="monedero",
    version="v1",
    lifespan=lifespan,
    docs_url="/monedero/docs",
    openapi_url="/monedero/openapi.json",
)
problemas.registrar(app, monedero.ERRORES)
id_peticion.registrar(app)
app.include_router(health.router)
app.include_router(monedero.router)
