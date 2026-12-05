from datetime import date

from fastapi import APIRouter, Depends, Query, Request, Response, status

from app.api.esquemas import FranjaOut, NuevaPista, PistaOut
from app.api.paginacion import Pagina, ParametrosPagina
from app.api.problemas import Problema, respuestas
from app.db import get_db
from app.repositorio import RepositorioPistas
from app.seguridad import Usuario, usuario_actual
from app.servicio import PistaDuplicada, PistaNoEncontrada, ServicioPistas

router = APIRouter(prefix="/v1/pistas", tags=["pistas"])

# Traducción de los errores de los casos de uso a Problem Details (ver main.py)
ERRORES = {
    PistaNoEncontrada: (404, "PISTA_NO_ENCONTRADA"),
    PistaDuplicada: (409, "PISTA_DUPLICADA"),
}

# El catálogo cambia poco y es igual para todos: navegadores y proxies pueden guardarlo 60 s
CACHE_CATALOGO = "public, max-age=60"


def get_servicio(db=Depends(get_db)) -> ServicioPistas:
    return ServicioPistas(RepositorioPistas(db))


@router.get("")
async def listar(
    response: Response,
    deporte: str | None = Query(None, examples=["padel"]),
    pagina: ParametrosPagina = Depends(),
    servicio: ServicioPistas = Depends(get_servicio),
) -> Pagina[PistaOut]:
    pistas, total = await servicio.catalogo(deporte, pagina.saltar, pagina.por_pagina)
    response.headers["Cache-Control"] = CACHE_CATALOGO
    return Pagina.crear([PistaOut.de(p) for p in pistas], pagina, total)


@router.get("/{pista_id}", responses=respuestas(404))
async def obtener(
    pista_id: str, response: Response, servicio: ServicioPistas = Depends(get_servicio)
) -> PistaOut:
    response.headers["Cache-Control"] = CACHE_CATALOGO
    return PistaOut.de(await servicio.pista(pista_id))


@router.get("/{pista_id}/franjas", responses=respuestas(404))
async def franjas_libres(
    pista_id: str,
    fecha: date = Query(description="Día civil en la zona horaria de la pista", examples=["2026-11-03"]),
    servicio: ServicioPistas = Depends(get_servicio),
) -> list[FranjaOut]:
    """CU1 · Ver franjas libres de una pista en un día."""
    pista, libres = await servicio.franjas_libres(pista_id, fecha)
    return [FranjaOut.de(f, pista) for f in libres]


@router.post("", status_code=status.HTTP_201_CREATED, responses=respuestas(403, 409, 422))
async def crear(
    datos: NuevaPista,
    request: Request,
    response: Response,
    usuario: Usuario = Depends(usuario_actual),
    servicio: ServicioPistas = Depends(get_servicio),
) -> PistaOut:
    if not usuario.tiene_rol("admin"):
        raise Problema(403, "PROHIBIDO", "Solo un administrador puede dar de alta pistas")
    pista = await servicio.dar_de_alta(datos.a_pista())
    # 201 Created + Location: dónde está el recurso nuevo
    response.headers["Location"] = request.url_for("obtener", pista_id=pista.id).path
    return PistaOut.de(pista)
