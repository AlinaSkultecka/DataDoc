import logging

from backend.agent.llm import get_llm
from backend.agent.state import AgentState
from backend.agent.exceptions import ResearchProviderError

from backend.agent.schemas import (
    RoutingDecision,
    EvidenceAssessment,
    SearchQueryDecision,
)

from backend.agent.tools import (
    retrieve_evidence,
    format_evidence,
)

from backend.agent.prompts import (
    ROUTER_PROMPT,
    EVIDENCE_PROMPT,
    ANSWER_PROMPT,
    SEARCH_QUERY_PROMPT,
    WEB_SEARCH_QUERY_PROMPT,
)

from backend.agent.citations import validate_citations
from backend.agent.search_validation import validate_search_query

from backend.agent.external_research import (
    search_external_articles,
    search_web_articles,
)


logger = logging.getLogger(__name__)


# ============================================================
# STAGE 1: LOCAL SCIENTIFIC RESEARCH
# ============================================================


def route_question(state: AgentState) -> dict:
    """Select the most appropriate retrieval strategy."""

    question = state["question"]

    if not question.strip():
        raise ValueError("Question cannot be empty")

    router = get_llm().with_structured_output(
        RoutingDecision
    )

    decision = router.invoke([
        ("system", ROUTER_PROMPT),
        ("human", question),
    ])

    return {
        "strategy": decision.strategy,
        "routing_reason": decision.reason,
    }


def retrieve_documents(state: AgentState) -> dict:
    """Retrieve evidence using the selected strategy."""

    chunks = retrieve_evidence(
        question=state["question"],
        strategy=state["strategy"],
        top_k=5,
    )

    return {
        "retrieved_chunks": chunks,
    }


def assess_evidence(state: AgentState) -> dict:
    """Determine whether the evidence is sufficient."""

    chunks = state["retrieved_chunks"]

    if not chunks:
        return {
            "evidence_sufficient": False,
            "evidence_reason": (
                "No scientific evidence retrieved."
            ),
        }

    evidence = format_evidence(chunks)

    evaluator = get_llm().with_structured_output(
        EvidenceAssessment
    )

    assessment = evaluator.invoke([
        ("system", EVIDENCE_PROMPT),
        (
            "human",
            f"Question:\n{state['question']}\n\n"
            f"Retrieved evidence:\n{evidence}",
        ),
    ])

    return {
        "evidence_sufficient": assessment.sufficient,
        "evidence_reason": assessment.reason,
    }


# ============================================================
# STAGE 2: DIRECT PMC RESEARCH
# ============================================================


def generate_search_query(state: AgentState) -> dict:
    """Generate a scientific query for external research."""

    question = state["question"]

    evidence_reason = state["evidence_reason"]

    planner = get_llm().with_structured_output(
        SearchQueryDecision
    )

    decision = planner.invoke([
        ("system", SEARCH_QUERY_PROMPT),
        (
            "human",
            f"Research question:\n{question}\n\n"
            f"Evidence assessment:\n{evidence_reason}",
        ),
    ])

    query = validate_search_query(decision.query)

    return {
        "external_query": query,
        "external_query_reason": decision.reason,
    }


def retrieve_external_documents(
    state: AgentState,
) -> dict:
    """Retrieve additional scientific evidence from PMC."""

    query = state["external_query"]

    local_chunks = state.get("retrieved_chunks", [])

    excluded_pmcids = {
        chunk["pmcid"]
        for chunk in local_chunks
    }

    errors = []

    try:
        external_chunks = search_external_articles(
            query=query,
            max_articles=3,
            exclude_pmcids=excluded_pmcids,
            errors=errors,
        )

    except ResearchProviderError as error:

        logger.warning(
            "External research failed: %s",
            error,
        )

        errors.append(str(error))

        external_chunks = []

    return {
        "external_chunks": external_chunks,
        "external_search_performed": True,
        "external_search_error": "; ".join(errors),
    }


def combine_evidence(state: AgentState) -> dict:
    """Combine local and external scientific evidence."""

    local_chunks = state.get("retrieved_chunks", [])

    external_chunks = state.get("external_chunks", [])

    return {
        "retrieved_chunks": (
            local_chunks + external_chunks
        ),
    }


def reassess_evidence(state: AgentState) -> dict:
    """Evaluate the combined scientific evidence."""

    if not state.get("external_chunks"):

        if state.get("external_search_error"):
            message = (
                "External research could not be "
                "completed successfully."
            )

        else:
            message = (
                "External research returned "
                "no additional evidence."
            )

        return {
            "evidence_sufficient": False,
            "evidence_reason": (
                f"{state['evidence_reason']} {message}"
            ),
        }

    # Partial failures do not prevent evidence assessment.
    return assess_evidence(state)


# ============================================================
# STAGE 3: SERPAPI WEB RESEARCH
# ============================================================


def generate_web_query(state: AgentState) -> dict:
    """Generate a query for web-based scientific discovery."""

    question = state["question"]

    evidence_reason = state["evidence_reason"]

    previous_query = state.get("external_query", "")

    planner = get_llm().with_structured_output(
        SearchQueryDecision
    )

    decision = planner.invoke([
        ("system", WEB_SEARCH_QUERY_PROMPT),
        (
            "human",
            f"Research question:\n{question}\n\n"
            f"Evidence assessment:\n{evidence_reason}\n\n"
            f"Previous PMC query:\n{previous_query}",
        ),
    ])

    query = validate_search_query(decision.query)

    return {
        "web_query": query,
        "web_query_reason": decision.reason,
    }


def retrieve_web_documents(state: AgentState) -> dict:
    """Discover additional scientific evidence via SerpAPI."""

    query = state["web_query"]

    existing_chunks = state.get("retrieved_chunks", [])

    excluded_pmcids = {
        chunk["pmcid"]
        for chunk in existing_chunks
    }

    errors = []

    try:
        web_chunks = search_web_articles(
            query=query,
            max_articles=3,
            exclude_pmcids=excluded_pmcids,
            errors=errors,
        )

    except ResearchProviderError as error:

        logger.warning(
            "Web research failed: %s",
            error,
        )

        errors.append(str(error))

        web_chunks = []

    return {
        "web_chunks": web_chunks,
        "web_search_performed": True,
        "web_search_error": "; ".join(errors),
    }


def combine_web_evidence(state: AgentState) -> dict:
    """Combine existing evidence with discovered abstracts."""

    existing_chunks = state.get("retrieved_chunks", [])

    web_chunks = state.get("web_chunks", [])

    return {
        "retrieved_chunks": (
            existing_chunks + web_chunks
        ),
    }


def assess_final_evidence(state: AgentState) -> dict:
    """Evaluate evidence after all research stages."""

    if not state.get("web_chunks"):

        if state.get("web_search_error"):
            message = (
                "Web research could not be "
                "completed successfully."
            )

        else:
            message = (
                "Web research returned "
                "no additional evidence."
            )

        return {
            "evidence_sufficient": False,
            "evidence_reason": (
                f"{state['evidence_reason']} {message}"
            ),
        }

    return assess_evidence(state)


# ============================================================
# STAGE 4: FINAL RESPONSE GENERATION
# ============================================================


def generate_answer(state: AgentState) -> dict:
    """Generate a scientific answer with validated citations."""

    if not state["evidence_sufficient"]:
        return insufficient_evidence(state)

    chunks = state["retrieved_chunks"]

    evidence = format_evidence(chunks)

    response = get_llm().invoke([
        ("system", ANSWER_PROMPT),
        (
            "human",
            f"Question:\n{state['question']}\n\n"
            f"Retrieved evidence:\n{evidence}",
        ),
    ])

    answer = response.content

    if not isinstance(answer, str):
        raise ValueError("Expected a text response")

    if not answer.strip():
        raise ValueError("Generated answer is empty")

    citations = validate_citations(
        answer=answer,
        chunks=chunks,
    )

    return {
        "answer": answer,
        "citations": citations,
    }


def insufficient_evidence(state: AgentState) -> dict:
    """Return a safe response when evidence is insufficient."""

    answer = (
        "The available scientific evidence is insufficient "
        "to answer this question reliably."
    )

    # Explain when research was limited by provider failures.
    if (
        state.get("external_search_error")
        or state.get("web_search_error")
    ):
        answer += (
            " Some external research requests failed, "
            "which limited the available evidence. "
            "Please try again later."
        )

    return {
        "answer": answer,
        "citations": [],
    }