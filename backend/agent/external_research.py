import logging

from datetime import datetime, timezone

from backend.research.research import (
    pmc_esearch,
    pmc_esummary,
    fetch_pmc_abstract,
)

from backend.agent.web_research import discover_pmc_articles
from backend.agent.exceptions import ResearchProviderError


logger = logging.getLogger(__name__)


def retrieve_pmc_evidence(
    pmcids: list[str],
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
    discovery_method: str = "pmc_search",
    errors: list[str] | None = None,
) -> list[dict]:
    """Retrieve and normalize scientific abstracts."""

    if max_articles <= 0:
        raise ValueError("max_articles must be positive")

    excluded = {
        pmcid.strip().upper()
        for pmcid in (exclude_pmcids or set())
    }

    normalized_ids = []

    for pmcid in pmcids:

        pmcid = pmcid.strip().upper()

        if not pmcid.startswith("PMC"):
            continue

        if not pmcid[3:].isdigit():
            continue

        if pmcid in excluded:
            continue

        normalized_ids.append(pmcid)

        excluded.add(pmcid)

    if not normalized_ids:
        return []

    numeric_ids = [
        pmcid.removeprefix("PMC")
        for pmcid in normalized_ids
    ]

    articles = pmc_esummary(numeric_ids)

    if articles.empty:
        return []

    article_map = {
        str(article["pmcid"]).strip().upper(): article
        for _, article in articles.iterrows()
    }

    evidence = []
    failed_articles = []

    # Preserve the original search result order.
    for pmcid in normalized_ids:

        article = article_map.get(pmcid)

        if article is None:
            continue

        try:
            abstract = fetch_pmc_abstract(pmcid)

        except ResearchProviderError as error:

            failed_articles.append(pmcid)

            if errors is not None:
                errors.append(f"{pmcid}: {error}")

            logger.warning(
                "Abstract retrieval failed for %s: %s",
                pmcid,
                error,
            )

            # Continue retrieving other articles.
            continue

        if not abstract or not abstract.strip():
            continue

        # Preserve scientific evidence and bibliographic metadata.
        evidence.append({
            "id": f"{pmcid}_abstract",
            "pmcid": pmcid,
            "score": None,
            "text": abstract,
            "page": None,
            "source": (
                f"https://pmc.ncbi.nlm.nih.gov/"
                f"articles/{pmcid}/"
            ),
            "metadata": {
                "title": article.get("title"),
                "pubdate": article.get("pubdate"),
                "journal": article.get("journal"),
                "authors": article.get("authors"),
                "author_names": article.get(
                    "author_names", []
                ),
                "doi": article.get("doi"),
                "source_type": "pmc_abstract",
                "discovery_method": discovery_method,
                "page_label": None,
            },
        })

        if len(evidence) >= max_articles:
            break

    # Do not silently report provider failures as empty results.
    if not evidence and failed_articles:
        raise ResearchProviderError(
            provider="pmc",
            message=(
                "Abstract retrieval failed and "
                "no usable abstracts were collected"
            ),
        )

    return evidence


def search_external_articles(
    query: str,
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
    errors: list[str] | None = None,
) -> list[dict]:
    """Discover scientific evidence through PMC search."""

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if max_articles <= 0:
        raise ValueError("max_articles must be positive")

    current_year = str(
        datetime.now(timezone.utc).year
    )

    pmc_ids = pmc_esearch(
        query=query,
        retmax=max_articles * 3,
        mindate="2015",
        maxdate=current_year,
    )

    pmcids = [
        f"PMC{pmc_id}"
        for pmc_id in pmc_ids
    ]

    return retrieve_pmc_evidence(
        pmcids=pmcids,
        max_articles=max_articles,
        exclude_pmcids=exclude_pmcids,
        discovery_method="pmc_search",
        errors=errors,
    )


def search_web_articles(
    query: str,
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
    errors: list[str] | None = None,
) -> list[dict]:
    """Discover scientific evidence through SerpAPI."""

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if max_articles <= 0:
        raise ValueError("max_articles must be positive")

    discovered = discover_pmc_articles(
        query=query,
        max_results=max(10, max_articles * 3),
        exclude_pmcids=exclude_pmcids,
    )

    pmcids = [
        article["pmcid"]
        for article in discovered
    ]

    return retrieve_pmc_evidence(
        pmcids=pmcids,
        max_articles=max_articles,
        exclude_pmcids=exclude_pmcids,
        discovery_method="serpapi",
        errors=errors,
    )