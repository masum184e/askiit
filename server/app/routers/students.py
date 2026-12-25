from fastapi import APIRouter, Query, status
from pydantic import BaseModel, EmailStr
from app.models.student import StudentCreate, StudentResponse, StudentUpdate
from app.routers.dependencies import StudentServiceDep

router = APIRouter()


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/signup", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
async def register_student(
    payload: StudentCreate,
    service: StudentServiceDep,
) -> StudentResponse:
    return await service.register_student(payload)


@router.post("/signin", response_model=StudentResponse)
async def signin_student(
    payload: LoginRequest,
    service: StudentServiceDep,
) -> StudentResponse:
    return await service.authenticate_student(payload.email, payload.password)


@router.get("/", response_model=list[StudentResponse])
async def list_students(
    service: StudentServiceDep,
    q: str | None = Query(default=None, description="Search by name, roll, or bio"),
    batch: int | None = Query(default=None, ge=1, le=50),
    skill: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[StudentResponse]:
    return await service.search_students(
        search_term=q,
        batch=batch,
        skill=skill,
        limit=limit,
        offset=offset,
    )


@router.get("/{roll}", response_model=StudentResponse)
async def get_student(
    roll: str,
    service: StudentServiceDep,
) -> StudentResponse:
    return await service.get_student(roll)


@router.patch("/{roll}", response_model=StudentResponse)
async def update_student(
    roll: str,
    payload: StudentUpdate,
    service: StudentServiceDep,
) -> StudentResponse:
    return await service.update_student(roll, payload)


@router.delete("/{roll}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_student(
    roll: str,
    service: StudentServiceDep,
) -> None:
    await service.delete_student(roll)