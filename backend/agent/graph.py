from typing import Literal

from langgraph.graph import StateGraph, START, END

from backend.agent.state import AgentState

from backend.agent.nodes import (
    route_question,
    retrieve_documents,
    assess_evidence,
    generate_answer,
    insufficient_evidence,
    generate_search_query,
    retrieve_external_documents,
    combine_evidence,
    reassess_evidence,
    generate_web_query,
    retrieve_web_documents,
    combine_web_evidence,
    assess_final_evidence,
)


def route_after_assessment(
    state: AgentState,
) -> Literal["generate_answer", "generate_search_query"]:

    if state["evidence_sufficient"]:
        return "generate_answer"

    return "generate_search_query"


def route_after_reassessment(
    state: AgentState,
) -> Literal["generate_answer", "generate_web_query"]:

    if state["evidence_sufficient"]:
        return "generate_answer"

    return "generate_web_query"


def route_after_final_assessment(
    state: AgentState,
) -> Literal["generate_answer", "insufficient_evidence"]:

    if state["evidence_sufficient"]:
        return "generate_answer"

    return "insufficient_evidence"


def build_graph():
    """Build the complete DataDoc research workflow."""

    workflow = StateGraph(AgentState)

    # Stage 1: Local research.
    workflow.add_node("route_question", route_question)
    workflow.add_node("retrieve_documents", retrieve_documents)
    workflow.add_node("assess_evidence", assess_evidence)

    # Stage 2: Direct PMC research.
    workflow.add_node("generate_search_query", generate_search_query)
    workflow.add_node(
        "retrieve_external_documents",
        retrieve_external_documents,
    )
    workflow.add_node("combine_evidence", combine_evidence)
    workflow.add_node("reassess_evidence", reassess_evidence)

    # Stage 3: SerpAPI research.
    workflow.add_node("generate_web_query", generate_web_query)
    workflow.add_node(
        "retrieve_web_documents",
        retrieve_web_documents,
    )
    workflow.add_node("combine_web_evidence", combine_web_evidence)
    workflow.add_node("assess_final_evidence", assess_final_evidence)

    # Final response nodes.
    workflow.add_node("generate_answer", generate_answer)
    workflow.add_node(
        "insufficient_evidence",
        insufficient_evidence,
    )

    # Local research workflow.
    workflow.add_edge(START, "route_question")
    workflow.add_edge("route_question", "retrieve_documents")
    workflow.add_edge("retrieve_documents", "assess_evidence")

    workflow.add_conditional_edges(
        "assess_evidence",
        route_after_assessment,
        {
            "generate_answer": "generate_answer",
            "generate_search_query": "generate_search_query",
        },
    )

    # Direct PMC workflow.
    workflow.add_edge(
        "generate_search_query",
        "retrieve_external_documents",
    )

    workflow.add_edge(
        "retrieve_external_documents",
        "combine_evidence",
    )

    workflow.add_edge(
        "combine_evidence",
        "reassess_evidence",
    )

    workflow.add_conditional_edges(
        "reassess_evidence",
        route_after_reassessment,
        {
            "generate_answer": "generate_answer",
            "generate_web_query": "generate_web_query",
        },
    )

    # SerpAPI workflow.
    workflow.add_edge(
        "generate_web_query",
        "retrieve_web_documents",
    )

    workflow.add_edge(
        "retrieve_web_documents",
        "combine_web_evidence",
    )

    workflow.add_edge(
        "combine_web_evidence",
        "assess_final_evidence",
    )

    workflow.add_conditional_edges(
        "assess_final_evidence",
        route_after_final_assessment,
        {
            "generate_answer": "generate_answer",
            "insufficient_evidence": "insufficient_evidence",
        },
    )

    # Termination.
    workflow.add_edge("generate_answer", END)
    workflow.add_edge("insufficient_evidence", END)

    return workflow.compile()


research_agent = build_graph()