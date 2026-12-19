import os
import secrets
from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_ingestion_key(key: str | None = Security(key_header)) -> None:
    expected = os.getenv("INGESTION_API_KEY", "")
    if len(expected) < 32:
        raise HTTPException(503, "Ingestion is disabled.")
    if not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid or missing API key.")
