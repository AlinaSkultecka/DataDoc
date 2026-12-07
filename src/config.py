import os
from pathlib import Path
from dotenv import load_dotenv


# Locate the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


def get_required_env(name: str) -> str:
    """Return an environment variable or raise an error if missing."""
    value = os.getenv(name)

    if not value:
        raise ValueError(f"Missing environment variable: {name}")

    return value


# API configuration
OPENAI_API_KEY = get_required_env("OPENAI_API_KEY")
PINECONE_API_KEY = get_required_env("PINECONE_API_KEY")
SERPAPI_KEY = get_required_env("SERPAPI_KEY")


# SQL Server configuration
SQL_SERVER = get_required_env("SQL_SERVER")
SQL_DATABASE = get_required_env("SQL_DATABASE")
SQL_DRIVER = get_required_env("SQL_DRIVER")

# PDF storage settings
PDF_RETENTION_DAYS = int(
    os.getenv("PDF_RETENTION_DAYS", "30")
)

if PDF_RETENTION_DAYS < 1:
    raise ValueError(
        "PDF retention days must be positive"
    )