"""DTO de la API: lo que ve el cliente, separado del agregado (dominio) y del documento
(persistencia). Cambiar el modelo interno no cambia el contrato público."""

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

from app.domain.pista import Franja, Pista


class Dinero(BaseModel):
    """Importe exacto (céntimos enteros) con su moneda, nunca un decimal ambiguo."""

    centimos: int = Field(examples=[650])
    moneda: Literal["EUR"] = "EUR"

    @classmethod
    def de_euros(cls, importe: Decimal) -> "Dinero":
        return cls(centimos=int((importe * 100).to_integral_value()))

    def a_euros(self) -> Decimal:
        return (Decimal(self.centimos) / 100).quantize(Decimal("0.01"))


class PistaOut(BaseModel):
    id: str
    nombre: str
    deporte: str
    cubierta: bool
    precio_hora: Dinero
    zona_horaria: str = Field(examples=["Europe/Madrid"])

    @classmethod
    def de(cls, p: Pista) -> "PistaOut":
        return cls(
            id=p.id,
            nombre=p.nombre,
            deporte=p.deporte,
            cubierta=p.cubierta,
            precio_hora=Dinero.de_euros(p.precio_hora),
            zona_horaria=p.zona_horaria,
        )


class NuevaPista(BaseModel):
    id: str = Field(pattern=r"^[a-z0-9-]+$", examples=["tenis-2"])
    nombre: str = Field(min_length=1, max_length=100)
    deporte: str = Field(min_length=1, max_length=30)
    cubierta: bool = False
    precio_hora: Dinero
    zona_horaria: str = "Europe/Madrid"

    def a_pista(self) -> Pista:
        return Pista(
            self.id, self.nombre, self.deporte, self.cubierta, self.precio_hora.a_euros(), self.zona_horaria
        )


class FranjaOut(BaseModel):
    inicio: datetime = Field(description="Instante de inicio en UTC")
    fin: datetime
    precio: Dinero

    @classmethod
    def de(cls, f: Franja, pista: Pista) -> "FranjaOut":
        return cls(inicio=f.inicio, fin=f.fin, precio=Dinero.de_euros(pista.precio_hora))
