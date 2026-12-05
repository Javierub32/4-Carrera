"""Identificador de petición (cabecera X-Request-ID) para la trazabilidad.

Si el cliente o el gateway envían X-Request-ID se reutiliza; si no, se genera.
Se devuelve en la respuesta y aparece en el cuerpo de los errores, de modo que
un error que ve el usuario se puede buscar en los logs de cada servicio.
"""

import re
import uuid

from fastapi import FastAPI, Request

CABECERA = "X-Request-ID"
_VALIDO = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


def registrar(app: FastAPI) -> None:
    @app.middleware("http")
    async def id_peticion(request: Request, call_next):
        recibido = request.headers.get(CABECERA, "")
        request.state.id_peticion = recibido if _VALIDO.match(recibido) else str(uuid.uuid4())
        respuesta = await call_next(request)
        respuesta.headers[CABECERA] = request.state.id_peticion
        return respuesta
