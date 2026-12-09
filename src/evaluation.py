def precision_at_k(relevance: list[bool]) -> float:
    """Calculate the proportion of relevant retrieved results."""

    if not relevance:
        return 0.0

    return sum(relevance) / len(relevance)


def hit_rate_at_k(
    retrieved_pmcids: list[str],
    expected_pmcids: list[str],
) -> float:
    """Check whether at least one expected article was retrieved."""

    return float(
        any(
            pmcid in expected_pmcids
            for pmcid in retrieved_pmcids
        )
    )


def reciprocal_rank(
    retrieved_pmcids: list[str],
    expected_pmcids: list[str],
) -> float:
    """Calculate the reciprocal rank of the first expected article."""

    for rank, pmcid in enumerate(retrieved_pmcids, start=1):

        if pmcid in expected_pmcids:
            return 1.0 / rank

    return 0.0