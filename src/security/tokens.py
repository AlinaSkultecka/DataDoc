"""Secure authentication session token utilities."""

import hashlib
import re
import secrets

from datetime import datetime, timedelta, timezone


# Session token configuration.
TOKEN_BYTES = 32
TOKEN_LENGTH = 43
TOKEN_HASH_LENGTH = 64

# Fixed session lifetime.
SESSION_LIFETIME_HOURS = 24

# URL-safe Base64 token format.
_TOKEN_PATTERN = re.compile(
    r"[A-Za-z0-9_-]{43}"
)


def generate_session_token() -> str:
    """Generate a cryptographically secure session token."""

    return secrets.token_urlsafe(TOKEN_BYTES)


def is_valid_session_token(token: str) -> bool:
    """Check whether a token has the expected format."""

    if not isinstance(token, str):
        return False

    return _TOKEN_PATTERN.fullmatch(token) is not None


def hash_session_token(token: str) -> str:
    """Convert a session token into its SHA-256 hash."""

    if not is_valid_session_token(token):
        raise ValueError("Invalid session token format.")

    return hashlib.sha256(
        token.encode("ascii")
    ).hexdigest()


def utc_now() -> datetime:
    """Return the current UTC time as a naive datetime.

    SQL Server DATETIME2 does not store timezone information.
    All authentication timestamps are interpreted as UTC.
    """

    return datetime.now(timezone.utc).replace(
        tzinfo=None
    )


def calculate_session_expiration(
    created_at: datetime | None = None,
) -> datetime:
    """Calculate the fixed expiration of a session."""

    if created_at is None:
        created_at = utc_now()

    if created_at.tzinfo is not None:
        created_at = created_at.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    return created_at + timedelta(
        hours=SESSION_LIFETIME_HOURS
    )


def is_session_expired(
    expires_at: datetime,
    now: datetime | None = None,
) -> bool:
    """Check whether a session has reached its expiration."""

    if now is None:
        now = utc_now()

    if expires_at.tzinfo is not None:
        expires_at = expires_at.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    if now.tzinfo is not None:
        now = now.astimezone(
            timezone.utc
        ).replace(tzinfo=None)

    return now >= expires_at