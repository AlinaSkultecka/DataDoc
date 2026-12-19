from backend.rag.embeddings import embed_query
from backend.rag.vector_store import get_index
from backend.settings import get_pinecone_namespace
from backend.rag.ranking import diversify_results


def semantic_search(
    query: str,
    top_k: int = 5,
    pmcid: str | None = None,
    namespace: str | None = None,
) -> list[dict]:
    """Retrieve relevant research chunks, optionally filtered by PMCID."""

    if not query.strip():
        raise ValueError("Query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    # Prepare an optional metadata filter.
    metadata_filter = None

    if pmcid is not None:

        pmcid = pmcid.strip().upper()

        if not pmcid.startswith("PMC") or not pmcid[3:].isdigit():
            raise ValueError("Invalid PMCID")

        metadata_filter = {
            "pmcid": {"$eq": pmcid}
        }

    # Generate the query embedding.
    query_vector = embed_query(query)

    # Resolve the configured namespace when needed.
    if namespace is None:
        namespace = get_pinecone_namespace()

    index = get_index()

    # Search Pinecone with an optional article filter.
    response = index.query(
        vector=query_vector,
        top_k=top_k,
        namespace=namespace,
        filter=metadata_filter,
        include_metadata=True,
        include_values=False,
    )

    results = []

    for match in response.matches:

        metadata = dict(match.metadata or {})

        results.append({
            "id": match.id,
            "score": match.score,
            "text": metadata.get("text", ""),
            "pmcid": metadata.get("pmcid", ""),
            "page": metadata.get("page"),
            "source": metadata.get("source", ""),
            "metadata": metadata,
        })

    return results

def diversified_search(
    query: str,
    top_k: int = 5,
    candidate_k: int = 20,
    max_per_article: int = 3,
    pmcid: str | None = None,
    namespace: str | None = None,
) -> list[dict]:

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if candidate_k < top_k:
        raise ValueError("candidate_k must be at least top_k")

    if max_per_article <= 0:
        raise ValueError("max_per_article must be positive")

    # Search within a specific article.
    if pmcid is not None:
        return semantic_search(
            query=query,
            top_k=top_k,
            pmcid=pmcid,
            namespace=namespace,
        )

    # Retrieve candidates from the selected namespace.
    candidates = semantic_search(
        query=query,
        top_k=candidate_k,
        namespace=namespace,
    )

    return diversify_results(
        candidates,
        top_k=top_k,
        max_per_article=max_per_article,
    )