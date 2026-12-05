"""Paginación por número de página: ?pagina=2&por_pagina=20 y metadatos en la respuesta."""

from math import ceil

from fastapi import Query
from pydantic import BaseModel


class ParametrosPagina:
    """Dependencia de FastAPI con los parámetros de paginación validados."""

    def __init__(
        self,
        pagina: int = Query(1, ge=1, description="Número de página, desde 1"),
        por_pagina: int = Query(20, ge=1, le=100, description="Elementos por página (máximo 100)"),
    ):
        self.pagina = pagina
        self.por_pagina = por_pagina

    @property
    def saltar(self) -> int:
        return (self.pagina - 1) * self.por_pagina


class Paginacion(BaseModel):
    pagina: int
    por_pagina: int
    total: int
    total_paginas: int


class Pagina[T](BaseModel):
    elementos: list[T]
    paginacion: Paginacion

    @classmethod
    def crear(cls, elementos: list[T], parametros: ParametrosPagina, total: int) -> "Pagina[T]":
        return cls(
            elementos=elementos,
            paginacion=Paginacion(
                pagina=parametros.pagina,
                por_pagina=parametros.por_pagina,
                total=total,
                total_paginas=ceil(total / parametros.por_pagina),
            ),
        )
