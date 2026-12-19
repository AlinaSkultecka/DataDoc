
import argparse
import json

from pathlib import Path
from datetime import datetime, timezone

from backend.paths import BASE_DIR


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


def label_retrieval(report_path: Path) -> Path:
    """Manually evaluate retrieved scientific evidence."""

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    strategy = report["strategy"]
    namespace = report["namespace"]
    top_k = report["summary"]["top_k"]

    labels = []

    print("Evaluating:", report_path.name)
    print("Strategy:", strategy)
    print("Namespace:", namespace)
    print("Top K:", top_k)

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

    if not labels:
        raise ValueError("No retrieved chunks to label")

    output = {
        "strategy": strategy,
        "namespace": namespace,
        "top_k": top_k,
        "labeling_method": "manual",
        "source_report": report_path.name,
        "evaluated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "labels": labels,
    }

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_path = RESULTS_DIR / (
        f"labels_{report_path.stem}_manual_{timestamp}.json"
    )

    output_path.write_text(
        json.dumps(
            output,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\nEvaluation labels saved to:")
    print(output_path)

    return output_path


def main() -> None:
    """Manually label a selected retrieval report."""

    parser = argparse.ArgumentParser(
        description="Manually label retrieval relevance"
    )

    parser.add_argument(
        "--report",
        type=Path,
        required=True,
        help="Path to a retrieval evaluation JSON report",
    )

    args = parser.parse_args()

    if not args.report.is_file():
        parser.error(f"Report not found: {args.report}")

    label_retrieval(args.report)


if __name__ == "__main__":
    main()
