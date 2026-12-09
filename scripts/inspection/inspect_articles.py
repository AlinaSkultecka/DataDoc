from src.research.research import fetch_pmc_abstract


PMCIDS = [
    "PMC12475056",
    "PMC12250329",
    "PMC12905631",
    "PMC11730808",
    "PMC12740904",
]


def inspect_articles() -> None:
    """Display abstracts for benchmark preparation."""

    for pmcid in PMCIDS:

        print("\n" + "=" * 70)
        print(pmcid)
        print("=" * 70)

        try:
            abstract = fetch_pmc_abstract(pmcid)

            if abstract:
                print(abstract)
            else:
                print("No abstract available")

        except Exception as error:
            print(f"Failed to fetch abstract: {error}")


if __name__ == "__main__":
    inspect_articles()