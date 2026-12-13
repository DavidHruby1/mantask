from datetime import datetime

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from backend.app.models.task import Task
from backend.app.models.enums import TaskStatus
from backend.app.schemas.task import TaskFilters, TaskCreate


# Advisory lock key: (this constant + column number, team id).
TASK_POSITIONS_LOCK_NAMESPACE = 1_298_695_507


def find_tasks(db: Session, filters: TaskFilters) -> list[Task]:
    stmt = select(Task).where(Task.team_id == filters.team_id)

    if filters.statuses:
        stmt = stmt.where(Task.status.in_(filters.statuses))
    if filters.assignee_member_id is not None:
        stmt = stmt.where(Task.assignee_member_id == filters.assignee_member_id)

    stmt = stmt.order_by(Task.status, Task.position, Task.id)
    return list(db.scalars(stmt).all())


def get_task_by_id(db: Session, task_id: int) -> Task | None:
    return db.get(Task, task_id)


def lock_task_column(db: Session, team_id: int, status: TaskStatus) -> None:
    """Lock one column of one team until the transaction commits or rolls back."""
    column_number = list(TaskStatus).index(status)

    db.execute(
        text(
            "SELECT pg_advisory_xact_lock("
            "CAST(:column_key AS INTEGER), CAST(:team_id AS INTEGER))"
        ),
        {
            "column_key": TASK_POSITIONS_LOCK_NAMESPACE + column_number,
            "team_id": team_id,
        },
    )


def get_destination_neighbors(
    db: Session,
    team_id: int,
    target_status: TaskStatus,
    anchor_task_id: int | None,
    moved_task_id: int,
) -> tuple[Task | None, Task | None]:
    """Return (anchor, next task). The moved task goes right after the anchor; no anchor = first.

    With an anchor given, (None, None) means the anchor is not in the destination column.
    """
    scope = (
        Task.team_id == team_id,
        Task.status == target_status,
        Task.id != moved_task_id,
    )
    if anchor_task_id is None:
        first = db.scalar(select(Task).where(*scope).order_by(Task.position, Task.id).limit(1))
        return None, first

    anchor = db.scalar(
        select(Task).where(*scope, Task.id == anchor_task_id).limit(1)
    )
    if anchor is None:
        return None, None

    successor = db.scalar(
        select(Task)
        .where(
            *scope,
            (Task.position > anchor.position)
            | ((Task.position == anchor.position) & (Task.id > anchor.id)),
        )
        .order_by(Task.position, Task.id)
        .limit(1)
    )
    return anchor, successor


def rebalance_task_column(
    db: Session,
    team_id: int,
    status: TaskStatus,
    moved_task_id: int,
    position_gap: int,
) -> list[Task]:
    """Respace the column (without the moved task) and return its tasks in order."""
    # Deferred because renumbering can briefly reuse a position another row still holds.
    db.execute(text("SET CONSTRAINTS uq_task_team_status_position DEFERRED"))
    tasks = list(
        db.scalars(
            select(Task)
            .where(
                Task.team_id == team_id,
                Task.status == status,
                Task.id != moved_task_id,
            )
            .order_by(Task.position, Task.id)
            .with_for_update()
        ).all()
    )
    for index, task in enumerate(tasks, start=1):
        task.position = index * position_gap
    return tasks


def get_last_task_position(db: Session, filters: TaskFilters) -> int | None:
    statuses = filters.statuses if filters.statuses is not None else [TaskStatus.BACKLOG]
    stmt = (
        select(Task)
        .where(Task.team_id == filters.team_id)
        .where(Task.status.in_(statuses))
        .order_by(Task.position.desc())
        .limit(1)
    )
    task = db.scalar(stmt)
    return task.position if task is not None else None


def insert_task(
    db: Session,
    team_id: int,
    creator_member_id: int,
    payload: TaskCreate,
    position: int,
    started_working_at: datetime | None
) -> Task:
    task = Task(
        **payload.model_dump(exclude={"team_id"}),
        team_id=team_id,
        creator_member_id=creator_member_id,
        position=position,
        started_working_at=started_working_at
    )
    
    db.add(task)
    return task


def update_task(task: Task, updates: dict[str, object]) -> Task:
    for field, value in updates.items():
        setattr(task, field, value)

    return task
