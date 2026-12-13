from enum import StrEnum, IntEnum


class TaskStatus(StrEnum):
    BACKLOG = "backlog"
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"


class TeamMemberRole(StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    MEMBER = "member"
    CONTRACTOR = "contractor"
    GUEST = "guest"


class TeamType(StrEnum):
    PRIVATE = "private"
    TEAM = "team"


class TaskPriority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4


class TaskEffort(IntEnum):
    XS = 1
    S = 2
    M = 3
    L = 5
    XL = 8
