import pytest
import requests

from unittest.mock import patch, Mock

from src.agent.web_research import (
    search_web,
    extract_pmcid,
)

from src.agent.exceptions import ResearchProviderError


@pytest.fixture(autouse=True)
def mock_serpapi_key(monkeypatch):
    """Provide a fake API key for unit tests."""

    monkeypatch.setattr(
        "src.agent.web_research.get_required_env",
        lambda name: "test-api-key",
    )


def assert_provider_error(expected_message: str):
    """Verify the provider exception and its message."""

    with pytest.raises(ResearchProviderError) as exc_info:
        search_web("liver fibrosis")

    assert exc_info.value.provider == "serpapi"

    assert exc_info.value.message == expected_message


def test_timeout():

    with patch(
        "src.agent.web_research.requests.get",
        side_effect=requests.Timeout(),
    ):
        assert_provider_error(
            "Search request timed out"
        )


def test_connection_error():

    with patch(
        "src.agent.web_research.requests.get",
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
        "src.agent.web_research.requests.get",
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
        "src.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Search provider returned an error"
        )


def test_invalid_response():

    response = Mock()

    response.json.return_value = []

    with patch(
        "src.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid response format"
        )


def test_empty_results():

    response = Mock()

    response.json.return_value = {
        "organic_results": []
    }

    with patch(
        "src.agent.web_research.requests.get",
        return_value=response,
    ):
        assert search_web("liver fibrosis") == []


def test_malformed_url():

    assert extract_pmcid(
        "https://[invalid"
    ) is None


def test_invalid_json():

    response = Mock()

    response.json.side_effect = ValueError(
        "Invalid JSON"
    )

    with patch(
        "src.agent.web_research.requests.get",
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
        "src.agent.web_research.requests.get",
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
        "src.agent.web_research.requests.get",
        return_value=response,
    ):
        assert_provider_error(
            "Invalid organic results"
        )


def test_missing_configuration():

    with patch(
        "src.agent.web_research.get_required_env",
        side_effect=ValueError("Missing environment variable"),
    ):
        with patch(
            "src.agent.web_research.requests.get"
        ) as mock_get:

            assert_provider_error(
                "Missing provider configuration"
            )

            mock_get.assert_not_called()