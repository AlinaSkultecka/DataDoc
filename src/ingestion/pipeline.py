import logging

from src.config import PINECONE_NAMESPACE
from src.ingestion.ingestion import ingest_article
from src.rag.embeddings import embed_documents
from src.rag.vector_store import upsert_documents
from src.ingestion.registry import (
    get_article,
    update_article_status,
    register_article,
    is_article_indexed,
)
from src.research.research import pmc_esearch


logger = logging.getLogger(__name__)


def index_article(pmcid: str) -> dict:
    """Process and index a research article in Pinecone."""

    pmcid = pmcid.strip().upper()

    # Skip articles indexed in the active namespace.
    if is_article_indexed(pmcid, PINECONE_NAMESPACE):

        article = get_article(pmcid)

        return {
            "pmcid": pmcid,
            "status": "skipped",
            "chunk_count": article.chunk_count,
            "namespace": PINECONE_NAMESPACE,
        }

    try:
        # Step 1: Prepare preprocessed document chunks.
        documents = ingest_article(pmcid)

        if not documents:
            return {
                "pmcid": pmcid,
                "status": "failed",
                "chunk_count": 0,
                "namespace": PINECONE_NAMESPACE,
            }

        # Step 2: Generate embeddings.
        vectors = embed_documents(documents)

        # Step 3: Store vectors in the active namespace.
        count = upsert_documents(
            documents=documents,
            vectors=vectors,
            namespace=PINECONE_NAMESPACE,
        )

        if count != len(documents):
            raise RuntimeError("Incomplete article indexing")

        # Step 4: Confirm successful indexing in SQL Server.
        update_article_status(
            pmcid,
            status="indexed",
            chunk_count=count,
            namespace=PINECONE_NAMESPACE,
        )

        logger.info(
            "Indexed article %s with %s chunks in %s",
            pmcid,
            count,
            PINECONE_NAMESPACE,
        )

        return {
            "pmcid": pmcid,
            "status": "indexed",
            "chunk_count": count,
            "namespace": PINECONE_NAMESPACE,
        }

    except Exception as error:

        logger.exception(
            "Indexing failed for %s",
            pmcid,
        )

        if get_article(pmcid) is not None:
            update_article_status(
                pmcid,
                status="failed",
                error_message=str(error),
            )

        raise


def index_articles(
    pmcids: list[str],
) -> dict:
    """Index multiple research articles independently."""

    results = {
        "total": len(pmcids),
        "indexed": 0,
        "skipped": 0,
        "failed": 0,
        "chunks_indexed": 0,
        "namespace": PINECONE_NAMESPACE,
        "articles": [],
    }

    for pmcid in pmcids:

        try:
            result = index_article(pmcid)

            status = result["status"]

            results[status] += 1

            if status == "indexed":
                results["chunks_indexed"] += result["chunk_count"]

            results["articles"].append(result)

        except Exception as error:

            results["failed"] += 1

            results["articles"].append({
                "pmcid": pmcid,
                "status": "failed",
                "error": str(error),
                "namespace": PINECONE_NAMESPACE,
            })

            logger.exception(
                "Failed to index article %s",
                pmcid,
            )

    return results


def index_research_topic(
    query: str,
    retmax: int = 5,
) -> dict:
    """Discover and index articles for a research topic."""

    if not query.strip():
        raise ValueError("Research query cannot be empty")

    if retmax <= 0:
        raise ValueError("retmax must be positive")

    pmc_ids = pmc_esearch(
        query,
        retmax=retmax,
    )

    pmcids = [
        f"PMC{pmc_id}"
        for pmc_id in pmc_ids
    ]

    for pmcid in pmcids:
        register_article(pmcid)

    return index_articles(pmcids)