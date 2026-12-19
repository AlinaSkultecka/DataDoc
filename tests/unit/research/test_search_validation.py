import pytest

from backend.agent.search_validation import validate_search_query


@pytest.mark.parametrize(
    "query",
    [
        'asprosin AND ("liver fibrosis" OR cirrhosis)',
        '("GDF-15" OR GDF15) AND "liver fibrosis"',
        'aspirin AND "hepatic fibrosis"',
    ],
)
def test_valid_queries(query):

    assert validate_search_query(query) == query


@pytest.mark.parametrize(
    "query",
    [
        "",
        'asprosin OR "FGF21"?',
        '(asprosin AND fibrosis',
        ')asprosin AND fibrosis(',
        'asprosin AND "liver fibrosis',
        "a" * 501,
    ],
)
def test_invalid_queries(query):

    with pytest.raises(ValueError):

        validate_search_query(query)


def test_whitespace_normalization():

    query = "  aspirin AND fibrosis  "

    assert validate_search_query(query) == (
        "aspirin AND fibrosis"
    )


def test_maximum_query_length():

    query = "a" * 500

    assert validate_search_query(query) == query


def test_whitespace_only_query():

    with pytest.raises(ValueError):

        validate_search_query("   ")