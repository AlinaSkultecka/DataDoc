"""Unit tests for database-backed session management."""

from datetime import timedelta
from unittest.mock import MagicMock

import pytest

from sqlalchemy.orm import Session

from backend.core.models import User, UserSession

from backend.security.sessions import (
    create_session,
    get_session_by_token,
    get_active_session,
    get_authenticated_user,
    revoke_session,
    revoke_all_user_sessions,
    delete_expired_sessions,
)

from backend.security.tokens import (
    generate_session_token,
    hash_session_token,
    utc_now,
)


@pytest.fixture
def db():
    """Mock SQLAlchemy database session."""

    return MagicMock(spec=Session)


@pytest.fixture
def user():
    """Example active user."""

    return User(
        id=1,
        email="test@example.com",
        password_hash="synthetic-test-hash",
        role="user",
        is_active=True,
    )


@pytest.fixture
def token():
    return generate_session_token()


@pytest.fixture
def active_session(user, token):
    """Example valid authentication session."""

    now = utc_now()

    return UserSession(
        id=1,
        user_id=user.id,
        user=user,
        token_hash=hash_session_token(token),
        created_at=now,
        expires_at=now + timedelta(hours=24),
        last_seen_at=now,
        revoked_at=None,
    )


def mock_session_lookup(db, session):
    """Configure the result of a database lookup."""

    db.execute.return_value.scalar_one_or_none.return_value = (
        session
    )


def test_create_session(db, user):
    result = create_session(db, user)

    assert result.session.user_id == user.id

    assert result.session.token_hash == (
        hash_session_token(result.token)
    )

    assert result.session.revoked_at is None

    db.add.assert_called_once_with(result.session)
    db.flush.assert_called_once()
    db.commit.assert_not_called()


def test_create_session_does_not_store_raw_token(
    db,
    user,
):
    result = create_session(db, user)

    assert result.token != result.session.token_hash


def test_create_session_expiration(db, user):
    result = create_session(db, user)

    assert (
        result.session.expires_at
        - result.session.created_at
    ) == timedelta(hours=24)


def test_create_session_for_disabled_user(db, user):
    user.is_active = False

    with pytest.raises(ValueError):
        create_session(db, user)

    db.add.assert_not_called()


def test_create_session_for_unsaved_user(db, user):
    user.id = None

    with pytest.raises(ValueError):
        create_session(db, user)


def test_get_session_by_valid_token(
    db,
    token,
    active_session,
):
    mock_session_lookup(db, active_session)

    result = get_session_by_token(db, token)

    assert result is active_session

    db.execute.assert_called_once()


def test_get_session_by_invalid_token(db):
    result = get_session_by_token(
        db,
        "invalid-token",
    )

    assert result is None

    db.execute.assert_not_called()


def test_get_session_not_found(db, token):
    mock_session_lookup(db, None)

    assert get_session_by_token(db, token) is None


def test_get_active_session(
    db,
    token,
    active_session,
):
    mock_session_lookup(db, active_session)

    assert get_active_session(
        db,
        token,
    ) is active_session


def test_reject_missing_session(db, token):
    mock_session_lookup(db, None)

    assert get_active_session(db, token) is None


def test_reject_revoked_session(
    db,
    token,
    active_session,
):
    active_session.revoked_at = utc_now()

    mock_session_lookup(db, active_session)

    assert get_active_session(db, token) is None


def test_reject_expired_session(
    db,
    token,
    active_session,
):
    active_session.expires_at = (
        utc_now() - timedelta(seconds=1)
    )

    mock_session_lookup(db, active_session)

    assert get_active_session(db, token) is None


def test_reject_session_without_user(
    db,
    token,
    active_session,
):
    active_session.user = None

    mock_session_lookup(db, active_session)

    assert get_active_session(db, token) is None


def test_reject_disabled_user_session(
    db,
    token,
    active_session,
):
    active_session.user.is_active = False

    mock_session_lookup(db, active_session)

    assert get_active_session(db, token) is None


def test_update_old_session_activity(
    db,
    token,
    active_session,
):
    old_timestamp = utc_now() - timedelta(minutes=10)

    active_session.last_seen_at = old_timestamp

    mock_session_lookup(db, active_session)

    result = get_active_session(db, token)

    assert result.last_seen_at > old_timestamp

    db.flush.assert_called_once()


def test_skip_recent_session_activity_update(
    db,
    token,
    active_session,
):
    original_timestamp = active_session.last_seen_at

    mock_session_lookup(db, active_session)

    result = get_active_session(db, token)

    assert result.last_seen_at == original_timestamp

    db.flush.assert_not_called()


def test_activity_does_not_extend_expiration(
    db,
    token,
    active_session,
):
    original_expiration = active_session.expires_at

    active_session.last_seen_at = (
        utc_now() - timedelta(minutes=10)
    )

    mock_session_lookup(db, active_session)

    result = get_active_session(db, token)

    assert result.expires_at == original_expiration


def test_get_authenticated_user(
    db,
    token,
    active_session,
    user,
):
    mock_session_lookup(db, active_session)

    assert get_authenticated_user(db, token) is user


def test_get_authenticated_user_without_session(
    db,
    token,
):
    mock_session_lookup(db, None)

    assert get_authenticated_user(db, token) is None


def test_revoke_session(
    db,
    token,
    active_session,
):
    mock_session_lookup(db, active_session)

    assert revoke_session(db, token)

    assert active_session.revoked_at is not None

    db.flush.assert_called_once()


def test_revoke_missing_session(db, token):
    mock_session_lookup(db, None)

    assert not revoke_session(db, token)

    db.flush.assert_not_called()


def test_revoke_already_revoked_session(
    db,
    token,
    active_session,
):
    active_session.revoked_at = utc_now()

    original_timestamp = active_session.revoked_at

    mock_session_lookup(db, active_session)

    assert not revoke_session(db, token)

    assert (
        active_session.revoked_at
        == original_timestamp
    )

    db.flush.assert_not_called()


def test_revoke_all_user_sessions(db):
    db.execute.return_value.rowcount = 3

    result = revoke_all_user_sessions(
        db,
        user_id=1,
    )

    assert result == 3

    db.execute.assert_called_once()
    db.commit.assert_not_called()


def test_revoke_all_user_sessions_when_none_exist(db):
    db.execute.return_value.rowcount = 0

    assert revoke_all_user_sessions(db, 1) == 0


def test_delete_expired_sessions(db):
    db.execute.return_value.rowcount = 5

    result = delete_expired_sessions(db)

    assert result == 5

    db.execute.assert_called_once()
    db.commit.assert_not_called()


def test_delete_expired_sessions_when_none_exist(db):
    db.execute.return_value.rowcount = 0

    assert delete_expired_sessions(db) == 0