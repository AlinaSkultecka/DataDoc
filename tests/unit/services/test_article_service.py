from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from backend.core.models import Article

from backend.api.services import article_service


@pytest.fixture
def article():

    return Article(
        pmcid="PMC100",
        title="Simulated scientific publication",
        doi="10.0000/test",
        status="indexed",
        chunk_count=25,
        indexed_namespace="datadoc-v2-clean",
        pdf_path="data/raw/PMC100.pdf",
        created_at=datetime(2025, 1, 1),
        updated_at=datetime(2025, 1, 2),
        indexed_at=datetime(2025, 1, 2),
    )


@pytest.fixture
def session(monkeypatch):

    factory = MagicMock()

    session = factory.return_value.__enter__.return_value

    monkeypatch.setattr(
        article_service,
        "SessionLocal",
        factory,
    )

    return session


def test_list_articles(session, article):

    session.scalar.return_value = 1

    session.scalars.return_value.all.return_value = [
        article
    ]

    result = article_service.list_articles()

    assert result.total == 1
    assert result.total_pages == 1
    assert result.page == 1
    assert result.page_size == 20
    assert len(result.items) == 1
    assert result.items[0].pmcid == "PMC100"


def test_empty_article_library(session):

    session.scalar.return_value = 0

    session.scalars.return_value.all.return_value = []

    result = article_service.list_articles()

    assert result.items == []
    assert result.total == 0
    assert result.total_pages == 0


def test_article_pagination(session, article):

    session.scalar.return_value = 25

    session.scalars.return_value.all.return_value = [
        article
    ]

    result = article_service.list_articles(
        page=3,
        page_size=10,
    )

    assert result.page == 3
    assert result.page_size == 10
    assert result.total_pages == 3

    statement = session.scalars.call_args.args[0]

    params = statement.compile().params

    assert 20 in params.values()
    assert 10 in params.values()


def test_article_filters(session, article):

    session.scalar.return_value = 1

    session.scalars.return_value.all.return_value = [
        article
    ]

    result = article_service.list_articles(
        status="indexed",
        namespace="datadoc-v2-clean",
        search="PMC100",
    )

    assert result.total == 1

    statement = session.scalars.call_args.args[0]

    params = statement.compile().params

    assert "indexed" in params.values()
    assert "datadoc-v2-clean" in params.values()
    assert "PMC100" in params.values()


def test_get_article_details(session, article):

    session.get.return_value = article

    result = article_service.get_article_details(
        "PMC100"
    )

    assert result.pmcid == "PMC100"
    assert result.chunk_count == 25
    assert result.pdf_available is True

    session.get.assert_called_once_with(
        Article,
        "PMC100",
    )


def test_article_not_found(session):

    session.get.return_value = None

    result = article_service.get_article_details(
        "PMC999"
    )

    assert result is None


def test_normalize_article_identifier(session, article):

    session.get.return_value = article

    result = article_service.get_article_details(
        "  pmc100  "
    )

    assert result.pmcid == "PMC100"

    session.get.assert_called_once_with(
        Article,
        "PMC100",
    )


def test_invalid_article_identifier():

    with pytest.raises(
        ValueError,
        match="Invalid PMCID",
    ):
        article_service.get_article_details(
            "INVALID"
        )


@pytest.mark.parametrize(
    "page,page_size",
    [
        (0, 20),
        (-1, 20),
        (1, 0),
        (1, 101),
    ],
)
def test_invalid_pagination(page, page_size):

    with pytest.raises(ValueError):

        article_service.list_articles(
            page=page,
            page_size=page_size,
        )


def test_empty_namespace():

    with pytest.raises(
        ValueError,
        match="Namespace cannot be empty",
    ):
        article_service.list_articles(
            namespace="   "
        )


def test_missing_optional_metadata(session, article):

    article.title = None
    article.doi = None
    article.pdf_path = None
    article.indexed_at = None

    session.get.return_value = article

    result = article_service.get_article_details(
        "PMC100"
    )

    assert result.title is None
    assert result.doi is None
    assert result.pdf_available is False
    assert result.indexed_at is None


def test_public_response_hides_internal_fields(
    session,
    article,
):

    article.error_message = "Internal database error"

    session.get.return_value = article

    result = article_service.get_article_details(
        "PMC100"
    ).model_dump()

    assert "pdf_path" not in result
    assert "error_message" not in result


def test_timestamps_are_utc(session, article):

    session.get.return_value = article

    result = article_service.get_article_details(
        "PMC100"
    )

    assert result.created_at.tzinfo == timezone.utc
    assert result.updated_at.tzinfo == timezone.utc
    assert result.indexed_at.tzinfo == timezone.utc