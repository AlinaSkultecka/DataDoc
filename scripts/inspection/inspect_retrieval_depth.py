from collections import Counter

from src.rag.retrieval import semantic_search


QUESTION = (
    "How are skeletal muscle mass and serum "
    "asprosin related to liver fibrosis severity?"
)

EXPECTED_PMCIDS = {
    "PMC11730808",
    "PMC12740904",
}


def inspect_retrieval_depth() -> None:
    """Investigate article coverage at different retrieval depths."""

    results = semantic_search(
        query=QUESTION,
        top_k=50,
    )

    for top_k in [5, 10, 15, 20, 30, 50]:

        selected = results[:top_k]

        pmcids = [
            result["pmcid"]
            for result in selected
        ]

        unique_pmcids = set(pmcids)

        matched = EXPECTED_PMCIDS.intersection(
            unique_pmcids
        )

        coverage = len(matched) / len(EXPECTED_PMCIDS)

        print("\n" + "=" * 60)
        print(f"TOP K: {top_k}")
        print("Retrieved chunks:", len(selected))
        print("Unique articles:", len(unique_pmcids))
        print("Article distribution:", dict(Counter(pmcids)))
        print(f"Coverage: {coverage:.1%}")

    print("\n" + "=" * 60)
    print("FIRST OCCURRENCE OF EACH EXPECTED ARTICLE")

    for pmcid in sorted(EXPECTED_PMCIDS):

        for rank, result in enumerate(results, start=1):

            if result["pmcid"] == pmcid:

                print(
                    f"{pmcid}: rank {rank}, "
                    f"score {result['score']:.4f}"
                )

                break

        else:
            print(f"{pmcid}: not found")


if __name__ == "__main__":
    inspect_retrieval_depth()