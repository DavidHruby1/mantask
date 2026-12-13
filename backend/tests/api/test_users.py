from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from backend.app.api.endpoints import users
from backend.app.error import NotAuthenticatedError


def test_get_current_user_returns_authenticated_user(monkeypatch):
    now = datetime.now(timezone.utc)
    user = SimpleNamespace(
        id=7,
        first_name="Alice",
        last_name="Smith",
        email="alice@example.com",
        is_active=True,
        profile_picture_path=None,
        created_at=now,
        updated_at=now,
    )
    monkeypatch.setattr(users, "get_user_by_id", lambda db, user_id: user)

    result = users.get_current_user(
        SimpleNamespace(), SimpleNamespace(user_id=7)
    )

    assert result.id == 7
    assert result.first_name == "Alice"
    assert result.last_name == "Smith"
    assert result.email == "alice@example.com"


def test_get_current_user_rejects_missing_session_user(monkeypatch):
    monkeypatch.setattr(users, "get_user_by_id", lambda db, user_id: None)

    with pytest.raises(NotAuthenticatedError):
        users.get_current_user(
            SimpleNamespace(), SimpleNamespace(user_id=7)
        )
