import logging
import re

from sqlalchemy import select

from backend.agent.exceptions import ResearchProviderError
from backend.core.database import (
    SessionLocal,
    get_session_factory,
)
from backend.core.models import Article
from backend.research.research import pmc_esummary


logger = logging.getLogger(__name__)


def _normalize_pmcid(pmcid: str) -> str:
    """Normalize and validate a PMC identifier."""

    pmcid = pmcid.strip().upper()

    if not re.fullmatch(r"PMC[0-9]{1,27}", pmcid):
        raise ValueError("Invalid PMCID")

    return pmcid


def _optional_text(value) -> str | None:
    """Normalize optional bibliographic metadata."""

    if not isinstance(value, str):
        return None

    return value.strip() or None


def update_article_metadata(
    pmcid: str,
    title: str | None = None,
    doi: str | None = None,
) -> bool:
    """Fill missing article metadata without changing its status."""

    pmcid = _normalize_pmcid(pmcid)

    title = _optional_text(title)
    doi = _optional_text(doi)

    if doi is not None and len(doi) > 255:
        raise ValueError("DOI exceeds database field length")

    with get_session_factory().begin() as session:

        article = session.get(Article, pmcid)

        if article is None:
            raise ValueError(f"Article not found: {pmcid}")

        changed = False

        # Preserve existing bibliographic information.
        if title and not _optional_text(article.title):
            article.title = title
            changed = True

        if doi and not _optional_text(article.doi):
            article.doi = doi
            changed = True

        if changed:
            session.flush()

        return changed


def get_articles_missing_metadata() -> list[str]:
    """Find indexed articles with incomplete metadata."""

    with SessionLocal() as session:

        statement = (
            select(Article)
            .where(Article.status == "indexed")
            .order_by(Article.pmcid)
        )

        articles = session.scalars(statement).all()

        return [
            article.pmcid
            for article in articles
            if not _optional_text(article.title)
            or not _optional_text(article.doi)
        ]


def enrich_article_metadata(
    pmcids: list[str],
    dry_run: bool = True,
) -> dict:
    """Retrieve and optionally persist missing metadata."""

    pmcids = list(
        dict.fromkeys(
            _normalize_pmcid(pmcid)
            for pmcid in pmcids
        )
    )

    results = {
        "dry_run": dry_run,
        "total": len(pmcids),
        "updated": 0,
        "would_update": 0,
        "unchanged": 0,
        "unavailable": 0,
        "failed": 0,
        "articles": [],
    }

    if not pmcids:
        return results

    # Retrieve metadata before opening write transactions.
    try:
        metadata = pmc_esummary(
            [
                pmcid.removeprefix("PMC")
                for pmcid in pmcids
            ]
        )

    except ResearchProviderError as error:

        logger.warning(
            "Article metadata retrieval failed: %s",
            error,
        )

        results["failed"] = len(pmcids)

        results["articles"] = [
            {
                "pmcid": pmcid,
                "status": "failed",
                "reason": "Metadata provider unavailable",
            }
            for pmcid in pmcids
        ]

        return results

    # Match metadata using both the numeric ID and PMCID.
    metadata_by_pmcid = {}

    for row in metadata.to_dict(orient="records"):

        pmcid = _optional_text(row.get("pmcid"))
        numeric_id = _optional_text(row.get("pmc_id"))

        if (
            pmcid in pmcids
            and numeric_id == pmcid.removeprefix("PMC")
        ):
            metadata_by_pmcid[pmcid] = row

    for pmcid in pmcids:

        row = metadata_by_pmcid.get(pmcid)

        if row is None:

            results["unavailable"] += 1

            results["articles"].append({
                "pmcid": pmcid,
                "status": "unavailable",
            })

            continue

        title = _optional_text(row.get("title"))
        doi = _optional_text(row.get("doi"))

        if doi is not None and len(doi) > 255:
            doi = None

        if not title and not doi:

            results["unavailable"] += 1

            results["articles"].append({
                "pmcid": pmcid,
                "status": "unavailable",
            })

            continue

        try:
            if dry_run:

                with SessionLocal() as session:

                    article = session.get(Article, pmcid)

                    if article is None:
                        raise ValueError("Article not found")

                    changed = bool(
                        (
                            title
                            and not _optional_text(article.title)
                        )
                        or (
                            doi
                            and not _optional_text(article.doi)
                        )
                    )

                status = (
                    "would_update"
                    if changed
                    else "unchanged"
                )

            else:

                changed = update_article_metadata(
                    pmcid=pmcid,
                    title=title,
                    doi=doi,
                )

                status = (
                    "updated"
                    if changed
                    else "unchanged"
                )

            results[status] += 1

            results["articles"].append({
                "pmcid": pmcid,
                "status": status,
                "title": title,
                "doi": doi,
            })

        except Exception:

            logger.exception(
                "Metadata persistence failed for %s",
                pmcid,
            )

            results["failed"] += 1

            results["articles"].append({
                "pmcid": pmcid,
                "status": "failed",
                "reason": "Metadata persistence failed",
            })

    return results
    

def enrich_metadata_for_ingestion(
    pmcid: str,
) -> bool:
    """Enrich a registered article without blocking ingestion."""

    pmcid = _normalize_pmcid(pmcid)

    try:
        # Check whether metadata is already available.
        with SessionLocal() as session:

            article = session.get(Article, pmcid)

            if article is None:
                raise ValueError(
                    f"Article not found: {pmcid}"
                )

            if (
                _optional_text(article.title)
                and _optional_text(article.doi)
            ):
                return True

        # Retrieve and persist missing metadata.
        result = enrich_article_metadata(
            pmcids=[pmcid],
            dry_run=False,
        )

        if result["failed"] or result["unavailable"]:

            logger.warning(
                "Metadata unavailable for %s. "
                "Continuing article ingestion.",
                pmcid,
            )

            return False

        return True

    except Exception:

        logger.exception(
            "Metadata enrichment failed for %s. "
            "Continuing article ingestion.",
            pmcid,
        )

        return False