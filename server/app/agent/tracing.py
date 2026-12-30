import os

from langsmith import Client

from app.core.config import settings

def setup_tracing(project: str | None = None) -> bool:
    """
    python-decouple reads .env but does NOT put values into os.environ,
    while LangSmith only reads os.environ. So copy them across here.

    Safe to call from multiple entry points (ingestion, generation);
    only the first call does the work.
    """

    # Explicitly expose Pydantic settings to the SDK
    os.environ["LANGSMITH_TRACING"] = settings.LANGSMITH_TRACING
    os.environ["LANGSMITH_API_KEY"] = settings.LANGSMITH_API_KEY.get_secret_value()
    os.environ["LANGSMITH_ENDPOINT"] = settings.LANGSMITH_ENDPOINT
    os.environ["LANGSMITH_PROJECT"] = settings.LANGSMITH_PROJECT