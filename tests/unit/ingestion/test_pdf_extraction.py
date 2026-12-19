from unittest.mock import Mock
import pytest
from backend.ingestion import ingestion


def test_page_metadata(monkeypatch,tmp_path):
    path = tmp_path / "PMC100.pdf"
    path.touch()
    reader = Mock()
    reader.pages = [Mock(extract_text=Mock(return_value=text)) for text in ("Evidence", " ", "More evidence")]
    reader.page_labels = ["i", "ii", "1"]
    monkeypatch.setattr(ingestion,"PdfReader",Mock(return_value=reader))
    pages = ingestion.extract_pdf_text(path)
    assert [p.page_content for p in pages] == ["Evidence","More evidence"]
    assert [p.metadata["page"] for p in pages] == [0,2]
    assert [p.metadata["page_label"] for p in pages] == ["i","1"]
    assert pages[1].metadata["total_pages"] == 3
    assert pages[0].metadata["pmcid"] == "PMC100"

def test_missing_pdf(tmp_path):
    with pytest.raises(FileNotFoundError):
        ingestion.extract_pdf_text(tmp_path / "missing.pdf")

def test_wrong_extension(tmp_path):
    path = tmp_path / "file.txt"
    path.touch()
    with pytest.raises(ValueError):
        ingestion.extract_pdf_text(path)
