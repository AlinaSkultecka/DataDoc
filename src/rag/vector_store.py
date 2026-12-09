from pinecone import Pinecone
from langchain_core.documents import Document

from src.config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    PINECONE_NAMESPACE,
    OPENAI_EMBEDDING_DIMENSIONS,
)


pc = Pinecone(api_key=PINECONE_API_KEY)


def get_index():
    """Connect to the configured Pinecone index."""

    return pc.Index(PINECONE_INDEX_NAME)


def validate_index() -> None:
    """Verify that the index is compatible with our embeddings."""

    info = pc.describe_index(PINECONE_INDEX_NAME)

    if not info.status["ready"]:
        raise RuntimeError("Pinecone index is not ready")

    if info.dimension != OPENAI_EMBEDDING_DIMENSIONS:
        raise ValueError(
            f"Index dimension mismatch: "
            f"expected {OPENAI_EMBEDDING_DIMENSIONS}, "
            f"received {info.dimension}"
        )

    if info.metric != "cosine":
        raise ValueError("Pinecone index must use cosine similarity")


def get_index_stats():
    """Return statistics for the configured index."""

    index = get_index()

    return index.describe_index_stats()


def get_namespace_count(
    namespace: str = PINECONE_NAMESPACE,
) -> int:
    """Return the number of vectors in the selected namespace."""

    stats = get_index_stats()

    namespace_stats = stats.namespaces.get(namespace)

    if namespace_stats is None:
        return 0

    return namespace_stats.vector_count


def upsert_documents(
    documents: list[Document],
    vectors: list[list[float]],
    batch_size: int = 100,
    namespace: str = PINECONE_NAMESPACE,
) -> int:
    """Store document embeddings and metadata in Pinecone."""

    if batch_size <= 0:
        raise ValueError("Batch size must be positive")

    if len(documents) != len(vectors):
        raise ValueError("Document and vector counts must match")

    if not documents:
        return 0

    records = []

    for document, vector in zip(documents, vectors):

        if len(vector) != OPENAI_EMBEDDING_DIMENSIONS:
            raise ValueError("Invalid embedding dimensions")

        metadata = document.metadata.copy()

        pmcid = metadata["pmcid"]
        chunk_index = metadata["chunk_index"]

        vector_id = f"{pmcid}_{chunk_index}"

        # Store the original text for RAG retrieval.
        metadata["text"] = document.page_content

        records.append({
            "id": vector_id,
            "values": vector,
            "metadata": metadata,
        })

    validate_index()

    index = get_index()
    total_upserted = 0

    for start in range(0, len(records), batch_size):

        batch = records[start:start + batch_size]

        response = index.upsert(
            vectors=batch,
            namespace=namespace,
        )

        if response.upserted_count != len(batch):
            raise RuntimeError("Incomplete vector upsert")

        total_upserted += response.upserted_count

    return total_upserted