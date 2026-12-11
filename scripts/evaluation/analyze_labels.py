
import argparse
import json

from pathlib import Path
from collections import defaultdict

from src.evaluation.evaluation import precision_at_k


def analyze_labels(file_path: Path) -> dict:
    """Calculate passage-level retrieval metrics."""

    with file_path.open(encoding="utf-8") as file:
        report = json.load(file)

    labels = report["labels"]

    if not labels:
        raise ValueError("No evaluation labels found")

    questions = defaultdict(list)

    for label in labels:
        questions[label["question_id"]].append(label)

    question_precision = {}

    for question_id, chunks in questions.items():

        # Unanswerable questions are evaluated separately.
        if chunks[0]["category"] == "unanswerable":
            continue

        relevance = [
            chunk["relevant"] for chunk in chunks
        ]

        question_precision[question_id] = precision_at_k(
            relevance
        )

    mean_precision = (
        sum(question_precision.values())
        / len(question_precision)
        if question_precision else 0.0
    )

    bibliography_count = sum(
        label["bibliography"] for label in labels
    )

    bibliography_noise = bibliography_count / len(labels)

    return {
        "strategy": report.get("strategy", "unknown"),
        "namespace": report.get("namespace", "unknown"),
        "top_k": report.get("top_k"),
        "labeling_method": report.get(
            "labeling_method",
            "unknown",
        ),
        "source_report": report.get(
            "source_report",
            "unknown",
        ),
        "total_chunks": len(labels),
        "answerable_questions": len(question_precision),
        "precision_at_k": mean_precision,
        "bibliography_count": bibliography_count,
        "bibliography_noise": bibliography_noise,
        "question_precision": question_precision,
    }


def main() -> None:
    """Analyze a selected relevance-label report."""

    parser = argparse.ArgumentParser(
        description="Analyze passage-level retrieval metrics"
    )

    parser.add_argument(
        "--labels",
        type=Path,
        required=True,
        help="Path to an evaluation labels JSON file",
    )

    args = parser.parse_args()

    if not args.labels.is_file():
        parser.error(f"Labels file not found: {args.labels}")

    results = analyze_labels(args.labels)

    top_k = results["top_k"]

    precision_name = (
        f"Precision@{top_k}"
        if top_k is not None
        else "Mean passage precision"
    )

    print("\n" + "=" * 70)
    print("EVALUATION LABEL SUMMARY")
    print("=" * 70)

    print("Strategy:", results["strategy"])
    print("Namespace:", results["namespace"])
    print("Top K:", top_k if top_k is not None else "Unknown")
    print("Labeling method:", results["labeling_method"])
    print("Source report:", results["source_report"])
    print("Total chunks:", results["total_chunks"])
    print("Answerable questions:", results["answerable_questions"])

    print(
        f"{precision_name}: "
        f"{results['precision_at_k']:.2%}"
    )

    print(
        f"Bibliography noise: "
        f"{results['bibliography_noise']:.2%}"
    )

    print("\nPer-question precision:")

    for question_id, precision in results[
        "question_precision"
    ].items():
        print(f"{question_id}: {precision:.2%}")


if __name__ == "__main__":
    main()
