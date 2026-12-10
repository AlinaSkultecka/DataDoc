import logging
from fastapi import APIRouter, HTTPException, Depends
from src.agent.exceptions import ResearchProviderError
from src.api.schemas.ingestion import (
    ArticleIngestionRequest, BatchIngestionRequest, TopicIngestionRequest,
    ArticleIngestionResponse, BatchIngestionResponse,
)
from src.api.services.ingestion_service import (
    ingest_single, ingest_batch, ingest_topic, IngestionBusyError,
)

from src.api.security import require_ingestion_key

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/ingestion", tags=["Ingestion"], dependencies=[Depends(require_ingestion_key)])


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
