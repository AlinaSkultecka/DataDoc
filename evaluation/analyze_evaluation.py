
import argparse
import json

from pathlib import Path


def analyze_evaluation(report_path: Path) -> None:
    """Identify missing articles in a retrieval report."""

    report = json.loads(
        report_path.read_text(encoding="utf-8")
    )

    print("Analyzing:", report_path.name)
    print("Strategy:", report["strategy"])
    print("Namespace:", report["namespace"])
    print("Top K:", report["summary"]["top_k"])

    missing_questions = 0

    for result in report["results"]:

        expected = set(result["expected_pmcids"])
        retrieved = set(result["retrieved_pmcids"])

        missing = expected - retrieved

        if not missing:
            continue

        missing_questions += 1

        print("\n" + "=" * 70)
        print("Question ID:", result["id"])
        print("Question:", result["question"])
        print("Expected articles:", sorted(expected))
        print("Retrieved articles:", sorted(retrieved))
        print("Missing articles:", sorted(missing))

        print("\nRetrieved chunks:")

        for rank, chunk in enumerate(
            result["retrieved_chunks"],
            start=1,
        ):
            print(f"\nRank: {rank}")
            print("PMCID:", chunk["pmcid"])
            print("Score:", chunk["score"])
            print("Text:", chunk["text"][:500])

    print("\n" + "=" * 70)
    print("Questions with missing articles:", missing_questions)


def main() -> None:
    """Analyze a selected retrieval report."""

    parser = argparse.ArgumentParser(
        description="Analyze retrieval evaluation results"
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

    analyze_evaluation(args.report)


if __name__ == "__main__":
    main()
