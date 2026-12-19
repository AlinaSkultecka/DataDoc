
"""Authenticated scientific research endpoints."""

import logging

from fastapi import APIRouter, Depends, HTTPException

from backend.api.dependencies.auth import (
    get_current_user,
    require_trusted_origin,
)

from backend.api.schemas.health import ErrorResponse

from backend.api.schemas.research import (
    ResearchRequest,
    ResearchResponse,
)

from backend.api.services.research_service import (
    run_research,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/research",
    tags=["Research"],

    # Security checks applied to all research endpoints.
    dependencies=[
        Depends(require_trusted_origin),
        Depends(get_current_user),
    ],

    # Document security errors in OpenAPI.
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Authentication required",
        },
        403: {
            "model": ErrorResponse,
            "description": "Request origin is not allowed",
        },
    },
)


@router.post(
    "",
    response_model=ResearchResponse,
    summary="Execute scientific research",
    description=(
        "Generate an evidence-based scientific answer "
        "with citations, literature sources and "
        "research workflow information. "
        "Requires an authenticated user."
    ),
)
def research(
    request: ResearchRequest,
) -> ResearchResponse:
    """Execute an authenticated scientific research question."""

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
