from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.student import StudentRepository
from app.services.student import StudentService
from app.schemas.student import StudentSearchInput


def student_service(db: AsyncSession) -> StudentService:
    repository = StudentRepository(db)
    return StudentService(repository)


@tool()
async def get_student(student_id: str) -> dict:
    """
    Get a student by their unique student ID.

    Args:
        student_id: Unique student identifier.
    """

    async with AsyncSessionLocal() as db:
        service = student_service(db)

        result = await service.get_student(student_id)

        return result.model_dump()


@tool(args_schema=StudentSearchInput)
async def get_students(
    search: str | None = None,
    session: str | None = None,
    page: int = 1,
    size: int = 10,
) -> dict:
    """
    Get all students with optional search and session filtering.

    Search by student name, email, or mobile number.
    Supports pagination.

    Args:
        search: Search by student name, email, or mobile.
        session: Filter by academic session.
        page: Page number (default: 1).
        size: Number of students per page (default: 10, maximum: 50).
    """

    async with AsyncSessionLocal() as db:
        service = student_service(db)

        result = await service.get_students(
            search=search,
            session=session,
            page=page,
            size=size,
        )

        return result.model_dump()