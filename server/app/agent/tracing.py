import logging
import os
from functools import lru_cache

from app.core.config import settings

logger = logging.getLogger(__name__)


@lru_cache
def setup_tracing(project: str | None = None) -> bool:
    key = settings.LANGSMITH_API_KEY
    api_key = key.get_secret_value().strip() if key else ""
    enabled = settings.LANGSMITH_TRACING and bool(api_key)

    os.environ["LANGSMITH_TRACING"] = "true" if enabled else "false"
    if enabled:
        os.environ["LANGSMITH_API_KEY"] = api_key
        os.environ["LANGSMITH_ENDPOINT"] = settings.LANGSMITH_ENDPOINT
        os.environ["LANGSMITH_PROJECT"] = project or settings.LANGSMITH_PROJECT

    logger.warning(
        "LangSmith tracing=%s, key_present=%s, project=%s",
        enabled, bool(api_key), project or settings.LANGSMITH_PROJECT,
    )
    return enabled