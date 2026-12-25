from app.logger import get_logger, StepTimer
from app.services.chat.nodes.rag_service import rag_service
from app.services.chat.utils.query import content_to_text, extract_query
from app.services.chat.utils.types import GraphState

log = get_logger(__name__)

NODE_NAME = "rag"
EMPTY_MESSAGE = "I didn't catch that. What would you like to ask?"
FALLBACK_MESSAGE = "Sorry, I couldn't search the documents right now. Please try again."


async def rag_node(state: GraphState) -> GraphState:
    query = extract_query(state)
    failed = False
    sources: list[dict] = []

    if not query:
        log.warning("%s | empty query", NODE_NAME)
        answer = EMPTY_MESSAGE
    else:
        log.debug("%s | query=%r", NODE_NAME, query)
        try:
            with StepTimer(log, f"{NODE_NAME}.ask"):
                result = await rag_service.ask_question(query)
            answer = content_to_text(result["answer"]).strip() or FALLBACK_MESSAGE
            sources = result["sources"]
        except Exception:
            log.exception("%s | rag call failed", NODE_NAME)
            answer = FALLBACK_MESSAGE
            failed = True

    log.debug("%s | answer_len=%d sources=%d failed=%s", NODE_NAME, len(answer), len(sources), failed)

    trace = [
        *state.get("trace", []),
        {"step": NODE_NAME, "answer_len": len(answer), "sources": len(sources), "failed": failed},
    ]

    return {
        **state,
        "final_response": answer,
        "sources": sources,
        "trace": trace,
    }