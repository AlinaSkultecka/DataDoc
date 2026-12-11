// Historical data derived from the supplied benchmark and LLM label files.
export const snapshot = {
  "namespace": "datadoc-v2-clean",
  "evaluatedAt": "2026-12-09T10:32:16.147412+00:00",
  "summary": {
    "total_questions": 15,
    "answerable_questions": 13,
    "unanswerable_questions": 2,
    "top_k": 5,
    "hit_rate_at_k": 1.0,
    "mrr_at_k": 1.0,
    "mean_article_coverage": 0.9230769230769231,
    "average_latency_seconds": 1.0285093200024373
  },
  "labels": [
    {
      "strategy": "baseline",
      "evaluatedAt": "2026-12-09T10:32:16.147412+00:00",
      "relevant": 41,
      "chunks": 65,
      "bibliography": 0,
      "allChunks": 75
    },
    {
      "strategy": "diversified",
      "evaluatedAt": "2026-12-09T10:32:38.278660+00:00",
      "relevant": 34,
      "chunks": 65,
      "bibliography": 0,
      "allChunks": 75
    }
  ]
};
