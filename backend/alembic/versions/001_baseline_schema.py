"""Baseline — schema gerenciado por database/schema.sql no Docker.

Revision ID: 001
"""

from typing import Sequence, Union

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Tabelas criadas via database/schema.sql na primeira subida do Postgres.
    pass


def downgrade() -> None:
    pass
