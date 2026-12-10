import json
import argparse

from pathlib import Path
from statistics import mean
from time import perf_counter
from datetime import datetime, timezone

from src.rag.retrieval import (
    semantic_search,
    diversified_search,
)

from src.settings import get_pinecone_namespace

from src.evaluation.evaluation import (
    hit_rate_at_k,
    reciprocal_rank,
    article_coverage,
)


from src.paths import BASE_DIR

QUESTIONS_PATH = BASE_DIR / "evaluation" / "questions.json"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

TOP_K = 5


def evaluate_retrieval(
    strategy: str = "baseline",
    namespace: str | None = None,
) -> dict:
    """Evaluate semantic retrieval against benchmark questions."""

    if namespace is None:
        namespace = get_pinecone_namespace()

    if not namespace.strip():
        raise ValueError("Namespace cannot be empty")

    # Available retrieval strategies.
    strategies = {
        "baseline": semantic_search,
        "diversified": diversified_search,
    }

    # Validate the selected strategy.
    if strategy not in strategies:
        raise ValueError(f"Unknown strategy: {strategy}")

    search_function = strategies[strategy]

    # Load benchmark questions.
    questions = json.loads(
        QUESTIONS_PATH.read_text(encoding="utf-8")
    )

    results = []

    for item in questions:

        print(f"\nEvaluating {item['id']}:")
        print(item["question"])

        # Measure retrieval latency.
        start_time = perf_counter()

        retrieved = search_function(
            query=item["question"],
            top_k=TOP_K,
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

    # Ensure that the benchmark contains answerable questions.
    if not answerable:
        raise ValueError(
            "Benchmark contains no answerable questions"
        )

    # Calculate aggregated evaluation metrics.
    summary = {
        "total_questions": len(results),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(results) - len(answerable),
        "top_k": TOP_K,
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

    # Return the complete evaluation report.
    return {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "namespace": namespace,
        "strategy": strategy,
        "summary": summary,
        "results": results,
    }


def save_results(report: dict) -> Path:
    """Save evaluation results without overwriting previous runs."""

    # Create the results directory if necessary.
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Generate a unique timestamp.
    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    strategy = report["strategy"]
    namespace = report["namespace"]

    output_path = (
        RESULTS_DIR / f"{strategy}_{namespace}_{timestamp}.json"
    )

    # Save the report as a JSON file.
    output_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8",
    )

    return output_path


if __name__ == "__main__":

    # Configure command-line arguments.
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
        choices=["datadoc-v2", "datadoc-v2-clean"],
        default=None,
        help="Pinecone namespace to evaluate",
    )

    args = parser.parse_args()

    if args.namespace is None:
        args.namespace = get_pinecone_namespace()

    if args.namespace not in {
        "datadoc-v2",
        "datadoc-v2-clean",
    }:
        parser.error("Invalid evaluation namespace")

    # Execute the selected evaluation strategy.
    report = evaluate_retrieval(
        strategy=args.strategy,
        namespace=args.namespace,
    )

    # Save the evaluation report.
    output_path = save_results(report)

    # Display the evaluation summary.
    print("\n" + "=" * 70)
    print("EVALUATION SUMMARY")
    print("=" * 70)

    print("Strategy:", args.strategy)
    print("Namespace:", report["namespace"])

    print(json.dumps(report["summary"], indent=4))

    print(f"\nResults saved to: {output_path}")