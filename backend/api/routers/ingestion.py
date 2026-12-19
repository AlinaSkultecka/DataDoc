import logging
from fastapi import APIRouter, HTTPException, Depends
from backend.agent.exceptions import ResearchProviderError
from backend.api.schemas.ingestion import (
    ArticleIngestionRequest, BatchIngestionRequest, TopicIngestionRequest,
    ArticleIngestionResponse, BatchIngestionResponse,
)
from backend.api.services.ingestion_service import (
    ingest_single, ingest_batch, ingest_topic, IngestionBusyError,
)

from backend.api.dependencies.auth import require_admin, require_trusted_origin
from backend.api.schemas.health import ErrorResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/ingestion", tags=["Ingestion"], dependencies=[Depends(require_trusted_origin), Depends(require_admin)], responses={403: {"model": ErrorResponse, "description": "Administrator access or trusted origin required"}})


def _run(service, *args):
    try:
        return service(*args)
    except IngestionBusyError:
        raise HTTPException(409, "Another ingestion is running.") from None
    except ResearchProviderError:
        logger.exception("Research provider failed during ingestion")
        raise HTTPException(502, "Research provider unavailable.") from None
    except Exception:
        logger.exception("Ingestion request failed")
        raise HTTPException(500, "Ingestion could not be completed.") from None


@router.post("/article", response_model=ArticleIngestionResponse)
def article(request: ArticleIngestionRequest):
    return _run(ingest_single, request.pmcid)


@router.post("/batch", response_model=BatchIngestionResponse)
def batch(request: BatchIngestionRequest):
    return _run(ingest_batch, request.pmcids)


@router.post("/topic", response_model=BatchIngestionResponse)
def topic(request: TopicIngestionRequest):
    return _run(ingest_topic, request.query, request.retmax)
