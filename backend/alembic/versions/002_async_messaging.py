"""Campos de controle do processamento assíncrono.

Revision ID: 002
Revises: 001
"""

from typing import Sequence, Union

from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE identificacoes "
        "ADD COLUMN IF NOT EXISTS erro_mensagem TEXT"
    )
    op.execute(
        "ALTER TABLE identificacoes "
        "ADD COLUMN IF NOT EXISTS tentativas INTEGER NOT NULL DEFAULT 0"
    )


def downgrade() -> None:
    op.execute("ALTER TABLE identificacoes DROP COLUMN IF EXISTS tentativas")
    op.execute("ALTER TABLE identificacoes DROP COLUMN IF EXISTS erro_mensagem")
