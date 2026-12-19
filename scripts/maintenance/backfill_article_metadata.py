import argparse
import json
import logging

from backend.ingestion.metadata import (
    enrich_article_metadata,
    get_articles_missing_metadata,
)


def main() -> None:
    """Populate missing metadata for indexed articles."""

    parser = argparse.ArgumentParser(
        description=(
            "Enrich existing DataDoc article metadata."
        )
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Persist metadata changes to SQL Server.",
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    pmcids = get_articles_missing_metadata()

    results = enrich_article_metadata(
        pmcids=pmcids,
        dry_run=not args.apply,
    )

    print(
        json.dumps(
            results,
            indent=2,
            ensure_ascii=False,
        )
    )

    if results["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()