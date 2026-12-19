
import argparse
import json
import re

from pathlib import Path
from statistics import mean
from time import perf_counter
from datetime import datetime, timezone

from backend.rag.retrieval import (
    semantic_search,
    diversified_search,
)

from backend.settings import get_pinecone_namespace

from evaluation.metrics import (
    hit_rate_at_k,
    reciprocal_rank,
    article_coverage,
)

from backend.paths import BASE_DIR


QUESTIONS_PATH = BASE_DIR / "evaluation" / "questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

DEFAULT_TOP_K = 5
MAX_TOP_K = 50


def evaluate_retrieval(
    strategy: str = "baseline",
    namespace: str | None = None,
    top_k: int = DEFAULT_TOP_K,
) -> dict:
    """Evaluate retrieval against benchmark questions."""

    # Use the configured application namespace by default.
    if namespace is None:
        namespace = get_pinecone_namespace()

    namespace = namespace.strip()

    if not namespace:
        raise ValueError("Namespace cannot be empty")

    # Validate the requested retrieval depth.
    if not 1 <= top_k <= MAX_TOP_K:
        raise ValueError(
            f"top_k must be between 1 and {MAX_TOP_K}"
        )

    # Available retrieval strategies.
    strategies = {
        "baseline": semantic_search,
        "diversified": diversified_search,
    }

    if strategy not in strategies:
        raise ValueError(f"Unknown strategy: {strategy}")

    search_function = strategies[strategy]

    # Load benchmark questions.
    questions = json.loads(
        QUESTIONS_PATH.read_text(encoding="utf-8")
    )

    # Validate the benchmark before making API requests.
    if not any(item["expected_pmcids"] for item in questions):
        raise ValueError(
            "Benchmark contains no answerable questions"
        )

    results = []

    for item in questions:

        print(f"\nEvaluating {item['id']}:")
        print(item["question"])

        # Measure retrieval latency.
        start_time = perf_counter()

        retrieved = search_function(
            query=item["question"],
            top_k=top_k,
            namespace=namespace,
        )

        latency = perf_counter() - start_time

        # Extract retrieved article identifiers.
        retrieved_pmcids = [
            result["pmcid"]
            for result in retrieved
        ]

        expected_pmcids = item["expected_pmcids"]

        metrics = None

        # Unanswerable questions require separate evaluation.
        if expected_pmcids:

            metrics = {
                "hit_rate": hit_rate_at_k(
                    retrieved_pmcids,
                    expected_pmcids,
                ),
                "reciprocal_rank": reciprocal_rank(
                    retrieved_pmcids,
                    expected_pmcids,
                ),
                "article_coverage": article_coverage(
                    retrieved_pmcids,
                    expected_pmcids,
                ),
            }

        # Store individual question results.
        result = {
            "id": item["id"],
            "category": item["category"],
            "question": item["question"],
            "expected_answer": item["expected_answer"],
            "expected_pmcids": expected_pmcids,
            "retrieved_pmcids": retrieved_pmcids,
            "latency_seconds": latency,
            "metrics": metrics,
            "retrieved_chunks": retrieved,
        }

        results.append(result)

        print("Retrieved:", retrieved_pmcids)
        print("Metrics:", metrics)
        print(f"Latency: {latency:.2f} seconds")

    # Exclude unanswerable questions from article-level metrics.
    answerable = [
        result for result in results
        if result["metrics"] is not None
    ]

    # Calculate aggregated evaluation metrics.
    summary = {
        "total_questions": len(results),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(results) - len(answerable),
        "top_k": top_k,
        "hit_rate_at_k": mean(
            r["metrics"]["hit_rate"] for r in answerable
        ),
        "mrr_at_k": mean(
            r["metrics"]["reciprocal_rank"] for r in answerable
        ),
        "mean_article_coverage": mean(
            r["metrics"]["article_coverage"] for r in answerable
        ),
        "average_latency_seconds": mean(
            r["latency_seconds"] for r in results
        ),
    }

    return {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "namespace": namespace,
        "strategy": strategy,
        "summary": summary,
        "results": results,
    }


def save_results(report: dict) -> Path:
    """Save evaluation results without overwriting previous runs."""

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    strategy = report["strategy"]
    namespace = report["namespace"]

    # Make the namespace safe to use in a filename.
    safe_namespace = re.sub(
        r"[^a-zA-Z0-9_-]",
        "_",
        namespace,
    )

    output_path = (
        RESULTS_DIR
        / f"{strategy}_{safe_namespace}_{timestamp}.json"
    )

    output_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    return output_path


def main() -> None:
    """Run retrieval evaluation from the command line."""

    parser = argparse.ArgumentParser(
        description="Evaluate DataDoc retrieval performance"
    )

    parser.add_argument(
        "--strategy",
        choices=["baseline", "diversified"],
        default="baseline",
        help="Retrieval strategy to evaluate",
    )

    parser.add_argument(
        "--namespace",
        default=None,
        help="Pinecone namespace (defaults to application configuration)",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=DEFAULT_TOP_K,
        help=f"Number of retrieved chunks (1-{MAX_TOP_K})",
    )

    args = parser.parse_args()

    if not 1 <= args.top_k <= MAX_TOP_K:
        parser.error(
            f"--top-k must be between 1 and {MAX_TOP_K}"
        )

    namespace = args.namespace

    if namespace is None:
        namespace = get_pinecone_namespace()

    namespace = namespace.strip()

    if not namespace:
        parser.error("Namespace cannot be empty")

    # Execute the selected evaluation strategy.
    report = evaluate_retrieval(
        strategy=args.strategy,
        namespace=namespace,
        top_k=args.top_k,
    )

    # Save the evaluation report.
    output_path = save_results(report)

    # Display the evaluation summary.
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)

    print("Strategy:", report["strategy"])
    print("Namespace:", report["namespace"])
    print("Top K:", report["summary"]["top_k"])

    print(json.dumps(report["summary"], indent=4))

    print(f"\nResults saved to: {output_path}")


if __name__ == "__main__":
    main()
