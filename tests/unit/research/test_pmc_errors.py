import pytest
import requests

from unittest.mock import Mock, patch

from backend.research.research import (
    pmc_esearch,
    pmc_esummary,
    fetch_pmc_abstract,
)

from backend.agent.exceptions import ResearchProviderError


def assert_provider_error(
    function,
    expected_message: str,
):
    """Verify a normalized PMC provider exception."""

    with pytest.raises(ResearchProviderError) as exc_info:
        function()

    assert exc_info.value.provider == "pmc"

    assert exc_info.value.message == expected_message


def test_search_timeout():

    with patch(
        "backend.research.research.SESSION.get",
        side_effect=requests.Timeout(),
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Research request timed out",
        )


def test_connection_error():

    with patch(
        "backend.research.research.SESSION.get",
        side_effect=requests.ConnectionError(),
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Research request failed",
        )


def test_http_error():

    response = Mock()

    response.status_code = 503

    response.raise_for_status.side_effect = (
        requests.HTTPError(response=response)
    )

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "HTTP request failed: 503",
        )


def test_invalid_json():

    response = Mock()

    response.json.side_effect = ValueError(
        "Invalid JSON"
    )

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Invalid JSON response",
        )


def test_invalid_response_format():

    response = Mock()

    response.json.return_value = []

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Invalid response format",
        )


def test_provider_error():

    response = Mock()

    response.json.return_value = {
        "error": "Simulated provider failure",
    }

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Research provider returned an error",
        )


def test_invalid_search_response():

    response = Mock()

    response.json.return_value = {}

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Invalid search response",
        )


def test_invalid_article_ids():

    response = Mock()

    response.json.return_value = {
        "esearchresult": {
            "idlist": ["invalid-id"],
        }
    }

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esearch("liver fibrosis"),
            "Invalid article ID list",
        )


def test_empty_search_results():

    response = Mock()

    response.json.return_value = {
        "esearchresult": {
            "idlist": [],
        }
    }

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert pmc_esearch("liver fibrosis") == []


def test_successful_search():

    response = Mock()

    response.json.return_value = {
        "esearchresult": {
            "idlist": ["123", "456"],
        }
    }

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert pmc_esearch(
            "liver fibrosis"
        ) == ["123", "456"]


def test_invalid_summary_response():

    response = Mock()

    response.json.return_value = {
        "result": [],
    }

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: pmc_esummary(
                ["123"],
                sleep_s=0,
            ),
            "Invalid summary response",
        )


def test_invalid_xml():

    response = Mock()

    response.text = "<invalid"

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: fetch_pmc_abstract("PMC123"),
            "Invalid XML response",
        )


def test_xml_provider_error():

    response = Mock()

    response.text = (
        "<pmc-articleset>"
        "<ERROR>Simulated failure</ERROR>"
        "</pmc-articleset>"
    )

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: fetch_pmc_abstract("PMC123"),
            "Research provider returned an error",
        )


def test_successful_abstract():

    response = Mock()

    response.text = """
    <pmc-articleset>
        <article>
            <front>
                <article-meta>
                    <abstract>
                        <p>Scientific evidence.</p>
                        <p>Research findings.</p>
                    </abstract>
                </article-meta>
            </front>
        </article>
    </pmc-articleset>
    """

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        abstract = fetch_pmc_abstract("PMC123")

        assert abstract == (
            "Scientific evidence.\n\n"
            "Research findings."
        )


def test_missing_abstract():

    response = Mock()

    response.text = (
        "<pmc-articleset>"
        "<article></article>"
        "</pmc-articleset>"
    )

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert fetch_pmc_abstract("PMC123") == ""


def test_unexpected_xml_document():

    response = Mock()

    response.text = "<html>Service unavailable</html>"

    with patch(
        "backend.research.research.SESSION.get",
        return_value=response,
    ):
        assert_provider_error(
            lambda: fetch_pmc_abstract("PMC123"),
            "Invalid article XML response",
        )