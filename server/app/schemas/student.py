
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
)


# Base schema: Shared student fields
class StudentBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    email: EmailStr
    mobile: str | None = Field(default=None, max_length=32)
    session: str = Field(min_length=1, max_length=32)
    address: str
    internship_company: str | None = Field(default=None, max_length=200)
    internship_technology: str | None = Field(default=None, max_length=200)
    codeforces_handle: str | None = Field(default=None, max_length=100)
    leetcode_handle: str | None = Field(default=None, max_length=100)
    image: str | None = Field(default=None, max_length=512)


# Create student
class StudentCreate(StudentBase):
    student_id: str = Field(min_length=1, max_length=20)


# Update student
class StudentUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=200)
    email: EmailStr | None = None
    mobile: str | None = Field(default=None, max_length=32)
    session: str | None = Field(default=None, min_length=1, max_length=32)
    address: str | None = None
    internship_company: str | None = Field(default=None, max_length=200)
    internship_technology: str | None = Field(default=None, max_length=200)
    codeforces_handle: str | None = Field(default=None, max_length=100)
    leetcode_handle: str | None = Field(default=None, max_length=100)
    image: str | None = Field(default=None, max_length=512)


# Student response
class StudentResponse(StudentBase):
    student_id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


# Student list response
class StudentListResponse(BaseModel):
    total: int
    students: list[StudentResponse]
