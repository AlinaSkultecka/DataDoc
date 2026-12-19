import logging
import re

from fastapi import APIRouter, Depends, HTTPException, Query

from backend.api.dependencies.auth import get_current_user
from backend.api.schemas.health import ErrorResponse
from backend.api.schemas.articles import (
    ArticleStatus,
    ArticleResponse,
    ArticleListResponse,
)

from backend.api.services.article_service import (
    list_articles,
    get_article_details,
)


logger = logging.getLogger(__name__)


router = APIRouter(
    prefix="/api/v1/articles",
    tags=["Articles"],
    dependencies=[Depends(get_current_user)],
    responses={
        401: {
            "model": ErrorResponse,
            "description": "Authentication required",
        },
    },
)


@router.get(
    "",
    response_model=ArticleListResponse,
    summary="List scientific publications",
)
def articles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: ArticleStatus | None = None,
    search: str | None = Query(
        default=None,
        max_length=200,
    ),
    namespace: str | None = Query(
        default=None,
        min_length=1,
        max_length=255,
    ),
) -> ArticleListResponse:
    """Return a paginated scientific article library."""

    if namespace is not None and not namespace.strip():
        raise HTTPException(
            status_code=422,
            detail="Namespace cannot be empty",
        )

    try:
        return list_articles(
            page=page,
            page_size=page_size,
            status=status,
            search=search,
            namespace=namespace,
        )

    except Exception:

        logger.exception(
            "Article library retrieval failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve the article library.",
        ) from None


@router.get(
    "/{pmcid}",
    response_model=ArticleResponse,
    summary="Retrieve scientific publication details",
)
def article_details(pmcid: str) -> ArticleResponse:
    """Return details of an individual publication."""

    pmcid = pmcid.strip().upper()

    if not re.fullmatch(r"PMC[0-9]+", pmcid):
        raise HTTPException(
            status_code=422,
            detail="Invalid PMCID",
        )

    try:
        article = get_article_details(pmcid)

    except Exception:

        logger.exception(
            "Article details retrieval failed"
        )

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve article details.",
        ) from None

    if article is None:
        raise HTTPException(
            status_code=404,
            detail="Article not found",
        )

    return article
