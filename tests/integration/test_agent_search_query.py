from src.agent.nodes import generate_search_query
from src.agent.state import AgentState


test_cases = [
    {
        "question": (
            "What is the relationship between GDF-15 "
            "and liver fibrosis?"
        ),
        "evidence_reason": (
            "The local evidence discusses other biomarkers "
            "but contains no information about GDF-15."
        ),
    },
    {
        "question": (
            "Compare asprosin and sarcopenia "
            "in relation to liver fibrosis."
        ),
        "evidence_reason": (
            "The retrieved passages describe sarcopenia "
            "but contain no evidence about asprosin."
        ),
    },
    {
        "question": (
            "What is the recommended dosage of aspirin "
            "for treating liver fibrosis?"
        ),
        "evidence_reason": (
            "The retrieved passages provide no evidence "
            "about aspirin treatment or dosage."
        ),
    },
]


def main():

    for case in test_cases:

        state: AgentState = {
            "question": case["question"],
            "evidence_sufficient": False,
            "evidence_reason": case["evidence_reason"],
        }

        state.update(generate_search_query(state))

        print("=" * 70)

        print(f"Question: {state['question']}")

        print(
            f"Missing evidence: "
            f"{state['evidence_reason']}"
        )

        print(
            f"Generated query: "
            f"{state['external_query']}"
        )

        print(
            f"Search reason: "
            f"{state['external_query_reason']}"
        )


if __name__ == "__main__":
    main()