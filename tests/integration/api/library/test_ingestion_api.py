from unittest.mock import Mock
import pytest
from backend.api.routers import ingestion
from backend.api.services.ingestion_service import IngestionBusyError

@pytest.fixture
def client(admin_client):
    return admin_client

@pytest.mark.parametrize("path,body", [
    ("article", {"pmcid": "bad"}), ("article", {"pmcid": "PMC" + "1"*28}),
    ("article", {"pmcid": "PMC1", "namespace": "other"}),
    ("batch", {"pmcids": []}), ("batch", {"pmcids": ["PMC1"]*21}),
    ("batch", {"pmcids": ["PMC1", "bad"]}),
    ("topic", {"query": "  "}), ("topic", {"query": "x"*501}),
    ("topic", {"query": "fibrosis", "retmax": 11}),
    ("topic", {"query": "fibrosis", "retmax": True}),
])
def test_invalid_requests(monkeypatch, path, body, client):
    service = Mock()
    for name in ("ingest_single", "ingest_batch", "ingest_topic"):
        monkeypatch.setattr(ingestion, name, service)
    assert client.post(f"/api/v1/ingestion/{path}", json=body).status_code == 422
    service.assert_not_called()


def test_single(monkeypatch, client):
    service = Mock(return_value=dict(pmcid="PMC1", status="skipped", chunk_count=5, namespace="test"))
    monkeypatch.setattr(ingestion, "ingest_single", service)
    response = client.post("/api/v1/ingestion/article", json={"pmcid": " pmc1 "})
    assert response.status_code == 200
    assert response.json()["status"] == "skipped"
    service.assert_called_once_with("PMC1")


@pytest.mark.parametrize("path,name,body,args", [
    ("batch", "ingest_batch", {"pmcids": ["PMC1", " pmc1 "]}, (["PMC1"],)),
    ("topic", "ingest_topic", {"query": " fibrosis "}, ("fibrosis", 5)),
])
def test_batch_topic(monkeypatch, path, name, body, args, client):
    service = Mock(return_value=dict(total=0, indexed=0, skipped=0, failed=0, chunks_indexed=0, namespace="test", articles=[]))
    monkeypatch.setattr(ingestion, name, service)
    assert client.post(f"/api/v1/ingestion/{path}", json=body).status_code == 200
    service.assert_called_once_with(*args)


@pytest.mark.parametrize("error,status", [(RuntimeError("secret"),500), (IngestionBusyError("secret"),409)])
def test_errors(monkeypatch, error, status, client):
    monkeypatch.setattr(ingestion, "ingest_single", Mock(side_effect=error))
    response = client.post("/api/v1/ingestion/article", json={"pmcid":"PMC1"})
    assert response.status_code == status
    assert "secret" not in response.text
