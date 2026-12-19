from threading import Lock
from backend.ingestion.pipeline import index_article, index_articles, index_research_topic
from backend.settings import get_pinecone_namespace
from backend.api.schemas.ingestion import ArticleIngestionResponse, BatchIngestionResponse

# Serialize ingestion requests within this server process.
_ingestion_lock = Lock()


class IngestionBusyError(RuntimeError):
    pass


def _execute(operation, *args, **kwargs):
    if not _ingestion_lock.acquire(blocking=False):
        raise IngestionBusyError("Another ingestion is running")
    try:
        return operation(*args, **kwargs)
    finally:
        _ingestion_lock.release()


def _public_article(result):
    # Never return raw provider or database exception messages.
    return ArticleIngestionResponse(
        pmcid=result["pmcid"], status=result["status"],
        chunk_count=result.get("chunk_count", 0), namespace=result["namespace"],
        error="Article indexing failed." if result["status"] == "failed" else None,
    )


def _public_batch(result):
    return BatchIngestionResponse(
        **{key: result[key] for key in (
            "total", "indexed", "skipped", "failed", "chunks_indexed", "namespace"
        )},
        articles=[_public_article(article) for article in result["articles"]],
    )


def ingest_single(pmcid):
    return _public_article(_execute(index_article, pmcid, namespace=get_pinecone_namespace()))


def ingest_batch(pmcids):
    return _public_batch(_execute(index_articles, pmcids, namespace=get_pinecone_namespace()))


def ingest_topic(query, retmax):
    return _public_batch(_execute(index_research_topic, query, retmax=retmax))
