from functools import lru_cache

from langchain_openai import ChatOpenAI

from src.config import (
    OPENAI_API_KEY,
    OPENAI_CHAT_MODEL,
)


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    """Return a configured language model for the research agent."""

    if not OPENAI_CHAT_MODEL:
        raise ValueError(
            "Missing environment variable: OPENAI_CHAT_MODEL"
        )

    return ChatOpenAI(
        model=OPENAI_CHAT_MODEL,
        api_key=OPENAI_API_KEY,
        timeout=60,
        max_retries=2,
    )