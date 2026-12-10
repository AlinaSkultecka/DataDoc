from sqlalchemy import select, func

from src.core.database import SessionLocal
from src.core.models import Article
from src.rag.vector_store import (
    get_index,
    get_namespace_count,
    validate_index,
)


SOURCE_NAMESPACE = "datadoc-v2"
TARGET_NAMESPACE = "datadoc-v2-clean"

# Original and cleaned chunk counts.
ARTICLE_COUNTS = {
    "PMC12475056": (66, 55),
    "PMC12250329": (58, 50),
    "PMC12905631": (81, 65),
    "PMC11730808": (86, 75),
    "PMC12740904": (72, 60),
}


def sync_clean_namespace() -> None:
    """Synchronize verified clean vectors with SQL Server."""

    validate_index()

    index = get_index()

    expected_total = sum(
        clean_count
        for _, clean_count in ARTICLE_COUNTS.values()
    )

    actual_total = get_namespace_count(TARGET_NAMESPACE)

    print("Expected vectors:", expected_total)
    print("Actual vectors:", actual_total)

    if actual_total != expected_total:
        raise RuntimeError("Namespace vector count mismatch")

    # Verify every expected vector before changing SQL.
    for pmcid, (_, clean_count) in ARTICLE_COUNTS.items():

        vector_ids = [
            f"{pmcid}_{chunk_index}"
            for chunk_index in range(clean_count)
        ]

        response = index.fetch(
            ids=vector_ids,
            namespace=TARGET_NAMESPACE,
        )

        if set(response.vectors.keys()) != set(vector_ids):
            raise RuntimeError(
                f"Missing or unexpected vectors for {pmcid}"
            )

        for vector_id in vector_ids:

            vector = response.vectors[vector_id]
            metadata = vector.metadata or {}

            if metadata.get("pmcid") != pmcid:
                raise RuntimeError(
                    f"Invalid article metadata: {vector_id}"
                )

            if not str(metadata.get("text", "")).strip():
                raise RuntimeError(
                    f"Missing text: {vector_id}"
                )

        print(f"Verified {pmcid}: {clean_count} vectors")

    # Update all SQL records in one transaction.
    with get_session_factory().begin() as session:

        articles = list(
            session.scalars(
                select(Article).where(
                    Article.status == "indexed"
                )
            ).all()
        )

        if {article.pmcid for article in articles} != set(ARTICLE_COUNTS):
            raise RuntimeError(
                "Unexpected set of indexed SQL articles"
            )

        for article in articles:

            original_count, clean_count = ARTICLE_COUNTS[
                article.pmcid
            ]

            # Allow the script to be run again safely.
            if (
                article.indexed_namespace == TARGET_NAMESPACE
                and article.chunk_count == clean_count
            ):
                continue

            if (
                article.indexed_namespace != SOURCE_NAMESPACE
                or article.chunk_count != original_count
            ):
                raise RuntimeError(
                    f"Unexpected SQL state for {article.pmcid}"
                )

            article.indexed_namespace = TARGET_NAMESPACE
            article.chunk_count = clean_count
            article.updated_at = func.sysutcdatetime()
            article.indexed_at = func.sysutcdatetime()
            article.error_message = None

    print("\nSQL synchronization completed.")
    print("Active indexed namespace:", TARGET_NAMESPACE)
    print("Total indexed chunks:", expected_total)


if __name__ == "__main__":
    sync_clean_namespace()