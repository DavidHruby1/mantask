"""Store task priority and effort as plain integers limited to their allowed values.

Revision ID: d0e6f8a2b4c5
Revises: c9d5e7f1a3b4
Create Date: 2026-12-13

"""
from typing import Sequence, Union

from alembic import op


revision: str = "d0e6f8a2b4c5"
down_revision: Union[str, Sequence[str], None] = "c9d5e7f1a3b4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE tasks
        ALTER COLUMN priority TYPE integer
        USING (
            CASE priority::text
                WHEN 'low' THEN 1
                WHEN 'medium' THEN 2
                WHEN 'high' THEN 3
                WHEN 'urgent' THEN 4
            END
        )
        """
    )
    op.execute("DROP TYPE task_priority")
    op.execute("ALTER TABLE tasks ALTER COLUMN effort TYPE integer")
    op.create_check_constraint("task_priority_valid", "tasks", "priority IN (1, 2, 3, 4)")
    op.create_check_constraint("task_effort_valid", "tasks", "effort IN (1, 2, 3, 5, 8)")


def downgrade() -> None:
    op.drop_constraint("task_effort_valid", "tasks", type_="check")
    op.drop_constraint("task_priority_valid", "tasks", type_="check")
    op.execute("ALTER TABLE tasks ALTER COLUMN effort TYPE smallint")
    op.execute("CREATE TYPE task_priority AS ENUM ('low', 'medium', 'high', 'urgent')")
    op.execute(
        """
        ALTER TABLE tasks
        ALTER COLUMN priority TYPE task_priority
        USING (
            CASE priority
                WHEN 1 THEN 'low'
                WHEN 2 THEN 'medium'
                WHEN 3 THEN 'high'
                WHEN 4 THEN 'urgent'
            END
        )::task_priority
        """
    )
