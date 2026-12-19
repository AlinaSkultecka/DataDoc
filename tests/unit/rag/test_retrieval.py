import pytest
from types import SimpleNamespace
from unittest.mock import Mock
from backend.rag import retrieval as m

@pytest.mark.parametrize("query,k,pmcid", [(" ",5,None),("x",0,None),("x",5,"bad")])
def test_invalid(monkeypatch,query,k,pmcid):
    embed = Mock()
    monkeypatch.setattr(m,"embed_query",embed)
    with pytest.raises(ValueError): m.semantic_search(query,k,pmcid)
    embed.assert_not_called()

def test_semantic(monkeypatch):
    index = Mock()
    index.query.return_value = SimpleNamespace(matches=[SimpleNamespace(id="a",score=.9,metadata={"text":"evidence","pmcid":"PMC1","page":0}),SimpleNamespace(id="b",score=.5,metadata=None)])
    monkeypatch.setattr(m,"get_index",lambda:index)
    monkeypatch.setattr(m,"embed_query",lambda q:[1,2])
    monkeypatch.setattr(m,"get_pinecone_namespace",lambda:"test")
    result = m.semantic_search("x",pmcid=" pmc1 ")
    index.query.assert_called_once_with(vector=[1,2],top_k=5,namespace="test",filter={"pmcid":{"$eq":"PMC1"}},include_metadata=True,include_values=False)
    assert result[0]["text"] == "evidence"
    assert result[1]["metadata"] == {}

@pytest.mark.parametrize("kwargs", [{"top_k":0},{"candidate_k":1},{"max_per_article":0}])
def test_diversified_invalid(kwargs):
    with pytest.raises(ValueError): m.diversified_search("x",**kwargs)

def test_diversified(monkeypatch):
    search = Mock(return_value=[])
    monkeypatch.setattr(m,"semantic_search",search)
    assert m.diversified_search("x",namespace="test") == []
    search.assert_called_once_with(query="x",top_k=20,namespace="test")
    search.reset_mock()
    assert m.diversified_search("x",pmcid="PMC1") == []
    search.assert_called_once_with(query="x",top_k=5,pmcid="PMC1",namespace=None)
