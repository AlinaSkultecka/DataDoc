import os

from dotenv import load_dotenv
from backend.paths import BASE_DIR


# Load environment variables from the project root.
load_dotenv(BASE_DIR / ".env")


def get_required_env(name: str) -> str:
    """Return a required environment variable."""

    value = os.getenv(name)

    if not value or not value.strip():
        raise ValueError(
            f"Missing environment variable: {name}"
        )

    return value

# OpenAI embedding settings
OPENAI_EMBEDDING_MODEL = os.getenv(
    "OPENAI_EMBEDDING_MODEL",
    "text-embedding-3-small",
)

OPENAI_EMBEDDING_DIMENSIONS = int(
    os.getenv("OPENAI_EMBEDDING_DIMENSIONS", "1536")
)

if OPENAI_EMBEDDING_DIMENSIONS < 1:
    raise ValueError("Embedding dimensions must be positive")

def get_pinecone_index_name() -> str:
    """Return the configured Pinecone index name."""

    return get_required_env("PINECONE_INDEX_NAME")


def get_pinecone_namespace() -> str:
    """Return the configured Pinecone namespace."""

    return get_required_env("PINECONE_NAMESPACE")

def get_pdf_retention_days() -> int:
    """Return the configured PDF retention period."""

    retention_days = int(
        os.getenv("PDF_RETENTION_DAYS", "30")
    )

    if retention_days < 1:
        raise ValueError(
            "PDF retention days must be positive"
        )

    return retention_days