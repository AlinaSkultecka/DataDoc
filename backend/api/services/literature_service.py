import logging
import re

from backend.agent.exceptions import ResearchProviderError
from backend.api.schemas.literature import (
    LiteratureResult,
    LiteratureSource,
    SupportingPassage,
)
from backend.research.research import pmc_esummary


logger = logging.getLogger(__name__)


def _optional_text(value) -> str | None:
    """Return a non-empty metadata string or None."""

    if not isinstance(value, str):
        return None

    value = value.strip()

    if not value:
        return None

    return value


def _normalize_authors(value) -> list[str]:
    """Normalize an existing list of author names."""

    if not isinstance(value, list):
        return []

    return [
        author.strip()
        for author in value
        if isinstance(author, str)
        and author.strip()
    ]


def _extract_year(
    publication_date: str | None,
) -> int | None:
    """Extract a four-digit year from a publication date."""

    if not publication_date:
        return None

    match = re.search(
        r"\b(?:18|19|20)\d{2}\b",
        publication_date,
    )

    if match is None:
        return None

    return int(match.group())


def _normalize_pmcid(pmcid: str) -> str:
    """Validate and normalize a PMC identifier."""

    pmcid = pmcid.strip().upper()

    if not re.fullmatch(r"PMC[0-9]+", pmcid):
        raise ValueError("Invalid PMCID")

    return pmcid


def _article_url(pmcid: str) -> str:
    """Build the canonical PubMed Central article URL."""

    return (
        f"https://pmc.ncbi.nlm.nih.gov/"
        f"articles/{pmcid}/"
    )


def _merge_metadata(
    source: LiteratureSource,
    metadata: dict,
) -> None:
    """Fill missing bibliographic fields without overwriting them."""

    if source.title is None:
        source.title = _optional_text(
            metadata.get("title")
        )

    if not source.authors:
        source.authors = _normalize_authors(
            metadata.get("author_names")
        )

    if source.journal is None:
        source.journal = _optional_text(
            metadata.get("journal")
        )

    if source.doi is None:
        source.doi = _optional_text(
            metadata.get("doi")
        )

    if source.publication_date is None:
        source.publication_date = _optional_text(
            metadata.get("pubdate")
        )

    if source.publication_year is None:
        source.publication_year = _extract_year(
            source.publication_date
        )


def _needs_enrichment(
    source: LiteratureSource,
) -> bool:
    """Check whether bibliographic information is incomplete."""

    return (
        source.title is None
        or not source.authors
        or source.journal is None
        or source.publication_year is None
        or source.doi is None
    )


def _enrich_sources(
    sources: list[LiteratureSource],
) -> list[str]:
    """Retrieve missing metadata in a single batched request."""

    pending = {
        source.pmcid: source
        for source in sources
        if _needs_enrichment(source)
    }

    if not pending:
        return []

    numeric_ids = [
        pmcid.removeprefix("PMC")
        for pmcid in pending
    ]

    try:
        articles = pmc_esummary(numeric_ids)

    except ResearchProviderError as error:

        logger.warning(
            "Literature metadata enrichment failed: %s",
            error,
        )

        return [
            "Additional literature metadata could not "
            "be retrieved. Existing citations remain available."
        ]

    for article in articles.to_dict(orient="records"):

        pmcid = _optional_text(
            article.get("pmcid")
        )

        if pmcid is None:
            continue

        source = pending.get(pmcid.upper())

        if source is None:
            continue

        _merge_metadata(
            source=source,
            metadata=article,
        )

    incomplete = [
        source.pmcid
        for source in pending.values()
        if _needs_enrichment(source)
    ]

    if incomplete:
        return [
            "Some bibliographic metadata is unavailable for: "
            + ", ".join(incomplete)
        ]

    return []


def build_literature_sources(
    citations: list[dict],
    retrieved_chunks: list[dict],
    enrich_metadata: bool = True,
) -> LiteratureResult:
    """Build unique literature sources from validated citations."""

    if not citations:
        return LiteratureResult()

    # Match the source numbering used by the agent.
    chunk_map = {
        f"S{index}": chunk
        for index, chunk in enumerate(
            retrieved_chunks,
            start=1,
        )
    }

    sources: dict[str, LiteratureSource] = {}

    seen_citations: set[str] = set()

    for citation in citations:

        source_id = citation["source_id"]

        if source_id in seen_citations:
            continue

        chunk = chunk_map.get(source_id)

        if chunk is None:
            raise ValueError(
                f"Missing supporting passage: {source_id}"
            )

        pmcid = _normalize_pmcid(
            citation["pmcid"]
        )

        chunk_pmcid = _normalize_pmcid(
            chunk["pmcid"]
        )

        # Ensure the citation belongs to the expected passage.
        if (
            pmcid != chunk_pmcid
            or citation["chunk_id"] != chunk["id"]
        ):
            raise ValueError(
                f"Citation metadata mismatch: {source_id}"
            )

        metadata = chunk.get("metadata") or {}

        source_type = citation.get(
            "source_type",
            "local_full_text",
        )

        discovery_method = citation.get(
            "discovery_method",
            "local_retrieval",
        )

        if pmcid not in sources:

            sources[pmcid] = LiteratureSource(
                pmcid=pmcid,
                title=_optional_text(
                    citation.get("title")
                ),
                url=_article_url(pmcid),
            )

        source = sources[pmcid]

        _merge_metadata(
            source=source,
            metadata=metadata,
        )

        passage = SupportingPassage(
            source_id=source_id,
            chunk_id=chunk["id"],
            text=chunk["text"],
            page=citation.get("page"),
            page_label=_optional_text(
                citation.get("page_label")
            ),
            source_type=source_type,
            discovery_method=discovery_method,
        )

        source.citation_ids.append(source_id)

        source.supporting_passages.append(passage)

        if source_type not in source.source_types:
            source.source_types.append(source_type)

        if discovery_method not in source.discovery_methods:
            source.discovery_methods.append(
                discovery_method
            )

        seen_citations.add(source_id)

    literature = list(sources.values())

    warnings = []

    if enrich_metadata:
        warnings = _enrich_sources(literature)

    return LiteratureResult(
        sources=literature,
        warnings=warnings,
    )