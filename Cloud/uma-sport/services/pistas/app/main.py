from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import health, id_peticion, pistas, problemas
from app.db import cliente
from app.messaging import broker


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Los índices y el catálogo inicial NO se crean aquí, sino en un proceso de administración
    # aparte (python -m app.admin semilla): con varias réplicas, cada arranque los repetiría
    await broker.start()  # conecta con RabbitMQ y arranca los suscriptores
    yield
    # Apagado ordenado (factor IX): deja de consumir mensajes y cierra las conexiones
    await broker.stop()
    await cliente.close()


# Traefik publica la API en /api/v1/pistas y quita /api antes de reenviar. El contenedor
# arranca con --root-path /api para que /api/pistas/docs funcione a través del gateway
app = FastAPI(
    title="pistas",
    version="v1",
    lifespan=lifespan,
    docs_url="/pistas/docs",
    openapi_url="/pistas/openapi.json",
)
problemas.registrar(app, pistas.ERRORES)
id_peticion.registrar(app)
app.include_router(health.router)
app.include_router(pistas.router)
