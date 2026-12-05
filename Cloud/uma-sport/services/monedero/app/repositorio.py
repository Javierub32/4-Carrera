from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app import persistencia  # noqa: F401  (registra el mapeo de las clases de dominio)
from app.db import Sesion
from app.domain.monedero import Monedero, Movimiento
from app.persistencia import monederos, movimientos


class RepositorioMonederos:
    def __init__(self, sesion: AsyncSession):
        self.sesion = sesion

    async def consultar(self, usuario_id: str) -> Monedero:
        """Solo lectura: un usuario sin monedero tiene saldo 0 (un GET no crea nada)."""
        return await self.sesion.get(Monedero, usuario_id) or Monedero(usuario_id)

    async def obtener(self, usuario_id: str, bloquear: bool = False) -> Monedero:
        """Devuelve el monedero del usuario (lo crea vacío la primera vez).
        Con bloquear=True hace SELECT ... FOR UPDATE (bloqueo pesimista): dos operaciones
        simultáneas sobre el mismo monedero no pueden leer el mismo saldo; la segunda espera."""
        # La primera vez no hay fila que bloquear: dos peticiones simultáneas la crearían a la
        # vez. INSERT ... ON CONFLICT DO NOTHING la crea una sola vez y después se bloquea
        await self.sesion.execute(
            insert(monederos).values(usuario_id=usuario_id, saldo=0).on_conflict_do_nothing()
        )
        return await self.sesion.get(Monedero, usuario_id, with_for_update=bloquear, populate_existing=True)

    def anadir(self, movimiento: Movimiento) -> None:
        """Guarda el movimiento nuevo en la misma transacción que el cambio de saldo."""
        self.sesion.add(movimiento)

    async def movimiento(self, usuario_id: str, movimiento_id: str) -> Movimiento | None:
        consulta = select(Movimiento).where(
            movimientos.c.id == movimiento_id, movimientos.c.usuario_id == usuario_id
        )
        return await self.sesion.scalar(consulta)

    async def movimiento_por_clave(self, usuario_id: str, clave: str) -> Movimiento | None:
        consulta = select(Movimiento).where(
            movimientos.c.usuario_id == usuario_id, movimientos.c.clave_idempotencia == clave
        )
        return await self.sesion.scalar(consulta)

    async def movimientos(self, usuario_id: str, saltar: int, limite: int) -> tuple[list[Movimiento], int]:
        """Una página de movimientos, del más reciente al más antiguo, y el total.
        Usa el índice (usuario_id, fecha): no lee ni ordena todo el historial."""
        filtro = [movimientos.c.usuario_id == usuario_id]
        consulta = (
            select(Movimiento)
            .where(*filtro)
            .order_by(movimientos.c.fecha.desc())
            .offset(saltar)
            .limit(limite)
        )
        total = await self.sesion.scalar(select(func.count()).select_from(movimientos).where(*filtro))
        return list(await self.sesion.scalars(consulta)), total


@asynccontextmanager
async def uow() -> AsyncIterator[RepositorioMonederos]:
    """Unidad de trabajo: una transacción por agregado. Confirma al salir del bloque
    o deshace si hay una excepción."""
    async with Sesion() as sesion, sesion.begin():
        yield RepositorioMonederos(sesion)


def get_uow():
    """Dependencia de FastAPI (se puede sustituir en las pruebas)."""
    return uow
