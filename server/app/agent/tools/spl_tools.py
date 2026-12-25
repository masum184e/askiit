from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.agent.utils.truncation import format_tool_output
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logger import get_logger
from app.database import AsyncSessionLocal
from app.models.spl import SPLCategory
from app.services.spl_service import SPLService

logger = get_logger(__name__)


class SearchSPLInput(BaseModel):
    category: SPLCategory | None = Field(default=None, description="SPL-1, SPL-2, or SPL-3.")
    supervisor: str | None = Field(default=None, description="Supervisor name or partial match.")
    tech: str | None = Field(default=None, description="Technology used (e.g., 'Next.js', 'YOLO').")
    student_roll: str | None = Field(default=None, description="Filter projects by member roll.")
    keyword: str | None = Field(default=None, description="Keyword in project title or description.")
    limit: int = Field(default=10, ge=1, le=15, description="Max projects to return.")


class GetSPLDetailsInput(BaseModel):
    spl_id: int = Field(..., ge=1, description="Numeric ID of the SPL project.")


@tool(args_schema=SearchSPLInput)
async def search_spl_projects(
    category: SPLCategory | None = None,
    supervisor: str | None = None,
    tech: str | None = None,
    student_roll: str | None = None,
    keyword: str | None = None,
    limit: int = 10,
) -> str:
    """Search Software Project Lab (SPL-1, SPL-2, SPL-3) projects by supervisor, tech stack, student, or keyword."""
    try:
        async with AsyncSessionLocal() as session:
            service = SPLService(session)
            results = await service.search_spls(
                category=category,
                supervisor=supervisor,
                tech=tech,
                student_roll=student_roll,
                keyword=keyword,
                limit=min(limit, settings.TOOL_OUTPUT_MAX_ITEMS),
            )
        records = [p.model_dump(mode="json") for p in results]
        return format_tool_output(
            records,
            max_items=settings.TOOL_OUTPUT_MAX_ITEMS,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        logger.warning("search_spl_projects domain error: %s", exc.message)
        return f"SPL lookup error: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in search_spl_projects")
        return "Unable to search SPL projects right now."


@tool(args_schema=GetSPLDetailsInput)
async def get_spl_details(spl_id: int) -> str:
    """Fetch full details for a specific SPL project by its numeric ID."""
    try:
        async with AsyncSessionLocal() as session:
            service = SPLService(session)
            spl = await service.get_spl(spl_id)
        return format_tool_output(
            [spl.model_dump(mode="json")],
            max_items=1,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        return f"SPL lookup failed: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in get_spl_details for id=%s", spl_id)
        return "Unable to retrieve SPL details right now."