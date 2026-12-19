import pytest
from unittest.mock import Mock
from langchain_core.documents import Document
from backend.rag import embeddings as m

@pytest.fixture
def model(monkeypatch):
    client = Mock()
    monkeypatch.setattr(m, "get_embedding_model", lambda: client)
    monkeypatch.setattr(m, "OPENAI_EMBEDDING_DIMENSIONS", 2)
    return client

def test_query(model):
    model.embed_query.return_value = [0.1,0.2]
    assert m.embed_query("question") == [0.1,0.2]
    model.embed_query.assert_called_once_with("question")

def test_invalid_query(model):
    with pytest.raises(ValueError): m.embed_query(" ")
    model.embed_query.assert_not_called()

@pytest.mark.parametrize("texts,batch", [(["x"],0), ([" "],1)])
def test_invalid_documents(model,texts,batch):
    with pytest.raises(ValueError): m.embed_documents([Document(page_content=t) for t in texts],batch)
    model.embed_documents.assert_not_called()

def test_empty(model):
    assert m.embed_documents([]) == []
    model.embed_documents.assert_not_called()

@pytest.mark.parametrize("vectors,error", [([],"count"), ([[1]],"dimension")])
def test_invalid_vectors(model,vectors,error):
    model.embed_documents.return_value = vectors
    with pytest.raises(RuntimeError,match=error): m.embed_documents([Document(page_content="x")])

def test_documents(model):
    model.embed_documents.return_value = [[1,2],[3,4]]
    assert m.embed_documents([Document(page_content="a"),Document(page_content="b")],1) == [[1,2],[3,4]]
    model.embed_documents.assert_called_once_with(["a","b"],chunk_size=1)
