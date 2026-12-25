
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Shared achievement fields
class AchievementBase(BaseModel):
    competition_name: str = Field(min_length=1, max_length=200)
    position: str | None = Field(default=None, max_length=50)
    description: str | None = None


# Create achievement
class AchievementCreate(AchievementBase):
    student_ids: list[str] = Field(default_factory=list)


# Update achievement
class AchievementUpdate(BaseModel):
    competition_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
    )
    position: str | None = Field(default=None, max_length=50)
    description: str | None = None
    student_ids: list[str] | None = None


# Achievement response
class AchievementResponse(AchievementBase):
    achievement_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Minimal student information
class AchievementStudentResponse(BaseModel):
    student_id: str
    name: str
    image: str | None = None

    model_config = ConfigDict(from_attributes=True)


# Achievement detail with associated students
class AchievementDetailResponse(AchievementResponse):
    students: list[AchievementStudentResponse] = Field(
        default_factory=list
    )


# Achievement list response
class AchievementListResponse(BaseModel):
    total: int
    achievements: list[AchievementResponse]
