from fastapi import APIRouter, Response, status
from sqlalchemy import text

from app.db import engine
from app.messaging import broker

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def live() -> dict:
    """El proceso responde."""
    return {"status": "ok"}


@router.get("/health/ready")
async def ready(response: Response) -> dict:
    """El servicio puede atender peticiones: llega a PostgreSQL y a RabbitMQ."""
    checks = {}
    try:
        async with engine.connect() as conexion:
            await conexion.execute(text("SELECT 1"))
        checks["postgres"] = "ok"
    except Exception as e:  # noqa: BLE001
        checks["postgres"] = f"error: {e}"
    checks["rabbitmq"] = "ok" if await broker.ping(timeout=1) else "error"
    if any(v != "ok" for v in checks.values()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return checks
