"""Centralized browser origin configuration."""

import os

from urllib.parse import urlsplit


DEVELOPMENT_ORIGINS = (
    "http://localhost:5173,"
    "http://127.0.0.1:5173"
)


def parse_origins(value: str) -> list[str]:
    """Parse and validate comma-separated HTTP origins."""

    origins: list[str] = []

    for item in value.split(","):

        origin = item.strip()

        if not origin:
            continue

        try:
            parsed = urlsplit(origin)

            # Accessing port also validates its format.
            port = parsed.port

        except ValueError:
            raise ValueError(
                "Invalid browser origin."
            ) from None

        if (
            parsed.scheme not in ("http", "https")
            or not parsed.hostname
            or parsed.path
            or parsed.query
            or parsed.fragment
            or parsed.username is not None
            or parsed.password is not None
            or "*" in origin
            or "?" in origin
            or "#" in origin
            or "\\" in origin
            or parsed.netloc.endswith(":")
            or any(
                character.isspace()
                or ord(character) < 32
                or ord(character) == 127
                for character in origin
            )
            or port == 0
        ):
            raise ValueError(
                "Invalid browser origin."
            )

        # Remove duplicates while preserving order.
        if origin not in origins:
            origins.append(origin)

    return origins


def get_cors_origins() -> list[str]:
    """Return origins permitted by CORS middleware."""

    configured = os.getenv("API_CORS_ORIGINS")

    if configured is None:

        environment = os.getenv(
            "APP_ENV",
            "production",
        ).strip().lower()

        configured = (
            DEVELOPMENT_ORIGINS
            if environment == "development"
            else ""
        )

    return parse_origins(configured)


def get_trusted_origins() -> list[str]:
    """Return origins trusted for protected requests."""

    configured = os.getenv(
        "AUTH_ALLOWED_ORIGINS",
        "",
    )

    return parse_origins(configured)