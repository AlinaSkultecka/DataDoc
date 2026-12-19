import math
import re

from datetime import timezone

from sqlalchemy import select, func, or_

from backend.core.database import SessionLocal
from backend.core.models import Article

from backend.api.schemas.articles import (
    ArticleStatus,
    ArticleResponse,
    ArticleListResponse,
)


def _normalize_pmcid(pmcid: str) -> str:
    """Normalize and validate a PMC identifier."""

    pmcid = pmcid.strip().upper()

    if not re.fullmatch(r"PMC[0-9]+", pmcid):
        raise ValueError("Invalid PMCID")

    return pmcid


def _as_utc(value):
    """Convert database timestamps into UTC timestamps."""

    if value is None:
        return None

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def _to_response(article: Article) -> ArticleResponse:
    """Convert a database article into a public API model."""

    return ArticleResponse(
        pmcid=article.pmcid,
        title=article.title,
        doi=article.doi,
        url=(
            "https://pmc.ncbi.nlm.nih.gov/"
            f"articles/{article.pmcid}/"
        ),
        status=article.status,
        chunk_count=article.chunk_count,
        indexed_namespace=article.indexed_namespace,
        pdf_available=bool(article.pdf_path),
        created_at=_as_utc(article.created_at),
        updated_at=_as_utc(article.updated_at),
        indexed_at=_as_utc(article.indexed_at),
    )


def list_articles(
    page: int = 1,
    page_size: int = 20,
    status: ArticleStatus | None = None,
    search: str | None = None,
    namespace: str | None = None,
) -> ArticleListResponse:
    """Retrieve a filtered and paginated article list."""

    if page < 1:
        raise ValueError("Page must be positive")

    if not 1 <= page_size <= 100:
        raise ValueError(
            "Page size must be between 1 and 100"
        )

    filters = []

    # Filter by processing status.
    if status is not None:
        filters.append(
            Article.status == status
        )

    # Filter by Pinecone namespace.
    if namespace is not None:

        namespace = namespace.strip()

        if not namespace:
            raise ValueError("Namespace cannot be empty")

        filters.append(
            Article.indexed_namespace == namespace
        )

    # Search by PMCID or article title.
    if search is not None:

        search = search.strip()

        if search:
            filters.append(
                or_(
                    Article.pmcid.contains(
                        search.upper(),
                        autoescape=True,
                    ),
                    Article.title.contains(
                        search,
                        autoescape=True,
                    ),
                )
            )

    offset = (page - 1) * page_size

    with SessionLocal() as session:

        # Count all articles matching the filters.
        count_statement = (
            select(func.count())
            .select_from(Article)
            .where(*filters)
        )

        total = session.scalar(count_statement) or 0

        # Retrieve only the requested page.
        statement = (
            select(Article)
            .where(*filters)
            .order_by(
                Article.created_at.desc(),
                Article.pmcid.asc(),
            )
            .offset(offset)
            .limit(page_size)
        )

        articles = session.scalars(statement).all()

        items = [
            _to_response(article)
            for article in articles
        ]

    return ArticleListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size),
    )


def get_article_details(
    pmcid: str,
) -> ArticleResponse | None:
    """Retrieve an individual registered publication."""

    pmcid = _normalize_pmcid(pmcid)

    with SessionLocal() as session:

        article = session.get(Article, pmcid)

        if article is None:
            return None

        return _to_response(article)