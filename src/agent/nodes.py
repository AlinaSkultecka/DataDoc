from src.agent.llm import get_llm
from src.agent.state import AgentState

from src.agent.schemas import (
    RoutingDecision,
    EvidenceAssessment,
    SearchQueryDecision,
)

from src.agent.tools import (
    retrieve_evidence,
    format_evidence,
)

from src.agent.prompts import (
    ROUTER_PROMPT,
    EVIDENCE_PROMPT,
    ANSWER_PROMPT,
    SEARCH_QUERY_PROMPT,
    WEB_SEARCH_QUERY_PROMPT,
)

from src.agent.citations import validate_citations
from src.agent.search_validation import validate_search_query

from src.agent.external_research import (
    search_external_articles,
    search_web_articles,
)


# ============================================================
# STAGE 1: LOCAL SCIENTIFIC RESEARCH
# ============================================================


def route_question(state: AgentState) -> dict:
    """Select the most appropriate retrieval strategy."""

    question = state["question"]

    if not question.strip():
        raise ValueError("Question cannot be empty")

    # Configure the LLM to return a structured decision.
    router = get_llm().with_structured_output(
        RoutingDecision
    )

    decision = router.invoke([
        ("system", ROUTER_PROMPT),
        ("human", question),
    ])

    # Return only the fields that should be updated.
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

    # Avoid an unnecessary LLM request if retrieval is empty.
    if not chunks:
        return {
            "evidence_sufficient": False,
            "evidence_reason": "No scientific evidence retrieved.",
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

    # Configure the LLM to return structured output.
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


def retrieve_external_documents(state: AgentState) -> dict:
    """Retrieve additional scientific evidence from PMC."""

    query = state["external_query"]

    local_chunks = state.get("retrieved_chunks", [])

    # Identify articles already represented in local evidence.
    excluded_pmcids = {
        chunk["pmcid"]
        for chunk in local_chunks
    }

    external_chunks = search_external_articles(
        query=query,
        max_articles=3,
        exclude_pmcids=excluded_pmcids,
    )

    return {
        "external_chunks": external_chunks,
        "external_search_performed": True,
    }


def combine_evidence(state: AgentState) -> dict:
    """Combine local and external scientific evidence."""

    local_chunks = state.get("retrieved_chunks", [])

    external_chunks = state.get("external_chunks", [])

    combined_chunks = local_chunks + external_chunks

    return {
        "retrieved_chunks": combined_chunks,
    }


def reassess_evidence(state: AgentState) -> dict:
    """Evaluate the combined scientific evidence."""

    if not state.get("external_chunks"):
        return {
            "evidence_sufficient": False,
            "evidence_reason": (
                f"{state['evidence_reason']} "
                "External research returned no additional evidence."
            ),
        }

    # Reuse the existing evidence assessment logic.
    return assess_evidence(state)


# ============================================================
# STAGE 3: SERPAPI WEB RESEARCH
# ============================================================


def generate_web_query(state: AgentState) -> dict:
    """Generate a query for web-based scientific discovery."""

    question = state["question"]

    evidence_reason = state["evidence_reason"]

    previous_query = state.get("external_query", "")

    # Generate a structured Google search query.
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

    # Validate the generated query before using it.
    query = validate_search_query(decision.query)

    return {
        "web_query": query,
        "web_query_reason": decision.reason,
    }


def retrieve_web_documents(state: AgentState) -> dict:
    """Discover additional scientific evidence via SerpAPI."""

    query = state["web_query"]

    existing_chunks = state.get("retrieved_chunks", [])

    # Exclude articles from both local and direct PMC research.
    excluded_pmcids = {
        chunk["pmcid"]
        for chunk in existing_chunks
    }

    # Discover articles and retrieve their scientific abstracts.
    web_chunks = search_web_articles(
        query=query,
        max_articles=3,
        exclude_pmcids=excluded_pmcids,
    )

    return {
        "web_chunks": web_chunks,
        "web_search_performed": True,
    }


def combine_web_evidence(state: AgentState) -> dict:
    """Combine existing evidence with newly discovered abstracts."""

    existing_chunks = state.get("retrieved_chunks", [])

    web_chunks = state.get("web_chunks", [])

    # Append evidence to preserve existing source identifiers.
    combined_chunks = existing_chunks + web_chunks

    return {
        "retrieved_chunks": combined_chunks,
    }


def assess_final_evidence(state: AgentState) -> dict:
    """Evaluate evidence after all research stages."""

    # Avoid another LLM request if no new evidence was found.
    if not state.get("web_chunks"):
        return {
            "evidence_sufficient": False,
            "evidence_reason": (
                f"{state['evidence_reason']} "
                "Web research returned no additional evidence."
            ),
        }

    # Reuse the same scientific evidence evaluator.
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

    # Validate the response type.
    if not isinstance(answer, str):
        raise ValueError("Expected a text response")

    # Reject empty answers.
    if not answer.strip():
        raise ValueError("Generated answer is empty")

    # Reject missing or invented citation identifiers.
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

    return {
        "answer": (
            "The available scientific evidence is insufficient "
            "to answer this question reliably."
        ),
        "citations": [],
    }