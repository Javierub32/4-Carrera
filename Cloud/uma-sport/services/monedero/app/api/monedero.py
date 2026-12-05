from fastapi import APIRouter, Depends, Header, Request, Response, status

from app.api.esquemas import Dinero, MonederoOut, MovimientoOut, NuevaRecarga, RecargaOut
from app.api.paginacion import Pagina, ParametrosPagina
from app.api.problemas import respuestas
from app.repositorio import get_uow
from app.seguridad import Usuario, usuario_actual
from app.servicio import ConflictoIdempotencia, MovimientoNoEncontrado, ServicioMonedero


def sin_cache(response: Response) -> None:
    """Datos de un usuario: ni el navegador ni los proxies deben guardarlos."""
    response.headers["Cache-Control"] = "no-store"


router = APIRouter(prefix="/v1/monedero", tags=["monedero"], dependencies=[Depends(sin_cache)])

# Traducción de los errores de los casos de uso a Problem Details (ver main.py)
ERRORES = {
    MovimientoNoEncontrado: (404, "MOVIMIENTO_NO_ENCONTRADO"),
    ConflictoIdempotencia: (409, "IDEMPOTENCIA_CONFLICTO"),
}


def get_servicio(uow=Depends(get_uow)) -> ServicioMonedero:
    return ServicioMonedero(uow)


@router.get("", responses=respuestas(401))
async def consultar(
    usuario: Usuario = Depends(usuario_actual), servicio: ServicioMonedero = Depends(get_servicio)
) -> MonederoOut:
    return MonederoOut.de(await servicio.consultar(usuario.id))


@router.post("/recargas", status_code=status.HTTP_201_CREATED, responses=respuestas(401, 409, 422))
async def recargar(
    datos: NuevaRecarga,
    request: Request,
    response: Response,
    idempotency_key: str | None = Header(None, max_length=64, description="UUID generado por el cliente"),
    usuario: Usuario = Depends(usuario_actual),
    servicio: ServicioMonedero = Depends(get_servicio),
) -> RecargaOut:
    """CU2 · Recargar el monedero. Repetir la petición con la misma Idempotency-Key no recarga dos veces."""
    movimiento, saldo = await servicio.recargar(
        usuario.id, usuario.email, datos.importe.a_euros(), idempotency_key
    )
    response.headers["Location"] = request.url_for("movimiento", movimiento_id=movimiento.id).path
    return RecargaOut(movimiento=MovimientoOut.de(movimiento), saldo=Dinero.de_euros(saldo))


@router.get("/movimientos", responses=respuestas(401))
async def movimientos(
    pagina: ParametrosPagina = Depends(),
    usuario: Usuario = Depends(usuario_actual),
    servicio: ServicioMonedero = Depends(get_servicio),
) -> Pagina[MovimientoOut]:
    """Movimientos del usuario, del más reciente al más antiguo."""
    elementos, total = await servicio.movimientos(usuario.id, pagina.saltar, pagina.por_pagina)
    return Pagina.crear([MovimientoOut.de(m) for m in elementos], pagina, total)


@router.get("/movimientos/{movimiento_id}", responses=respuestas(401, 404))
async def movimiento(
    movimiento_id: str,
    usuario: Usuario = Depends(usuario_actual),
    servicio: ServicioMonedero = Depends(get_servicio),
) -> MovimientoOut:
    return MovimientoOut.de(await servicio.movimiento(usuario.id, movimiento_id))
