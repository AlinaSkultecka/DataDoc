import requests

from unittest.mock import patch, Mock

from src.agent.web_research import (
    search_web,
    extract_pmcid,
)

from src.agent.exceptions import ResearchProviderError


def assert_provider_error(expected_message):

    try:
        search_web("liver fibrosis")

    except ResearchProviderError as error:

        assert error.provider == "serpapi"

        assert error.message == expected_message

        print(f"PASS: {expected_message}")

    else:
        raise AssertionError(
            "Expected ResearchProviderError"
        )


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

        results = search_web("liver fibrosis")

        assert results == []

        print("PASS: Empty search results")


def test_malformed_url():

    result = extract_pmcid("https://[invalid")

    assert result is None

    print("PASS: Malformed URL rejected")


def main():

    test_timeout()

    test_connection_error()

    test_http_error()

    test_provider_error()

    test_invalid_response()

    test_empty_results()

    test_malformed_url()

    print("\nAll web error tests passed.")


if __name__ == "__main__":
    main()