
"""Authorization tests for scientific research endpoints."""

from unittest.mock import Mock

import pytest

from backend.api.routers import research as research_router

from backend.api.schemas.research import (
    ResearchResponse,
    ResearchTrace,
)

from backend.security.cookies import SESSION_COOKIE_NAME
from backend.security.tokens import generate_session_token


RESEARCH_URL = "/api/v1/research"

PAYLOAD = {
    "question": "What is liver fibrosis?",
}


@pytest.fixture
def mock_research(monkeypatch):
    """Replace the expensive scientific research workflow."""

    service = Mock(
        return_value=ResearchResponse(
            question=PAYLOAD["question"],
            answer="Simulated scientific answer [S1].",
            evidence_sufficient=True,
            research=ResearchTrace(
                strategy="semantic",
                retrieved_chunk_count=1,
            ),
        )
    )

    monkeypatch.setattr(
        research_router,
        "run_research",
        service,
    )

    return service


def test_anonymous_research_is_rejected(
    anonymous_client,
    mock_research,
):
    response = anonymous_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Authentication required."
    )

    mock_research.assert_not_called()


def test_authenticated_user_can_execute_research(
    authenticated_client,
    mock_research,
):
    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 200

    mock_research.assert_called_once_with(
        PAYLOAD["question"],
    )


def test_administrator_can_execute_research(
    admin_client,
    mock_research,
):
    response = admin_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 200

    mock_research.assert_called_once_with(
        PAYLOAD["question"],
    )


def test_invalid_session_is_rejected(
    anonymous_client,
    api_session_lookup,
    mock_research,
):
    token = generate_session_token()

    anonymous_client.cookies.set(
        SESSION_COOKIE_NAME,
        token,
    )

    api_session_lookup.return_value = None

    response = anonymous_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid or expired session."
    )

    mock_research.assert_not_called()


def test_untrusted_origin_is_rejected(
    authenticated_client,
    mock_research,
):
    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
        headers={
            "Origin": "https://untrusted.example.com",
        },
    )

    assert response.status_code == 403

    mock_research.assert_not_called()


def test_missing_origin_is_rejected(
    authenticated_client,
    mock_research,
):
    authenticated_client.headers.pop(
        "Origin",
        None,
    )

    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 403

    mock_research.assert_not_called()


def test_untrusted_origin_prevents_session_lookup(
    authenticated_client,
    api_session_lookup,
    mock_research,
):
    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
        headers={
            "Origin": "https://untrusted.example.com",
        },
    )

    assert response.status_code == 403

    api_session_lookup.assert_not_called()
    mock_research.assert_not_called()


def test_research_commits_session_activity(
    authenticated_client,
    api_db,
    mock_research,
):
    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 200

    api_db.commit.assert_called_once()


def test_database_session_is_closed(
    authenticated_client,
    api_db,
    mock_research,
):
    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 200

    api_db.close.assert_called_once()


def test_database_failure_prevents_research(
    authenticated_client,
    api_db,
    mock_research,
):
    api_db.commit.side_effect = RuntimeError(
        "Sensitive database failure"
    )

    response = authenticated_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 500

    assert (
        "Sensitive database failure"
        not in response.text
    )

    api_db.rollback.assert_called_once()
    api_db.close.assert_called_once()

    mock_research.assert_not_called()


def test_unauthorized_response_is_not_cached(
    anonymous_client,
    mock_research,
):
    response = anonymous_client.post(
        RESEARCH_URL,
        json=PAYLOAD,
    )

    assert response.status_code == 401

    assert response.headers["Cache-Control"] == (
        "no-store"
    )

    mock_research.assert_not_called()


@pytest.mark.parametrize(
    "status_code",
    ["401", "403"],
)
def test_openapi_documents_authorization_errors(
    api_app,
    status_code,
):
    operation = api_app.openapi()[
        "paths"
    ][RESEARCH_URL]["post"]

    assert status_code in operation["responses"]
