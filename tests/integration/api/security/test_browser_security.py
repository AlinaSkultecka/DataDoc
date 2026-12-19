"""HTTP tests for CORS and authentication security."""

from unittest.mock import MagicMock, patch

import pytest

from fastapi.testclient import TestClient

from sqlalchemy.orm import Session

from backend.api.main import create_app
from backend.api.dependencies.auth import get_db


ORIGIN = "http://127.0.0.1:5173"

LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"

CREDENTIALS = {
    "email": "researcher@example.com",
    "password": "Synthetic-Test-Password-2026!",
}


@pytest.fixture
def app(monkeypatch):

    monkeypatch.setenv(
        "APP_ENV",
        "development",
    )

    monkeypatch.setenv(
        "API_CORS_ORIGINS",
        ORIGIN,
    )

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        ORIGIN,
    )

    application = create_app()

    db = MagicMock(spec=Session)

    def override_get_db():
        yield db

    application.dependency_overrides[
        get_db
    ] = override_get_db

    yield application

    application.dependency_overrides.clear()


@pytest.fixture
def client(app):

    with TestClient(
        app,
        raise_server_exceptions=False,
    ) as test_client:
        yield test_client


def test_trusted_cors_preflight(client):

    response = client.options(
        LOGIN_URL,
        headers={
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200

    assert response.headers[
        "Access-Control-Allow-Origin"
    ] == ORIGIN

    assert response.headers[
        "Access-Control-Allow-Credentials"
    ] == "true"


def test_untrusted_cors_preflight(client):

    response = client.options(
        LOGIN_URL,
        headers={
            "Origin": "https://untrusted.example.com",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 400

    assert (
        "Access-Control-Allow-Origin"
        not in response.headers
    )


def test_unsupported_cors_method(client):

    response = client.options(
        LOGIN_URL,
        headers={
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "DELETE",
        },
    )

    assert response.status_code == 400


def test_unsupported_cors_header(client):

    response = client.options(
        LOGIN_URL,
        headers={
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "x-unknown-header",
        },
    )

    assert response.status_code == 400


def test_ingestion_api_key_header_is_rejected(client):

    response = client.options(
        "/api/v1/ingestion/article",
        headers={
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": (
                "content-type,x-api-key"
            ),
        },
    )

    assert response.status_code == 400


def test_retry_after_is_exposed_to_browser(client):

    response = client.get(
        ME_URL,
        headers={
            "Origin": ORIGIN,
        },
    )

    exposed = {
        item.strip().lower()
        for item in response.headers[
            "Access-Control-Expose-Headers"
        ].split(",")
    }

    assert "retry-after" in exposed
    assert "x-request-id" in exposed


def test_unauthorized_response_is_not_cached(client):

    response = client.get(ME_URL)

    assert response.status_code == 401

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_forbidden_response_is_not_cached(client):

    response = client.post(
        LOGOUT_URL,
        headers={
            "Origin": "https://untrusted.example.com",
        },
    )

    assert response.status_code == 403

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_validation_error_is_not_cached(client):

    response = client.post(
        LOGIN_URL,
        json={},
        headers={
            "Origin": ORIGIN,
        },
    )

    assert response.status_code == 422

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_internal_error_is_not_cached(client):

    with patch(
        "backend.api.routers.auth.login_user",
        side_effect=RuntimeError(
            "Synthetic internal failure"
        ),
    ):

        response = client.post(
            LOGIN_URL,
            json=CREDENTIALS,
            headers={
                "Origin": ORIGIN,
            },
        )

    assert response.status_code == 500

    assert response.headers[
        "Cache-Control"
    ] == "no-store"

    assert (
        "Synthetic internal failure"
        not in response.text
    )


def test_nosniff_header(client):

    response = client.get("/")

    assert response.headers[
        "X-Content-Type-Options"
    ] == "nosniff"


def test_duplicate_origin_headers_are_rejected(client):

    response = client.post(
        LOGOUT_URL,
        headers=[
            ("Origin", ORIGIN),
            ("Origin", ORIGIN),
        ],
    )

    assert response.status_code == 403


def test_combined_origin_header_is_rejected(client):

    response = client.post(
        LOGOUT_URL,
        headers={
            "Origin": (
                f"{ORIGIN}, "
                "https://untrusted.example.com"
            ),
        },
    )

    assert response.status_code == 403
