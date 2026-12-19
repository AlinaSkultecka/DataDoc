from types import SimpleNamespace
from unittest.mock import Mock
from backend.ingestion import cleanup as m

def test_cleanup(monkeypatch,tmp_path):
    raw = tmp_path / "raw"
    raw.mkdir()
    pdf = raw / "PMC1.pdf"
    pdf.write_bytes(b"test")
    unsafe = tmp_path / "PMC3.pdf"
    unsafe.write_bytes(b"test")
    articles = [SimpleNamespace(pmcid="PMC1",pdf_path="raw/PMC1.pdf"),SimpleNamespace(pmcid="PMC2",pdf_path="raw/PMC2.pdf"),SimpleNamespace(pmcid="PMC3",pdf_path="PMC3.pdf")]
    monkeypatch.setattr(m,"BASE_DIR",tmp_path)
    monkeypatch.setattr(m,"PDF_DIR",raw)
    monkeypatch.setattr(m,"get_expired_pdfs",lambda days:articles)
    clear = Mock()
    monkeypatch.setattr(m,"clear_pdf_path",clear)
    assert m.cleanup_expired_pdfs(30) == {"eligible":3,"deleted":0,"missing":1,"skipped":1,"failed":0}
    assert pdf.exists()
    clear.assert_not_called()
    assert m.cleanup_expired_pdfs(30,False) == {"eligible":3,"deleted":1,"missing":1,"skipped":1,"failed":0}
    assert not pdf.exists() and unsafe.exists()
    assert [c.args for c in clear.call_args_list] == [("PMC1",),("PMC2",)]
