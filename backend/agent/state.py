from typing import TypedDict, Literal, NotRequired


RetrievalStrategy = Literal[
    "semantic",
    "diversified",
]


class AgentState(TypedDict):
    """Shared state for the DataDoc research workflow."""

    # Original user question.
    question: str

    # Selected retrieval strategy.
    strategy: NotRequired[RetrievalStrategy]

    # Retrieved scientific passages.
    retrieved_chunks: NotRequired[list[dict]]

    # Whether the retrieved evidence is sufficient.
    evidence_sufficient: NotRequired[bool]

    # Explanation of the evidence assessment.
    evidence_reason: NotRequired[str]

    # Generated research answer.
    answer: NotRequired[str]

    # Scientific sources supporting the answer.
    citations: NotRequired[list[dict]]

    # Explanation of the retrieval decision.
    routing_reason: NotRequired[str]

    external_query: NotRequired[str]
    external_query_reason: NotRequired[str]
    external_chunks: NotRequired[list[dict]]
    external_search_performed: NotRequired[bool]

    web_query: NotRequired[str]
    web_query_reason: NotRequired[str]
    web_chunks: NotRequired[list[dict]]
    web_search_performed: NotRequired[bool]

    external_search_error: NotRequired[str]
    web_search_error: NotRequired[str]