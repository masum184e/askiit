from app.core.logger import get_logger, thread_id_ctx

logger = get_logger(__name__)


async def run_with_thread_context(thread_id: str, coro):
    """Bind thread_id to contextvars so all nested tool and RAG logs include it."""
    token = thread_id_ctx.set(thread_id)
    try:
        logger.info("Starting agent execution")
        return await coro
    finally:
        thread_id_ctx.reset(token)