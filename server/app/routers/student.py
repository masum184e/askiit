
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.student import StudentRepository
from app.services.student import (
    StudentService,
    StudentNotFoundError,
)
from app.schemas.student import (
    StudentResponse,
    StudentListResponse,
)

router = APIRouter(
    prefix="/students",
    tags=["Students"],
)

# Dependency
def student_service(
    db: AsyncSession = Depends(get_db),
) -> StudentService:
    repository = StudentRepository(db)
    return StudentService(repository)

# Exception handler
def handle_service_error(error: Exception):
    if isinstance(error, StudentNotFoundError):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(error),
        )

    raise error

# Get all students
@router.get("/", response_model=StudentListResponse)
async def get_students(
    search: str | None = Query(
        None, max_length=100, description="Search by Student name or email or mobile"
    ),
    session: str | None = Query(None, max_length=50),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
    service: StudentService = Depends(student_service),
) -> StudentListResponse:

    return await service.get_students(
        search=search,
        session=session,
        page=page,
        size=size
    )


# Get student by ID
@router.get("/{student_id}", response_model=StudentResponse)
async def get_student(
    student_id: str,
    service: StudentService = Depends(student_service),
):
    try:
        return await service.get_student(student_id)
    except StudentNotFoundError as error:
        handle_service_error(error)