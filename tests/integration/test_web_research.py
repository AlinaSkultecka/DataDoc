from src.agent.web_research import (
    search_web,
    extract_pmcid,
    discover_pmc_articles,
)

def test_pmcid_extraction():

    test_cases = [
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC12816942/",
            "PMC12816942",
        ),
        (
            "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5347653/",
            "PMC5347653",
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC123/?test=1",
            "PMC123",
        ),
        (
            "https://example.com/articles/PMC12816942/",
            None,
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov.example.com/articles/PMC123/",
            None,
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/invalid/",
            None,
        ),
        (
            "https://www.nature.com/articles/s41387-022-00187-2",
            None,
        ),
        (
            "https://europepmc.org/article/pmc/12816942",
            "PMC12816942",
        ),
        (
            "https://europepmc.org/article/PMC/PMC12816942",
            "PMC12816942",
        ),
        (
            "https://europepmc.org.example.com/article/pmc/123",
            None,
        ),
    ]

    for url, expected in test_cases:

        actual = extract_pmcid(url)

        assert actual == expected, (
            f"Expected {expected}, got {actual}"
        )

        print(f"PASS: {actual} | {url}")


def test_web_discovery():

    query = "GDF-15 liver fibrosis"

    excluded = {"PMC5347653"}

    articles = discover_pmc_articles(
        query=query,
        max_results=10,
        exclude_pmcids=excluded,
    )

    print("\nScientific discovery results:")
    print(f"Discovered articles: {len(articles)}")

    discovered_ids = set()

    for article in articles:

        pmcid = article["pmcid"]

        # Verify exclusion.
        assert pmcid not in excluded

        # Verify deduplication.
        assert pmcid not in discovered_ids

        discovered_ids.add(pmcid)

        print("=" * 70)
        print(f"PMCID: {pmcid}")
        print(f"Title: {article['title']}")
        print(f"URL: {article['url']}")
        print(f"Position: {article['position']}")

    # Ensure the live discovery test actually found articles.
    assert articles, "No PMC articles discovered"

    print("\nPASS: Scientific article discovery")
    print("PASS: Article exclusion")
    print("PASS: No duplicate PMCIDs")
    

def main():

    test_pmcid_extraction()

    test_web_discovery()


if __name__ == "__main__":
    main()