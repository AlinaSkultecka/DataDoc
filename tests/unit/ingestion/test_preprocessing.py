import pytest
from langchain_core.documents import Document
from backend.ingestion.preprocessing import remove_references

@pytest.mark.parametrize("ratio", [0,1,-1])
def test_invalid_ratio(ratio):
    with pytest.raises(ValueError):
        remove_references([], ratio)

def test_empty():
    assert remove_references([]) == []
    docs = [Document(page_content="")]
    assert remove_references(docs) == docs

@pytest.mark.parametrize("heading", ["References", "Bibliography", "Literature Cited"])
def test_trailing_references(heading):
    text = "Scientific evidence. " * 30
    docs = [Document(page_content=text + "\n" + heading + "\nCitation", metadata={"page":0}), Document(page_content="More citations")]
    result = remove_references(docs)
    assert len(result) == 1
    assert result[0].page_content == text.strip()
    assert result[0].metadata == {"page":0}
    assert heading in docs[0].page_content

def test_guard():
    docs = [Document(page_content="Short\nReferences\n" + "x"*100)]
    assert remove_references(docs) == docs

def test_inline_reference_not_heading():
    docs = [Document(page_content="References are discussed here.")]
    assert remove_references(docs) == docs
