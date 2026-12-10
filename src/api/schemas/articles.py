from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


ArticleStatus = Literal[
    "discovered",
    "downloaded",
    "processed",
    "indexed",
    "failed",
]


class ArticleResponse(BaseModel):
    """Public information about a registered article."""

    pmcid: str

    title: str | None = None

    doi: str | None = None

    url: str

    status: ArticleStatus

    chunk_count: int

    indexed_namespace: str | None = None

    pdf_available: bool = False

    created_at: datetime

    updated_at: datetime

    indexed_at: datetime | None = None


class ArticleListResponse(BaseModel):
    """Paginated article library response."""

    items: list[ArticleResponse] = Field(
        default_factory=list
    )

    total: int

    page: int

    page_size: int

    total_pages: int