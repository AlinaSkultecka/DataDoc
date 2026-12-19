"""Unit tests for authentication session tokens."""

from datetime import datetime, timedelta, timezone

import hashlib
import pytest

from backend.security.tokens import (
    TOKEN_LENGTH,
    TOKEN_HASH_LENGTH,
    SESSION_LIFETIME_HOURS,
    generate_session_token,
    is_valid_session_token,
    hash_session_token,
    utc_now,
    calculate_session_expiration,
    is_session_expired,
)


def test_generate_session_token():
    token = generate_session_token()

    assert isinstance(token, str)
    assert len(token) == TOKEN_LENGTH


def test_generated_token_is_valid():
    token = generate_session_token()

    assert is_valid_session_token(token)


def test_generated_tokens_are_unique():
    tokens = {
        generate_session_token()
        for _ in range(100)
    }

    assert len(tokens) == 100


def test_reject_empty_token():
    assert not is_valid_session_token("")


def test_reject_short_token():
    assert not is_valid_session_token("abc")


def test_reject_long_token():
    assert not is_valid_session_token("a" * 44)


def test_reject_invalid_characters():
    assert not is_valid_session_token("!" * 43)


def test_reject_non_string_token():
    assert not is_valid_session_token(None)


def test_hash_session_token():
    token = generate_session_token()

    token_hash = hash_session_token(token)

    assert len(token_hash) == TOKEN_HASH_LENGTH
    assert token_hash != token


def test_token_hash_matches_sha256():
    token = generate_session_token()

    expected = hashlib.sha256(
        token.encode("ascii")
    ).hexdigest()

    assert hash_session_token(token) == expected


def test_token_hash_is_deterministic():
    token = generate_session_token()

    assert (
        hash_session_token(token)
        == hash_session_token(token)
    )


def test_different_tokens_have_different_hashes():
    first = generate_session_token()
    second = generate_session_token()

    assert (
        hash_session_token(first)
        != hash_session_token(second)
    )


def test_reject_hashing_invalid_token():
    with pytest.raises(ValueError):
        hash_session_token("invalid-token")


def test_utc_now_returns_naive_datetime():
    result = utc_now()

    assert isinstance(result, datetime)
    assert result.tzinfo is None


def test_utc_now_matches_current_utc_time():
    before = datetime.now(timezone.utc).replace(
        tzinfo=None
    )

    result = utc_now()

    after = datetime.now(timezone.utc).replace(
        tzinfo=None
    )

    assert before <= result <= after


def test_calculate_session_expiration():
    created_at = datetime(2026, 12, 11, 10, 0)

    expires_at = calculate_session_expiration(
        created_at
    )

    assert expires_at == created_at + timedelta(
        hours=SESSION_LIFETIME_HOURS
    )


def test_expiration_without_creation_timestamp():
    before = utc_now()

    expires_at = calculate_session_expiration()

    after = utc_now()

    lifetime = timedelta(
        hours=SESSION_LIFETIME_HOURS
    )

    assert (
        before + lifetime
        <= expires_at
        <= after + lifetime
    )


def test_expiration_normalizes_timezone():
    created_at = datetime(
        2026, 12, 11, 10, 0,
        tzinfo=timezone(timedelta(hours=1)),
    )

    expires_at = calculate_session_expiration(
        created_at
    )

    assert expires_at == datetime(
        2026, 12, 12, 9, 0
    )


def test_session_not_expired():
    now = datetime(2026, 12, 11, 10, 0)

    expires_at = now + timedelta(hours=1)

    assert not is_session_expired(
        expires_at,
        now,
    )


def test_session_expired():
    now = datetime(2026, 12, 11, 10, 0)

    expires_at = now - timedelta(seconds=1)

    assert is_session_expired(
        expires_at,
        now,
    )


def test_session_expires_at_exact_timestamp():
    now = datetime(2026, 12, 11, 10, 0)

    assert is_session_expired(now, now)


def test_session_expiration_uses_current_time():
    expires_at = utc_now() - timedelta(hours=1)

    assert is_session_expired(expires_at)


def test_session_expiration_with_timezones():
    expires_at = datetime(
        2026, 12, 11, 10, 0,
        tzinfo=timezone.utc,
    )

    now = datetime(
        2026, 12, 11, 11, 0,
        tzinfo=timezone(timedelta(hours=1)),
    )

    assert is_session_expired(expires_at, now)