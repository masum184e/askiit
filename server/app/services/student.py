from fastapi import Query

from app.repositories.student import StudentRepository
from app.schemas.student import (
    StudentResponse,
    StudentListResponse,
)

class StudentNotFoundError(Exception):
    pass

class StudentService:

    def __init__(self, repository: StudentRepository):
        self.repository = repository

    # Get student by ID
    def get_student(self, student_id: str) -> StudentResponse:

        student = self.repository.get_by_id(student_id)
        if not student:
            raise StudentNotFoundError("Student not found")

        return StudentResponse.model_validate(student)

    # Get all students
    async def get_students(
        self,
        search: str | None = Query(
            None, max_length=100, description="Search by Student name or email or mobile"
        ),
        session: str | None = Query(None, max_length=50),
        page: int = Query(1, ge=1),
        size: int = Query(10, ge=1, le=50),
    ) -> StudentListResponse:
    
        students, total = await self.repository.get_all(
            search=search,
            session=session,
            page=page,
            size=size,
        )
    
        return StudentListResponse(
            total=total,
            students=[
                StudentResponse.model_validate(student)
                for student in students
            ],
        )