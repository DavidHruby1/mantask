"""Replace the username with a first and last name.

Revision ID: e1f7a9b3c5d6
Revises: d0e6f8a2b4c5
Create Date: 2026-12-13

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e1f7a9b3c5d6"
down_revision: Union[str, Sequence[str], None] = "d0e6f8a2b4c5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("app_users", sa.Column("first_name", sa.Text(), nullable=True))
    op.add_column("app_users", sa.Column("last_name", sa.Text(), nullable=True))

    op.execute(
        """
        UPDATE app_users
        SET first_name = 'David', last_name = 'Hrubý'
        WHERE username_normalized = 'davidhruby'
        """
    )
    # A name cannot be derived from a username, so any other user must be filled in by hand first.
    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM app_users WHERE first_name IS NULL OR last_name IS NULL) THEN
                RAISE EXCEPTION 'Cannot migrate app_users: some users have no known first and last name';
            END IF;
        END
        $$
        """
    )

    op.alter_column("app_users", "first_name", nullable=False)
    op.alter_column("app_users", "last_name", nullable=False)
    op.create_check_constraint(
        "user_first_name_not_blank", "app_users", "btrim(first_name) <> ''"
    )
    op.create_check_constraint(
        "user_last_name_not_blank", "app_users", "btrim(last_name) <> ''"
    )

    op.drop_index("uq_app_users_active_username", table_name="app_users")
    op.drop_constraint("user_username_not_blank", "app_users", type_="check")
    op.drop_constraint("user_username_normalized_not_blank", "app_users", type_="check")
    op.drop_column("app_users", "username_normalized")
    op.drop_column("app_users", "username")


def downgrade() -> None:
    op.add_column("app_users", sa.Column("username", sa.Text(), nullable=True))
    op.add_column("app_users", sa.Column("username_normalized", sa.Text(), nullable=True))

    # The id suffix keeps rebuilt usernames unique when two users share a name.
    op.execute(
        """
        UPDATE app_users
        SET username = regexp_replace(first_name || last_name, '\\s', '', 'g') || id,
            username_normalized = lower(regexp_replace(first_name || last_name, '\\s', '', 'g')) || id
        """
    )

    op.alter_column("app_users", "username", nullable=False)
    op.alter_column("app_users", "username_normalized", nullable=False)
    op.create_check_constraint(
        "user_username_not_blank", "app_users", "btrim(username) <> ''"
    )
    op.create_check_constraint(
        "user_username_normalized_not_blank", "app_users", "btrim(username_normalized) <> ''"
    )
    op.create_index(
        "uq_app_users_active_username",
        "app_users",
        ["username_normalized"],
        unique=True,
        postgresql_where=sa.text("is_active = TRUE"),
    )

    op.drop_constraint("user_last_name_not_blank", "app_users", type_="check")
    op.drop_constraint("user_first_name_not_blank", "app_users", type_="check")
    op.drop_column("app_users", "last_name")
    op.drop_column("app_users", "first_name")
