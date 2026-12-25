from datetime import datetime
from enum import Enum
from pydantic import ConfigDict, Field, HttpUrl
from app.models.student import DomainBaseModel


class SPLCategory(str, Enum):
    SPL1 = "SPL-1"
    SPL2 = "SPL-2"
    SPL3 = "SPL-3"


class SPLBase(DomainBaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    category: SPLCategory = Field(..., description="SPL-1, SPL-2, or SPL-3")
    description: str = Field(..., min_length=10, max_length=4000)
    supervisor: str = Field(..., min_length=2, max_length=120)
    tech_stack: list[str] = Field(default_factory=list)
    repo_url: HttpUrl | None = None
    live_url: HttpUrl | None = None
    year: int = Field(..., ge=2008, le=2100)


class SPLCreate(SPLBase):
    model_config = ConfigDict(extra="forbid")
    student_rolls: list[str] = Field(
        ...,
        min_length=1,
        max_length=5,
        description="Team member roll numbers (e.g., ['BSSE-1401'])",
    )


class SPLUpdate(DomainBaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str | None = Field(default=None, min_length=3, max_length=200)
    category: SPLCategory | None = None
    description: str | None = Field(default=None, min_length=10, max_length=4000)
    supervisor: str | None = Field(default=None, min_length=2, max_length=120)
    tech_stack: list[str] | None = None
    repo_url: HttpUrl | None = None
    live_url: HttpUrl | None = None


class SPLResponse(SPLBase):
    id: int
    student_rolls: list[str] = Field(default_factory=list)
    created_at: datetime | None = None