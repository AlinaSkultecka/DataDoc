"""Unit tests for user management and authentication."""

from unittest.mock import MagicMock, patch

import pytest

from sqlalchemy.orm import Session

from backend.core.models import User

from backend.security.passwords import (
    hash_password,
    verify_password,
)

from backend.security.users import (
    ROLE_USER,
    ROLE_ADMIN,
    DuplicateEmailError,
    normalize_email,
    validate_role,
    get_user_by_email,
    get_user_by_id,
    create_user,
    authenticate_user,
    login_user,
    deactivate_user,
    activate_user,
)


VALID_EMAIL = "researcher@example.com"
VALID_PASSWORD = "DataDoc-Test-Password-2026!"


@pytest.fixture
def db():
    return MagicMock(spec=Session)


@pytest.fixture
def user():
    return User(
        id=1,
        email=VALID_EMAIL,
        password_hash=hash_password(VALID_PASSWORD),
        role=ROLE_USER,
        is_active=True,
    )


def mock_user_lookup(db, user):
    db.execute.return_value.scalar_one_or_none.return_value = (
        user
    )


def test_normalize_email():
    assert normalize_email(
        "Researcher@Example.com"
    ) == VALID_EMAIL


def test_normalize_email_whitespace():
    assert normalize_email(
        "  researcher@example.com  "
    ) == VALID_EMAIL


@pytest.mark.parametrize(
    "email",
    [
        "",
        "invalid-email",
        "researcher@",
        "@example.com",
        None,
    ],
)
def test_reject_invalid_email(email):
    with pytest.raises(ValueError):
        normalize_email(email)


@pytest.mark.parametrize(
    "role",
    [ROLE_USER, ROLE_ADMIN],
)
def test_validate_supported_role(role):
    validate_role(role)


@pytest.mark.parametrize(
    "role",
    ["superadmin", "guest", "", None],
)
def test_reject_invalid_role(role):
    with pytest.raises(ValueError):
        validate_role(role)


def test_get_user_by_email(db, user):
    mock_user_lookup(db, user)

    result = get_user_by_email(
        db,
        VALID_EMAIL,
    )

    assert result is user

    db.execute.assert_called_once()


def test_get_user_by_email_not_found(db):
    mock_user_lookup(db, None)

    assert get_user_by_email(
        db,
        VALID_EMAIL,
    ) is None


def test_get_user_by_id(db, user):
    db.get.return_value = user

    assert get_user_by_id(db, 1) is user

    db.get.assert_called_once_with(User, 1)


def test_create_regular_user(db):
    mock_user_lookup(db, None)

    result = create_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    )

    assert result.email == VALID_EMAIL
    assert result.role == ROLE_USER
    assert result.is_active is True

    assert verify_password(
        VALID_PASSWORD,
        result.password_hash,
    )

    db.add.assert_called_once_with(result)
    db.flush.assert_called_once()
    db.commit.assert_not_called()


def test_create_admin_user(db):
    mock_user_lookup(db, None)

    result = create_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
        role=ROLE_ADMIN,
    )

    assert result.role == ROLE_ADMIN


def test_create_user_normalizes_email(db):
    mock_user_lookup(db, None)

    result = create_user(
        db,
        " Researcher@Example.com ",
        VALID_PASSWORD,
    )

    assert result.email == VALID_EMAIL


def test_create_user_does_not_store_password(db):
    mock_user_lookup(db, None)

    result = create_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    )

    assert result.password_hash != VALID_PASSWORD


def test_reject_duplicate_email(db, user):
    mock_user_lookup(db, user)

    with pytest.raises(DuplicateEmailError):
        create_user(
            db,
            VALID_EMAIL,
            VALID_PASSWORD,
        )

    db.add.assert_not_called()


def test_reject_user_with_invalid_role(db):
    with pytest.raises(ValueError):
        create_user(
            db,
            VALID_EMAIL,
            VALID_PASSWORD,
            role="superadmin",
        )

    db.add.assert_not_called()


def test_reject_user_with_invalid_password(db):
    mock_user_lookup(db, None)

    with pytest.raises(ValueError):
        create_user(
            db,
            VALID_EMAIL,
            "short",
        )

    db.add.assert_not_called()


def test_authenticate_valid_user(db, user):
    mock_user_lookup(db, user)

    result = authenticate_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    )

    assert result is user


def test_reject_incorrect_password(db, user):
    mock_user_lookup(db, user)

    assert authenticate_user(
        db,
        VALID_EMAIL,
        "incorrect-password",
    ) is None


def test_reject_unknown_user(db):
    mock_user_lookup(db, None)

    assert authenticate_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    ) is None


def test_unknown_user_performs_dummy_verification(db):
    mock_user_lookup(db, None)

    with patch(
        "backend.security.users.verify_password",
        return_value=False,
    ) as verify:

        authenticate_user(
            db,
            VALID_EMAIL,
            VALID_PASSWORD,
        )

        verify.assert_called_once()


def test_reject_invalid_login_email(db):
    assert authenticate_user(
        db,
        "invalid-email",
        VALID_PASSWORD,
    ) is None

    db.execute.assert_not_called()


def test_reject_disabled_user(db, user):
    user.is_active = False

    mock_user_lookup(db, user)

    assert authenticate_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    ) is None


def test_rehash_outdated_password(db, user):
    mock_user_lookup(db, user)

    with patch(
        "backend.security.users.password_needs_rehash",
        return_value=True,
    ):
        original_hash = user.password_hash

        result = authenticate_user(
            db,
            VALID_EMAIL,
            VALID_PASSWORD,
        )

        assert result is user

        assert user.password_hash != original_hash

        assert verify_password(
            VALID_PASSWORD,
            user.password_hash,
        )

        db.flush.assert_called_once()


def test_successful_login(db, user):
    mock_user_lookup(db, user)

    result = login_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    )

    assert result is not None
    assert result.user is user
    assert result.created_session.token
    assert user.last_login_at is not None

    assert (
        result.created_session.session.user_id
        == user.id
    )

    db.commit.assert_not_called()


def test_failed_login_does_not_create_session(db, user):
    mock_user_lookup(db, user)

    result = login_user(
        db,
        VALID_EMAIL,
        "incorrect-password",
    )

    assert result is None

    db.add.assert_not_called()


def test_deactivate_user(db, user):
    db.execute.return_value.rowcount = 3

    revoked_count = deactivate_user(
        db,
        user,
    )

    assert user.is_active is False
    assert revoked_count == 3

    db.flush.assert_called_once()
    db.commit.assert_not_called()


def test_activate_user(db, user):
    user.is_active = False

    activate_user(db, user)

    assert user.is_active is True

    db.flush.assert_called_once()
    db.commit.assert_not_called()


def test_login_result_does_not_expose_token(db, user):
    mock_user_lookup(db, user)

    result = login_user(
        db,
        VALID_EMAIL,
        VALID_PASSWORD,
    )

    token = result.created_session.token

    assert token not in repr(result)

    assert token not in repr(
        result.created_session
    )