from datetime import datetime, timezone

from src.research.research import (
    pmc_esearch,
    pmc_esummary,
    fetch_pmc_abstract,
)

from src.agent.web_research import discover_pmc_articles


def retrieve_pmc_evidence(
    pmcids: list[str],
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
    discovery_method: str = "pmc_search",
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

    # ESummary expects numeric PMC identifiers.
    numeric_ids = [
        pmcid.removeprefix("PMC")
        for pmcid in normalized_ids
    ]

    articles = pmc_esummary(numeric_ids)

    if articles.empty:
        return []

    # Map article identifiers to their metadata.
    article_map = {
        str(article["pmcid"]).strip().upper(): article
        for _, article in articles.iterrows()
    }

    evidence = []

    # Preserve the original search result order.
    for pmcid in normalized_ids:

        article = article_map.get(pmcid)

        if article is None:
            continue

        abstract = fetch_pmc_abstract(pmcid)

        if not abstract or not abstract.strip():
            continue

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
                "title": str(article["title"]),
                "pubdate": str(article["pubdate"]),
                "source_type": "pmc_abstract",
                "discovery_method": discovery_method,
                "page_label": None,
            },
        })

        if len(evidence) >= max_articles:
            break

    return evidence

def search_external_articles(
    query: str,
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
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
    )

def search_web_articles(
    query: str,
    max_articles: int = 3,
    exclude_pmcids: set[str] | None = None,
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
    )