"""User management and credential authentication."""

from dataclasses import dataclass, field

import secrets

from email_validator import (
    EmailNotValidError,
    validate_email,
)

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.core.models import User

from backend.security.passwords import (
    hash_password,
    verify_password,
    password_needs_rehash,
)

from backend.security.sessions import (
    CreatedSession,
    create_session,
    revoke_all_user_sessions,
)

from backend.security.tokens import utc_now


# Supported application roles.
ROLE_USER = "user"
ROLE_ADMIN = "admin"

VALID_ROLES = frozenset({
    ROLE_USER,
    ROLE_ADMIN,
})


# Used when an email address does not belong to a user.
# This reduces login timing differences.
_DUMMY_PASSWORD_HASH = hash_password(
    secrets.token_urlsafe(32)
)


class DuplicateEmailError(ValueError):
    """Raised when an email address is already registered."""


@dataclass(frozen=True)
class LoginResult:
    """Result of a successful login."""

    user: User

    # Avoid exposing the session token in object representations.
    created_session: CreatedSession = field(repr=False)


def normalize_email(email: str) -> str:
    """Validate and normalize an email address."""

    if not isinstance(email, str):
        raise ValueError("Email must be a string.")

    try:
        result = validate_email(
            email.strip(),
            check_deliverability=False,
        )

    except EmailNotValidError as exc:
        raise ValueError(
            "Invalid email address."
        ) from exc

    # DataDoc treats email addresses as case-insensitive
    # account identifiers.
    normalized = result.normalized.casefold()

    # SQL Server NVARCHAR(320) uses UTF-16 storage units.
    if len(normalized.encode("utf-16-le")) // 2 > 320:
        raise ValueError("Email address is too long.")

    return normalized


def validate_role(role: str) -> None:
    """Ensure that the requested role is supported."""

    if not isinstance(role, str):
        raise ValueError("Invalid user role.")

    if role not in VALID_ROLES:
        raise ValueError("Invalid user role.")


def get_user_by_email(
    db: Session,
    email: str,
) -> User | None:
    """Find a registered user by email."""

    normalized_email = normalize_email(email)

    statement = select(User).where(
        User.email == normalized_email
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def get_user_by_id(
    db: Session,
    user_id: int,
) -> User | None:
    """Find a registered user by primary key."""

    return db.get(User, user_id)


def create_user(
    db: Session,
    email: str,
    password: str,
    role: str = ROLE_USER,
) -> User:
    """Create a new DataDoc user."""

    normalized_email = normalize_email(email)

    validate_role(role)

    existing_user = get_user_by_email(
        db,
        normalized_email,
    )

    if existing_user is not None:
        raise DuplicateEmailError(
            "Email address is already registered."
        )

    now = utc_now()

    user = User(
        email=normalized_email,
        password_hash=hash_password(password),
        role=role,
        is_active=True,
        created_at=now,
        updated_at=now,
        last_login_at=None,
    )

    db.add(user)

    # The calling service controls the transaction.
    db.flush()

    return user


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:
    """Verify user credentials without creating a session."""

    try:
        user = get_user_by_email(db, email)

    except ValueError:
        user = None

    # Perform password verification even when no user exists.
    stored_hash = (
        user.password_hash
        if user is not None
        else _DUMMY_PASSWORD_HASH
    )

    password_valid = verify_password(
        password,
        stored_hash,
    )

    if user is None:
        return None

    if not password_valid:
        return None

    if not user.is_active:
        return None

    # Upgrade old password hashes after successful login.
    if password_needs_rehash(user.password_hash):
        user.password_hash = hash_password(password)

        db.flush()

    return user


def login_user(
    db: Session,
    email: str,
    password: str,
) -> LoginResult | None:
    """Authenticate a user and create a new session."""

    user = authenticate_user(
        db,
        email,
        password,
    )

    if user is None:
        return None

    user.last_login_at = utc_now()

    created_session = create_session(
        db,
        user,
    )

    return LoginResult(
        user=user,
        created_session=created_session,
    )


def deactivate_user(
    db: Session,
    user: User,
) -> int:
    """Disable an account and revoke its sessions."""

    user.is_active = False

    user.updated_at = utc_now()

    revoked_count = revoke_all_user_sessions(
        db,
        user.id,
    )

    db.flush()

    return revoked_count


def activate_user(
    db: Session,
    user: User,
) -> None:
    """Reactivate a disabled account."""

    user.is_active = True

    user.updated_at = utc_now()

    db.flush()