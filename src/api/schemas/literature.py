from typing import Literal

from pydantic import BaseModel, Field


SourceType = Literal[
    "local_full_text",
    "pmc_abstract",
]

DiscoveryMethod = Literal[
    "local_retrieval",
    "pmc_search",
    "serpapi",
]


class SupportingPassage(BaseModel):
    """A scientific passage cited in the generated answer."""

    source_id: str

    chunk_id: str

    text: str

    page: int | None = None

    page_label: str | None = None

    source_type: SourceType

    discovery_method: DiscoveryMethod


class LiteratureSource(BaseModel):
    """A unique scientific publication cited in an answer."""

    pmcid: str

    title: str | None = None

    authors: list[str] = Field(default_factory=list)

    journal: str | None = None

    publication_date: str | None = None

    publication_year: int | None = None

    doi: str | None = None

    url: str

    source_types: list[SourceType] = Field(
        default_factory=list
    )

    discovery_methods: list[DiscoveryMethod] = Field(
        default_factory=list
    )

    citation_ids: list[str] = Field(
        default_factory=list
    )

    supporting_passages: list[SupportingPassage] = Field(
        default_factory=list
    )


class LiteratureResult(BaseModel):
    """Literature sources and metadata enrichment warnings."""

    sources: list[LiteratureSource] = Field(
        default_factory=list
    )

    warnings: list[str] = Field(
        default_factory=list
    )