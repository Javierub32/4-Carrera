"""CU2: tablas de monederos y movimientos

Revision ID: 0001
Revises:
Create Date: 2026-10-20
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "monederos",
        sa.Column("usuario_id", sa.String(64), primary_key=True),
        sa.Column("saldo", sa.Numeric(10, 2), nullable=False),
    )
    op.create_table(
        "movimientos",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("usuario_id", sa.String(64), sa.ForeignKey("monederos.usuario_id"), nullable=False),
        sa.Column("tipo", sa.String(16), nullable=False),
        sa.Column("importe", sa.Numeric(10, 2), nullable=False),
        sa.Column("reserva_id", sa.String(36), nullable=True),
        sa.Column("clave_idempotencia", sa.String(64), nullable=True),
        sa.Column("fecha", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("usuario_id", "clave_idempotencia", name="uq_movimientos_idempotencia"),
    )
    op.create_index("ix_movimientos_usuario_fecha", "movimientos", ["usuario_id", "fecha"])


def downgrade() -> None:
    op.drop_table("movimientos")
    op.drop_table("monederos")
