
from uuid import uuid4

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agent.react_agent import ReactAgent


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)

# Initialize agent once
agent = ReactAgent()


class ChatRequest(BaseModel):
    input: str = Field(..., min_length=1, max_length=2000)
    thread_id: str | None = Field(
        default=None,
        max_length=64,
    )


class ChatResponse(BaseModel):
    response: str
    thread_id: str


@router.post("/", response_model=ChatResponse)
async def ask(payload: ChatRequest):

    user_query = payload.input.strip()

    if not user_query:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    thread_id = payload.thread_id or str(uuid4())

    try:

        response = await agent.chat(
            user_input=user_query,
            thread_id=thread_id,
        )

        return ChatResponse(
            response=response,
            thread_id=thread_id,
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Agent execution failed.",
        )
