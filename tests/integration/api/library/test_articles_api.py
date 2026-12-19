from datetime import datetime, timezone
from unittest.mock import Mock

import pytest



from backend.api.routers import articles as articles_router

from backend.api.schemas.articles import (
    ArticleResponse,
    ArticleListResponse,
)


@pytest.fixture
def client(authenticated_client):
    """Use a valid mocked authentication session."""
    return authenticated_client


@pytest.fixture
def article():

    return ArticleResponse(
        pmcid="PMC100",
        title="Simulated scientific publication",
        doi="10.0000/test",
        url=(
            "https://pmc.ncbi.nlm.nih.gov/"
            "articles/PMC100/"
        ),
        status="indexed",
        chunk_count=25,
        indexed_namespace="datadoc-v2-clean",
        pdf_available=True,
        created_at=datetime(
            2025, 1, 1, tzinfo=timezone.utc
        ),
        updated_at=datetime(
            2025, 1, 2, tzinfo=timezone.utc
        ),
    )


def test_list_articles_endpoint(monkeypatch, article, client):

    service = Mock(
        return_value=ArticleListResponse(
            items=[article],
            total=1,
            page=1,
            page_size=20,
            total_pages=1,
        )
    )

    monkeypatch.setattr(
        articles_router,
        "list_articles",
        service,
    )

    response = client.get("/api/v1/articles")

    assert response.status_code == 200
    assert response.json()["total"] == 1

    assert (
        response.json()["items"][0]["pmcid"]
        == "PMC100"
    )


def test_article_query_parameters(monkeypatch, client):

    service = Mock(
        return_value=ArticleListResponse(
            items=[],
            total=0,
            page=2,
            page_size=5,
            total_pages=0,
        )
    )

    monkeypatch.setattr(
        articles_router,
        "list_articles",
        service,
    )

    response = client.get(
        "/api/v1/articles",
        params={
            "page": 2,
            "page_size": 5,
            "status": "indexed",
            "search": "fibrosis",
            "namespace": "datadoc-v2-clean",
        },
    )

    assert response.status_code == 200

    service.assert_called_once_with(
        page=2,
        page_size=5,
        status="indexed",
        search="fibrosis",
        namespace="datadoc-v2-clean",
    )


@pytest.mark.parametrize(
    "params",
    [
        {"page": 0},
        {"page_size": 0},
        {"page_size": 101},
        {"status": "unknown"},
        {"search": "x" * 201},
        {"namespace": ""},
        {"namespace": "   "},
    ],
)
def test_invalid_article_query(
    monkeypatch,
    params, client):

    service = Mock()

    monkeypatch.setattr(
        articles_router,
        "list_articles",
        service,
    )

    response = client.get(
        "/api/v1/articles",
        params=params,
    )

    assert response.status_code == 422

    service.assert_not_called()


def test_article_details_endpoint(
    monkeypatch,
    article, client):

    service = Mock(return_value=article)

    monkeypatch.setattr(
        articles_router,
        "get_article_details",
        service,
    )

    response = client.get(
        "/api/v1/articles/pmc100"
    )

    assert response.status_code == 200

    assert response.json()["pmcid"] == "PMC100"

    service.assert_called_once_with("PMC100")


def test_article_not_found(monkeypatch, client):

    monkeypatch.setattr(
        articles_router,
        "get_article_details",
        Mock(return_value=None),
    )

    response = client.get(
        "/api/v1/articles/PMC999"
    )

    assert response.status_code == 404


def test_invalid_pmcid(monkeypatch, client):

    service = Mock()

    monkeypatch.setattr(
        articles_router,
        "get_article_details",
        service,
    )

    response = client.get(
        "/api/v1/articles/INVALID"
    )

    assert response.status_code == 422

    service.assert_not_called()


def test_article_list_database_failure(monkeypatch, client):

    monkeypatch.setattr(
        articles_router,
        "list_articles",
        Mock(
            side_effect=RuntimeError(
                "Sensitive database error"
            )
        ),
    )

    response = client.get("/api/v1/articles")

    assert response.status_code == 500

    assert "Sensitive database error" not in response.text


def test_article_details_database_failure(monkeypatch, client):

    monkeypatch.setattr(
        articles_router,
        "get_article_details",
        Mock(
            side_effect=RuntimeError(
                "Sensitive database error"
            )
        ),
    )

    response = client.get(
        "/api/v1/articles/PMC100"
    )

    assert response.status_code == 500

    assert "Sensitive database error" not in response.text
