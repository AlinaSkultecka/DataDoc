from collections import Counter

from src.rag.retrieval import semantic_search
from src.rag.ranking import diversify_results
from src.evaluation.evaluation import article_coverage


QUESTION = (
    "How are skeletal muscle mass and serum "
    "asprosin related to liver fibrosis severity?"
)

EXPECTED_PMCIDS = [
    "PMC11730808",
    "PMC12740904",
]


# Retrieve a larger candidate pool.
candidates = semantic_search(
    query=QUESTION,
    top_k=20,
)

# Select five chunks with improved source diversity.
selected = diversify_results(
    candidates,
    top_k=5,
    max_per_article=3,
)

retrieved_pmcids = [
    result["pmcid"]
    for result in selected
]

for rank, result in enumerate(selected, start=1):

    print(f"\nRank: {rank}")
    print("PMCID:", result["pmcid"])
    print("Score:", result["score"])
    print("Text:", result["text"][:500])


print("\nArticle distribution:")
print(dict(Counter(retrieved_pmcids)))

coverage = article_coverage(
    retrieved_pmcids,
    EXPECTED_PMCIDS,
)

print(f"\nArticle coverage: {coverage:.1%}")