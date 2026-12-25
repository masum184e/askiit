from datetime import date, datetime
from pydantic import ConfigDict, Field, HttpUrl
from app.models.student import DomainBaseModel


class AchievementBase(DomainBaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    event_name: str = Field(..., min_length=2, max_length=200)
    position: str = Field(..., min_length=1, max_length=80, examples=["Champion", "1st Runner-Up"])
    category: str = Field(
        default="Hackathon",
        max_length=60,
        examples=["Hackathon", "Competitive Programming", "Research", "Datathon"],
    )
    description: str | None = Field(default=None, max_length=2000)
    achieved_date: date | None = None
    proof_url: HttpUrl | None = None


class AchievementCreate(AchievementBase):
    model_config = ConfigDict(extra="forbid")
    student_rolls: list[str] = Field(..., min_length=1, max_length=10)


class AchievementUpdate(DomainBaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=3, max_length=200)
    event_name: str | None = Field(default=None, min_length=2, max_length=200)
    position: str | None = Field(default=None, min_length=1, max_length=80)
    category: str | None = Field(default=None, max_length=60)
    description: str | None = Field(default=None, max_length=2000)
    achieved_date: date | None = None
    proof_url: HttpUrl | None = None


class AchievementResponse(AchievementBase):
    id: int
    student_rolls: list[str] = Field(default_factory=list)
    created_at: datetime | None = None