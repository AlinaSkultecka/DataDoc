from backend.agent.graph import research_agent

from backend.api.schemas.research import (
    ResearchResponse,
    ResearchTrace,
)

from backend.api.services.literature_service import (
    build_literature_sources,
)


def run_research(question: str) -> ResearchResponse:
    """Execute the scientific research workflow."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty")

    # Execute the existing LangGraph agent.
    state = research_agent.invoke({
        "question": question,
    })

    # Extract the final scientific evidence.
    retrieved_chunks = state.get(
        "retrieved_chunks", []
    )

    citations = state.get("citations", [])

    # Prepare the cited scientific publications.
    literature = build_literature_sources(
        citations=citations,
        retrieved_chunks=retrieved_chunks,
    )

    # Collect public-facing warnings.
    warnings = list(literature.warnings)

    if state.get("external_search_error"):
        warnings.append(
            "Some PubMed Central research requests failed."
        )

    if state.get("web_search_error"):
        warnings.append(
            "Some external web research requests failed."
        )

    # Prepare the research workflow summary.
    research_trace = ResearchTrace(
        strategy=state.get("strategy"),
        routing_reason=state.get("routing_reason"),
        evidence_reason=state.get("evidence_reason"),
        retrieved_chunk_count=len(retrieved_chunks),
        external_query=state.get("external_query"),
        external_search_performed=state.get(
            "external_search_performed", False
        ),
        external_chunk_count=len(
            state.get("external_chunks", [])
        ),
        web_query=state.get("web_query"),
        web_search_performed=state.get(
            "web_search_performed", False
        ),
        web_chunk_count=len(
            state.get("web_chunks", [])
        ),
    )

    return ResearchResponse(
        question=question,
        answer=state["answer"],
        evidence_sufficient=state[
            "evidence_sufficient"
        ],
        literature_sources=literature.sources,
        research=research_trace,
        warnings=warnings,
    )