import json
import argparse

from pathlib import Path
from datetime import datetime, timezone


BASE_DIR = Path(__file__).resolve().parent.parent

RESULTS_DIR = BASE_DIR / "evaluation" / "results"


def read_label(prompt: str) -> bool:
    """Read and validate a binary relevance label."""

    while True:

        answer = input(prompt).strip()

        if answer == "1":
            return True

        if answer == "0":
            return False

        print("Please enter 1 or 0.")


def label_retrieval(strategy: str) -> None:
    """Manually evaluate retrieved scientific evidence."""

    files = sorted(
        RESULTS_DIR.glob(f"{strategy}_*.json")
    )

    if not files:
        print(f"No {strategy} evaluation report found.")
        return

    report_path = files[-1]

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    labels = []

    print("Evaluating:", report_path.name)

    for result in report["results"]:

        print("\n" + "=" * 70)
        print("Question ID:", result["id"])
        print("Question:", result["question"])
        print("Expected answer:", result["expected_answer"])
        print("Expected articles:", result["expected_pmcids"])

        for rank, chunk in enumerate(
            result["retrieved_chunks"],
            start=1,
        ):

            print("\n" + "-" * 70)

            print("Rank:", rank)
            print("PMCID:", chunk["pmcid"])
            print("Score:", chunk["score"])

            print("\nRetrieved text:\n")
            print(chunk["text"])

            relevant = read_label(
                "\nContains relevant evidence? (1/0): "
            )

            bibliography = read_label(
                "Primarily bibliography? (1/0): "
            )

            labels.append({
                "question_id": result["id"],
                "category": result["category"],
                "rank": rank,
                "chunk_id": chunk["id"],
                "pmcid": chunk["pmcid"],
                "relevant": relevant,
                "bibliography": bibliography,
            })

    output = {
        "strategy": strategy,
        "source_report": report_path.name,
        "evaluated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "labels": labels,
    }

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output_path = RESULTS_DIR / (
        f"labels_{strategy}_{timestamp}.json"
    )

    output_path.write_text(
        json.dumps(output, indent=4),
        encoding="utf-8",
    )

    print("\nEvaluation labels saved to:")
    print(output_path)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="Manually label retrieval relevance"
    )

    parser.add_argument(
        "--strategy",
        choices=["baseline", "diversified"],
        required=True,
    )

    args = parser.parse_args()

    label_retrieval(args.strategy)