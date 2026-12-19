
"""Unit tests for web research and PMCID extraction."""

from unittest.mock import patch, Mock

import pytest
import requests

from backend.agent.web_research import (
    search_web,
    extract_pmcid,
)
from backend.agent.exceptions import ResearchProviderError


@pytest.fixture(autouse=True)
def mock_serpapi_key(monkeypatch):
    """Provide a fake API key for unit tests."""

    monkeypatch.setattr(
        "backend.agent.web_research.get_required_env",
        lambda name: "test-api-key",
    )


def assert_provider_error(expected_message: str):
    """Verify the provider exception and its message."""

    with pytest.raises(ResearchProviderError) as exc_info:
        search_web("liver fibrosis")

    assert exc_info.value.provider == "serpapi"
    assert exc_info.value.message == expected_message


# ==================================================
# Provider error handling
# ==================================================


def test_timeout():
    with patch(
        "backend.agent.web_research.requests.get",
        side_effect=requests.Timeout(),
    ):
        assert_provider_error(
            "Search request timed out"
        )


def test_connection_error():
    with patch(
        "backend.agent.web_research.requests.get",
        side_effect=requests.ConnectionError(),
    ):
        assert_provider_error(
            "Search request failed"
        )


def test_http_error():
    response = Mock()
    response.status_code = 429

    response.raise_for_status.side_effect = (
        requests.HTTPError(response=response)
    )

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "HTTP request failed: 429"
        )


def test_provider_error():
    response = Mock()

    response.json.return_value = {
        "error": "Simulated provider error"
    }

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Search provider returned an error"
        )


def test_invalid_response():
    response = Mock()
    response.json.return_value = []

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid response format"
        )


def test_invalid_json():
    response = Mock()

    response.json.side_effect = ValueError(
        "Invalid JSON"
    )

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid JSON response"
        )


def test_invalid_organic_results():
    response = Mock()

    response.json.return_value = {
        "organic_results": None,
    }

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid organic results"
        )


def test_invalid_result_item():
    response = Mock()

    response.json.return_value = {
        "organic_results": ["invalid item"],
    }

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid organic results"
        )


def test_missing_configuration():
    with patch(
        "backend.agent.web_research.get_required_env",
        side_effect=ValueError(
            "Missing environment variable"
        ),
    ):
        with patch(
            "backend.agent.web_research.requests.get"
        ) as mock_get:

            assert_provider_error(
                "Missing provider configuration"
            )

            mock_get.assert_not_called()


# ==================================================
# Search results
# ==================================================


def test_empty_results():
    response = Mock()

    response.json.return_value = {
        "organic_results": []
    }

    with patch(
        "backend.agent.web_research.requests.get",
        return_value=response,
    ):
        assert search_web("liver fibrosis") == []


# ==================================================
# PMCID extraction
# ==================================================


@pytest.mark.parametrize(
    "url, expected",
    [
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC12816942/",
            "PMC12816942",
        ),
        (
            "https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5347653/",
            "PMC5347653",
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/PMC123/?test=1",
            "PMC123",
        ),
        (
            "https://example.com/articles/PMC12816942/",
            None,
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov.example.com/articles/PMC123/",
            None,
        ),
        (
            "https://pmc.ncbi.nlm.nih.gov/articles/invalid/",
            None,
        ),
        (
            "https://www.nature.com/articles/s41387-022-00187-2",
            None,
        ),
        (
            "https://europepmc.org/article/pmc/12816942",
            "PMC12816942",
        ),
        (
            "https://europepmc.org/article/PMC/PMC12816942",
            "PMC12816942",
        ),
        (
            "https://europepmc.org.example.com/article/pmc/123",
            None,
        ),
        (
            "https://[invalid",
            None,
        ),
    ],
    ids=[
        "standard-pmc-url",
        "legacy-pmc-url",
        "url-with-query",
        "unsupported-domain",
        "spoofed-pmc-domain",
        "invalid-pmcid",
        "non-pmc-publication",
        "europe-pmc-numeric",
        "europe-pmc-prefixed",
        "spoofed-europe-pmc-domain",
        "malformed-url",
    ],
)
def test_pmcid_extraction(url, expected):
    """Verify PMCID extraction and domain validation."""

    assert extract_pmcid(url) == expected
