import pytest
import pandas as pd

from unittest.mock import patch

from backend.agent.exceptions import ResearchProviderError

from backend.agent.external_research import (
    retrieve_pmc_evidence,
)

from backend.agent.nodes import (
    retrieve_external_documents,
    combine_evidence,
    reassess_evidence,
    retrieve_web_documents,
    combine_web_evidence,
    assess_final_evidence,
    insufficient_evidence,
)

from backend.agent.graph import (
    route_after_reassessment,
    route_after_final_assessment,
)


@pytest.fixture
def local_chunk():
    """Provide simulated local scientific evidence."""

    return {
        "id": "PMC100_0",
        "pmcid": "PMC100",
        "text": "Local scientific evidence.",
        "score": 0.85,
        "page": 1,
        "source": (
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC100/"
        ),
        "metadata": {
            "source_type": "local_full_text",
        },
    }


@pytest.fixture
def article_metadata():
    """Provide simulated PMC article metadata."""

    return pd.DataFrame([
        {
            "pmcid": "PMC200",
            "title": "First research article",
            "pubdate": "2025",
        },
        {
            "pmcid": "PMC300",
            "title": "Second research article",
            "pubdate": "2025",
        },
        {
            "pmcid": "PMC400",
            "title": "Third research article",
            "pubdate": "2025",
        },
    ])


def test_external_provider_failure(local_chunk):

    state = {
        "question": "What causes liver fibrosis?",
        "external_query": "liver fibrosis",
        "retrieved_chunks": [local_chunk],
    }

    with patch(
        "backend.agent.nodes.search_external_articles",
        side_effect=ResearchProviderError(
            provider="pmc",
            message="Research request timed out",
        ),
    ):
        result = retrieve_external_documents(state)

    assert result["external_chunks"] == []

    assert result["external_search_performed"] is True

    assert "pmc" in result["external_search_error"]

    assert "timed out" in result["external_search_error"]


def test_local_evidence_preserved(local_chunk):

    state = {
        "retrieved_chunks": [local_chunk],
        "external_chunks": [],
        "external_search_error": "pmc: Request failed",
    }

    result = combine_evidence(state)

    assert result["retrieved_chunks"] == [local_chunk]


def test_external_failure_triggers_web_fallback():

    state = {
        "external_chunks": [],
        "external_search_error": "pmc: Request failed",
        "evidence_reason": "Local evidence insufficient.",
    }

    result = reassess_evidence(state)

    assert result["evidence_sufficient"] is False

    assert "could not be completed" in (
        result["evidence_reason"]
    )

    assert route_after_reassessment(result) == (
        "generate_web_query"
    )


def test_empty_external_results_are_not_failure():

    state = {
        "external_chunks": [],
        "external_search_error": "",
        "evidence_reason": "Local evidence insufficient.",
    }

    result = reassess_evidence(state)

    assert result["evidence_sufficient"] is False

    assert "no additional evidence" in (
        result["evidence_reason"]
    )


def test_web_provider_failure(local_chunk):

    state = {
        "question": "What causes liver fibrosis?",
        "web_query": "liver fibrosis research",
        "retrieved_chunks": [local_chunk],
    }

    with patch(
        "backend.agent.nodes.search_web_articles",
        side_effect=ResearchProviderError(
            provider="serpapi",
            message="Search request timed out",
        ),
    ):
        result = retrieve_web_documents(state)

    assert result["web_chunks"] == []

    assert result["web_search_performed"] is True

    assert "serpapi" in result["web_search_error"]


def test_web_failure_preserves_evidence(local_chunk):

    state = {
        "retrieved_chunks": [local_chunk],
        "web_chunks": [],
        "web_search_error": "serpapi: Request failed",
    }

    result = combine_web_evidence(state)

    assert result["retrieved_chunks"] == [local_chunk]


def test_final_failure_triggers_safe_response():

    state = {
        "web_chunks": [],
        "web_search_error": "serpapi: Request failed",
        "evidence_reason": "Evidence insufficient.",
    }

    result = assess_final_evidence(state)

    assert result["evidence_sufficient"] is False

    assert route_after_final_assessment(result) == (
        "insufficient_evidence"
    )


def test_safe_response_explains_provider_failure():

    state = {
        "external_search_error": "pmc: Request failed",
        "web_search_error": "serpapi: Request failed",
    }

    result = insufficient_evidence(state)

    assert "insufficient" in result["answer"]

    assert "requests failed" in result["answer"]

    assert result["citations"] == []


def test_normal_insufficient_evidence_response():

    result = insufficient_evidence({})

    assert "insufficient" in result["answer"]

    assert "requests failed" not in result["answer"]

    assert result["citations"] == []


def test_partial_abstract_failure(article_metadata):

    errors = []

    with patch(
        "backend.agent.external_research.pmc_esummary",
        return_value=article_metadata,
    ):
        with patch(
            "backend.agent.external_research.fetch_pmc_abstract",
            side_effect=[
                "First scientific abstract.",
                ResearchProviderError(
                    provider="pmc",
                    message="Research request timed out",
                ),
                "Third scientific abstract.",
            ],
        ):
            evidence = retrieve_pmc_evidence(
                pmcids=[
                    "PMC200",
                    "PMC300",
                    "PMC400",
                ],
                max_articles=3,
                errors=errors,
            )

    assert len(evidence) == 2

    assert [
        chunk["pmcid"]
        for chunk in evidence
    ] == [
        "PMC200",
        "PMC400",
    ]

    assert len(errors) == 1

    assert "PMC300" in errors[0]


def test_all_abstract_requests_fail(article_metadata):

    with patch(
        "backend.agent.external_research.pmc_esummary",
        return_value=article_metadata,
    ):
        with patch(
            "backend.agent.external_research.fetch_pmc_abstract",
            side_effect=ResearchProviderError(
                provider="pmc",
                message="Research request timed out",
            ),
        ):
            with pytest.raises(ResearchProviderError):
                retrieve_pmc_evidence(
                    pmcids=[
                        "PMC200",
                        "PMC300",
                        "PMC400",
                    ],
                )


def test_partial_failure_still_assesses_evidence():

    state = {
        "external_chunks": [
            {
                "pmcid": "PMC200",
                "text": "Additional scientific evidence.",
            }
        ],
        "external_search_error": "PMC300: Request failed",
    }

    with patch(
        "backend.agent.nodes.assess_evidence",
        return_value={
            "evidence_sufficient": True,
            "evidence_reason": "Evidence is sufficient.",
        },
    ) as mock_assess:

        result = reassess_evidence(state)

    mock_assess.assert_called_once_with(state)

    assert result["evidence_sufficient"] is True

    assert route_after_reassessment(result) == (
        "generate_answer"
    )


def test_web_research_recovers_after_pmc_failure(
    local_chunk,
):

    web_chunk = {
        "pmcid": "PMC200",
        "text": "Additional scientific evidence.",
    }

    state = {
        "question": "What causes liver fibrosis?",
        "web_query": "liver fibrosis research",
        "retrieved_chunks": [local_chunk],
        "external_search_error": "pmc: Request failed",
    }

    with patch(
        "backend.agent.nodes.search_web_articles",
        return_value=[web_chunk],
    ):
        state.update(
            retrieve_web_documents(state)
        )

    state.update(
        combine_web_evidence(state)
    )

    assert state["web_search_error"] == ""

    assert state["retrieved_chunks"] == [
        local_chunk,
        web_chunk,
    ]

    with patch(
        "backend.agent.nodes.assess_evidence",
        return_value={
            "evidence_sufficient": True,
            "evidence_reason": "Evidence is sufficient.",
        },
    ):
        result = assess_final_evidence(state)

    assert route_after_final_assessment(result) == (
        "generate_answer"
    )