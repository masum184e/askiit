from langchain_groq import ChatGroq

from app.core.config import settings


class LLM:

    def __init__(
        self,
        model_name: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ):

        self.model = ChatGroq(
            model=model_name or settings.GROQ_MODEL,
            api_key=settings.GROQ_API_KEY.get_secret_value(),

            temperature=(
                temperature
                if temperature is not None
                else settings.GROQ_TEMPERATURE
            ),

            max_tokens=(
                max_tokens
                if max_tokens is not None
                else settings.GROQ_MAX_TOKENS
            ),

            reasoning_format="parsed",
            timeout=settings.GROQ_TIMEOUT,
            max_retries=settings.GROQ_MAX_RETRIES,
        )

    def get_model(self) -> ChatGroq:
        return self.model