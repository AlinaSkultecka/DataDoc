from src.agent.graph import research_agent


questions = [
    (
        "What is the relationship between sarcopenia "
        "and liver fibrosis in MASLD patients?"
    ),
    (
        "Compare how asprosin and sarcopenia are "
        "each associated with liver fibrosis."
    ),
    (
        "What is the recommended dosage of aspirin "
        "for treating liver fibrosis?"
    ),
]


def main():

    for question in questions:

        # Execute the entire LangGraph workflow.
        result = research_agent.invoke({
            "question": question
        })

        print("=" * 70)
        print(f"Question: {result['question']}")
        print(f"Strategy: {result['strategy']}")
        print(f"Evidence sufficient: {result['evidence_sufficient']}")
        print(f"Evidence reason: {result['evidence_reason']}")

        print("\nAnswer:")
        print(result["answer"])

        print("\nCitations:")

        for citation in result["citations"]:
            print(
                f"  [{citation['source_id']}] "
                f"{citation['pmcid']}"
            )

            print(f"  URL: {citation['url']}")

        if not result["citations"]:
            print("No citations.")


if __name__ == "__main__":
    main()