"""Tests for browser origin configuration."""

import pytest

from backend.security.origins import (
    parse_origins,
    get_cors_origins,
    get_trusted_origins,
)


def test_parse_single_origin():

    assert parse_origins(
        "https://app.example.com"
    ) == [
        "https://app.example.com",
    ]


def test_parse_multiple_origins():

    assert parse_origins(
        "http://localhost:5173,"
        "https://app.example.com"
    ) == [
        "http://localhost:5173",
        "https://app.example.com",
    ]


def test_parse_removes_whitespace():

    assert parse_origins(
        "  http://localhost:5173  "
    ) == [
        "http://localhost:5173",
    ]


def test_parse_removes_duplicates():

    assert parse_origins(
        "https://app.example.com,"
        "https://app.example.com"
    ) == [
        "https://app.example.com",
    ]


def test_parse_ignores_empty_entries():

    assert parse_origins(
        ",,https://app.example.com,,"
    ) == [
        "https://app.example.com",
    ]


def test_parse_empty_configuration():

    assert parse_origins("") == []


@pytest.mark.parametrize(
    "origin",
    [
        "*",
        "null",
        "ftp://example.com",
        "example.com",
        "https://*.example.com",
        "https://example.com/",
        "https://example.com/login",
        "https://example.com?query=1",
        "https://example.com#fragment",
        "https://user@example.com",
        "https://user:password@example.com",
        "https://example.com:abc",
        "https://example.com:99999",
        "https://example.com:0",
        "https://example.com:",
        "https://",
        "https://exam ple.com",
        "https://example.com?",
        "https://example.com#",
        "https://[invalid",
        "https://example.com\\evil",
    ],
)
def test_invalid_origins_are_rejected(origin):

    with pytest.raises(
        ValueError,
        match="Invalid browser origin.",
    ):
        parse_origins(origin)


def test_cors_reads_environment(monkeypatch):

    monkeypatch.setenv(
        "API_CORS_ORIGINS",
        "https://app.example.com",
    )

    assert get_cors_origins() == [
        "https://app.example.com",
    ]


def test_cors_development_defaults(monkeypatch):

    monkeypatch.delenv(
        "API_CORS_ORIGINS",
        raising=False,
    )

    monkeypatch.setenv(
        "APP_ENV",
        "development",
    )

    assert get_cors_origins() == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_cors_production_fails_closed(monkeypatch):

    monkeypatch.delenv(
        "API_CORS_ORIGINS",
        raising=False,
    )

    monkeypatch.setenv(
        "APP_ENV",
        "production",
    )

    assert get_cors_origins() == []


def test_cors_empty_configuration(monkeypatch):

    monkeypatch.setenv(
        "API_CORS_ORIGINS",
        "",
    )

    assert get_cors_origins() == []


def test_trusted_origins_read_environment(monkeypatch):

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        "https://app.example.com",
    )

    assert get_trusted_origins() == [
        "https://app.example.com",
    ]


def test_trusted_origins_fail_closed(monkeypatch):

    monkeypatch.delenv(
        "AUTH_ALLOWED_ORIGINS",
        raising=False,
    )

    assert get_trusted_origins() == []


def test_trusted_origins_reject_wildcard(monkeypatch):

    monkeypatch.setenv(
        "AUTH_ALLOWED_ORIGINS",
        "*",
    )

    with pytest.raises(ValueError):
        get_trusted_origins()