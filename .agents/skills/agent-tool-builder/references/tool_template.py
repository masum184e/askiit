from langchain_core.tools import tool
from pydantic import BaseModel, Field
from app.agent.utils.truncation import format_tool_output
from app.core.config import settings
from app.core.exceptions import AppError
from app.core.logger import get_logger
from app.database import AsyncSessionLocal

logger = get_logger(__name__)


class ExampleToolInput(BaseModel):
    query: str = Field(..., min_length=1, max_length=200, description="Search keyword.")
    limit: int = Field(default=10, ge=1, le=15, description="Max items to return.")


@tool(args_schema=ExampleToolInput)
async def example_domain_tool(query: str, limit: int = 10) -> str:
    """Concise description of when the Supervisor should call this tool."""
    try:
        async with AsyncSessionLocal() as session:
            # service = DomainService(session)
            # results = await service.search(query=query, limit=limit)
            records: list[dict] = []
        return format_tool_output(
            records,
            max_items=settings.TOOL_OUTPUT_MAX_ITEMS,
            max_chars=settings.TOOL_OUTPUT_MAX_CHARS,
        )
    except AppError as exc:
        logger.warning("example_domain_tool domain error: %s", exc.message)
        return f"Lookup error: {exc.message}"
    except Exception:
        logger.exception("Unexpected error in example_domain_tool")
        return "Unable to complete this lookup right now."