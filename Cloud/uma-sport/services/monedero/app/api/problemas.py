"""Errores de la API con el formato Problem Details (RFC 9457).

Cada error separa el código HTTP (``status``), un código interno estable que el
cliente puede comparar (``codigo``), un mensaje para personas (``detail``), los
errores de cada campo (``errores``) y el identificador de la petición para
buscarla en los logs (``id_peticion``). El cliente nunca debe interpretar el texto.
"""

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException

TIPO_BASE = "https://uma-sport.example/problemas/"
MEDIA_TYPE = "application/problem+json"

TITULOS = {
    400: "Petición incorrecta",
    401: "No autenticado",
    403: "Acceso denegado",
    404: "Recurso no encontrado",
    405: "Método no permitido",
    409: "Conflicto con el estado del recurso",
    422: "Datos no válidos",
    503: "Servicio no disponible",
}

# Código interno de los errores que genera el propio framework (ruta inexistente, 405...)
CODIGOS = {
    400: "PETICION_INCORRECTA",
    401: "NO_AUTENTICADO",
    403: "PROHIBIDO",
    404: "RECURSO_NO_ENCONTRADO",
    405: "METODO_NO_PERMITIDO",
    409: "CONFLICTO",
    422: "ERROR_VALIDACION",
    503: "SERVICIO_NO_DISPONIBLE",
}


class Problema(Exception):
    """Error de la API con un código propio. Se lanza desde los endpoints:

    raise Problema(404, "PISTA_NO_ENCONTRADA", "No existe la pista padel-9")
    """

    def __init__(self, status: int, codigo: str, detalle: str, cabeceras: dict | None = None):
        super().__init__(detalle)
        self.status = status
        self.codigo = codigo
        self.detalle = detalle
        self.cabeceras = cabeceras


class ErrorDeCampo(BaseModel):
    campo: str
    codigo: str
    mensaje: str


class ProblemaOut(BaseModel):
    """Esquema del cuerpo de error, para que aparezca en la documentación OpenAPI."""

    type: str
    title: str
    status: int
    detail: str
    instance: str
    codigo: str
    id_peticion: str | None = None
    errores: list[ErrorDeCampo] | None = None


def respuestas(*codigos_http: int) -> dict:
    """Documenta en OpenAPI las respuestas de error de un endpoint:
    @router.get(..., responses=respuestas(404))"""
    return {s: {"model": ProblemaOut, "content": {MEDIA_TYPE: {}}} for s in codigos_http}


def problema(
    request: Request,
    status: int,
    codigo: str,
    detalle: str,
    errores: list[dict] | None = None,
    cabeceras: dict | None = None,
) -> JSONResponse:
    cuerpo = {
        "type": TIPO_BASE + codigo.lower().replace("_", "-"),
        "title": TITULOS.get(status, "Error"),
        "status": status,
        "detail": detalle,
        "instance": request.url.path,
        "codigo": codigo,
        "id_peticion": getattr(request.state, "id_peticion", None),
    }
    if errores:
        cuerpo["errores"] = errores
    return JSONResponse(cuerpo, status_code=status, headers=cabeceras, media_type=MEDIA_TYPE)


def _traducir(status: int, codigo: str):
    async def manejador(request: Request, e: Exception):
        return problema(request, status, codigo, str(e))

    return manejador


def registrar(app: FastAPI, errores: dict[type[Exception], tuple[int, str]] | None = None) -> None:
    """Sustituye las respuestas de error por defecto de FastAPI por Problem Details.

    `errores` traduce las excepciones de la aplicación a (estado HTTP, código), p. ej.
    {PistaNoEncontrada: (404, "PISTA_NO_ENCONTRADA")}: el dominio y los casos de uso no
    saben nada de HTTP y los endpoints no necesitan try/except.
    """
    for tipo, (status, codigo) in (errores or {}).items():
        app.add_exception_handler(tipo, _traducir(status, codigo))

    @app.exception_handler(Problema)
    async def _problema(request: Request, e: Problema):
        return problema(request, e.status, e.codigo, e.detalle, cabeceras=e.cabeceras)

    @app.exception_handler(HTTPException)
    async def _http(request: Request, e: HTTPException):
        codigo = CODIGOS.get(e.status_code, "ERROR")
        return problema(request, e.status_code, codigo, str(e.detail), cabeceras=e.headers)

    @app.exception_handler(RequestValidationError)
    async def _validacion(request: Request, e: RequestValidationError):
        errores = [
            {
                # loc = ("body", "importe", "centimos") -> "importe.centimos"
                "campo": ".".join(str(p) for p in err["loc"][1:]) or str(err["loc"][0]),
                "codigo": err["type"].upper(),
                "mensaje": err["msg"],
            }
            for err in e.errors()
        ]
        detalle = f"{len(errores)} campo(s) con valores no válidos"
        return problema(request, 422, "ERROR_VALIDACION", detalle, errores=errores)
