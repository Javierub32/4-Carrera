"""Procesos de administración (factor XII): se ejecutan una vez con la misma imagen y la
misma configuración que el servicio, no al arrancar cada réplica.

    python -m app.admin semilla     # índices, catálogo de ejemplo y franjas de los próximos días
"""

import asyncio
import sys

from app.db import cliente, db
from app.repositorio import RepositorioPistas
from app.semilla import sembrar


async def semilla() -> None:
    repo = RepositorioPistas(db)
    await repo.crear_indices()
    await sembrar(repo)
    print(f"Catálogo listo: {await repo.contar()} pistas")
    await cliente.close()


COMANDOS = {"semilla": semilla}

if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in COMANDOS:
        sys.exit(f"Uso: python -m app.admin {{{'|'.join(COMANDOS)}}}")
    asyncio.run(COMANDOS[sys.argv[1]]())
