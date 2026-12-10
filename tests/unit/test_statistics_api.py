from unittest.mock import Mock
from fastapi.testclient import TestClient
from src.api.main import create_app
from src.api.routers import statistics

client = TestClient(create_app())


def test_statistics(monkeypatch):
    monkeypatch.setattr(statistics, "get_statistics", Mock(return_value=dict(total_articles=0, articles_by_status={}, namespace="test", registered_chunks=0, pinecone_vectors=0, vector_count_matches=True)))
    assert client.get("/api/v1/statistics").json()["vector_count_matches"] is True


def test_failure(monkeypatch):
    monkeypatch.setattr(statistics, "get_statistics", Mock(side_effect=RuntimeError("secret")))
    response = client.get("/api/v1/statistics")
    assert response.status_code == 500
    assert "secret" not in response.text
