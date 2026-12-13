"""Flip the task date check: a review date must not be after the due date.

Revision ID: b8c4d6e0f2a3
Revises: a7b3c5d9e1f2
Create Date: 2026-12-12

"""
from typing import Sequence, Union

from alembic import op


revision: str = "b8c4d6e0f2a3"
down_revision: Union[str, Sequence[str], None] = "a7b3c5d9e1f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("task_review_date_not_before_due_date", "tasks", type_="check")
    # Rows valid under the old rule may break the new one; pull their review date back to the due date.
    op.execute("UPDATE tasks SET review_date = due_date WHERE review_date > due_date")
    op.create_check_constraint(
        "task_review_date_not_after_due_date",
        "tasks",
        "review_date IS NULL OR due_date IS NULL OR review_date <= due_date",
    )


def downgrade() -> None:
    op.drop_constraint("task_review_date_not_after_due_date", "tasks", type_="check")
    op.execute("UPDATE tasks SET review_date = due_date WHERE review_date < due_date")
    op.create_check_constraint(
        "task_review_date_not_before_due_date",
        "tasks",
        "review_date IS NULL OR due_date IS NULL OR review_date >= due_date",
    )
