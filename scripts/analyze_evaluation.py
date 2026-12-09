import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = BASE_DIR / "evaluation" / "results"


def analyze_evaluation() -> None:
    """Identify missing articles in the latest baseline report."""

    files = sorted(RESULTS_DIR.glob("baseline_*.json"))

    if not files:
        print("No baseline evaluation found.")
        return

    latest_file = files[-1]

    report = json.loads(
        latest_file.read_text(encoding="utf-8")
    )

    print("Analyzing:", latest_file.name)

    for result in report["results"]:

        expected = set(result["expected_pmcids"])
        retrieved = set(result["retrieved_pmcids"])

        missing = expected - retrieved

        if missing:
            print("\n" + "=" * 70)
            print("Question ID:", result["id"])
            print("Question:", result["question"])
            print("Expected articles:", sorted(expected))
            print("Retrieved articles:", sorted(retrieved))
            print("Missing articles:", sorted(missing))

            print("\nRetrieved chunks:")

            for rank, chunk in enumerate(
                result["retrieved_chunks"], start=1
            ):
                print(f"\nRank: {rank}")
                print("PMCID:", chunk["pmcid"])
                print("Score:", chunk["score"])
                print("Text:", chunk["text"][:500])


if __name__ == "__main__":
    analyze_evaluation()