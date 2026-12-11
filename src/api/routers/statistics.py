import logging
from fastapi import APIRouter, Depends, HTTPException
from src.api.dependencies.auth import get_current_user
from src.api.schemas.health import ErrorResponse
from src.api.schemas.statistics import StatisticsResponse
from src.api.services.statistics_service import get_statistics

logger = logging.getLogger(__name__)
router = APIRouter(
    prefix="/api/v1/statistics",
    tags=["Statistics"],
    dependencies=[Depends(get_current_user)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Authentication required",
        },
    },
)


@router.get("", response_model=StatisticsResponse)
def statistics():
    try:
        return get_statistics()
    except Exception:
        logger.exception("Statistics retrieval failed")
        raise HTTPException(500, "Could not retrieve statistics.") from None
