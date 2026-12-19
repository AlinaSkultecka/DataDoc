from unittest.mock import MagicMock, Mock

import pandas as pd
import pytest

from backend.agent.exceptions import ResearchProviderError
from backend.core.models import Article
from backend.ingestion import metadata


@pytest.fixture
def article():

    return Article(
        pmcid="PMC100",
        title=None,
        doi=None,
        status="indexed",
        chunk_count=25,
        indexed_namespace="datadoc-v2-clean",
        pdf_path="data/raw/PMC100.pdf",
    )


@pytest.fixture
def write_session(monkeypatch, article):

    factory = MagicMock()

    session = (
        factory.return_value
        .begin.return_value
        .__enter__.return_value
    )

    session.get.return_value = article

    monkeypatch.setattr(
        metadata,
        "get_session_factory",
        factory,
    )

    return session


@pytest.fixture
def read_session(monkeypatch, article):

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
def provider(monkeypatch):

    provider = Mock(
        return_value=pd.DataFrame([
            {
                "pmc_id": "100",
                "pmcid": "PMC100",
                "title": "Scientific publication",
                "doi": "10.0000/test",
            }
        ])
    )

    monkeypatch.setattr(
        metadata,
        "pmc_esummary",
        provider,
    )

    return provider


def test_update_missing_metadata(
    write_session,
    article,
):

    changed = metadata.update_article_metadata(
        "PMC100",
        title="Scientific publication",
        doi="10.0000/test",
    )

    assert changed is True
    assert article.title == "Scientific publication"
    assert article.doi == "10.0000/test"

    write_session.flush.assert_called_once()


def test_preserve_existing_metadata(
    write_session,
    article,
):

    article.title = "Existing title"
    article.doi = "10.0000/existing"

    changed = metadata.update_article_metadata(
        "PMC100",
        title="Different title",
        doi="10.0000/different",
    )

    assert changed is False
    assert article.title == "Existing title"
    assert article.doi == "10.0000/existing"

    write_session.flush.assert_not_called()


def test_partial_metadata_update(
    write_session,
    article,
):

    article.title = "Existing title"

    changed = metadata.update_article_metadata(
        "PMC100",
        title="Different title",
        doi="10.0000/test",
    )

    assert changed is True
    assert article.title == "Existing title"
    assert article.doi == "10.0000/test"


def test_preserve_indexing_information(
    write_session,
    article,
):

    from datetime import datetime

    article.indexed_at = datetime(2025, 1, 1)
    article.error_message = None

    metadata.update_article_metadata(
        "PMC100",
        title="Scientific publication",
        doi="10.0000/test",
    )

    assert article.status == "indexed"
    assert article.chunk_count == 25
    assert article.indexed_namespace == "datadoc-v2-clean"
    assert article.pdf_path == "data/raw/PMC100.pdf"
    assert article.indexed_at == datetime(2025, 1, 1)
    assert article.error_message is None


def test_empty_metadata(
    write_session,
    article,
):

    changed = metadata.update_article_metadata(
        "PMC100",
        title="   ",
        doi=None,
    )

    assert changed is False
    assert article.title is None

    write_session.flush.assert_not_called()


def test_article_not_found(write_session):

    write_session.get.return_value = None

    with pytest.raises(
        ValueError,
        match="Article not found",
    ):
        metadata.update_article_metadata(
            "PMC999",
            title="Publication",
        )


def test_invalid_pmcid():

    with pytest.raises(
        ValueError,
        match="Invalid PMCID",
    ):
        metadata.update_article_metadata(
            "INVALID",
            title="Publication",
        )


def test_doi_length_validation():

    with pytest.raises(
        ValueError,
        match="DOI exceeds",
    ):
        metadata.update_article_metadata(
            "PMC100",
            doi="x" * 256,
        )


def test_missing_metadata_selection(
    read_session,
    article,
):

    complete_article = Article(
        pmcid="PMC200",
        title="Existing title",
        doi="10.0000/existing",
        status="indexed",
    )

    read_session.scalars.return_value.all.return_value = [
        article,
        complete_article,
    ]

    result = metadata.get_articles_missing_metadata()

    assert result == ["PMC100"]

    statement = read_session.scalars.call_args.args[0]

    assert "indexed" in statement.compile().params.values()


def test_dry_run(
    provider,
    read_session,
    article,
    monkeypatch,
):

    update = Mock()

    monkeypatch.setattr(
        metadata,
        "update_article_metadata",
        update,
    )

    result = metadata.enrich_article_metadata(
        ["PMC100"]
    )

    assert result["dry_run"] is True
    assert result["would_update"] == 1
    assert result["updated"] == 0
    assert article.title is None

    update.assert_not_called()


def test_apply_metadata(
    provider,
    write_session,
    article,
):

    result = metadata.enrich_article_metadata(
        ["PMC100"],
        dry_run=False,
    )

    assert result["updated"] == 1
    assert result["failed"] == 0
    assert article.title == "Scientific publication"


def test_duplicate_identifiers(
    provider,
    read_session,
):

    result = metadata.enrich_article_metadata(
        ["PMC100", "pmc100", " PMC100 "]
    )

    assert result["total"] == 1

    provider.assert_called_once_with(["100"])


def test_empty_article_list(provider):

    result = metadata.enrich_article_metadata([])

    assert result["total"] == 0

    provider.assert_not_called()


def test_provider_failure(
    provider,
    monkeypatch,
):

    provider.side_effect = ResearchProviderError(
        "pmc",
        "Provider unavailable",
    )

    update = Mock()

    monkeypatch.setattr(
        metadata,
        "update_article_metadata",
        update,
    )

    result = metadata.enrich_article_metadata(
        ["PMC100"],
        dry_run=False,
    )

    assert result["failed"] == 1
    assert result["updated"] == 0

    update.assert_not_called()


def test_unavailable_metadata(provider):

    provider.return_value = pd.DataFrame()

    result = metadata.enrich_article_metadata(
        ["PMC100"]
    )

    assert result["unavailable"] == 1
    assert result["failed"] == 0


def test_database_failure(
    provider,
    monkeypatch,
):

    update = Mock(
        side_effect=RuntimeError("Database unavailable")
    )

    monkeypatch.setattr(
        metadata,
        "update_article_metadata",
        update,
    )

    result = metadata.enrich_article_metadata(
        ["PMC100"],
        dry_run=False,
    )

    assert result["failed"] == 1
    assert result["updated"] == 0


def test_mismatched_metadata_identifier(provider):

    provider.return_value = pd.DataFrame([
        {
            "pmc_id": "200",
            "pmcid": "PMC100",
            "title": "Unrelated publication",
        }
    ])

    result = metadata.enrich_article_metadata(
        ["PMC100"]
    )

    assert result["unavailable"] == 1
    assert result["updated"] == 0


def test_idempotent_enrichment(
    provider,
    write_session,
):

    first = metadata.enrich_article_metadata(
        ["PMC100"],
        dry_run=False,
    )

    second = metadata.enrich_article_metadata(
        ["PMC100"],
        dry_run=False,
    )

    assert first["updated"] == 1
    assert second["updated"] == 0
    assert second["unchanged"] == 1

    write_session.flush.assert_called_once()