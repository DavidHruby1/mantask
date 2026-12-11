"""Normalize unset task effort to null.

Revision ID: 9f1a2b3c4d5e
Revises: 8c7d9e1f2a3b
Create Date: 2026-09-21

"""
from typing import Sequence, Union

from alembic import op


revision: str = "9f1a2b3c4d5e"
down_revision: Union[str, Sequence[str], None] = "8c7d9e1f2a3b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("UPDATE tasks SET effort = NULL WHERE effort = 0")


def downgrade() -> None:
    # NULL remains valid under the previous contract, so this data normalization is not reversed.
    pass
