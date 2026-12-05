"""Casos de uso de pistas: coordinan el agregado y el repositorio. No saben nada de HTTP."""

from datetime import date

from app.domain.pista import Franja, Pista
from app.repositorio import RepositorioPistas
from app.semilla import DIAS_ABIERTOS


class PistaNoEncontrada(Exception):
    pass


class PistaDuplicada(Exception):
    pass


class ServicioPistas:
    def __init__(self, repo: RepositorioPistas):
        self.repo = repo

    async def catalogo(self, deporte: str | None, saltar: int, limite: int) -> tuple[list[Pista], int]:
        return await self.repo.listar(deporte, saltar, limite), await self.repo.contar(deporte)

    async def pista(self, pista_id: str) -> Pista:
        pista = await self.repo.obtener(pista_id)
        if pista is None:
            raise PistaNoEncontrada(f"No existe la pista {pista_id}")
        return pista

    async def franjas_libres(self, pista_id: str, fecha: date) -> tuple[Pista, list[Franja]]:
        """CU1 · Ver franjas libres: una lectura de un único documento, sin hablar con nadie más."""
        pista = await self.pista(pista_id)
        return pista, pista.libres(fecha)

    async def dar_de_alta(self, pista: Pista) -> Pista:
        if await self.repo.obtener(pista.id):
            raise PistaDuplicada(f"Ya existe una pista con el id {pista.id}")
        pista.abrir_dias(pista.hoy(), DIAS_ABIERTOS)
        await self.repo.crear(pista)
        return pista
