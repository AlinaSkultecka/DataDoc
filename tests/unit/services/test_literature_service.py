from unittest.mock import Mock

import pandas as pd
import pytest

from backend.agent.citations import validate_citations
from backend.agent.exceptions import ResearchProviderError

from backend.api.services import literature_service
from backend.api.services.literature_service import (
    build_literature_sources,
)

from backend.api.schemas.research import ResearchRequest
from backend.research import research


def make_chunk(
    pmcid: str,
    chunk_index: int = 0,
    metadata: dict | None = None,
) -> dict:

    return {
        "id": f"{pmcid}_{chunk_index}",
        "pmcid": pmcid,
        "score": 0.85,
        "text": f"Scientific evidence {pmcid}, {chunk_index}.",
        "page": chunk_index,
        "source": (
            f"https://pmc.ncbi.nlm.nih.gov/"
            f"articles/{pmcid}/"
        ),
        "metadata": {
            "page_label": str(chunk_index + 1),
            "source_type": "local_full_text",
            "discovery_method": "local_retrieval",
            **(metadata or {}),
        },
    }


@pytest.fixture
def chunks():

    return [
        make_chunk("PMC100", 0),
        make_chunk("PMC200", 0),
        make_chunk("PMC100", 1),
        make_chunk("PMC300", 0),
    ]


@pytest.fixture
def complete_metadata():

    return {
        "title": "Simulated scientific publication",
        "author_names": ["Smith J", "Brown A"],
        "journal": "Simulated Research Journal",
        "pubdate": "2025 Jan 15",
        "doi": "10.0000/test",
    }


def test_empty_citations(monkeypatch):

    provider = Mock()

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        provider,
    )

    result = build_literature_sources([], [])

    assert result.sources == []
    assert result.warnings == []

    provider.assert_not_called()


def test_group_citations_by_article(chunks):

    citations = validate_citations(
        answer="Research findings [S1][S2][S3].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    assert len(result.sources) == 2

    assert result.sources[0].pmcid == "PMC100"

    assert result.sources[0].citation_ids == [
        "S1",
        "S3",
    ]

    assert result.sources[1].pmcid == "PMC200"

    assert result.sources[1].citation_ids == ["S2"]


def test_exclude_uncited_articles(chunks):

    citations = validate_citations(
        answer="Research findings [S2].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    assert len(result.sources) == 1

    assert result.sources[0].pmcid == "PMC200"


def test_preserve_exact_passage(chunks):

    citations = validate_citations(
        answer="Research findings [S3].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    passage = result.sources[0].supporting_passages[0]

    assert passage.source_id == "S3"

    assert passage.text == chunks[2]["text"]

    assert passage.chunk_id == chunks[2]["id"]

    assert passage.page == chunks[2]["page"]

    assert passage.page_label == "2"


def test_duplicate_citations(chunks):

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    citations.append(citations[0].copy())

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    assert len(result.sources) == 1

    assert result.sources[0].citation_ids == ["S1"]

    assert len(
        result.sources[0].supporting_passages
    ) == 1


def test_preserve_citation_order(chunks):

    citations = validate_citations(
        answer="Research findings [S2][S3][S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    assert [
        source.pmcid
        for source in result.sources
    ] == [
        "PMC200",
        "PMC100",
    ]

    assert result.sources[1].citation_ids == [
        "S3",
        "S1",
    ]


def test_missing_supporting_passage(chunks):

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    with pytest.raises(
        ValueError,
        match="Missing supporting passage",
    ):
        build_literature_sources(
            citations,
            [],
            enrich_metadata=False,
        )


def test_citation_metadata_mismatch(chunks):

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    citations[0]["pmcid"] = "PMC999"

    with pytest.raises(
        ValueError,
        match="Citation metadata mismatch",
    ):
        build_literature_sources(
            citations,
            chunks,
            enrich_metadata=False,
        )


def test_missing_metadata_is_not_invented(chunks):

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    source = result.sources[0]

    assert source.title is None
    assert source.authors == []
    assert source.journal is None
    assert source.doi is None
    assert source.publication_year is None


def test_complete_metadata_skips_provider(
    monkeypatch,
    complete_metadata,
):

    chunks = [
        make_chunk(
            "PMC100",
            metadata=complete_metadata,
        )
    ]

    provider = Mock()

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        provider,
    )

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
    )

    source = result.sources[0]

    assert source.title == complete_metadata["title"]

    assert source.authors == ["Smith J", "Brown A"]

    assert source.publication_year == 2025

    assert result.warnings == []

    provider.assert_not_called()


def test_batch_metadata_enrichment(
    monkeypatch,
    chunks,
    complete_metadata,
):

    provider = Mock(
        return_value=pd.DataFrame([
            {
                "pmcid": "PMC100",
                **complete_metadata,
            },
            {
                "pmcid": "PMC200",
                **complete_metadata,
            },
        ])
    )

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        provider,
    )

    citations = validate_citations(
        answer="Research findings [S1][S2][S3].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
    )

    provider.assert_called_once_with(
        ["100", "200"]
    )

    assert len(result.sources) == 2

    assert result.sources[0].publication_year == 2025

    assert result.sources[1].doi == "10.0000/test"

    assert result.warnings == []


def test_provider_failure_preserves_citations(
    monkeypatch,
    chunks,
):

    provider = Mock(
        side_effect=ResearchProviderError(
            provider="pmc",
            message="Research request timed out",
        )
    )

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        provider,
    )

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
    )

    assert len(result.sources) == 1

    assert result.sources[0].citation_ids == ["S1"]

    assert result.sources[0].title is None

    assert result.warnings


def test_missing_provider_metadata(
    monkeypatch,
    chunks,
):

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        Mock(return_value=pd.DataFrame()),
    )

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
    )

    assert len(result.sources) == 1

    assert result.sources[0].pmcid == "PMC100"

    assert "PMC100" in result.warnings[0]


def test_existing_metadata_not_overwritten(
    monkeypatch,
    complete_metadata,
):

    chunks = [
        make_chunk(
            "PMC100",
            metadata={
                "title": "Existing article title",
            },
        )
    ]

    monkeypatch.setattr(
        literature_service,
        "pmc_esummary",
        Mock(
            return_value=pd.DataFrame([
                {
                    "pmcid": "PMC100",
                    **complete_metadata,
                }
            ])
        ),
    )

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
    )

    assert (
        result.sources[0].title
        == "Existing article title"
    )

    assert result.sources[0].journal is not None


def test_abstract_source_type():

    chunks = [
        make_chunk(
            "PMC100",
            metadata={
                "source_type": "pmc_abstract",
                "discovery_method": "serpapi",
                "page_label": None,
            },
        )
    ]

    chunks[0]["page"] = None

    citations = validate_citations(
        answer="Research findings [S1].",
        chunks=chunks,
    )

    result = build_literature_sources(
        citations,
        chunks,
        enrich_metadata=False,
    )

    source = result.sources[0]

    assert source.source_types == ["pmc_abstract"]

    assert source.discovery_methods == ["serpapi"]

    assert source.supporting_passages[0].page is None


def test_pmc_summary_author_names_and_doi(
    monkeypatch,
):

    payload = {
        "result": {
            "100": {
                "title": "Simulated publication",
                "pubdate": "2025 Jan",
                "fulljournalname": "Research Journal",
                "authors": [
                    {"name": "Smith J"},
                    {"name": "Brown A"},
                ],
                "articleids": [
                    {
                        "idtype": "pmcid",
                        "value": "PMC100",
                    },
                    {
                        "idtype": "doi",
                        "value": "10.0000/test",
                    },
                ],
            }
        }
    }

    monkeypatch.setattr(
        research,
        "_request_json",
        Mock(return_value=payload),
    )

    result = research.pmc_esummary(
        ["100"],
        sleep_s=0,
    )

    article = result.iloc[0]

    assert article["authors"] == "Smith J, Brown A"

    assert article["author_names"] == [
        "Smith J",
        "Brown A",
    ]

    assert article["doi"] == "10.0000/test"


def test_question_whitespace_normalization():

    request = ResearchRequest(
        question="  What is liver fibrosis?  "
    )

    assert request.question == "What is liver fibrosis?"


@pytest.mark.parametrize(
    "question",
    [
        "",
        "   ",
        "x" * 2001,
    ],
)
def test_invalid_research_question(question):

    with pytest.raises(ValueError):
        ResearchRequest(question=question)