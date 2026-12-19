import pytest
from unittest.mock import Mock
from backend.api.routers import statistics

@pytest.fixture
def client(authenticated_client):
    """Use a valid mocked authentication session."""
    return authenticated_client


def test_statistics(monkeypatch, client):
    monkeypatch.setattr(statistics, "get_statistics", Mock(return_value=dict(total_articles=0, articles_by_status={}, namespace="test", registered_chunks=0, pinecone_vectors=0, vector_count_matches=True)))
    assert client.get("/api/v1/statistics").json()["vector_count_matches"] is True


def test_failure(monkeypatch, client):
    monkeypatch.setattr(statistics, "get_statistics", Mock(side_effect=RuntimeError("secret")))
    response = client.get("/api/v1/statistics")
    assert response.status_code == 500
    assert "secret" not in response.text
