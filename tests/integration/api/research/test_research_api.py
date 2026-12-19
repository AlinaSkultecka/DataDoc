
"""Tests for the scientific research API and research service."""

from unittest.mock import Mock

import pytest

from backend.api.routers import research as research_router

from backend.api.schemas.research import (
    ResearchResponse,
    ResearchTrace,
)

from backend.api.services import research_service

from backend.agent.citations import validate_citations


@pytest.fixture
def client(authenticated_client):
    """Authenticated client for research endpoint tests."""

    return authenticated_client


@pytest.fixture
def successful_response():
    """Create a simulated successful research response."""

    return ResearchResponse(
        question="What is liver fibrosis?",
        answer="Simulated scientific answer [S1].",
        evidence_sufficient=True,
        research=ResearchTrace(
            strategy="semantic",
            retrieved_chunk_count=1,
        ),
    )


# --------------------------------------------------
# Research API endpoint tests
# --------------------------------------------------


def test_research_endpoint(
    monkeypatch,
    successful_response,
    client,
):

    service = Mock(
        return_value=successful_response
    )

    monkeypatch.setattr(
        research_router,
        "run_research",
        service,
    )

    response = client.post(
        "/api/v1/research",
        json={
            "question": "What is liver fibrosis?",
        },
    )

    assert response.status_code == 200

    assert response.json()[
        "evidence_sufficient"
    ] is True

    service.assert_called_once_with(
        "What is liver fibrosis?"
    )


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"question": ""},
        {"question": "   "},
        {"question": "x" * 2001},
        {"question": None},
        {"question": 123},
    ],
)
def test_invalid_research_request(
    monkeypatch,
    payload,
    client,
):

    service = Mock()

    monkeypatch.setattr(
        research_router,
        "run_research",
        service,
    )

    response = client.post(
        "/api/v1/research",
        json=payload,
    )

    assert response.status_code == 422

    service.assert_not_called()


def test_research_endpoint_failure(
    monkeypatch,
    client,
):

    monkeypatch.setattr(
        research_router,
        "run_research",
        Mock(
            side_effect=RuntimeError(
                "Internal provider error"
            )
        ),
    )

    response = client.post(
        "/api/v1/research",
        json={
            "question": "What is liver fibrosis?",
        },
    )

    assert response.status_code == 500

    assert "Internal provider error" not in response.text


# --------------------------------------------------
# Research service tests
# --------------------------------------------------


def test_research_service_success(monkeypatch):

    chunks = [
        {
            "id": "PMC100_0",
            "pmcid": "PMC100",
            "score": 0.85,
            "text": "Simulated scientific evidence.",
            "page": 0,
            "source": (
                "https://pmc.ncbi.nlm.nih.gov/"
                "articles/PMC100/"
            ),
            "metadata": {
                "title": "Simulated publication",
                "author_names": ["Smith J"],
                "journal": "Simulated journal",
                "pubdate": "2025 Jan",
                "doi": "10.0000/test",
                "page_label": "1",
                "source_type": "local_full_text",
                "discovery_method": "local_retrieval",
            },
        }
    ]

    answer = "Simulated scientific answer [S1]."

    citations = validate_citations(
        answer=answer,
        chunks=chunks,
    )

    agent = Mock()

    agent.invoke.return_value = {
        "question": "What is liver fibrosis?",
        "answer": answer,
        "strategy": "semantic",
        "evidence_sufficient": True,
        "retrieved_chunks": chunks,
        "citations": citations,
    }

    monkeypatch.setattr(
        research_service,
        "research_agent",
        agent,
    )

    response = research_service.run_research(
        "What is liver fibrosis?"
    )

    assert response.answer == answer

    assert response.evidence_sufficient is True

    assert len(response.literature_sources) == 1

    source = response.literature_sources[0]

    assert source.pmcid == "PMC100"

    assert source.citation_ids == ["S1"]

    assert source.supporting_passages[0].text == (
        chunks[0]["text"]
    )

    assert response.research.strategy == "semantic"

    agent.invoke.assert_called_once_with({
        "question": "What is liver fibrosis?",
    })


def test_insufficient_evidence(monkeypatch):

    agent = Mock()

    agent.invoke.return_value = {
        "answer": "Insufficient scientific evidence.",
        "evidence_sufficient": False,
        "retrieved_chunks": [],
        "citations": [],
    }

    monkeypatch.setattr(
        research_service,
        "research_agent",
        agent,
    )

    response = research_service.run_research(
        "Example scientific question"
    )

    assert response.evidence_sufficient is False

    assert response.literature_sources == []


def test_provider_warnings(monkeypatch):

    agent = Mock()

    agent.invoke.return_value = {
        "answer": "Insufficient scientific evidence.",
        "evidence_sufficient": False,
        "retrieved_chunks": [],
        "citations": [],
        "external_search_performed": True,
        "web_search_performed": True,
        "external_search_error": "PMC timeout",
        "web_search_error": "SerpAPI timeout",
    }

    monkeypatch.setattr(
        research_service,
        "research_agent",
        agent,
    )

    response = research_service.run_research(
        "Example scientific question"
    )

    assert len(response.warnings) == 2

    assert response.research.external_search_performed

    assert response.research.web_search_performed


def test_empty_service_question():

    with pytest.raises(
        ValueError,
        match="Question cannot be empty",
    ):
        research_service.run_research("   ")
