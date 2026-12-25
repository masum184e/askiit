
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.repositories.student import StudentRepository
from app.services.student import (
    StudentService,
    StudentNotFoundError,
    StudentAlreadyExistsError,
)
from app.schemas.student import (
    StudentCreate,
    StudentUpdate,
    StudentResponse,
    StudentListResponse,
)


router = APIRouter(
    prefix="/students",
    tags=["Students"],
)


# Dependency
def get_student_service(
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

    if isinstance(error, StudentAlreadyExistsError):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(error),
        )

    raise error


# Create student
@router.post(
    "/",
    response_model=StudentResponse,
    status_code=status.HTTP_201_CREATED,
)
async def create_student(
    data: StudentCreate,
    service: StudentService = Depends(get_student_service),
):
    try:
        return await service.create_student(data)
    except (StudentNotFoundError, StudentAlreadyExistsError) as error:
        handle_service_error(error)


# Get all students
# Get all students
@router.get(
    "/",
    response_model=StudentListResponse,
)
async def get_students(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    search: str | None = None,
    session: str | None = None,
    service: StudentService = Depends(get_student_service),
) -> StudentListResponse:

    return await service.get_students(
        skip=skip,
        limit=limit,
        search=search,
        session=session,
    )


# Get student by ID
@router.get(
    "/{student_id}",
    response_model=StudentResponse,
)
async def get_student(
    student_id: str,
    service: StudentService = Depends(get_student_service),
):
    try:
        return await service.get_student(student_id)
    except StudentNotFoundError as error:
        handle_service_error(error)


# Update student
@router.patch(
    "/{student_id}",
    response_model=StudentResponse,
)
async def update_student(
    student_id: str,
    data: StudentUpdate,
    service: StudentService = Depends(get_student_service),
):
    try:
        return await service.update_student(student_id, data)
    except (StudentNotFoundError, StudentAlreadyExistsError) as error:
        handle_service_error(error)


# Soft delete student
@router.delete("/{student_id}")
async def delete_student(
    student_id: str,
    service: StudentService = Depends(get_student_service),
):
    try:
        return await service.delete_student(student_id)
    except StudentNotFoundError as error:
        handle_service_error(error)


# Restore student
@router.post(
    "/{student_id}/restore",
    response_model=StudentResponse,
)
async def restore_student(
    student_id: str,
    service: StudentService = Depends(get_student_service),
):
    try:
        return await service.restore_student(student_id)
    except StudentNotFoundError as error:
        handle_service_error(error)
