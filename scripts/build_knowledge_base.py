
import argparse
import logging
import time

from backend.settings import get_pinecone_namespace
from backend.research.research import pmc_esearch
from backend.ingestion.pipeline import index_article


# Scientific topics for the initial knowledge base.
TOPICS = [
    "MASLD OR MAFLD OR NAFLD",
    "Liver fibrosis AND cirrhosis",
    "Type 2 diabetes AND insulin resistance",
    "Obesity AND metabolic syndrome",
    "MASLD AND cardiovascular disease",
]


def build_knowledge_base(articles_per_topic: int):

    namespace = get_pinecone_namespace()

    total_indexed = 0
    total_skipped = 0
    total_failed = 0
    total_chunks = 0

    # Process each research topic separately.
    for topic in TOPICS:

        print(f"\nResearch topic: {topic}", flush=True)

        # Select articles with permissive reuse licenses.
        query = (
            f"({topic})"
            " AND open_access[filter]"
            " AND has_pdf[filter]"
            " AND (cc by license[filter]"
            " OR cc0 license[filter])"
            " NOT pmc embargo[filter]"
        )

        # Find extra candidates in case some fail
        # or are already indexed.
        pmc_ids = pmc_esearch(
            query,
            retmax=articles_per_topic * 4,
        )

        indexed = 0

        for pmc_id in dict.fromkeys(pmc_ids):

            if indexed >= articles_per_topic:
                break

            pmcid = f"PMC{pmc_id}"

            try:
                result = index_article(
                    pmcid,
                    namespace=namespace,
                )

                status = result["status"]

                if status == "indexed":
                    indexed += 1
                    total_indexed += 1
                    total_chunks += result["chunk_count"]

                elif status == "skipped":
                    total_skipped += 1

                elif status == "failed":
                    total_failed += 1

                print(
                    f"{pmcid}: {status} | "
                    f"Topic: {indexed}/{articles_per_topic} | "
                    f"Total indexed: {total_indexed}",
                    flush=True,
                )

            except Exception:
                total_failed += 1
                logging.exception("Failed: %s", pmcid)

            finally:
                # Avoid sending requests too quickly.
                time.sleep(1)

        print(
            f"Topic finished: "
            f"{indexed}/{articles_per_topic} indexed"
        )

        time.sleep(1)

    print("\n===== FINAL RESULTS =====")
    print(f"Namespace: {namespace}")
    print(f"Target: {len(TOPICS) * articles_per_topic}")
    print(f"New articles indexed: {total_indexed}")
    print(f"Duplicates skipped: {total_skipped}")
    print(f"Failed articles: {total_failed}")
    print(f"Vectors created: {total_chunks}")


if __name__ == "__main__":

    logging.basicConfig(level=logging.INFO)

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--per-topic",
        type=int,
        default=30,
    )

    args = parser.parse_args()

    if not 1 <= args.per_topic <= 250:
        parser.error("--per-topic must be between 1 and 250")

    build_knowledge_base(args.per_topic)
