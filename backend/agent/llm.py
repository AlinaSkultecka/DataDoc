from functools import lru_cache

from langchain_openai import ChatOpenAI

from backend.settings import get_required_env


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    """Return a configured language model for the research agent."""

    return ChatOpenAI(
        model=get_required_env("OPENAI_CHAT_MODEL"),
        api_key=get_required_env("OPENAI_API_KEY"),
        timeout=60,
        max_retries=2,
    )