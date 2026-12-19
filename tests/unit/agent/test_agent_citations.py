import pytest

from backend.agent.citations import validate_citations


@pytest.fixture
def sample_chunks():
    """Provide reusable scientific evidence for citation tests."""

    return [
        {
            "id": "PMC1234567_0",
            "pmcid": "PMC1234567",
            "page": 2,
            "source": (
                "https://pmc.ncbi.nlm.nih.gov/"
                "articles/PMC1234567/"
            ),
            "text": "Example scientific evidence.",
            "metadata": {
                "title": "Example scientific article",
                "page_label": "3",
                "source_type": "local_full_text",
                "discovery_method": "local_retrieval",
            },
        },
        {
            "id": "PMC7654321_abstract",
            "pmcid": "PMC7654321",
            "page": None,
            "source": (
                "https://pmc.ncbi.nlm.nih.gov/"
                "articles/PMC7654321/"
            ),
            "text": "Example external scientific evidence.",
            "metadata": {
                "title": "Example external article",
                "source_type": "pmc_abstract",
                "discovery_method": "serpapi",
            },
        },
    ]


def test_valid_citations(sample_chunks):

    citations = validate_citations(
        answer="Scientific evidence [S1][S2].",
        chunks=sample_chunks,
    )

    assert len(citations) == 2

    assert citations[0]["source_id"] == "S1"
    assert citations[1]["source_id"] == "S2"

    assert citations[0]["pmcid"] == "PMC1234567"
    assert citations[1]["pmcid"] == "PMC7654321"


def test_duplicate_citations(sample_chunks):

    citations = validate_citations(
        answer="Evidence [S1]. More evidence [S1].",
        chunks=sample_chunks,
    )

    assert len(citations) == 1

    assert citations[0]["source_id"] == "S1"


def test_invalid_citation(sample_chunks):

    with pytest.raises(ValueError):

        validate_citations(
            answer="Unsupported citation [S9].",
            chunks=sample_chunks,
        )


def test_missing_citations(sample_chunks):

    with pytest.raises(ValueError):

        validate_citations(
            answer="Answer without scientific citations.",
            chunks=sample_chunks,
        )


def test_citation_order(sample_chunks):

    citations = validate_citations(
        answer="First [S2], then [S1].",
        chunks=sample_chunks,
    )

    assert citations[0]["source_id"] == "S2"
    assert citations[1]["source_id"] == "S1"


def test_local_citation_metadata(sample_chunks):

    citations = validate_citations(
        answer="Local evidence [S1].",
        chunks=sample_chunks,
    )

    citation = citations[0]

    assert citation["source_type"] == "local_full_text"

    assert citation["discovery_method"] == "local_retrieval"

    assert citation["page"] == 2

    assert citation["page_label"] == "3"


def test_external_citation_metadata(sample_chunks):

    citations = validate_citations(
        answer="External evidence [S2].",
        chunks=sample_chunks,
    )

    citation = citations[0]

    assert citation["source_type"] == "pmc_abstract"

    assert citation["discovery_method"] == "serpapi"

    assert citation["page"] is None

    assert citation["title"] == "Example external article"