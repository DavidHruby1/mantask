"""Add check that a task review date is not before its due date.

Revision ID: a7b3c5d9e1f2
Revises: 9f1a2b3c4d5e
Create Date: 2026-12-11

"""
from typing import Sequence, Union

from alembic import op


revision: str = "a7b3c5d9e1f2"
down_revision: Union[str, Sequence[str], None] = "9f1a2b3c4d5e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_check_constraint(
        "task_review_date_not_before_due_date",
        "tasks",
        "review_date IS NULL OR due_date IS NULL OR review_date >= due_date",
    )


def downgrade() -> None:
    op.drop_constraint("task_review_date_not_before_due_date", "tasks", type_="check")
