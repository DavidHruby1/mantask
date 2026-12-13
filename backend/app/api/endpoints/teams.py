from fastapi import APIRouter

from backend.app.api.dependencies import CurrentSessionDep, DbSessionDep
from backend.app.error import TeamMembershipError
from backend.app.repositories.teams import (
    get_team_members,
    get_teams_by_user_id,
    is_team_member,
)
from backend.app.schemas.team import TeamMemberRead, TeamRead


router = APIRouter(prefix="/teams", tags=["teams"])


@router.get("", response_model=list[TeamRead])
def get_current_user_teams(
    db: DbSessionDep, session: CurrentSessionDep
) -> list[TeamRead]:
    teams = get_teams_by_user_id(db, session.user_id)
    return [TeamRead.model_validate(team) for team in teams]


@router.get("/{team_id}/members", response_model=list[TeamMemberRead])
def get_team_members_list(
    db: DbSessionDep, session: CurrentSessionDep, team_id: int
) -> list[TeamMemberRead]:
    if not is_team_member(db, team_id, session.user_id):
        raise TeamMembershipError()

    team_members = get_team_members(db, team_id)
    return [
        TeamMemberRead(
            member_id=team_member.id,
            user_id=team_member.user_id,
            first_name=team_member.user.first_name,
            last_name=team_member.user.last_name,
            email=team_member.user.email,
            role=team_member.role,
        )
        for team_member in team_members
    ]
