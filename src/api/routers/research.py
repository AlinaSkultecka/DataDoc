import logging

from fastapi import APIRouter, HTTPException

from src.api.schemas.research import (
    ResearchRequest,
    ResearchResponse,
)

from src.api.services.research_service import (
    run_research,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/research",
    tags=["Research"],
)


@router.post(
    "",
    response_model=ResearchResponse,
    summary="Execute scientific research",
    description=(
        "Generate an evidence-based scientific answer "
        "with citations, literature sources and "
        "research workflow information."
    ),
)
def research(
    request: ResearchRequest,
) -> ResearchResponse:
    """Execute a scientific research question."""

    try:
        return run_research(request.question)

    except Exception:

        logger.exception(
            "Scientific research workflow failed"
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "The research workflow could not "
                "be completed. Please try again."
            ),
        ) from None