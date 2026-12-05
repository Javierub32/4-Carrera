from fastapi import APIRouter, Depends, Response, status

from app.db import get_db
from app.messaging import broker

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def live() -> dict:
    """El proceso responde."""
    return {"status": "ok"}


@router.get("/health/ready")
async def ready(response: Response, db=Depends(get_db)) -> dict:
    """El servicio puede atender peticiones: llega a MongoDB y a RabbitMQ."""
    checks = {}
    try:
        await db.command("ping")
        checks["mongo"] = "ok"
    except Exception as e:  # noqa: BLE001
        checks["mongo"] = f"error: {e}"
    checks["rabbitmq"] = "ok" if await broker.ping(timeout=1) else "error"
    if any(v != "ok" for v in checks.values()):
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return checks
