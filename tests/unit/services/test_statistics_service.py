from unittest.mock import MagicMock, Mock
import pytest
from backend.api.services import statistics_service as service


@pytest.mark.parametrize("vectors,match", [(510,True),(480,False),(None,None)])
def test_statistics(monkeypatch, vectors, match):
    factory = MagicMock()
    session = factory.return_value.__enter__.return_value
    session.execute.return_value = [("indexed",6,510),("failed",1,99)]
    monkeypatch.setattr(service, "SessionLocal", factory)
    monkeypatch.setattr(service, "get_pinecone_namespace", lambda: "test")
    provider = Mock(return_value=vectors) if vectors is not None else Mock(side_effect=RuntimeError)
    monkeypatch.setattr(service, "get_namespace_count", provider)
    result = service.get_statistics()
    assert result.total_articles == 7
    assert result.registered_chunks == 510
    assert result.articles_by_status["processed"] == 0
    assert result.vector_count_matches is match
    assert result.pinecone_vectors == vectors
    provider.assert_called_once_with("test")
    assert "test" in session.execute.call_args.args[0].compile().params.values()


def test_empty(monkeypatch):
    factory = MagicMock()
    factory.return_value.__enter__.return_value.execute.return_value = []
    monkeypatch.setattr(service, "SessionLocal", factory)
    monkeypatch.setattr(service, "get_pinecone_namespace", lambda: "test")
    monkeypatch.setattr(service, "get_namespace_count", lambda namespace: 0)
    result = service.get_statistics()
    assert result.total_articles == result.registered_chunks == 0
    assert result.vector_count_matches is True
