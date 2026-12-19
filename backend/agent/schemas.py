from pydantic import BaseModel, Field

from backend.agent.state import RetrievalStrategy


class RoutingDecision(BaseModel):
    """Structured output for retrieval routing."""

    strategy: RetrievalStrategy = Field(
        description="The most appropriate retrieval strategy"
    )

    reason: str = Field(
        description="A short explanation of the selected strategy"
    )


class EvidenceAssessment(BaseModel):
    """Structured output for scientific evidence evaluation."""

    sufficient: bool = Field(
        description="Whether the evidence can answer the question"
    )

    reason: str = Field(
        description="Explanation of the evidence assessment"
    )

class SearchQueryDecision(BaseModel):
    """Structured output for external search planning."""

    query: str = Field(
        min_length=1,
        max_length=500,
        description="A scientific search query for PMC",
    )

    reason: str = Field(
        description="Explanation of the search strategy"
    )