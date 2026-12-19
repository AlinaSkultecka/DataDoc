"""Access control for article and statistics endpoints."""

from unittest.mock import Mock

import pytest

from backend.api.routers import articles, statistics
from backend.security.cookies import SESSION_COOKIE_NAME
from backend.security.tokens import generate_session_token


ENDPOINTS = [
    ("/api/v1/articles", articles, "list_articles"),
    ("/api/v1/articles/PMC100", articles, "get_article_details"),
    ("/api/v1/statistics", statistics, "get_statistics"),
]


@pytest.fixture(params=ENDPOINTS)
def protected_endpoint(request, monkeypatch):
    url, module, name = request.param
    if name == "list_articles":
        result = dict(items=[], total=0, page=1, page_size=20, total_pages=0)
    elif name == "get_article_details":
        result = dict(pmcid="PMC100", url="https://pmc.ncbi.nlm.nih.gov/articles/PMC100/",
                      status="indexed", chunk_count=0,
                      created_at="2026-01-01T00:00:00Z", updated_at="2026-01-01T00:00:00Z")
    else:
        result = dict(total_articles=0, articles_by_status={}, namespace="test",
                      registered_chunks=0, pinecone_vectors=0, vector_count_matches=True)
    service = Mock(return_value=result)
    monkeypatch.setattr(module, name, service)
    return url, service


def test_anonymous_rejected(anonymous_client, protected_endpoint):
    url, service = protected_endpoint
    response = anonymous_client.get(url)
    assert response.status_code == 401
    assert response.headers["Cache-Control"] == "no-store"
    service.assert_not_called()


def test_invalid_session_rejected(anonymous_client, api_session_lookup, protected_endpoint):
    url, service = protected_endpoint
    anonymous_client.cookies.set(SESSION_COOKIE_NAME, generate_session_token())
    api_session_lookup.return_value = None
    assert anonymous_client.get(url).status_code == 401
    service.assert_not_called()


def test_user_allowed(authenticated_client, protected_endpoint):
    url, service = protected_endpoint
    authenticated_client.headers.pop("Origin", None)
    assert authenticated_client.get(url).status_code == 200
    service.assert_called_once()


def test_admin_allowed(admin_client, protected_endpoint):
    url, service = protected_endpoint
    assert admin_client.get(url).status_code == 200
    service.assert_called_once()


def test_openapi_documents_401(api_app, protected_endpoint):
    url, _ = protected_endpoint
    path = url.replace("PMC100", "{pmcid}")
    assert "401" in api_app.openapi()["paths"][path]["get"]["responses"]
