import os
from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


def get_required_env(name: str) -> str:
    """Return an environment variable or raise an error."""

    value = os.getenv(name)

    if not value:
        raise ValueError(f"Missing environment variable: {name}")

    return value


# API credentials
OPENAI_API_KEY = get_required_env("OPENAI_API_KEY")
PINECONE_API_KEY = get_required_env("PINECONE_API_KEY")
SERPAPI_KEY = get_required_env("SERPAPI_KEY")


# SQL Server settings
SQL_SERVER = get_required_env("SQL_SERVER")
SQL_DATABASE = get_required_env("SQL_DATABASE")
SQL_DRIVER = get_required_env("SQL_DRIVER")


# PDF storage settings
PDF_RETENTION_DAYS = int(
    os.getenv("PDF_RETENTION_DAYS", "30")
)

if PDF_RETENTION_DAYS < 1:
    raise ValueError("PDF retention days must be positive")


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


# OpenAI language model settings
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL")

# Pinecone vector database settings
PINECONE_INDEX_NAME = get_required_env(
    "PINECONE_INDEX_NAME"
)

PINECONE_NAMESPACE = get_required_env(
    "PINECONE_NAMESPACE"
)