import pytest
from types import SimpleNamespace
from unittest.mock import Mock
from langchain_core.documents import Document
from backend.rag import vector_store as m

@pytest.fixture
def index(monkeypatch):
    obj = Mock()
    monkeypatch.setattr(m,"get_index",lambda:obj)
    monkeypatch.setattr(m,"validate_index",Mock())
    monkeypatch.setattr(m,"get_pinecone_namespace",lambda:"test")
    monkeypatch.setattr(m,"OPENAI_EMBEDDING_DIMENSIONS",2)
    return obj

def test_namespace(index):
    index.describe_index_stats.return_value = SimpleNamespace(namespaces={"test":SimpleNamespace(vector_count=3)})
    assert m.get_namespace_count() == 3
    assert m.get_namespace_count("missing") == 0

def test_upsert(index):
    docs = [Document(page_content="text",metadata={"pmcid":"PMC1","chunk_index":i}) for i in range(2)]
    index.upsert.return_value = SimpleNamespace(upserted_count=1)
    assert m.upsert_documents(docs,[[1,2],[3,4]],batch_size=1) == 2
    assert index.upsert.call_count == 2
    assert index.upsert.call_args_list[0].kwargs == {"vectors":[{"id":"PMC1_0","values":[1,2],"metadata":{"pmcid":"PMC1","chunk_index":0,"text":"text"}}],"namespace":"test"}
    assert "text" not in docs[0].metadata

def test_incomplete(index):
    index.upsert.return_value = SimpleNamespace(upserted_count=0)
    with pytest.raises(RuntimeError,match="Incomplete"):
        m.upsert_documents([Document(page_content="x",metadata={"pmcid":"PMC1","chunk_index":0})],[[1,2]])

@pytest.mark.parametrize("vectors,batch", [([],1),([[1]],1),([[1,2]],0)])
def test_invalid(index,vectors,batch):
    with pytest.raises(ValueError): m.upsert_documents([Document(page_content="x")],vectors,batch)
    index.upsert.assert_not_called()

def test_empty(index):
    assert m.upsert_documents([],[]) == 0
    index.upsert.assert_not_called()

@pytest.mark.parametrize("ready,dimension,metric,error", [(False,2,"cosine",RuntimeError),(True,3,"cosine",ValueError),(True,2,"dotproduct",ValueError),(True,2,"cosine",None)])
def test_validate(monkeypatch,ready,dimension,metric,error):
    client = Mock()
    client.describe_index.return_value = SimpleNamespace(status={"ready":ready},dimension=dimension,metric=metric)
    monkeypatch.setattr(m,"get_pinecone_client",lambda:client)
    monkeypatch.setattr(m,"get_pinecone_index_name",lambda:"test")
    monkeypatch.setattr(m,"OPENAI_EMBEDDING_DIMENSIONS",2)
    if error:
        with pytest.raises(error): m.validate_index()
    else: m.validate_index()
