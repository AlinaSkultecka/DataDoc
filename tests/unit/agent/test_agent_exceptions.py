import pytest

from backend.agent.exceptions import ResearchProviderError


def test_provider_identification():

    error = ResearchProviderError(
        provider="serpapi",
        message="Search request failed",
    )

    assert error.provider == "serpapi"


def test_error_message():

    error = ResearchProviderError(
        provider="serpapi",
        message="Search request failed",
    )

    assert error.message == "Search request failed"


def test_exception_formatting():

    error = ResearchProviderError(
        provider="serpapi",
        message="Search request failed",
    )

    assert str(error) == "serpapi: Search request failed"


def test_runtime_error_inheritance():

    error = ResearchProviderError(
        provider="serpapi",
        message="Search request failed",
    )

    assert isinstance(error, RuntimeError)


def test_provider_error_raised():

    with pytest.raises(
        ResearchProviderError,
        match="serpapi: Search request failed",
    ):
        raise ResearchProviderError(
            provider="serpapi",
            message="Search request failed",
        )