import pytest

from backend.rag.ranking import diversify_results


@pytest.fixture
def sample_results():
    """Provide sample retrieval results for ranking tests."""

    return [
        {"id": "A1", "pmcid": "PMC111", "score": 0.95},
        {"id": "A2", "pmcid": "PMC111", "score": 0.93},
        {"id": "A3", "pmcid": "PMC111", "score": 0.91},
        {"id": "A4", "pmcid": "PMC111", "score": 0.89},
        {"id": "A5", "pmcid": "PMC111", "score": 0.87},
        {"id": "B1", "pmcid": "PMC222", "score": 0.85},
        {"id": "B2", "pmcid": "PMC222", "score": 0.83},
    ]


def test_result_count(sample_results):

    selected = diversify_results(
        sample_results,
        top_k=5,
        max_per_article=3,
    )

    assert len(selected) == 5


def test_article_diversity(sample_results):

    selected = diversify_results(
        sample_results,
        top_k=5,
        max_per_article=3,
    )

    pmcids = {
        result["pmcid"]
        for result in selected
    }

    assert pmcids == {"PMC111", "PMC222"}


def test_max_per_article(sample_results):

    selected = diversify_results(
        sample_results,
        top_k=5,
        max_per_article=3,
    )

    article_a_count = sum(
        result["pmcid"] == "PMC111"
        for result in selected
    )

    article_b_count = sum(
        result["pmcid"] == "PMC222"
        for result in selected
    )

    assert article_a_count == 3
    assert article_b_count == 2


def test_expected_selection(sample_results):

    selected = diversify_results(
        sample_results,
        top_k=5,
        max_per_article=3,
    )

    selected_ids = [
        result["id"]
        for result in selected
    ]

    assert selected_ids == [
        "A1", "A2", "A3", "B1", "B2"
    ]


def test_empty_results():

    selected = diversify_results(
        [],
        top_k=5,
        max_per_article=3,
    )

    assert selected == []


def test_backfill_when_diversity_is_limited(sample_results):

    single_article_results = [
        result
        for result in sample_results
        if result["pmcid"] == "PMC111"
    ]

    selected = diversify_results(
        single_article_results,
        top_k=5,
        max_per_article=3,
    )

    # The article limit is a soft limit.
    # Backfill results when there are not enough
    # different articles.

    assert len(selected) == 5


def test_no_duplicate_results(sample_results):

    selected = diversify_results(
        sample_results,
        top_k=5,
        max_per_article=3,
    )

    selected_ids = [
        result["id"]
        for result in selected
    ]

    assert len(selected_ids) == len(set(selected_ids))