import re
import logging

from langchain_core.documents import Document


logger = logging.getLogger(__name__)


REFERENCES_PATTERN = re.compile(
    r"^[ \t]*(References|Bibliography|Literature Cited)[ \t]*$",
    re.IGNORECASE | re.MULTILINE,
)


def remove_references(
    documents: list[Document],
    max_removal_ratio: float = 0.5,
) -> list[Document]:
    """Remove trailing references with a content-loss safety check."""

    if not 0 < max_removal_ratio < 1:
        raise ValueError(
            "max_removal_ratio must be between 0 and 1"
        )

    if not documents:
        return []

    original_length = sum(
        len(document.page_content)
        for document in documents
    )

    if original_length == 0:
        return documents

    cleaned_documents = []

    for document in documents:

        text = document.page_content

        match = REFERENCES_PATTERN.search(text)

        if match:
            text = text[:match.start()].strip()

        if text.strip():
            cleaned_documents.append(
                Document(
                    page_content=text,
                    metadata=document.metadata.copy(),
                )
            )

        if match:
            break

    cleaned_length = sum(
        len(document.page_content)
        for document in cleaned_documents
    )

    removal_ratio = (
        original_length - cleaned_length
    ) / original_length

    # Prevent excessive content removal.
    if removal_ratio > max_removal_ratio:

        logger.warning(
            "Bibliography removal skipped for %s: "
            "would remove %.1f%% of document content",
            documents[0].metadata.get("pmcid", "unknown"),
            removal_ratio * 100,
        )

        return documents

    return cleaned_documents