from time import perf_counter

from backend.agent.graph import research_agent


questions = [
    (
        "What is the relationship between sarcopenia "
        "and liver fibrosis in MASLD patients?"
    ),
    (
        "What is the relationship between GDF-15 "
        "and liver fibrosis?"
    ),
    (
        "What is the recommended dosage of aspirin "
        "for treating liver fibrosis?"
    ),
]


def main():

    for question in questions:

        start_time = perf_counter()

        result = research_agent.invoke({
            "question": question
        })

        elapsed = perf_counter() - start_time

        print("=" * 70)
        print(f"Question: {question}")
        print(f"Strategy: {result['strategy']}")

        print(
            "PMC search performed: "
            f"{result.get('external_search_performed', False)}"
        )

        print(
            "PMC query: "
            f"{result.get('external_query', 'Not required')}"
        )

        print(
            "PMC articles: "
            f"{len(result.get('external_chunks', []))}"
        )

        print(
            "Web search performed: "
            f"{result.get('web_search_performed', False)}"
        )

        print(
            "Web query: "
            f"{result.get('web_query', 'Not required')}"
        )

        print(
            "Web articles: "
            f"{len(result.get('web_chunks', []))}"
        )

        print(
            "Total evidence passages: "
            f"{len(result['retrieved_chunks'])}"
        )

        print(
            "Evidence sufficient: "
            f"{result['evidence_sufficient']}"
        )

        print(
            "Evidence reason: "
            f"{result['evidence_reason']}"
        )

        print(f"Execution time: {elapsed:.2f} seconds")

        print("\nAnswer:")
        print(result["answer"])

        print("\nCitations:")

        for citation in result["citations"]:

            print(
                f"  [{citation['source_id']}] "
                f"{citation['pmcid']}"
            )

            print(f"  Title: {citation['title']}")

            print(
                f"  Source type: "
                f"{citation['source_type']}"
            )

            print(
                f"  Discovery method: "
                f"{citation['discovery_method']}"
            )

            print(f"  URL: {citation['url']}")

        if not result["citations"]:
            print("No citations.")


if __name__ == "__main__":
    main()