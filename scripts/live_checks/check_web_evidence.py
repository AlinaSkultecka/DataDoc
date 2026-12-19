from backend.agent.external_research import search_web_articles

from backend.agent.tools import format_evidence

from backend.agent.citations import validate_citations


def main():

    excluded = {"PMC5347653"}

    evidence = search_web_articles(
        query="GDF-15 liver fibrosis",
        max_articles=3,
        exclude_pmcids=excluded,
    )

    print(f"Retrieved web articles: {len(evidence)}")

    assert evidence, "No scientific evidence retrieved"

    discovered_ids = set()

    for chunk in evidence:

        metadata = chunk["metadata"]

        assert chunk["pmcid"] not in excluded

        assert chunk["pmcid"] not in discovered_ids

        assert metadata["source_type"] == "pmc_abstract"

        assert metadata["discovery_method"] == "serpapi"

        assert chunk["text"].strip()

        assert chunk["score"] is None

        assert chunk["page"] is None

        discovered_ids.add(chunk["pmcid"])

        print("=" * 70)

        print(f"PMCID: {chunk['pmcid']}")
        print(f"Title: {metadata['title']}")
        print(f"Publication date: {metadata['pubdate']}")
        print(f"Source type: {metadata['source_type']}")
        print(
            f"Discovery method: "
            f"{metadata['discovery_method']}"
        )
        print(f"Abstract length: {len(chunk['text'])}")

    print("\nFormatted evidence preview:\n")

    print(format_evidence(evidence)[:2000])

    # Verify that citation metadata preserves provenance.
    citations = validate_citations(
        answer="Test citation [S1].",
        chunks=evidence,
    )

    assert citations[0]["discovery_method"] == "serpapi"

    assert citations[0]["source_type"] == "pmc_abstract"

    print("\nCitation metadata:")

    print(citations[0])

    print("\nPASS: Web evidence retrieval")
    print("PASS: Article exclusion")
    print("PASS: Evidence normalization")
    print("PASS: Citation provenance")


if __name__ == "__main__":
    main()