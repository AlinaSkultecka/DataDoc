from backend.rag.retrieval import (
    semantic_search,
    diversified_search,
)
from backend.agent.state import RetrievalStrategy


def retrieve_evidence(
    question: str,
    strategy: RetrievalStrategy,
    top_k: int = 5,
) -> list[dict]:
    """Retrieve scientific evidence using the selected strategy."""

    if not question.strip():
        raise ValueError("Question cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be positive")

    if strategy == "semantic":
        return semantic_search(
            query=question,
            top_k=top_k,
        )

    if strategy == "diversified":
        return diversified_search(
            query=question,
            top_k=top_k,
            candidate_k=max(20, top_k),
            max_per_article=3,
        )

    raise ValueError(
        f"Unknown retrieval strategy: {strategy}"
    )

def format_evidence(chunks: list[dict]) -> str:
    """Format scientific evidence for the language model."""

    if not chunks:
        return "No scientific evidence retrieved."

    passages = []

    for index, chunk in enumerate(chunks, start=1):

        metadata = chunk.get("metadata", {})

        source_type = metadata.get(
            "source_type",
            "local_full_text",
        )

        title = metadata.get("title", "Not available")

        page = chunk.get("page")

        if page is None:
            page = "Not applicable"

        passage = (
            f"Source ID: S{index}\n"
            f"PMCID: {chunk['pmcid']}\n"
            f"Source type: {source_type}\n"
            f"Title: {title}\n"
            f"Page index: {page}\n"
            f"URL: {chunk['source']}\n"
            f"Evidence:\n{chunk['text']}"
        )

        passages.append(passage)

    return "\n\n---\n\n".join(passages)