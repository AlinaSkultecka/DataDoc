from src.agent.nodes import (
    route_question,
    retrieve_documents,
    assess_evidence,
)
from src.agent.state import AgentState


questions = [
    (
        "What is the relationship between sarcopenia "
        "and liver fibrosis in MASLD patients?"
    ),
    (
        "Compare the relationship between asprosin "
        "and sarcopenia with liver fibrosis."
    ),
    (
        "What is the recommended dosage of aspirin "
        "for treating liver fibrosis?"
    ),
]


def main():

    for question in questions:

        # Initialize the agent state.
        state: AgentState = {
            "question": question
        }

        # Step 1: Select the retrieval strategy.
        state.update(route_question(state))

        # Step 2: Retrieve scientific evidence.
        state.update(retrieve_documents(state))

        # Step 3: Evaluate the retrieved evidence.
        state.update(assess_evidence(state))

        print("=" * 70)
        print(f"Question: {state['question']}")
        print(f"Strategy: {state['strategy']}")
        print(f"Routing reason: {state['routing_reason']}")
        print(f"Retrieved chunks: {len(state['retrieved_chunks'])}")
        print(f"Evidence sufficient: {state['evidence_sufficient']}")
        print(f"Evidence reason: {state['evidence_reason']}")

        print("\nRetrieved articles:")

        for chunk in state["retrieved_chunks"]:
            print(
                f"  {chunk['pmcid']} | "
                f"Score: {chunk['score']:.4f}"
            )


if __name__ == "__main__":
    main()