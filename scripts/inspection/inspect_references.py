from src.ingestion.ingestion import PDF_DIR, extract_pdf_text
from src.ingestion.preprocessing import REFERENCES_PATTERN


PMCIDS = [
    "PMC12475056",
    "PMC12250329",
    "PMC12905631",
    "PMC11730808",
    "PMC12740904",
]


def inspect_references(pmcid: str) -> None:
    """Inspect text around a detected bibliography heading."""

    file_path = PDF_DIR / f"{pmcid}.pdf"

    pages = extract_pdf_text(file_path)

    print("\n" + "=" * 70)
    print(pmcid)
    print("=" * 70)

    for page in pages:

        text = page.page_content
        match = REFERENCES_PATTERN.search(text)

        if match:

            print("Page:", page.metadata.get("page_label"))

            print("\nCONTENT BEFORE REFERENCES:\n")
            print(text[max(0, match.start() - 500):match.start()])

            print("\nCONTENT AFTER HEADING:\n")
            print(text[match.start():match.end() + 500])

            return

    print("No bibliography heading detected")


if __name__ == "__main__":

    for pmcid in PMCIDS:
        inspect_references(pmcid)