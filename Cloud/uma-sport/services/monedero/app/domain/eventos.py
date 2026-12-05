"""Eventos de dominio que publica el monedero en el exchange monedero.eventos."""

from datetime import UTC, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


def ahora() -> datetime:
    return datetime.now(UTC)


class MonederoRecargado(BaseModel):
    tipo: Literal["MonederoRecargado"] = "MonederoRecargado"
    usuario_id: str
    email: str
    importe: Decimal
    saldo: Decimal
    fecha: datetime = Field(default_factory=ahora)
