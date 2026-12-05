from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum
from uuid import uuid4

from app.domain.eventos import MonederoRecargado


class TipoMovimiento(StrEnum):
    RECARGA = "RECARGA"
    CARGO = "CARGO"
    REEMBOLSO = "REEMBOLSO"


class ImporteInvalido(ValueError):
    pass


@dataclass
class Movimiento:
    usuario_id: str
    tipo: TipoMovimiento
    importe: Decimal
    reserva_id: str | None = None
    clave_idempotencia: str | None = None
    id: str = field(default_factory=lambda: str(uuid4()))
    fecha: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass
class Monedero:
    """Agregado Monedero. Invariante: el saldo nunca es negativo.
    Es una clase de dominio pura: la correspondencia con las tablas está en app/persistencia.py."""

    usuario_id: str
    saldo: Decimal = Decimal("0.00")
    # El agregado NO guarda la lista de movimientos: el historial puede tener miles de filas y
    # no hace falta para proteger la invariante. Cada operación devuelve el movimiento nuevo,
    # que se guarda en la misma transacción; el historial se consulta paginado.

    def recargar(
        self, importe: Decimal, email: str, clave_idempotencia: str | None = None
    ) -> tuple[Movimiento, MonederoRecargado]:
        if importe <= 0:
            raise ImporteInvalido(f"El importe debe ser positivo: {importe}")
        self.saldo += importe
        movimiento = Movimiento(
            self.usuario_id, TipoMovimiento.RECARGA, importe, clave_idempotencia=clave_idempotencia
        )
        evento = MonederoRecargado(usuario_id=self.usuario_id, email=email, importe=importe, saldo=self.saldo)
        return movimiento, evento
