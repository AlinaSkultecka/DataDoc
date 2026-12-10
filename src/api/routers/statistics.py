import logging
from fastapi import APIRouter, HTTPException
from src.api.schemas.statistics import StatisticsResponse
from src.api.services.statistics_service import get_statistics

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/statistics", tags=["Statistics"])


@router.get("", response_model=StatisticsResponse)
def statistics():
    try:
        return get_statistics()
    except Exception:
        logger.exception("Statistics retrieval failed")
        raise HTTPException(500, "Could not retrieve statistics.") from None
