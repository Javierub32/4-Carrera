from decimal import Decimal

from app.domain.pista import Pista
from app.repositorio import RepositorioPistas

DIAS_ABIERTOS = 14

CATALOGO = [
    Pista("padel-1", "Pádel 1", "padel", True, Decimal("6.00")),
    Pista("padel-2", "Pádel 2", "padel", False, Decimal("5.00")),
    Pista("tenis-1", "Tenis 1", "tenis", False, Decimal("8.00")),
    Pista("futsal-1", "Fútbol sala", "futsal", True, Decimal("20.00")),
]


async def sembrar(repo: RepositorioPistas) -> None:
    """Crea el catálogo si está vacío y abre las franjas de los próximos días.
    Es idempotente: se puede ejecutar cada día (p. ej. con un CronJob) sin duplicar nada."""
    if not await repo.contar():
        for p in CATALOGO:
            await repo.crear(Pista(p.id, p.nombre, p.deporte, p.cubierta, p.precio_hora))
    for resumen in await repo.listar():
        # listar() no trae las franjas (proyección): hace falta la pista completa para saber
        # cuáles existen ya y no duplicarlas
        pista = await repo.obtener(resumen.id)
        await repo.anadir_franjas(pista.id, pista.abrir_dias(pista.hoy(), DIAS_ABIERTOS))
