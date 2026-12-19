from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from backend.agent import nodes
from backend.agent.graph import build_graph
from backend.agent.exceptions import ResearchProviderError

from backend.agent.schemas import (
    RoutingDecision,
    EvidenceAssessment,
    SearchQueryDecision,
)


QUESTION = "What is associated with liver fibrosis?"


# ============================================================
# TEST DATA
# ============================================================


def make_chunk(
    pmcid: str,
    source_type: str = "local_full_text",
    discovery_method: str = "local_retrieval",
) -> dict:
    """Create simulated scientific evidence."""

    is_abstract = source_type == "pmc_abstract"

    return {
        "id": (
            f"{pmcid}_abstract"
            if is_abstract
            else f"{pmcid}_0"
        ),
        "pmcid": pmcid,
        "score": None if is_abstract else 0.85,
        "text": "Simulated scientific research evidence.",
        "page": None if is_abstract else 1,
        "source": (
            f"https://pmc.ncbi.nlm.nih.gov/"
            f"articles/{pmcid}/"
        ),
        "metadata": {
            "pmcid": pmcid,
            "title": f"Research article {pmcid}",
            "source_type": source_type,
            "discovery_method": discovery_method,
            "page_label": None if is_abstract else "1",
            "pubdate": "2025",
        },
    }


@pytest.fixture
def local_chunk():
    return make_chunk("PMC100")


@pytest.fixture
def external_chunk():
    return make_chunk(
        pmcid="PMC200",
        source_type="pmc_abstract",
        discovery_method="pmc_search",
    )


@pytest.fixture
def web_chunk():
    return make_chunk(
        pmcid="PMC300",
        source_type="pmc_abstract",
        discovery_method="serpapi",
    )


# ============================================================
# MOCK EXTERNAL SERVICES
# ============================================================


@pytest.fixture
def services(monkeypatch, local_chunk):
    """Replace external services with deterministic mocks."""

    local = Mock(return_value=[local_chunk])

    external = Mock(return_value=[])

    web = Mock(return_value=[])

    monkeypatch.setattr(
        nodes,
        "retrieve_evidence",
        local,
    )

    monkeypatch.setattr(
        nodes,
        "search_external_articles",
        external,
    )

    monkeypatch.setattr(
        nodes,
        "search_web_articles",
        web,
    )

    return SimpleNamespace(
        local=local,
        external=external,
        web=web,
    )


@pytest.fixture
def configure_llm(monkeypatch):
    """Configure simulated structured LLM responses."""

    def configure(
        assessments: list[bool],
        strategy: str = "semantic",
        answer: str = "Simulated research answer [S1].",
        external_query: str = "liver fibrosis",
        web_query: str = "liver fibrosis clinical studies",
    ):

        router = Mock()

        router.invoke.return_value = RoutingDecision(
            strategy=strategy,
            reason="Simulated routing decision.",
        )

        evaluator = Mock()

        evaluator.invoke.side_effect = [
            EvidenceAssessment(
                sufficient=sufficient,
                reason=(
                    "Evidence is sufficient."
                    if sufficient
                    else "Evidence is insufficient."
                ),
            )
            for sufficient in assessments
        ]

        planner = Mock()

        planner.invoke.side_effect = [
            SearchQueryDecision(
                query=external_query,
                reason="Simulated PMC search query.",
            ),
            SearchQueryDecision(
                query=web_query,
                reason="Simulated web search query.",
            ),
        ]

        structured_outputs = {
            RoutingDecision: router,
            EvidenceAssessment: evaluator,
            SearchQueryDecision: planner,
        }

        llm = Mock()

        llm.with_structured_output.side_effect = (
            lambda schema: structured_outputs[schema]
        )

        llm.invoke.return_value = SimpleNamespace(
            content=answer
        )

        monkeypatch.setattr(
            nodes,
            "get_llm",
            lambda: llm,
        )

        return SimpleNamespace(
            llm=llm,
            router=router,
            evaluator=evaluator,
            planner=planner,
        )

    return configure


def run_agent(question: str = QUESTION) -> dict:
    """Execute the actual compiled LangGraph workflow."""

    graph = build_graph()

    return graph.invoke({
        "question": question,
    })


# ============================================================
# LOCAL RETRIEVAL WORKFLOW
# ============================================================


def test_local_evidence_sufficient(
    services,
    configure_llm,
    local_chunk,
):

    mocks = configure_llm(
        assessments=[True],
    )

    result = run_agent()

    assert result["evidence_sufficient"] is True

    assert result["strategy"] == "semantic"

    assert result["retrieved_chunks"] == [local_chunk]

    assert result["citations"][0]["source_id"] == "S1"

    assert result["citations"][0]["pmcid"] == "PMC100"

    assert not result.get("external_search_performed")

    assert not result.get("web_search_performed")

    services.local.assert_called_once_with(
        question=QUESTION,
        strategy="semantic",
        top_k=5,
    )

    services.external.assert_not_called()

    services.web.assert_not_called()

    mocks.planner.invoke.assert_not_called()

    mocks.evaluator.invoke.assert_called_once()

    mocks.llm.invoke.assert_called_once()


def test_diversified_retrieval_strategy(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[True],
        strategy="diversified",
    )

    result = run_agent()

    assert result["strategy"] == "diversified"

    services.local.assert_called_once_with(
        question=QUESTION,
        strategy="diversified",
        top_k=5,
    )

    services.external.assert_not_called()

    services.web.assert_not_called()


# ============================================================
# DIRECT PMC RESEARCH WORKFLOW
# ============================================================


def test_pmc_research_success(
    services,
    configure_llm,
    local_chunk,
    external_chunk,
):

    services.external.return_value = [
        external_chunk
    ]

    mocks = configure_llm(
        assessments=[False, True],
        answer="Simulated research answer [S2].",
    )

    result = run_agent()

    assert result["evidence_sufficient"] is True

    assert result["external_search_performed"] is True

    assert result["external_search_error"] == ""

    assert result["retrieved_chunks"] == [
        local_chunk,
        external_chunk,
    ]

    assert result["citations"][0]["pmcid"] == "PMC200"

    assert result["citations"][0]["source_id"] == "S2"

    assert not result.get("web_search_performed")

    services.external.assert_called_once_with(
        query="liver fibrosis",
        max_articles=3,
        exclude_pmcids={"PMC100"},
        errors=[],
    )

    services.web.assert_not_called()

    assert mocks.evaluator.invoke.call_count == 2

    assert mocks.planner.invoke.call_count == 1


def test_empty_local_retrieval(
    services,
    configure_llm,
    external_chunk,
):

    services.local.return_value = []

    services.external.return_value = [
        external_chunk
    ]

    mocks = configure_llm(
        assessments=[True],
    )

    result = run_agent()

    assert result["external_search_performed"] is True

    assert result["evidence_sufficient"] is True

    assert result["retrieved_chunks"] == [
        external_chunk
    ]

    assert result["citations"][0]["pmcid"] == "PMC200"

    # No LLM assessment is needed for empty local evidence.
    mocks.evaluator.invoke.assert_called_once()

    services.external.assert_called_once_with(
        query="liver fibrosis",
        max_articles=3,
        exclude_pmcids=set(),
        errors=[],
    )

    services.web.assert_not_called()


# ============================================================
# SERPAPI FALLBACK WORKFLOW
# ============================================================


def test_empty_pmc_results_trigger_web_research(
    services,
    configure_llm,
    local_chunk,
    web_chunk,
):

    services.external.return_value = []

    services.web.return_value = [
        web_chunk
    ]

    mocks = configure_llm(
        assessments=[False, True],
        answer="Simulated web-supported answer [S2].",
    )

    result = run_agent()

    assert result["external_search_performed"] is True

    assert result["external_search_error"] == ""

    assert result["web_search_performed"] is True

    assert result["web_search_error"] == ""

    assert result["evidence_sufficient"] is True

    assert result["retrieved_chunks"] == [
        local_chunk,
        web_chunk,
    ]

    assert result["citations"][0]["pmcid"] == "PMC300"

    assert mocks.planner.invoke.call_count == 2

    assert mocks.evaluator.invoke.call_count == 2


def test_pmc_insufficient_web_success(
    services,
    configure_llm,
    local_chunk,
    external_chunk,
    web_chunk,
):

    services.external.return_value = [
        external_chunk
    ]

    services.web.return_value = [
        web_chunk
    ]

    mocks = configure_llm(
        assessments=[False, False, True],
        answer=(
            "Simulated combined research answer "
            "[S1][S2][S3]."
        ),
    )

    result = run_agent()

    assert result["evidence_sufficient"] is True

    assert result["external_search_performed"] is True

    assert result["web_search_performed"] is True

    assert result["retrieved_chunks"] == [
        local_chunk,
        external_chunk,
        web_chunk,
    ]

    assert [
        citation["pmcid"]
        for citation in result["citations"]
    ] == [
        "PMC100",
        "PMC200",
        "PMC300",
    ]

    services.web.assert_called_once_with(
        query="liver fibrosis clinical studies",
        max_articles=3,
        exclude_pmcids={
            "PMC100",
            "PMC200",
        },
        errors=[],
    )

    assert mocks.evaluator.invoke.call_count == 3

    assert mocks.planner.invoke.call_count == 2


# ============================================================
# PROVIDER FAILURE RECOVERY
# ============================================================


def test_pmc_failure_web_recovery(
    services,
    configure_llm,
    local_chunk,
    web_chunk,
):

    services.external.side_effect = (
        ResearchProviderError(
            provider="pmc",
            message="Research request timed out",
        )
    )

    services.web.return_value = [
        web_chunk
    ]

    configure_llm(
        assessments=[False, True],
        answer="Simulated recovered answer [S2].",
    )

    result = run_agent()

    assert result["external_search_performed"] is True

    assert result["external_chunks"] == []

    assert "pmc" in result["external_search_error"]

    assert "timed out" in result["external_search_error"]

    assert result["web_search_performed"] is True

    assert result["web_search_error"] == ""

    assert result["evidence_sufficient"] is True

    assert result["retrieved_chunks"] == [
        local_chunk,
        web_chunk,
    ]

    assert result["citations"][0]["pmcid"] == "PMC300"


def test_partial_pmc_failure(
    services,
    configure_llm,
    local_chunk,
    external_chunk,
):

    def partial_search(**kwargs):

        kwargs["errors"].append(
            "PMC999: pmc: Research request timed out"
        )

        return [external_chunk]

    services.external.side_effect = partial_search

    configure_llm(
        assessments=[False, True],
        answer="Simulated partial research answer [S2].",
    )

    result = run_agent()

    assert result["evidence_sufficient"] is True

    assert "PMC999" in result["external_search_error"]

    assert result["retrieved_chunks"] == [
        local_chunk,
        external_chunk,
    ]

    assert result["citations"][0]["pmcid"] == "PMC200"

    services.web.assert_not_called()


def test_partial_web_failure(
    services,
    configure_llm,
    local_chunk,
    web_chunk,
):

    def partial_search(**kwargs):

        kwargs["errors"].append(
            "PMC999: pmc: Research request failed"
        )

        return [web_chunk]

    services.web.side_effect = partial_search

    configure_llm(
        assessments=[False, True],
        answer="Simulated web research answer [S2].",
    )

    result = run_agent()

    assert result["evidence_sufficient"] is True

    assert "PMC999" in result["web_search_error"]

    assert result["retrieved_chunks"] == [
        local_chunk,
        web_chunk,
    ]

    assert result["citations"][0]["pmcid"] == "PMC300"


def test_both_external_providers_fail(
    services,
    configure_llm,
    local_chunk,
):

    services.external.side_effect = (
        ResearchProviderError(
            provider="pmc",
            message="Research request failed",
        )
    )

    services.web.side_effect = (
        ResearchProviderError(
            provider="serpapi",
            message="Search request failed",
        )
    )

    mocks = configure_llm(
        assessments=[False],
    )

    result = run_agent()

    assert result["evidence_sufficient"] is False

    assert result["external_search_performed"] is True

    assert result["web_search_performed"] is True

    assert "pmc" in result["external_search_error"]

    assert "serpapi" in result["web_search_error"]

    assert result["retrieved_chunks"] == [
        local_chunk
    ]

    assert "insufficient" in result["answer"]

    assert "requests failed" in result["answer"]

    assert result["citations"] == []

    mocks.llm.invoke.assert_not_called()

    mocks.evaluator.invoke.assert_called_once()


def test_web_failure_preserves_pmc_evidence(
    services,
    configure_llm,
    local_chunk,
    external_chunk,
):

    services.external.return_value = [
        external_chunk
    ]

    services.web.side_effect = (
        ResearchProviderError(
            provider="serpapi",
            message="Search request timed out",
        )
    )

    mocks = configure_llm(
        assessments=[False, False],
    )

    result = run_agent()

    assert result["evidence_sufficient"] is False

    assert result["retrieved_chunks"] == [
        local_chunk,
        external_chunk,
    ]

    assert result["external_search_error"] == ""

    assert "serpapi" in result["web_search_error"]

    assert "requests failed" in result["answer"]

    assert result["citations"] == []

    mocks.llm.invoke.assert_not_called()


# ============================================================
# INSUFFICIENT EVIDENCE
# ============================================================


def test_all_evidence_insufficient(
    services,
    configure_llm,
    local_chunk,
    external_chunk,
    web_chunk,
):

    services.external.return_value = [
        external_chunk
    ]

    services.web.return_value = [
        web_chunk
    ]

    mocks = configure_llm(
        assessments=[False, False, False],
    )

    result = run_agent()

    assert result["evidence_sufficient"] is False

    assert result["retrieved_chunks"] == [
        local_chunk,
        external_chunk,
        web_chunk,
    ]

    assert result["external_search_error"] == ""

    assert result["web_search_error"] == ""

    assert "insufficient" in result["answer"]

    assert "requests failed" not in result["answer"]

    assert result["citations"] == []

    assert mocks.evaluator.invoke.call_count == 3

    mocks.llm.invoke.assert_not_called()


def test_no_evidence_from_any_source(
    services,
    configure_llm,
):

    services.local.return_value = []

    services.external.return_value = []

    services.web.return_value = []

    mocks = configure_llm(
        assessments=[],
    )

    result = run_agent()

    assert result["retrieved_chunks"] == []

    assert result["external_chunks"] == []

    assert result["web_chunks"] == []

    assert result["evidence_sufficient"] is False

    assert result["citations"] == []

    assert result["external_search_performed"] is True

    assert result["web_search_performed"] is True

    mocks.evaluator.invoke.assert_not_called()

    mocks.llm.invoke.assert_not_called()

    assert mocks.planner.invoke.call_count == 2


# ============================================================
# ANSWER AND INPUT VALIDATION
# ============================================================


def test_invalid_citation_rejected(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[True],
        answer="Simulated invalid citation [S999].",
    )

    with pytest.raises(ValueError):
        run_agent()


def test_missing_citations_rejected(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[True],
        answer="An answer without citations.",
    )

    with pytest.raises(ValueError):
        run_agent()


def test_empty_generated_answer_rejected(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[True],
        answer="   ",
    )

    with pytest.raises(
        ValueError,
        match="Generated answer is empty",
    ):
        run_agent()


def test_non_text_answer_rejected(
    services,
    configure_llm,
):

    mocks = configure_llm(
        assessments=[True],
    )

    mocks.llm.invoke.return_value = SimpleNamespace(
        content=[{"type": "text", "text": "Answer"}]
    )

    with pytest.raises(
        ValueError,
        match="Expected a text response",
    ):
        run_agent()


def test_empty_question_rejected(
    services,
    configure_llm,
):

    mocks = configure_llm(
        assessments=[],
    )

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        run_agent(question="   ")

    services.local.assert_not_called()

    services.external.assert_not_called()

    services.web.assert_not_called()

    mocks.router.invoke.assert_not_called()


def test_invalid_external_query_rejected(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[False],
        external_query="What causes liver fibrosis?",
    )

    with pytest.raises(ValueError):
        run_agent()

    services.external.assert_not_called()

    services.web.assert_not_called()


def test_invalid_web_query_rejected(
    services,
    configure_llm,
):

    configure_llm(
        assessments=[False],
        web_query="(liver fibrosis",
    )

    with pytest.raises(ValueError):
        run_agent()

    services.external.assert_called_once()

    services.web.assert_not_called()