import re


# Match citation identifiers such as [S1], [S2], [S15].
CITATION_PATTERN = re.compile(r"\[(S\d+)\]")


def extract_citation_ids(answer: str) -> list[str]:
    """Extract unique citation IDs in their original order."""

    citation_ids = CITATION_PATTERN.findall(answer)

    return list(dict.fromkeys(citation_ids))


def validate_citations(
    answer: str,
    chunks: list[dict],
) -> list[dict]:
    """Validate citations and return their source metadata."""

    # Build a mapping between source IDs and retrieved chunks.
    source_map = {
        f"S{index}": chunk
        for index, chunk in enumerate(chunks, start=1)
    }

    citation_ids = extract_citation_ids(answer)

    if not citation_ids:
        raise ValueError("Answer contains no citations")

    citations = []

    for citation_id in citation_ids:

        if citation_id not in source_map:
            raise ValueError(
                f"Invalid citation: {citation_id}"
            )

        chunk = source_map[citation_id]

        citations.append({
            "source_id": citation_id,
            "pmcid": chunk["pmcid"],
            "page": chunk.get("page"),
            "page_label": chunk.get(
                "metadata", {}
            ).get("page_label"),
            "url": chunk["source"],
            "chunk_id": chunk["id"],
            "source_type": chunk.get(
                "metadata", {}
            ).get("source_type", "local_full_text"),
            "title": chunk.get(
                "metadata", {}
            ).get("title"),
            "discovery_method": chunk.get(
                "metadata", {}
            ).get("discovery_method", "local_retrieval"),
        })

    return citations