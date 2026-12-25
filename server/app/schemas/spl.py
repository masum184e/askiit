
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


# Shared SPL fields
class SPLBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    github: str = Field(min_length=1, max_length=512)
    live: str | None = Field(default=None, max_length=512)
    mentor: str = Field(min_length=1, max_length=200)
    categories: str = Field(min_length=1, max_length=10)
    description: str
    banner: str | None = Field(default=None, max_length=512)


# Create SPL
class SPLCreate(SPLBase):
    pass


# Update SPL
class SPLUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    github: str | None = Field(default=None, min_length=1, max_length=512)
    live: str | None = Field(default=None, max_length=512)
    mentor: str | None = Field(default=None, min_length=1, max_length=200)
    categories: str | None = Field(default=None, min_length=1, max_length=10)
    description: str | None = None
    banner: str | None = Field(default=None, max_length=512)


# SPL response
class SPLResponse(SPLBase):
    spl_id: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# SPL list response
class SPLListResponse(BaseModel):
    total: int
    spls: list[SPLResponse]


# SPL with associated students
class SPLDetailResponse(SPLResponse):
    students: list["StudentBriefResponse"] = []


# Minimal student information for nested responses
class StudentBriefResponse(BaseModel):
    student_id: str
    name: str
    image: str | None = None

    model_config = ConfigDict(from_attributes=True)
