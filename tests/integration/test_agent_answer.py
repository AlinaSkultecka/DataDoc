from src.agent.nodes import (
    route_question,
    retrieve_documents,
    assess_evidence,
    generate_answer,
)
from src.agent.state import AgentState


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

        # Initialize the shared state.
        state: AgentState = {
            "question": question
        }

        # Execute the agent nodes sequentially.
        state.update(route_question(state))
        state.update(retrieve_documents(state))
        state.update(assess_evidence(state))
        state.update(generate_answer(state))

        print("=" * 70)
        print(f"Question: {state['question']}")
        print(f"Strategy: {state['strategy']}")
        print(f"Evidence sufficient: {state['evidence_sufficient']}")
        print(f"Evidence reason: {state['evidence_reason']}")

        print("\nAnswer:")
        print(state["answer"])

        print("\nCitations:")

        if not state["citations"]:
            print("No citations.")

        for citation in state["citations"]:
            print(
                f"  [{citation['source_id']}] "
                f"{citation['pmcid']} | "
                f"Page index: {citation['page']}"
            )

            print(f"  URL: {citation['url']}")
            print(f"  Chunk ID: {citation['chunk_id']}")


if __name__ == "__main__":
    main()