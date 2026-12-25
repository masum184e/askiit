from langchain_core.tools import tool
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.repositories.student import StudentRepository
from app.services.student import StudentService


def student_service(db: AsyncSession) -> StudentService:
    repository = StudentRepository(db)
    return StudentService(repository)


@tool
async def get_student_profile(student_id: str) -> dict:
    """
    Get a student profile using the unique student ID.

    Args:
        student_id: Unique student identifier.
    """

    async with AsyncSessionLocal() as db:

        service = student_service(db)

        result = await service.get_student(student_id)

        if result is None:
            return {
                "success": False,
                "message": f"Student {student_id} not found."
            }

        return {
            "success": True,
            "data": result.model_dump()
        }


@tool()
async def search_students(
    search: str | None = None,
    session: str | None = None,
    page: int = 1,
    size: int = 10,
) -> dict:
    """
    Search students by name, email, mobile number,
    or academic session.

    Supports pagination.

    Args:
        search: Search by student name, email, or mobile.
        session: Filter by academic session.
        page: Page number.
        size: Number of students per page.
    """

    async with AsyncSessionLocal() as db:

        service = student_service(db)

        result = await service.get_students(
            search=search,
            session=session,
            page=page,
            size=size,
        )

        return {
            "success": True,
            "data": result.model_dump()
        }