import logging

from backend.settings import get_pdf_retention_days
from backend.ingestion.ingestion import BASE_DIR, PDF_DIR
from backend.ingestion.registry import (
    get_expired_pdfs,
    clear_pdf_path,
)


logger = logging.getLogger(__name__)


def cleanup_expired_pdfs(
    retention_days: int | None = None,
    dry_run: bool = True,
) -> dict[str, int]:
    """Remove expired PDFs belonging to indexed articles."""

    if retention_days is None:
        retention_days = get_pdf_retention_days()

    articles = get_expired_pdfs(retention_days)

    results = {
        "eligible": len(articles),
        "deleted": 0,
        "missing": 0,
        "skipped": 0,
        "failed": 0,
    }

    storage_directory = PDF_DIR.resolve()

    for article in articles:

        try:
            # Resolve the registered PDF path
            file_path = (BASE_DIR / article.pdf_path).resolve()

            # Only allow the expected PDF inside data/raw
            expected_path = (
                storage_directory / f"{article.pmcid}.pdf"
            )

            if (
                file_path != expected_path
                or file_path.suffix.lower() != ".pdf"
            ):
                logger.warning(
                    "Unsafe PDF path: %s", file_path
                )

                results["skipped"] += 1
                continue

            # Handle files that no longer exist
            if not file_path.exists():

                if not dry_run:
                    clear_pdf_path(article.pmcid)

                results["missing"] += 1
                continue

            # Preview deletion without modifying anything
            if dry_run:
                logger.info(
                    "Would delete: %s", file_path
                )
                continue

            # Delete the local PDF
            file_path.unlink()
            results["deleted"] += 1

            # Update SQL Server
            clear_pdf_path(article.pmcid)

            logger.info("Deleted: %s", file_path)

        except Exception:
            logger.exception(
                "Cleanup failed for %s", article.pmcid
            )

            results["failed"] += 1

    return results