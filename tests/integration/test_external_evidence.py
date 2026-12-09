from src.agent.external_research import (
    search_external_articles,
)
from src.agent.tools import format_evidence


def main():

    evidence = search_external_articles(
        query="liver fibrosis biomarkers",
        max_articles=3,
        exclude_pmcids={"PMC12740904"},
    )

    print(f"Retrieved external articles: {len(evidence)}")

    for chunk in evidence:

        print("=" * 70)
        print(f"PMCID: {chunk['pmcid']}")
        print(f"Title: {chunk['metadata']['title']}")
        print(f"Source type: {chunk['metadata']['source_type']}")
        print(f"Similarity score: {chunk['score']}")
        print(f"Abstract length: {len(chunk['text'])}")

        # Verify the exclusion mechanism.
        assert chunk["pmcid"] != "PMC12740904"

    print("\nFormatted evidence preview:\n")

    print(format_evidence(evidence)[:2000])


if __name__ == "__main__":
    main()