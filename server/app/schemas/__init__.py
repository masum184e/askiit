from app.schemas.student import (
    StudentBase,
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    StudentListResponse,
)

from app.schemas.spl import (
    SPLBase,
    SPLCreate,
    SPLUpdate,
    SPLResponse,
    SPLListResponse,
    SPLDetailResponse,
    StudentBriefResponse,
)

from app.schemas.achievement import (
    AchievementBase,
    AchievementCreate,
    AchievementUpdate,
    AchievementResponse,
    AchievementStudentResponse,
    AchievementDetailResponse,
    AchievementListResponse,
)


__all__ = [
    # Student
    "StudentBase",
    "StudentCreate",
    "StudentUpdate",
    "StudentResponse",
    "StudentListResponse",

    # SPL
    "SPLBase",
    "SPLCreate",
    "SPLUpdate",
    "SPLResponse",
    "SPLListResponse",
    "SPLDetailResponse",
    "StudentBriefResponse",

    # Achievement
    "AchievementBase",
    "AchievementCreate",
    "AchievementUpdate",
    "AchievementResponse",
    "AchievementStudentResponse",
    "AchievementDetailResponse",
    "AchievementListResponse",
]