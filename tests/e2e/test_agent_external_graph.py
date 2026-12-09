from src.agent.graph import research_agent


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

        result = research_agent.invoke({
            "question": question
        })

        print("=" * 70)

        print(f"Question: {result['question']}")
        print(f"Strategy: {result['strategy']}")

        print(
            "External search performed: "
            f"{result.get('external_search_performed', False)}"
        )

        print(
            "External query: "
            f"{result.get('external_query', 'Not required')}"
        )

        print(
            "External articles: "
            f"{len(result.get('external_chunks', []))}"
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

        print("\nAnswer:")
        print(result["answer"])

        print("\nCitations:")

        for citation in result["citations"]:

            print(
                f"  [{citation['source_id']}] "
                f"{citation['pmcid']}"
            )

            print(
                f"  Source type: {citation['source_type']}"
            )

            print(f"  Title: {citation['title']}")
            print(f"  URL: {citation['url']}")

        if not result["citations"]:
            print("No citations.")


if __name__ == "__main__":
    main()