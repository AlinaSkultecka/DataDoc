
"""Shared fixtures for DataDoc backend tests."""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from fastapi.testclient import TestClient

from sqlalchemy.orm import Session

from backend.api.main import create_app

from backend.api.dependencies import auth

from backend.core.models import User

from backend.security.cookies import SESSION_COOKIE_NAME
from backend.security.tokens import generate_session_token


TEST_ORIGIN = "http://127.0.0.1:5173"


@pytest.fixture
def api_db(monkeypatch):
    """Replace the real database session with a mock."""

    db = MagicMock(spec=Session)

    monkeypatch.setattr(
        auth,
        "SessionLocal",
        lambda: db,
    )

    return db


@pytest.fixture
def api_user():
    """Create a synthetic researcher."""

    return User(
        id=1,
        email="researcher@example.com",
        password_hash="synthetic-password-hash",
        role="user",
        is_active=True,
        created_at=datetime(2026, 1, 1),
        updated_at=datetime(2026, 1, 1),
        last_login_at=None,
    )


@pytest.fixture
def api_admin(api_user):
    """Create a synthetic administrator."""

    api_user.id = 2
    api_user.email = "admin@example.com"
    api_user.role = "admin"

    return api_user


@pytest.fixture
def api_app(api_db, monkeypatch):
    """Create an isolated FastAPI application."""

    monkeypatch.setenv(
        "APP_ENV",
        "development",
    )

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        TEST_ORIGIN,
    )

    monkeypatch.setenv(
        "API_CORS_ORIGINS",
        TEST_ORIGIN,
    )

    application = create_app()

    yield application

    application.dependency_overrides.clear()


@pytest.fixture
def anonymous_client(api_app):
    """Create a client without an authentication session."""

    with TestClient(
        api_app,
        base_url="http://127.0.0.1",
        headers={"Origin": TEST_ORIGIN},
        raise_server_exceptions=False,
    ) as client:

        yield client


@pytest.fixture
def api_session_lookup(monkeypatch):
    """Mock the database-backed session lookup."""

    lookup = MagicMock(return_value=None)

    monkeypatch.setattr(
        auth,
        "get_authenticated_user",
        lookup,
    )

    return lookup


@pytest.fixture
def authenticated_client(
    anonymous_client,
    api_user,
    api_session_lookup,
):
    """Create an authenticated researcher client."""

    api_session_lookup.return_value = api_user

    anonymous_client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    return anonymous_client


@pytest.fixture
def admin_client(
    anonymous_client,
    api_admin,
    api_session_lookup,
):
    """Create an authenticated administrator client."""

    api_session_lookup.return_value = api_admin

    anonymous_client.cookies.set(
        SESSION_COOKIE_NAME,
        generate_session_token(),
    )

    return anonymous_client
