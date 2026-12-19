"""Authentication cookie configuration."""

import os

from fastapi import Response

from backend.security.tokens import SESSION_LIFETIME_HOURS


SESSION_COOKIE_NAME = "datadoc_session"

SESSION_COOKIE_MAX_AGE = (
    SESSION_LIFETIME_HOURS * 60 * 60
)


def is_secure_cookie_enabled() -> bool:
    """Determine whether cookies require HTTPS."""

    environment = os.getenv(
        "APP_ENV",
        "production",
    ).strip().lower()

    # Only explicit local development permits HTTP.
    return environment != "development"


def set_session_cookie(
    response: Response,
    token: str,
) -> None:
    """Store the authentication token in a browser cookie."""

    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_COOKIE_MAX_AGE,
        httponly=True,
        secure=is_secure_cookie_enabled(),
        samesite="lax",
        path="/",
    )


def clear_session_cookie(
    response: Response,
) -> None:
    """Remove the authentication cookie."""

    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        path="/",
        httponly=True,
        secure=is_secure_cookie_enabled(),
        samesite="lax",
    )