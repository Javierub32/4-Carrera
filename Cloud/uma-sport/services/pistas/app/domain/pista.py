from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from enum import StrEnum
from zoneinfo import ZoneInfo

HORA_APERTURA = 9  # primera franja: 9:00 en la hora local de la pista
HORA_CIERRE = 22  # última franja: 21:00-22:00
DURACION = timedelta(hours=1)
ZONA_POR_DEFECTO = "Europe/Madrid"


class EstadoFranja(StrEnum):
    LIBRE = "LIBRE"
    BLOQUEADA = "BLOQUEADA"


@dataclass
class Franja:
    inicio: datetime  # instante en UTC
    estado: EstadoFranja = EstadoFranja.LIBRE
    reserva_id: str | None = None

    @property
    def libre(self) -> bool:
        return self.estado == EstadoFranja.LIBRE

    @property
    def fin(self) -> datetime:
        return self.inicio + DURACION


@dataclass
class Pista:
    """Agregado Pista: la pista y sus franjas horarias se guardan y se modifican juntas,
    como un único documento de MongoDB."""

    id: str
    nombre: str
    deporte: str
    cubierta: bool
    precio_hora: Decimal
    zona_horaria: str = ZONA_POR_DEFECTO
    franjas: list[Franja] = field(default_factory=list)

    @property
    def zona(self) -> ZoneInfo:
        return ZoneInfo(self.zona_horaria)

    def hoy(self) -> date:
        """Fecha civil actual en la zona horaria de la pista."""
        return datetime.now(self.zona).date()

    def libres(self, dia: date) -> list[Franja]:
        """Franjas libres de un día civil, en la hora local de la pista (no en UTC)."""
        return [f for f in self.franjas if f.libre and f.inicio.astimezone(self.zona).date() == dia]

    def franja(self, inicio: datetime) -> Franja | None:
        return next((f for f in self.franjas if f.inicio == inicio), None)

    def abrir_dias(self, desde: date, dias: int) -> list[Franja]:
        """Añade las franjas de una hora que falten entre `desde` y `desde + dias`.
        Las horas de apertura son locales; los instantes se guardan en UTC, así que en
        horario de verano la primera franja empieza a las 7:00 UTC y en invierno a las 8:00."""
        existentes = {f.inicio for f in self.franjas}
        nuevas = []
        for d in range(dias):
            for hora in range(HORA_APERTURA, HORA_CIERRE):
                local = datetime.combine(desde + timedelta(days=d), time(hora), self.zona)
                inicio = local.astimezone(UTC)
                if inicio not in existentes:
                    nuevas.append(Franja(inicio))
        self.franjas.extend(nuevas)
        return nuevas
