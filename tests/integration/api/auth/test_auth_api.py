"""HTTP tests for the authentication REST API."""

from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch

import pytest

from fastapi import Depends
from fastapi.testclient import TestClient

from sqlalchemy.orm import Session

from backend.api.main import create_app

from backend.api.dependencies.auth import (
    get_db,
    require_admin,
)

from backend.core.models import User, UserSession

from backend.security.cookies import SESSION_COOKIE_NAME

from backend.security.sessions import CreatedSession

from backend.security.tokens import (
    generate_session_token,
    hash_session_token,
)

from backend.security.users import LoginResult


# Synthetic test credentials.
EMAIL = "researcher@example.com"
PASSWORD = "DataDoc-Test-Password-2026!"

ORIGIN = "http://127.0.0.1:5173"

LOGIN_URL = "/api/v1/auth/login"
LOGOUT_URL = "/api/v1/auth/logout"
ME_URL = "/api/v1/auth/me"

ADMIN_URL = "/test/admin"

HEADERS = {
    "Origin": ORIGIN,
}

CREDENTIALS = {
    "email": EMAIL,
    "password": PASSWORD,
}


@pytest.fixture
def db():
    """Mock database session."""

    return MagicMock(spec=Session)


@pytest.fixture
def user():
    """Synthetic active user."""

    return User(
        id=1,
        email=EMAIL,
        password_hash="synthetic-password-hash",
        role="user",
        is_active=True,
        created_at=datetime(2026, 1, 1),
        updated_at=datetime(2026, 1, 1),
        last_login_at=datetime(2026, 1, 2),
    )


@pytest.fixture
def login_result(user):
    """Synthetic successful authentication result."""

    token = generate_session_token()

    now = datetime(2026, 1, 2)

    session = UserSession(
        id=1,
        user_id=user.id,
        user=user,
        token_hash=hash_session_token(token),
        created_at=now,
        expires_at=now + timedelta(hours=24),
        last_seen_at=now,
        revoked_at=None,
    )

    return LoginResult(
        user=user,
        created_session=CreatedSession(
            token=token,
            session=session,
        ),
    )


@pytest.fixture
def app(db, monkeypatch):
    """Create an isolated FastAPI application."""

    monkeypatch.setenv(
        "APP_ENV",
        "development",
    )

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        ORIGIN,
    )

    application = create_app()

    def override_get_db():
        try:
            yield db

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    application.dependency_overrides[
        get_db
    ] = override_get_db

    # Test-only endpoint for administrator authorization.
    @application.get(ADMIN_URL)
    def admin_endpoint(
        current_user: User = Depends(require_admin),
    ):
        return {
            "role": current_user.role,
        }

    yield application

    application.dependency_overrides.clear()


@pytest.fixture
def client(app):
    """HTTP client for local development."""

    with TestClient(
        app,
        base_url="http://127.0.0.1",
        raise_server_exceptions=False,
    ) as test_client:
        yield test_client


@pytest.fixture
def mock_login(login_result):
    """Replace the login service."""

    with patch(
        "backend.api.routers.auth.login_user",
        return_value=login_result,
    ) as mocked:
        yield mocked


@pytest.fixture
def mock_authenticated_user(user):
    """Replace the session authentication service."""

    with patch(
        "backend.api.dependencies.auth.get_authenticated_user",
        return_value=user,
    ) as mocked:
        yield mocked


@pytest.fixture
def mock_revoke():
    """Replace session revocation."""

    with patch(
        "backend.api.routers.auth.revoke_session",
        return_value=True,
    ) as mocked:
        yield mocked


# --------------------------------------------------
# Login tests
# --------------------------------------------------


def test_successful_login(client, mock_login):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["user"]["email"] == EMAIL
    assert data["user"]["role"] == "user"
    assert "expires_at" in data


def test_login_calls_authentication_service(
    client,
    db,
    mock_login,
):
    client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    mock_login.assert_called_once_with(
        db,
        EMAIL,
        PASSWORD,
    )


def test_successful_login_commits_transaction(
    client,
    db,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 200

    db.commit.assert_called_once()


def test_login_sets_session_cookie(
    client,
    mock_login,
    login_result,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.cookies.get(
        SESSION_COOKIE_NAME
    ) == login_result.created_session.token


def test_login_cookie_security_attributes(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    cookie = response.headers[
        "set-cookie"
    ].lower()

    assert "httponly" in cookie
    assert "samesite=lax" in cookie
    assert "max-age=86400" in cookie
    assert "path=/" in cookie
    assert "domain=" not in cookie


def test_development_cookie_allows_http(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    cookie = response.headers[
        "set-cookie"
    ].lower()

    assert "; secure" not in cookie


def test_production_cookie_requires_https(
    app,
    monkeypatch,
    mock_login,
):
    monkeypatch.setenv(
        "APP_ENV",
        "production",
    )

    with TestClient(
        app,
        base_url="https://datadoc.example.com",
    ) as secure_client:

        response = secure_client.post(
            LOGIN_URL,
            json=CREDENTIALS,
            headers=HEADERS,
        )

    assert response.status_code == 200

    cookie = response.headers[
        "set-cookie"
    ].lower()

    assert "; secure" in cookie


def test_cookie_defaults_to_secure(
    client,
    monkeypatch,
    mock_login,
):
    monkeypatch.delenv(
        "APP_ENV",
        raising=False,
    )

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert "; secure" in response.headers[
        "set-cookie"
    ].lower()


def test_login_does_not_expose_sensitive_data(
    client,
    mock_login,
    login_result,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    body = response.text

    assert PASSWORD not in body
    assert "password_hash" not in body
    assert "token_hash" not in body

    assert (
        login_result.created_session.token
        not in body
    )


def test_login_response_disables_caching(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.headers[
        "cache-control"
    ] == "no-store"


def test_invalid_credentials(
    client,
    db,
    mock_login,
):
    mock_login.return_value = None

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 401

    assert response.json()["detail"] == (
        "Invalid email or password."
    )

    assert "set-cookie" not in response.headers

    db.commit.assert_not_called()


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"email": EMAIL},
        {"password": PASSWORD},
        {"email": "", "password": PASSWORD},
        {"email": EMAIL, "password": ""},
        {"email": EMAIL, "password": "a" * 129},
        {
            "email": EMAIL,
            "password": PASSWORD,
            "role": "admin",
        },
    ],
)
def test_invalid_login_payload(
    client,
    mock_login,
    payload,
):
    response = client.post(
        LOGIN_URL,
        json=payload,
        headers=HEADERS,
    )

    assert response.status_code == 422

    mock_login.assert_not_called()


def test_validation_error_does_not_expose_password(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json={
            "email": EMAIL,
            "password": PASSWORD,
            "unexpected": True,
        },
        headers=HEADERS,
    )

    assert response.status_code == 422
    assert PASSWORD not in response.text


# --------------------------------------------------
# Origin validation and CSRF tests
# --------------------------------------------------


def test_login_rejects_untrusted_origin(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers={
            "Origin": "https://untrusted.example.com",
        },
    )

    assert response.status_code == 403

    mock_login.assert_not_called()


def test_login_rejects_missing_origin(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
    )

    assert response.status_code == 403

    mock_login.assert_not_called()


def test_login_rejects_null_origin(
    client,
    mock_login,
):
    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers={
            "Origin": "null",
        },
    )

    assert response.status_code == 403

    mock_login.assert_not_called()


def test_empty_origin_configuration_fails_closed(
    client,
    monkeypatch,
    mock_login,
):
    monkeypatch.delenv(
        "AUTH_ALLOWED_ORIGINS",
        raising=False,
    )

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 403

    mock_login.assert_not_called()


# --------------------------------------------------
# Session rotation and transaction tests
# --------------------------------------------------


def test_login_revokes_previous_session(
    client,
    db,
    mock_login,
    mock_revoke,
    login_result,
):
    previous_token = generate_session_token()

    client.cookies.set(
        SESSION_COOKIE_NAME,
        previous_token,
    )

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 200

    mock_revoke.assert_called_once_with(
        db,
        previous_token,
    )

    assert response.cookies.get(
        SESSION_COOKIE_NAME
    ) == login_result.created_session.token


def test_failed_login_preserves_previous_session(
    client,
    mock_login,
    mock_revoke,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    mock_login.return_value = None

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 401

    mock_revoke.assert_not_called()


def test_login_database_commit_failure(
    client,
    db,
    mock_login,
):
    db.commit.side_effect = RuntimeError(
        "Synthetic database failure"
    )

    response = client.post(
        LOGIN_URL,
        json=CREDENTIALS,
        headers=HEADERS,
    )

    assert response.status_code == 500

    assert "set-cookie" not in response.headers

    assert (
        "Synthetic database failure"
        not in response.text
    )

    db.rollback.assert_called_once()


# --------------------------------------------------
# Logout tests
# --------------------------------------------------


def test_successful_logout(
    client,
    db,
    mock_revoke,
):
    token = generate_session_token()

    client.cookies.set(
        SESSION_COOKIE_NAME,
        token,
    )

    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    assert response.status_code == 200

    mock_revoke.assert_called_once_with(
        db,
        token,
    )

    db.commit.assert_called_once()


def test_logout_clears_session_cookie(
    client,
    mock_revoke,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    cookie = response.headers[
        "set-cookie"
    ].lower()

    assert "max-age=0" in cookie


def test_logout_without_session(
    client,
    db,
    mock_revoke,
):
    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    assert response.status_code == 200

    mock_revoke.assert_not_called()
    db.commit.assert_not_called()


def test_logout_already_revoked_session(
    client,
    mock_revoke,
):
    mock_revoke.return_value = False

    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    assert response.status_code == 200


def test_logout_rejects_untrusted_origin(
    client,
    mock_revoke,
):
    response = client.post(
        LOGOUT_URL,
        headers={
            "Origin": "https://untrusted.example.com",
        },
    )

    assert response.status_code == 403

    mock_revoke.assert_not_called()


def test_logout_disables_caching(client):
    response = client.post(
        LOGOUT_URL,
        headers=HEADERS,
    )

    assert response.headers[
        "cache-control"
    ] == "no-store"


# --------------------------------------------------
# Current user tests
# --------------------------------------------------


def test_get_current_user(
    client,
    db,
    mock_authenticated_user,
):
    token = generate_session_token()

    client.cookies.set(
        SESSION_COOKIE_NAME,
        token,
    )

    response = client.get(ME_URL)

    assert response.status_code == 200

    assert response.json()["email"] == EMAIL

    mock_authenticated_user.assert_called_once_with(
        db,
        token,
    )


def test_current_user_requires_authentication(
    client,
    mock_authenticated_user,
):
    response = client.get(ME_URL)

    assert response.status_code == 401

    mock_authenticated_user.assert_not_called()


def test_current_user_rejects_invalid_session(
    client,
    mock_authenticated_user,
):
    mock_authenticated_user.return_value = None

    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ME_URL)

    assert response.status_code == 401


def test_current_user_commits_activity_update(
    client,
    db,
    mock_authenticated_user,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ME_URL)

    assert response.status_code == 200

    db.commit.assert_called_once()


def test_current_user_excludes_password_hash(
    client,
    mock_authenticated_user,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ME_URL)

    assert response.status_code == 200
    assert "password_hash" not in response.json()
    assert "token_hash" not in response.json()


def test_current_user_disables_caching(
    client,
    mock_authenticated_user,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ME_URL)

    assert response.headers[
        "cache-control"
    ] == "no-store"


# --------------------------------------------------
# Administrator authorization tests
# --------------------------------------------------


def test_admin_endpoint_accepts_administrator(
    client,
    user,
    mock_authenticated_user,
):
    user.role = "admin"

    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ADMIN_URL)

    assert response.status_code == 200

    assert response.json()["role"] == "admin"


def test_admin_endpoint_rejects_regular_user(
    client,
    mock_authenticated_user,
):
    client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    response = client.get(ADMIN_URL)

    assert response.status_code == 403


def test_admin_endpoint_rejects_anonymous_user(
    client,
):
    response = client.get(ADMIN_URL)

    assert response.status_code == 401