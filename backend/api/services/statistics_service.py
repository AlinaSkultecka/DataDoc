import logging
from sqlalchemy import select, func, case
from backend.core.database import SessionLocal
from backend.core.models import Article
from backend.settings import get_pinecone_namespace
from backend.rag.vector_store import get_namespace_count
from backend.api.schemas.statistics import StatisticsResponse

logger = logging.getLogger(__name__)


def get_statistics():
    namespace = get_pinecone_namespace()
    counts = dict.fromkeys(("discovered", "downloaded", "processed", "indexed", "failed"), 0)
    registered_chunks = 0
    # Count all statuses, but sum chunks only for indexed articles in the active namespace.
    statement = select(
        Article.status, func.count(),
        func.sum(case((Article.indexed_namespace == namespace, Article.chunk_count), else_=0)),
    ).group_by(Article.status)
    with SessionLocal() as session:
        for status, count, chunks in session.execute(statement):
            counts[status] = count
            if status == "indexed":
                registered_chunks = chunks or 0
    try:
        vectors = get_namespace_count(namespace)
    except Exception:
        logger.exception("Pinecone statistics unavailable")
        vectors = None
    return StatisticsResponse(
        total_articles=sum(counts.values()), articles_by_status=counts,
        namespace=namespace, registered_chunks=registered_chunks,
        pinecone_vectors=vectors,
        vector_count_matches=None if vectors is None else vectors == registered_chunks,
    )
