"""Correspondencia entre los agregados (clases puras) y las tablas, con el mapeo imperativo
de SQLAlchemy: el dominio no importa nada de SQLAlchemy."""

from sqlalchemy import Column, DateTime, ForeignKey, Index, MetaData, Numeric, String, Table, UniqueConstraint
from sqlalchemy.orm import registry

from app.domain.monedero import Monedero, Movimiento

metadata = MetaData()
mapper_registry = registry(metadata=metadata)

monederos = Table(
    "monederos",
    metadata,
    Column("usuario_id", String(64), primary_key=True),
    Column("saldo", Numeric(10, 2), nullable=False),
)

movimientos = Table(
    "movimientos",
    metadata,
    Column("id", String(36), primary_key=True),
    Column("usuario_id", String(64), ForeignKey("monederos.usuario_id"), nullable=False),
    Column("tipo", String(16), nullable=False),
    Column("importe", Numeric(10, 2), nullable=False),
    Column("reserva_id", String(36), nullable=True),
    Column("clave_idempotencia", String(64), nullable=True),
    Column("fecha", DateTime(timezone=True), nullable=False),
    # Listado paginado de un usuario por fecha: el índice compuesto evita leer y ordenar todo
    Index("ix_movimientos_usuario_fecha", "usuario_id", "fecha"),
    # Una misma Idempotency-Key no puede crear dos movimientos del mismo usuario
    UniqueConstraint("usuario_id", "clave_idempotencia", name="uq_movimientos_idempotencia"),
)

mapper_registry.map_imperatively(Movimiento, movimientos)
mapper_registry.map_imperatively(Monedero, monederos)
