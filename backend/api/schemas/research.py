from typing import Literal

from pydantic import BaseModel, Field, field_validator

from backend.api.schemas.literature import LiteratureSource


class ResearchRequest(BaseModel):
    """Research question submitted by the frontend."""

    question: str = Field(
        min_length=1,
        max_length=2000,
        description="Scientific research question",
    )

    @field_validator("question", mode="before")
    @classmethod
    def normalize_question(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value


class ResearchTrace(BaseModel):
    """Public information about the research workflow."""

    strategy: Literal[
        "semantic",
        "diversified",
    ] | None = None

    routing_reason: str | None = None

    evidence_reason: str | None = None

    retrieved_chunk_count: int = 0

    external_query: str | None = None

    external_search_performed: bool = False

    external_chunk_count: int = 0

    web_query: str | None = None

    web_search_performed: bool = False

    web_chunk_count: int = 0


class ResearchResponse(BaseModel):
    """Scientific answer with its supporting literature."""

    question: str

    answer: str

    evidence_sufficient: bool

    literature_sources: list[LiteratureSource] = Field(
        default_factory=list
    )

    research: ResearchTrace

    warnings: list[str] = Field(
        default_factory=list
    )