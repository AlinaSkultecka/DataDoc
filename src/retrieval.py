from src.embeddings import embed_query
from src.vector_store import get_index
from src.config import PINECONE_NAMESPACE


def semantic_search(
    query: str,
    top_k: int = 5,
    pmcid: str | None = None,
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

    index = get_index()

    # Search Pinecone with an optional article filter.
    response = index.query(
        vector=query_vector,
        top_k=top_k,
        namespace=PINECONE_NAMESPACE,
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