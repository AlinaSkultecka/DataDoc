from unittest.mock import Mock
import pytest
from backend.api.services import ingestion_service as service


@pytest.fixture(autouse=True)
def namespace(monkeypatch):
    monkeypatch.setattr(service, "get_pinecone_namespace", lambda: "test")


def test_single(monkeypatch):
    pipeline = Mock(return_value=dict(pmcid="PMC1", status="skipped", chunk_count=5, namespace="test"))
    monkeypatch.setattr(service, "index_article", pipeline)
    assert service.ingest_single("PMC1").chunk_count == 5
    pipeline.assert_called_once_with("PMC1", namespace="test")


@pytest.mark.parametrize("name", ["index_articles", "index_research_topic"])
def test_batch_sanitizes_errors(monkeypatch, name):
    pipeline = Mock(return_value=dict(total=1, indexed=0, skipped=0, failed=1, chunks_indexed=0, namespace="test", articles=[dict(pmcid="PMC1", status="failed", error="secret", namespace="test")]))
    monkeypatch.setattr(service, name, pipeline)
    result = service.ingest_batch(["PMC1"]) if name == "index_articles" else service.ingest_topic("fibrosis", 5)
    assert result.failed == 1
    assert result.articles[0].chunk_count == 0
    assert "secret" not in result.model_dump_json()


def test_busy(monkeypatch):
    pipeline = Mock()
    monkeypatch.setattr(service, "index_article", pipeline)
    with service._ingestion_lock:
        with pytest.raises(service.IngestionBusyError):
            service.ingest_single("PMC1")
    pipeline.assert_not_called()


def test_lock_released_after_error(monkeypatch):
    monkeypatch.setattr(service, "index_article", Mock(side_effect=RuntimeError))
    with pytest.raises(RuntimeError):
        service.ingest_single("PMC1")
    assert not service._ingestion_lock.locked()
