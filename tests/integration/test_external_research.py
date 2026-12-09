from src.research.research import (
    pmc_esearch,
    pmc_esummary,
    fetch_pmc_abstract,
)


def main():

    query = "liver fibrosis biomarkers"

    # Search for three scientific articles.
    pmc_ids = pmc_esearch(
        query=query,
        retmax=3,
        mindate="2020",
        maxdate="2026",
    )

    print(f"Query: {query}")
    print(f"Found IDs: {pmc_ids}")

    if not pmc_ids:
        print("No articles found.")
        return

    # Retrieve article metadata.
    articles = pmc_esummary(pmc_ids)

    if articles.empty:
        print("No article metadata found.")
        return

    print("\nArticles:")

    print(
        articles[
            ["pmcid", "title", "pubdate"]
        ].to_string(index=False)
    )

    # Retrieve the abstract of the first article.
    pmcid = articles.iloc[0]["pmcid"]

    abstract = fetch_pmc_abstract(pmcid)

    print("\n" + "=" * 70)
    print(f"PMCID: {pmcid}")
    print(f"Abstract length: {len(abstract)} characters")

    print("\nAbstract preview:")
    print(abstract[:1500])


if __name__ == "__main__":
    main()