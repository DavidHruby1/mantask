from datetime import datetime, timezone
from types import SimpleNamespace

from backend.app.api.endpoints import teams
import pytest

from backend.app.error import TeamMembershipError
from backend.app.models.enums import TeamType, TeamMemberRole


def test_get_current_user_teams_returns_repository_teams(monkeypatch):
    now = datetime.now(timezone.utc)
    team = SimpleNamespace(
        id=3,
        name="Engineering",
        type=TeamType.TEAM,
        created_at=now,
        updated_at=now,
        is_active=True,
    )
    monkeypatch.setattr(
        teams,
        "get_teams_by_user_id",
        lambda db, user_id: [team],
    )

    result = teams.get_current_user_teams(
        SimpleNamespace(), SimpleNamespace(user_id=7)
    )

    assert len(result) == 1
    assert result[0].id == 3
    assert result[0].name == "Engineering"
    assert result[0].type == TeamType.TEAM


def test_get_team_members_list_returns_members(monkeypatch):
    user = SimpleNamespace(first_name="Jane", last_name="Doe", email="jane@example.com")
    team_member = SimpleNamespace(id=11, user_id=7, user=user, role=TeamMemberRole.ADMIN)
    monkeypatch.setattr(teams, "is_team_member", lambda db, team_id, user_id: True)
    monkeypatch.setattr(teams, "get_team_members", lambda db, team_id: [team_member])

    result = teams.get_team_members_list(
        SimpleNamespace(), SimpleNamespace(user_id=7), 3
    )

    assert len(result) == 1
    assert result[0].member_id == 11
    assert result[0].user_id == 7
    assert result[0].first_name == "Jane"
    assert result[0].last_name == "Doe"
    assert result[0].email == "jane@example.com"
    assert result[0].role == TeamMemberRole.ADMIN


def test_get_team_members_list_rejects_non_member(monkeypatch):
    monkeypatch.setattr(teams, "is_team_member", lambda db, team_id, user_id: False)

    with pytest.raises(TeamMembershipError):
        teams.get_team_members_list(
            SimpleNamespace(), SimpleNamespace(user_id=7), 3
        )
