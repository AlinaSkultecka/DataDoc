from functools import lru_cache

from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

from backend.settings import (
    get_required_env,
    OPENAI_EMBEDDING_MODEL,
    OPENAI_EMBEDDING_DIMENSIONS,
)


@lru_cache(maxsize=1)
def get_embedding_model() -> OpenAIEmbeddings:
    """Return a configured and cached embedding client."""

    return OpenAIEmbeddings(
        api_key=get_required_env("OPENAI_API_KEY"),
        model=OPENAI_EMBEDDING_MODEL,
        dimensions=OPENAI_EMBEDDING_DIMENSIONS,
    )


def embed_query(text: str) -> list[float]:
    """Convert a search query into an embedding vector."""

    if not text.strip():
        raise ValueError("Query cannot be empty")

    return get_embedding_model().embed_query(text)


def embed_documents(
    documents: list[Document],
    batch_size: int = 100,
) -> list[list[float]]:
    """Convert document chunks into embedding vectors."""

    if batch_size <= 0:
        raise ValueError("Batch size must be positive")

    if not documents:
        return []

    texts = [
        document.page_content
        for document in documents
    ]

    if any(not text.strip() for text in texts):
        raise ValueError("Documents cannot contain empty text")

    vectors = get_embedding_model().embed_documents(
        texts,
        chunk_size=batch_size,
    )

    if len(vectors) != len(documents):
        raise RuntimeError("Embedding count mismatch")

    if any(
        len(vector) != OPENAI_EMBEDDING_DIMENSIONS
        for vector in vectors
    ):
        raise RuntimeError("Embedding dimension mismatch")

    return vectors