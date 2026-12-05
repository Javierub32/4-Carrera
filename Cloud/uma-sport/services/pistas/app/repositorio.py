from bson import Decimal128
from pymongo.asynchronous.database import AsyncDatabase

from app.domain.pista import ZONA_POR_DEFECTO, EstadoFranja, Franja, Pista


def a_documento(pista: Pista) -> dict:
    return {
        "_id": pista.id,
        "nombre": pista.nombre,
        "deporte": pista.deporte,
        "cubierta": pista.cubierta,
        "precio_hora": Decimal128(pista.precio_hora),
        "zona_horaria": pista.zona_horaria,
        "franjas": [_franja_a_documento(f) for f in pista.franjas],
    }


def _franja_a_documento(f: Franja) -> dict:
    return {"inicio": f.inicio, "estado": f.estado.value, "reserva_id": f.reserva_id}


def de_documento(doc: dict) -> Pista:
    return Pista(
        id=doc["_id"],
        nombre=doc["nombre"],
        deporte=doc["deporte"],
        cubierta=doc["cubierta"],
        precio_hora=doc["precio_hora"].to_decimal(),
        zona_horaria=doc.get("zona_horaria", ZONA_POR_DEFECTO),
        franjas=[
            Franja(f["inicio"], EstadoFranja(f["estado"]), f.get("reserva_id"))
            for f in doc.get("franjas", [])
        ],
    )


class RepositorioPistas:
    """Un repositorio por agregado: guarda y recupera documentos Pista completos."""

    def __init__(self, db: AsyncDatabase):
        self.coleccion = db.pistas

    async def crear_indices(self) -> None:
        await self.coleccion.create_index("deporte")

    async def listar(self, deporte: str | None = None, saltar: int = 0, limite: int = 0) -> list[Pista]:
        """Catálogo sin las franjas: la proyección evita traer cientos de subdocumentos
        que el listado no muestra (menos datos por la red y menos memoria)."""
        filtro = {"deporte": deporte} if deporte else {}
        cursor = self.coleccion.find(filtro, {"franjas": 0}).sort("_id").skip(saltar).limit(limite)
        return [de_documento(d) async for d in cursor]

    async def contar(self, deporte: str | None = None) -> int:
        return await self.coleccion.count_documents({"deporte": deporte} if deporte else {})

    async def obtener(self, pista_id: str) -> Pista | None:
        doc = await self.coleccion.find_one({"_id": pista_id})
        return de_documento(doc) if doc else None

    async def crear(self, pista: Pista) -> None:
        await self.coleccion.insert_one(a_documento(pista))

    async def anadir_franjas(self, pista_id: str, franjas: list[Franja]) -> None:
        if franjas:
            await self.coleccion.update_one(
                {"_id": pista_id},
                {"$push": {"franjas": {"$each": [_franja_a_documento(f) for f in franjas]}}},
            )
