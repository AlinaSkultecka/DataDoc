from src.ingestion.ingestion import (
    PDF_DIR,
    extract_pdf_text,
    chunk_documents,
    normalize_metadata,
)

from src.ingestion.preprocessing import remove_references
from src.rag.embeddings import embed_documents
from src.rag.vector_store import (
    upsert_documents,
    get_namespace_count,
)


NAMESPACE = "datadoc-v2-clean"

PMCIDS = [
    "PMC12475056",
    "PMC12250329",
    "PMC12905631",
    "PMC11730808",
    "PMC12740904",
]


def index_clean_documents() -> None:
    """Index preprocessed articles for the retrieval experiment."""

    # Protect existing experimental vectors.
    if get_namespace_count(NAMESPACE) != 0:
        raise RuntimeError(
            "Experimental namespace is not empty"
        )

    # Verify all PDFs exist before making API requests.
    for pmcid in PMCIDS:
        file_path = PDF_DIR / f"{pmcid}.pdf"

        if not file_path.is_file():
            raise FileNotFoundError(file_path)

    total_original_chunks = 0
    total_clean_chunks = 0
    total_indexed = 0

    for pmcid in PMCIDS:

        print(f"\nProcessing {pmcid}")

        file_path = PDF_DIR / f"{pmcid}.pdf"

        # Extract original PDF content.
        pages = extract_pdf_text(file_path)

        # Count chunks before preprocessing.
        original_chunks = chunk_documents(pages)

        # Remove bibliography.
        cleaned_pages = remove_references(pages)

        # Split cleaned text into chunks.
        cleaned_chunks = chunk_documents(cleaned_pages)

        documents = normalize_metadata(cleaned_chunks)

        if not documents:
            raise RuntimeError(
                f"No documents produced for {pmcid}"
            )

        print("Original chunks:", len(original_chunks))
        print("Clean chunks:", len(documents))

        # Generate embeddings.
        vectors = embed_documents(documents)

        # Store only in the experimental namespace.
        indexed = upsert_documents(
            documents=documents,
            vectors=vectors,
            namespace=NAMESPACE,
        )

        total_original_chunks += len(original_chunks)
        total_clean_chunks += len(documents)
        total_indexed += indexed

        print("Indexed vectors:", indexed)

    print("\n" + "=" * 50)
    print("Original chunks:", total_original_chunks)
    print("Clean chunks:", total_clean_chunks)
    print("Indexed vectors:", total_indexed)

    reduction = (
        1 - total_clean_chunks / total_original_chunks
    )

    print(f"Chunk reduction: {reduction:.2%}")


if __name__ == "__main__":
    index_clean_documents()