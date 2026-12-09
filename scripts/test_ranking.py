from src.ranking import diversify_results


results = [
    {"id": "A1", "pmcid": "PMC111", "score": 0.95},
    {"id": "A2", "pmcid": "PMC111", "score": 0.93},
    {"id": "A3", "pmcid": "PMC111", "score": 0.91},
    {"id": "A4", "pmcid": "PMC111", "score": 0.89},
    {"id": "A5", "pmcid": "PMC111", "score": 0.87},
    {"id": "B1", "pmcid": "PMC222", "score": 0.85},
    {"id": "B2", "pmcid": "PMC222", "score": 0.83},
]


selected = diversify_results(
    results,
    top_k=5,
    max_per_article=3,
)

for result in selected:
    print(result)