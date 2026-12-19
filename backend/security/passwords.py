"""Secure password hashing and verification."""

from argon2 import PasswordHasher
from argon2.exceptions import (
    InvalidHashError,
    VerificationError,
)
from argon2.low_level import Type


# Password policy.
MIN_PASSWORD_LENGTH = 15
MAX_PASSWORD_LENGTH = 128


# Argon2id configuration.
_password_hasher = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
    type=Type.ID,
)


def validate_password(password: str) -> None:
    """Validate a new password against the password policy."""

    if not isinstance(password, str):
        raise ValueError("Password must be a string.")

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must contain at least "
            f"{MIN_PASSWORD_LENGTH} characters."
        )

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Password must contain no more than "
            f"{MAX_PASSWORD_LENGTH} characters."
        )

    if not password.strip():
        raise ValueError(
            "Password cannot contain only whitespace."
        )


def hash_password(password: str) -> str:
    """Validate and hash a new password using Argon2id."""

    validate_password(password)

    return _password_hasher.hash(password)


def verify_password(
    password: str,
    password_hash: str,
) -> bool:
    """Verify a password against its stored hash."""

    if not isinstance(password, str):
        return False

    if not isinstance(password_hash, str):
        return False

    if not password or len(password) > MAX_PASSWORD_LENGTH:
        return False

    if not password_hash:
        return False

    try:
        return _password_hasher.verify(
            password_hash,
            password,
        )

    except (VerificationError, InvalidHashError):
        return False


def password_needs_rehash(password_hash: str) -> bool:
    """Check whether a hash uses outdated security parameters."""

    return _password_hasher.check_needs_rehash(
        password_hash
    )