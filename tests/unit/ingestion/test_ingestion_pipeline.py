from unittest.mock import Mock
from types import SimpleNamespace
import pytest
from backend.ingestion import pipeline


@pytest.fixture
def deps(monkeypatch):
    mocks = dict(get_pinecone_namespace=Mock(return_value="test"), is_article_indexed=Mock(return_value=False), get_article=Mock(return_value=SimpleNamespace(chunk_count=5)), ingest_article=Mock(return_value=["document"]), embed_documents=Mock(return_value=[[0.1]]), upsert_documents=Mock(return_value=1), update_article_status=Mock(), register_article=Mock(), pmc_esearch=Mock(return_value=["1","2"]))
    for name, mock in mocks.items():
        monkeypatch.setattr(pipeline, name, mock)
    return mocks


def test_success(deps):
    assert pipeline.index_article(" pmc1 ")["status"] == "indexed"
    deps["update_article_status"].assert_called_once_with("PMC1", status="indexed", chunk_count=1, namespace="test")


def test_skip(deps):
    deps["is_article_indexed"].return_value = True
    assert pipeline.index_article("PMC1")["chunk_count"] == 5
    deps["ingest_article"].assert_not_called()


def test_empty(deps):
    deps["ingest_article"].return_value = []
    assert pipeline.index_article("PMC1")["status"] == "failed"
    deps["embed_documents"].assert_not_called()


def test_incomplete_upsert(deps):
    deps["upsert_documents"].return_value = 0
    with pytest.raises(RuntimeError, match="Incomplete"):
        pipeline.index_article("PMC1")
    assert deps["update_article_status"].call_args.kwargs["status"] == "failed"


def test_batch_partial_failure(deps):
    deps["embed_documents"].side_effect = [RuntimeError("failure"), [[0.1]]]
    result = pipeline.index_articles(["PMC1","PMC2"])
    assert (result["failed"],result["indexed"],result["chunks_indexed"]) == (1,1,1)


def test_topic(deps):
    result = pipeline.index_research_topic("fibrosis", retmax=2)
    assert result["indexed"] == 2
    deps["pmc_esearch"].assert_called_once_with("fibrosis", retmax=2)
    assert deps["register_article"].call_count == 2


@pytest.mark.parametrize("query,retmax", [(" ",5),("fibrosis",0)])
def test_invalid_topic(deps, query, retmax):
    with pytest.raises(ValueError):
        pipeline.index_research_topic(query, retmax)
    deps["pmc_esearch"].assert_not_called()
