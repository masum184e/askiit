import re
from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field, HttpUrl, field_validator


class DomainBaseModel(BaseModel):
    """Shared Pydantic v2 configuration for all askiit domain schemas."""

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        str_strip_whitespace=True,
    )


class StudentBase(DomainBaseModel):
    roll: str = Field(..., min_length=4, max_length=20, examples=["BSSE-1401"])
    name: str = Field(..., min_length=2, max_length=120)
    email: EmailStr
    batch: int = Field(..., ge=1, le=50, description="IIT batch number (e.g., 14)")
    session: str = Field(..., max_length=20, examples=["2021-22"])
    bio: str | None = Field(default=None, max_length=1000)
    github_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    codeforces_handle: str | None = Field(default=None, max_length=60)
    skills: list[str] = Field(default_factory=list)

    @field_validator("roll", mode="before")
    @classmethod
    def normalize_roll(cls, value: str) -> str:
        match = re.match(r"^([a-zA-Z]+)[-\s]?(\d+)$", value.strip())
        if not match:
            return value.strip().upper()
        dept, number = match.groups()
        return f"{dept.upper()}-{number}"


class StudentCreate(StudentBase):
    model_config = ConfigDict(extra="forbid")
    password: str = Field(..., min_length=8, max_length=128)


class StudentUpdate(DomainBaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = Field(default=None, min_length=2, max_length=120)
    bio: str | None = Field(default=None, max_length=1000)
    github_url: HttpUrl | None = None
    linkedin_url: HttpUrl | None = None
    codeforces_handle: str | None = Field(default=None, max_length=60)
    skills: list[str] | None = None


class StudentResponse(StudentBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None