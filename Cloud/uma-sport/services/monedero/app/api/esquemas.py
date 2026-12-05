"""DTO de la API: lo que ve el cliente, separado del agregado (dominio) y de las tablas
(persistencia). Cambiar el modelo interno no cambia el contrato público."""

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.monedero import Monedero, Movimiento, TipoMovimiento


class Dinero(BaseModel):
    """Importe exacto (céntimos enteros) con su moneda, nunca un decimal ambiguo."""

    centimos: int = Field(examples=[650])
    moneda: Literal["EUR"] = "EUR"

    @classmethod
    def de_euros(cls, importe: Decimal) -> "Dinero":
        return cls(centimos=int((importe * 100).to_integral_value()))

    def a_euros(self) -> Decimal:
        return (Decimal(self.centimos) / 100).quantize(Decimal("0.01"))


class ImportePositivo(Dinero):
    centimos: int = Field(gt=0, le=100_000, examples=[2000], description="Entre 0,01 € y 1000 €")


class NuevaRecarga(BaseModel):
    importe: ImportePositivo


class MovimientoOut(BaseModel):
    id: str
    tipo: TipoMovimiento
    importe: Dinero
    reserva_id: str | None
    fecha: datetime

    @classmethod
    def de(cls, m: Movimiento) -> "MovimientoOut":
        return cls(
            id=m.id, tipo=m.tipo, importe=Dinero.de_euros(m.importe), reserva_id=m.reserva_id, fecha=m.fecha
        )


class MonederoOut(BaseModel):
    usuario_id: str
    saldo: Dinero

    @classmethod
    def de(cls, m: Monedero) -> "MonederoOut":
        return cls(usuario_id=m.usuario_id, saldo=Dinero.de_euros(m.saldo))


class RecargaOut(BaseModel):
    movimiento: MovimientoOut
    saldo: Dinero
