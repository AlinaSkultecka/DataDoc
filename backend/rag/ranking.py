from collections import Counter


def diversify_results(
    results: list[dict],
    top_k: int = 5,
    max_per_article: int = 3,
) -> list[dict]:
    """Select relevant results while improving article diversity."""

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if max_per_article <= 0:
        raise ValueError("max_per_article must be positive")

    selected = []
    remaining = []

    article_counts = Counter()

    # First pass: prioritize source diversity.
    for result in results:

        pmcid = result["pmcid"]

        if article_counts[pmcid] < max_per_article:

            selected.append(result)
            article_counts[pmcid] += 1

        else:
            remaining.append(result)

        if len(selected) == top_k:
            return selected

    # Second pass: fill unused positions if necessary.
    for result in remaining:

        selected.append(result)

        if len(selected) == top_k:
            break

    return selected