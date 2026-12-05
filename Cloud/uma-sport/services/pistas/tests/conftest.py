from datetime import timedelta
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from app.api.pistas import get_servicio
from app.domain.pista import Pista
from app.main import app
from app.servicio import ServicioPistas


class RepositorioEnMemoria:
    """Doble de prueba del repositorio para las pruebas unitarias de la API (sin MongoDB).
    El repositorio real se prueba contra MongoDB en tests/integracion."""

    def __init__(self, pistas: list[Pista]):
        self.pistas = {p.id: p for p in pistas}

    def _filtradas(self, deporte):
        return [p for _, p in sorted(self.pistas.items()) if deporte in (None, p.deporte)]

    async def listar(self, deporte=None, saltar=0, limite=0):
        pistas = self._filtradas(deporte)[saltar:]
        return pistas[:limite] if limite else pistas

    async def contar(self, deporte=None):
        return len(self._filtradas(deporte))

    async def obtener(self, pista_id):
        return self.pistas.get(pista_id)

    async def crear(self, pista):
        self.pistas[pista.id] = pista


def nueva_pista(pista_id="padel-1", deporte="padel") -> Pista:
    return Pista(pista_id, pista_id.replace("-", " ").title(), deporte, True, Decimal("6.00"))


@pytest.fixture
def pista():
    p = nueva_pista()
    p.abrir_dias(p.hoy() + timedelta(days=1), 1)
    return p


@pytest.fixture
def manana(pista):
    return pista.hoy() + timedelta(days=1)


@pytest.fixture
def repo(pista):
    return RepositorioEnMemoria([pista, nueva_pista("padel-2"), nueva_pista("tenis-1", "tenis")])


@pytest.fixture
def cliente(repo):
    app.dependency_overrides[get_servicio] = lambda: ServicioPistas(repo)
    yield TestClient(app)  # sin «with»: no se ejecuta el lifespan (ni MongoDB ni RabbitMQ)
    app.dependency_overrides.clear()


ADMIN = {"X-Usuario-Id": "jefe", "X-Usuario-Rol": "admin"}
