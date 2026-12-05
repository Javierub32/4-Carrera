from datetime import date
from decimal import Decimal

from app.domain.pista import Pista
from app.semilla import sembrar


def pista(pista_id: str, deporte: str = "padel") -> Pista:
    p = Pista(pista_id, pista_id, deporte, True, Decimal("6.00"))
    p.abrir_dias(date(2026, 11, 3), 1)
    return p


async def test_guarda_y_recupera_el_agregado_completo(repo):
    await repo.crear(pista("padel-1"))
    recuperada = await repo.obtener("padel-1")
    assert recuperada.precio_hora == Decimal("6.00")
    assert len(recuperada.franjas) == 13
    assert recuperada.franjas[0].inicio.tzinfo is not None


async def test_listado_paginado_filtrado_y_sin_franjas(repo):
    for i in range(5):
        await repo.crear(pista(f"padel-{i}"))
    await repo.crear(pista("tenis-1", "tenis"))
    pagina = await repo.listar("padel", saltar=2, limite=2)
    assert [p.id for p in pagina] == ["padel-2", "padel-3"]
    assert all(p.franjas == [] for p in pagina)  # proyección: el listado no trae las franjas
    assert await repo.contar("padel") == 5


async def test_el_filtro_por_deporte_usa_un_indice(repo):
    plan = await repo.coleccion.find({"deporte": "padel"}).explain()
    assert "IXSCAN" in str(plan["queryPlanner"]["winningPlan"])


async def test_la_semilla_es_idempotente(repo):
    await sembrar(repo)
    pista = await repo.obtener("padel-1")
    await sembrar(repo)  # p. ej. al volver a levantar el sistema
    assert len((await repo.obtener("padel-1")).franjas) == len(pista.franjas)
