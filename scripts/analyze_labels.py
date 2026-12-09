import json
from pathlib import Path
from collections import defaultdict

from src.evaluation import precision_at_k

BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "evaluation" / "results"


def analyze_labels(strategy: str) -> dict:
    """Calculate passage-level retrieval metrics."""

    file_path = RESULTS_DIR / f"labels_{strategy}_llm.json"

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
        "strategy": strategy,
        "total_chunks": len(labels),
        "answerable_questions": len(question_precision),
        "precision_at_k": mean_precision,
        "bibliography_count": bibliography_count,
        "bibliography_noise": bibliography_noise,
        "question_precision": question_precision,
    }


if __name__ == "__main__":

    for strategy in ["baseline", "diversified"]:

        results = analyze_labels(strategy)

        print("\n" + "=" * 50)
        print("Strategy:", strategy)
        print("Total chunks:", results["total_chunks"])
        print("Answerable questions:", results["answerable_questions"])

        print(
            f"Precision@5: "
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