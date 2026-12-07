from src.database import SessionLocal
from src.models import Article
from sqlalchemy import select, func
from datetime import datetime, timedelta, timezone

def _normalize_pmcid(pmcid: str) -> str:
    """Normalize and validate a PMC article identifier."""

    pmcid = pmcid.strip().upper()

    if not pmcid.startswith("PMC") or not pmcid[3:].isdigit():
        raise ValueError("Invalid PMCID")

    return pmcid


def get_article(pmcid: str) -> Article | None:
    """Retrieve an article by its PMCID."""

    pmcid = _normalize_pmcid(pmcid)

    with SessionLocal() as session:
        return session.get(Article, pmcid)


def register_article(
    pmcid: str,
    title: str | None = None,
    doi: str | None = None,
) -> Article:
    """Register an article if it does not already exist."""

    pmcid = _normalize_pmcid(pmcid)

    with SessionLocal.begin() as session:

        # Check whether the article already exists
        existing_article = session.get(Article, pmcid)

        if existing_article is not None:
            return existing_article

        # Create a new article
        article = Article(
            pmcid=pmcid,
            title=title,
            doi=doi,
            status="discovered",
            chunk_count=0,
        )

        session.add(article)
        session.flush()

        return article


VALID_STATUSES = {
    "discovered",
    "downloaded",
    "processed",
    "indexed",
    "failed",
}


def update_article_status(
    pmcid: str,
    status: str,
    pdf_path: str | None = None,
    chunk_count: int | None = None,
    error_message: str | None = None,
) -> Article:
    """Update an article's processing status."""

    pmcid = _normalize_pmcid(pmcid)
    status = status.strip().lower()

    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid article status: {status}")

    if chunk_count is not None and chunk_count < 0:
        raise ValueError("Chunk count cannot be negative")

    with SessionLocal.begin() as session:

        article = session.get(Article, pmcid)

        if article is None:
            raise ValueError(f"Article not found: {pmcid}")

        article.status = status

        if pdf_path is not None:
            article.pdf_path = pdf_path

        if chunk_count is not None:
            article.chunk_count = chunk_count

        article.error_message = error_message
        article.updated_at = func.sysutcdatetime()

        if status == "indexed":
            article.indexed_at = func.sysutcdatetime()
        else:
            article.indexed_at = None

        session.flush()
        session.refresh(article)

        return article


def is_article_indexed(pmcid: str) -> bool:
    """Check whether an article is already indexed."""

    article = get_article(pmcid)

    return article is not None and article.status == "indexed"


def get_articles_by_status(status: str) -> list[Article]:
    """Retrieve all articles with a particular status."""

    status = status.strip().lower()

    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid article status: {status}")

    with SessionLocal() as session:

        statement = (
            select(Article)
            .where(Article.status == status)
            .order_by(Article.pmcid)
        )

        return list(session.scalars(statement).all())


def get_expired_pdfs(
    retention_days: int = 30,
) -> list[Article]:
    """Retrieve indexed articles with expired local PDFs."""

    if retention_days < 1:
        raise ValueError("Retention days must be positive")

    cutoff_date = (
        datetime.now(timezone.utc)
        - timedelta(days=retention_days)
    ).replace(tzinfo=None)

    with SessionLocal() as session:

        statement = (
            select(Article)
            .where(
                Article.status == "indexed",
                Article.pdf_path.is_not(None),
                Article.indexed_at.is_not(None),
                Article.indexed_at <= cutoff_date,
            )
            .order_by(Article.indexed_at)
        )

        return list(session.scalars(statement).all())

def clear_pdf_path(pmcid: str) -> None:
    """Remove the local PDF reference from an indexed article."""

    pmcid = _normalize_pmcid(pmcid)

    with SessionLocal.begin() as session:

        article = session.get(Article, pmcid)

        if article is None:
            raise ValueError(f"Article not found: {pmcid}")

        if article.status != "indexed":
            raise ValueError("Article has not been indexed")

        article.pdf_path = None
        article.updated_at = func.sysutcdatetime()