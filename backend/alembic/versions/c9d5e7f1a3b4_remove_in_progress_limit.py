"""Remove the in-progress limit from the application config.

Revision ID: c9d5e7f1a3b4
Revises: b8c4d6e0f2a3
Create Date: 2026-12-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c9d5e7f1a3b4"
down_revision: Union[str, Sequence[str], None] = "b8c4d6e0f2a3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("app_config_in_progress_limit", "app_config", type_="check")
    op.drop_column("app_config", "in_progress_limit")


def downgrade() -> None:
    op.add_column(
        "app_config",
        sa.Column(
            "in_progress_limit",
            sa.Integer(),
            server_default=sa.text("2"),
            nullable=False,
        ),
    )
    op.create_check_constraint(
        "app_config_in_progress_limit", "app_config", "in_progress_limit > 0"
    )
