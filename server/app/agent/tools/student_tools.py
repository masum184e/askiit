from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.agent.utils.truncation import format_tool_output
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logger import get_logger
from app.database import AsyncSessionLocal
from app.services.student_service import StudentService

logger = get_logger(__name__)


class SearchStudentsInput(BaseModel):
    query: str | None = Field(default=None, description="Keyword matching name, roll, or bio.")
    limit: int = Field(default=10, ge=1, le=15, description="Max students to return (capped at 15).")


class GetStudentProfileInput(BaseModel):
    roll: str = Field(..., description="Student roll number (e.g., 'BSSE-1401').")


@tool(args_schema=SearchStudentsInput)
async def search_students(
    query: str | None = None,
    limit: int = 10,
) -> str:
    """Search IIT students by name, roll, bio keyword number"""
    try:
        async with AsyncSessionLocal() as session:
            service = StudentService(session)
            results = await service.search_students(
                search_term=query,
                limit=min(limit, settings.TOOL_OUTPUT_MAX_ITEMS),
            )
        records = [s.model_dump(mode="json") for s in results]
        return format_tool_output(
            records,
            max_items=settings.TOOL_OUTPUT_MAX_ITEMS,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        logger.warning("search_students domain error: %s", exc.message)
        return f"Lookup error: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in search_students")
        return "Unable to search students right now due to a database error."


@tool(args_schema=GetStudentProfileInput)
async def get_student_profile(roll: str) -> str:
    """Fetch a single student's full profile using their roll number (e.g., 'BSSE-1401')."""
    try:
        async with AsyncSessionLocal() as session:
            service = StudentService(session)
            student = await service.get_student(roll)
        return format_tool_output(
            [student.model_dump(mode="json")],
            max_items=1,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        return f"Student lookup failed: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in get_student_profile for roll=%s", roll)
        return "Unable to retrieve student profile due to an internal error."