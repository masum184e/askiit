from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.agent.utils.truncation import format_tool_output
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logger import get_logger
from app.database import AsyncSessionLocal
from app.services.achievement_service import AchievementService

logger = get_logger(__name__)


class SearchAchievementsInput(BaseModel):
    student_roll: str | None = Field(default=None, description="Filter awards by student roll.")
    category: str | None = Field(
        default=None,
        description="Award category (e.g., 'Hackathon', 'Competitive Programming', 'Research').",
    )
    keyword: str | None = Field(default=None, description="Keyword in title, event, or position.")
    limit: int = Field(default=10, ge=1, le=15, description="Max achievements to return.")


class GetAchievementDetailsInput(BaseModel):
    achievement_id: int = Field(..., ge=1, description="Numeric ID of the achievement record.")


@tool(args_schema=SearchAchievementsInput)
async def search_achievements(
    student_roll: str | None = None,
    category: str | None = None,
    keyword: str | None = None,
    limit: int = 10,
) -> str:
    """Search student awards, hackathons, datathons, and competitive programming achievements."""
    try:
        async with AsyncSessionLocal() as session:
            service = AchievementService(session)
            results = await service.search_achievements(
                student_roll=student_roll,
                category=category,
                keyword=keyword,
                limit=min(limit, settings.TOOL_OUTPUT_MAX_ITEMS),
            )
        records = [a.model_dump(mode="json") for a in results]
        return format_tool_output(
            records,
            max_items=settings.TOOL_OUTPUT_MAX_ITEMS,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        logger.warning("search_achievements domain error: %s", exc.message)
        return f"Achievement lookup error: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in search_achievements")
        return "Unable to search achievements right now."


@tool(args_schema=GetAchievementDetailsInput)
async def get_achievement_details(achievement_id: int) -> str:
    """Fetch full details for a single achievement record by its numeric ID."""
    try:
        async with AsyncSessionLocal() as session:
            service = AchievementService(session)
            award = await service.get_achievement(achievement_id)
        return format_tool_output(
            [award.model_dump(mode="json")],
            max_items=1,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        return f"Achievement lookup failed: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in get_achievement_details for id=%s", achievement_id)
        return "Unable to retrieve achievement details right now."