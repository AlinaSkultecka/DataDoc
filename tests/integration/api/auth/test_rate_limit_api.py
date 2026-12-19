"""HTTP tests for login rate limiting."""

from unittest.mock import MagicMock, patch

import pytest

from fastapi import Request
from fastapi.testclient import TestClient

from sqlalchemy.orm import Session

from backend.api.main import create_app

from backend.api.dependencies.auth import get_db

from backend.api.dependencies.rate_limit import (
    get_client_key,
)

from backend.security.rate_limit import (
    SlidingWindowRateLimiter,
)


LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"

ORIGIN = "http://127.0.0.1:5173"

HEADERS = {
    "Origin": ORIGIN,
}

CREDENTIALS = {
    "email": "researcher@example.com",
    "password": "DataDoc-Test-Password-2026!",
}


class FakeClock:
    """Controllable monotonic clock."""

    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


@pytest.fixture
def clock():
    return FakeClock()


@pytest.fixture
def db():
    return MagicMock(spec=Session)


@pytest.fixture
def app(db, clock, monkeypatch):

    monkeypatch.setenv(
        "APP_ENV",
        "development",
    )

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        ORIGIN,
    )

    application = create_app()

    # Smaller limit for faster tests.
    application.state.login_rate_limiter = (
        SlidingWindowRateLimiter(
            max_attempts=3,
            window_seconds=60,
            clock=clock,
        )
    )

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
        base_url="http://127.0.0.1",
    ) as test_client:
        yield test_client


@pytest.fixture
def mock_login():

    with patch(
        "backend.api.routers.auth.login_user",
        return_value=None,
    ) as mocked:
        yield mocked


def send_login(client, headers=None):

    return client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=(
            HEADERS
            if headers is None
            else headers
        ),
    )


def exhaust_limit(client):

    for _ in range(3):
        response = send_login(client)

        assert response.status_code == 401


def test_application_initializes_rate_limiter():

    application = create_app()

    limiter = (
        application.state.login_rate_limiter
    )

    assert isinstance(
        limiter,
        SlidingWindowRateLimiter,
    )

    assert limiter.max_attempts == 10
    assert limiter.window_seconds == 60
    assert limiter.max_keys == 10_000


def test_applications_have_independent_limiters():

    first = create_app()
    second = create_app()

    assert (
        first.state.login_rate_limiter
        is not second.state.login_rate_limiter
    )


def test_login_is_allowed_within_limit(
    client,
    mock_login,
):
    exhaust_limit(client)

    assert mock_login.call_count == 3


def test_login_returns_429_after_limit(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = send_login(client)

    assert response.status_code == 429


def test_blocked_login_does_not_call_service(
    client,
    mock_login,
):
    exhaust_limit(client)

    send_login(client)
    send_login(client)

    assert mock_login.call_count == 3


def test_rate_limit_response_message(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = send_login(client)

    assert response.json()["detail"] == (
        "Too many login attempts. "
        "Please try again later."
    )


def test_rate_limit_retry_after_header(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = send_login(client)

    assert response.headers["Retry-After"] == "60"


def test_retry_after_decreases(
    client,
    mock_login,
    clock,
):
    exhaust_limit(client)

    clock.advance(25)

    response = send_login(client)

    assert response.status_code == 429

    assert response.headers["Retry-After"] == "35"


def test_rate_limit_response_is_not_cached(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = send_login(client)

    assert response.headers[
        "Cache-Control"
    ] == "no-store"


def test_login_allowed_after_window_expires(
    client,
    mock_login,
    clock,
):
    exhaust_limit(client)

    assert send_login(client).status_code == 429

    clock.advance(60)

    assert send_login(client).status_code == 401

    assert mock_login.call_count == 4


def test_untrusted_origin_does_not_consume_limit(
    client,
    mock_login,
):
    for _ in range(5):

        response = send_login(
            client,
            headers={
                "Origin": (
                    "https://untrusted.example.com"
                ),
            },
        )

        assert response.status_code == 403

    mock_login.assert_not_called()

    exhaust_limit(client)

    assert send_login(client).status_code == 429


def test_missing_origin_does_not_consume_limit(
    client,
    mock_login,
):
    for _ in range(5):

        response = send_login(
            client,
            headers={},
        )

        assert response.status_code == 403

    exhaust_limit(client)

    assert send_login(client).status_code == 429


def test_forwarded_header_does_not_bypass_limit(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = send_login(
        client,
        headers={
            **HEADERS,
            "X-Forwarded-For": "203.0.113.10",
        },
    )

    assert response.status_code == 429

    assert mock_login.call_count == 3


def test_rate_limit_is_independent_of_email(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = client.post(
        LOGIN_URL,
        json={
            **CREDENTIALS,
            "email": "another@example.com",
        },
        headers=HEADERS,
    )

    assert response.status_code == 429

    assert mock_login.call_count == 3


def test_logout_is_not_blocked_by_login_limit(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    assert response.status_code == 200


def test_me_is_not_blocked_by_login_limit(
    client,
    mock_login,
):
    exhaust_limit(client)

    response = client.get(ME_URL)

    # No authentication cookie exists.
    assert response.status_code == 401


def test_get_client_key():

    request = Request({
        "type": "http",
        "client": ("192.0.2.10", 12345),
    })

    assert get_client_key(request) == "192.0.2.10"


def test_get_client_key_without_address():

    request = Request({
        "type": "http",
        "client": None,
    })

    assert get_client_key(
        request
    ) == "unknown-client"


def test_openapi_documents_rate_limit(app):

    operation = app.openapi()[
        "paths"
    ][LOGIN_URL]["post"]

    response = operation["responses"]["429"]

    assert "Retry-After" in response["headers"]