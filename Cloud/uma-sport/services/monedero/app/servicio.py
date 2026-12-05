"""Casos de uso del monedero: coordinan agregado, repositorio y mensajería. No saben nada de HTTP."""

from decimal import Decimal

from app.domain.monedero import Monedero, Movimiento
from app.messaging import EVENTOS, broker


class MovimientoNoEncontrado(Exception):
    pass


class ConflictoIdempotencia(Exception):
    pass


class ServicioMonedero:
    def __init__(self, uow):
        self.uow = uow

    async def consultar(self, usuario_id: str) -> Monedero:
        async with self.uow() as repo:
            return await repo.consultar(usuario_id)

    async def recargar(
        self, usuario_id: str, email: str, importe: Decimal, clave: str | None
    ) -> tuple[Movimiento, Decimal]:
        """CU2 · Recargar el monedero: una transacción sobre un agregado y, tras el commit, se
        publica el evento de dominio. El monedero no sabe quién lo escucha.

        Con Idempotency-Key, repetir la petición devuelve la recarga original sin volver a
        sumar el saldo ni publicar el evento."""
        async with self.uow() as repo:  # una transacción, un agregado
            monedero = await repo.obtener(usuario_id, bloquear=True)
            # Se comprueba DESPUÉS de bloquear: una copia simultánea de la misma petición
            # espera al bloqueo y aquí ya ve el movimiento que creó la primera
            if clave and (anterior := await repo.movimiento_por_clave(usuario_id, clave)):
                if anterior.importe != importe:
                    raise ConflictoIdempotencia("La Idempotency-Key ya se usó con otro importe")
                return anterior, monedero.saldo
            movimiento, evento = monedero.recargar(importe, email, clave)
            repo.anadir(movimiento)
        await broker.publish(evento, exchange=EVENTOS, routing_key="monedero.recargado")
        return movimiento, monedero.saldo

    async def movimientos(self, usuario_id: str, saltar: int, limite: int) -> tuple[list[Movimiento], int]:
        async with self.uow() as repo:
            return await repo.movimientos(usuario_id, saltar, limite)

    async def movimiento(self, usuario_id: str, movimiento_id: str) -> Movimiento:
        async with self.uow() as repo:
            movimiento = await repo.movimiento(usuario_id, movimiento_id)
        if movimiento is None:
            raise MovimientoNoEncontrado(f"No existe el movimiento {movimiento_id}")
        return movimiento
