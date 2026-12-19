import pytest

from argon2 import PasswordHasher

from backend.security.passwords import (
    MIN_PASSWORD_LENGTH,
    MAX_PASSWORD_LENGTH,
    validate_password,
    hash_password,
    verify_password,
    password_needs_rehash,
)


VALID_PASSWORD = "DataDoc-Test-Password-2026!"


def test_validate_valid_password():
    validate_password(VALID_PASSWORD)


def test_validate_minimum_length():
    validate_password("a" * MIN_PASSWORD_LENGTH)


def test_validate_maximum_length():
    validate_password("a" * MAX_PASSWORD_LENGTH)


def test_reject_short_password():
    with pytest.raises(ValueError):
        validate_password("short")


def test_reject_long_password():
    with pytest.raises(ValueError):
        validate_password(
            "a" * (MAX_PASSWORD_LENGTH + 1)
        )


def test_reject_empty_password():
    with pytest.raises(ValueError):
        validate_password("")


def test_reject_whitespace_password():
    with pytest.raises(ValueError):
        validate_password(" " * 20)


def test_reject_non_string_password():
    with pytest.raises(ValueError):
        validate_password(None)


def test_unicode_password():
    password = "Säkerhetslösenord-2026!"

    hashed = hash_password(password)

    assert verify_password(password, hashed)


def test_hash_password():
    hashed = hash_password(VALID_PASSWORD)

    assert hashed.startswith("$argon2id$")
    assert hashed != VALID_PASSWORD


def test_password_hashes_use_random_salts():
    first_hash = hash_password(VALID_PASSWORD)
    second_hash = hash_password(VALID_PASSWORD)

    assert first_hash != second_hash


def test_verify_correct_password():
    hashed = hash_password(VALID_PASSWORD)

    assert verify_password(
        VALID_PASSWORD,
        hashed,
    )


def test_verify_incorrect_password():
    hashed = hash_password(VALID_PASSWORD)

    assert not verify_password(
        "incorrect-password",
        hashed,
    )


def test_verify_invalid_hash():
    assert not verify_password(
        VALID_PASSWORD,
        "invalid-hash",
    )


def test_verify_empty_hash():
    assert not verify_password(
        VALID_PASSWORD,
        "",
    )


def test_verify_empty_password():
    hashed = hash_password(VALID_PASSWORD)

    assert not verify_password("", hashed)


def test_verify_oversized_password():
    hashed = hash_password(VALID_PASSWORD)

    assert not verify_password(
        "a" * (MAX_PASSWORD_LENGTH + 1),
        hashed,
    )


def test_current_hash_does_not_need_rehash():
    hashed = hash_password(VALID_PASSWORD)

    assert not password_needs_rehash(hashed)


def test_old_hash_needs_rehash():
    old_hasher = PasswordHasher(
        time_cost=1,
        memory_cost=8192,
        parallelism=1,
    )

    old_hash = old_hasher.hash(VALID_PASSWORD)

    assert password_needs_rehash(old_hash)

    assert verify_password(
        VALID_PASSWORD,
        old_hash,
    )