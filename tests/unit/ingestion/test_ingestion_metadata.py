from unittest.mock import MagicMock, Mock

import pytest

from langchain_core.documents import Document

from backend.core.models import Article
from backend.ingestion import metadata
from backend.ingestion import ingestion


@pytest.fixture
def article():

    return Article(
        pmcid="PMC100",
        title=None,
        doi=None,
        status="discovered",
        chunk_count=0,
    )


@pytest.fixture
def session(monkeypatch, article):

    factory = MagicMock()

    session = (
        factory.return_value
        .__enter__.return_value
    )

    session.get.return_value = article

    monkeypatch.setattr(
        metadata,
        "SessionLocal",
        factory,
    )

    return session


@pytest.fixture
def enrichment(monkeypatch):

    service = Mock(
        return_value={
            "updated": 1,
            "failed": 0,
            "unavailable": 0,
        }
    )

    monkeypatch.setattr(
        metadata,
        "enrich_article_metadata",
        service,
    )

    return service


def test_enrich_missing_metadata(
    session,
    enrichment,
):

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is True

    enrichment.assert_called_once_with(
        pmcids=["PMC100"],
        dry_run=False,
    )


def test_skip_complete_metadata(
    session,
    article,
    enrichment,
):

    article.title = "Existing publication"
    article.doi = "10.0000/existing"

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is True

    enrichment.assert_not_called()


def test_metadata_provider_failure(
    session,
    enrichment,
):

    enrichment.return_value = {
        "updated": 0,
        "failed": 1,
        "unavailable": 0,
    }

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is False


def test_metadata_unavailable(
    session,
    enrichment,
):

    enrichment.return_value = {
        "updated": 0,
        "failed": 0,
        "unavailable": 1,
    }

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is False


def test_metadata_unexpected_failure(
    session,
    enrichment,
):

    enrichment.side_effect = RuntimeError(
        "Unexpected provider failure"
    )

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is False


def test_missing_article(
    session,
    enrichment,
):

    session.get.return_value = None

    result = metadata.enrich_metadata_for_ingestion(
        "PMC100"
    )

    assert result is False

    enrichment.assert_not_called()


@pytest.fixture
def ingestion_dependencies(monkeypatch):

    file_path = (
        ingestion.BASE_DIR
        / "data"
        / "raw"
        / "PMC100.pdf"
    )

    documents = [
        Document(
            page_content="Simulated scientific evidence",
            metadata={"pmcid": "PMC100"},
        )
    ]

    dependencies = {
        "register_article": Mock(),
        "is_article_indexed": Mock(return_value=False),
        "enrich_metadata_for_ingestion": Mock(
            return_value=True
        ),
        "download_pdf": Mock(return_value=file_path),
        "extract_pdf_text": Mock(return_value=documents),
        "remove_references": Mock(return_value=documents),
        "chunk_documents": Mock(return_value=documents),
        "normalize_metadata": Mock(return_value=documents),
        "update_article_status": Mock(),
    }

    for name, dependency in dependencies.items():

        monkeypatch.setattr(
            ingestion,
            name,
            dependency,
        )

    return dependencies


def test_ingestion_enriches_metadata(
    ingestion_dependencies,
):

    result = ingestion.ingest_article(
        "PMC100",
        namespace="test-namespace",
    )

    assert len(result) == 1

    ingestion_dependencies[
        "enrich_metadata_for_ingestion"
    ].assert_called_once_with("PMC100")


def test_ingestion_continues_without_metadata(
    ingestion_dependencies,
):

    ingestion_dependencies[
        "enrich_metadata_for_ingestion"
    ].return_value = False

    result = ingestion.ingest_article(
        "PMC100",
        namespace="test-namespace",
    )

    assert len(result) == 1

    ingestion_dependencies[
        "download_pdf"
    ].assert_called_once_with("PMC100")

    ingestion_dependencies[
        "update_article_status"
    ].assert_any_call(
        "PMC100",
        "processed",
        chunk_count=1,
    )


def test_indexed_article_skips_enrichment(
    ingestion_dependencies,
):

    ingestion_dependencies[
        "is_article_indexed"
    ].return_value = True

    result = ingestion.ingest_article(
        "PMC100",
        namespace="test-namespace",
    )

    assert result == []

    ingestion_dependencies[
        "enrich_metadata_for_ingestion"
    ].assert_not_called()

    ingestion_dependencies[
        "download_pdf"
    ].assert_not_called()