from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    Index,
    DateTime,
    Integer,
    Text,
    Boolean,
    func,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.app.core.db import Base


if TYPE_CHECKING:
    from backend.app.models.team_member import TeamMember
    from backend.app.models.user_session import UserSession


class User(Base):
    __tablename__ = "app_users"

    __table_args__ = (
        CheckConstraint("btrim(first_name) <> ''", name="user_first_name_not_blank"),
        CheckConstraint("btrim(last_name) <> ''", name="user_last_name_not_blank"),
        CheckConstraint("btrim(email) <> ''", name="user_email_not_blank"),
        CheckConstraint(
            "btrim(password_hash) <> ''", name="user_password_hash_not_blank"
        ),
        Index(
            "uq_app_users_active_email",
            "email",
            unique=True,
            postgresql_where=text("is_active = TRUE")
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    first_name: Mapped[str] = mapped_column(Text, nullable=False)
    last_name: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str] = mapped_column(Text, nullable=False)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("TRUE")
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()"),
        onupdate=func.now(),
    )
    profile_picture_path: Mapped[str | None] = mapped_column(Text)
    team_members: Mapped[list["TeamMember"]] = relationship(back_populates="user")
    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user")
