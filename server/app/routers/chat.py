from uuid import uuid4

from fastapi import APIRouter, HTTPException
from groq import APIStatusError
from pydantic import BaseModel, Field

from app.agent.react_agent import ReactAgent
from app.core.logging import get_logger


log = get_logger(__name__)

router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

# Initialize agent once
agent = ReactAgent()


class ChatRequest(BaseModel):
    input: str = Field(..., min_length=1, max_length=2000)
    thread_id: str | None = Field(default=None, max_length=64)


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@router.post("/", response_model=ChatResponse)
async def ask(payload: ChatRequest):

    user_query = payload.input.strip()

    if not user_query:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    thread_id = payload.thread_id or str(uuid4())

    try:
        response = await agent.chat(
            user_input=user_query,
            thread_id=thread_id,
        )

    except APIStatusError as e:
        log.exception("Groq error | thread_id=%s", thread_id)

        if e.status_code in (413, 429):
            raise HTTPException(
                status_code=429,
                detail="The AI service limit was reached. Wait a minute or start a new chat.",
            ) from e

        raise HTTPException(status_code=500, detail="Agent execution failed.") from e

    except Exception as e:
        log.exception("Agent failed | thread_id=%s", thread_id)
        raise HTTPException(status_code=500, detail="Agent execution failed.") from e

    return ChatResponse(response=response, thread_id=thread_id)