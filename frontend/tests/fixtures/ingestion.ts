import type {
  ArticleIngestionResponse,
  BatchIngestionResponse,
} from "@/api/ingestion";

// Synthetic API key used only in automated tests.
export const TEST_API_KEY =
  "synthetic-ingestion-api-key-for-tests";

// Synthetic namespace.
export const TEST_NAMESPACE = "test-namespace";

export const indexedIngestion: ArticleIngestionResponse = {
  pmcid: "PMC123456",
  status: "indexed",
  chunk_count: 75,
  namespace: TEST_NAMESPACE,
  error: null,
};

export const skippedIngestion: ArticleIngestionResponse = {
  pmcid: "PMC654321",
  status: "skipped",
  chunk_count: 50,
  namespace: TEST_NAMESPACE,
  error: null,
};

export const failedIngestion: ArticleIngestionResponse = {
  pmcid: "PMC999999",
  status: "failed",
  chunk_count: 0,
  namespace: TEST_NAMESPACE,
  error: "Publication ingestion failed.",
};

export const successfulBatch: BatchIngestionResponse = {
  total: 1,
  indexed: 1,
  skipped: 0,
  failed: 0,
  chunks_indexed: 75,
  namespace: TEST_NAMESPACE,
  articles: [
    indexedIngestion,
  ],
};

export const mixedBatch: BatchIngestionResponse = {
  total: 3,
  indexed: 1,
  skipped: 1,
  failed: 1,
  chunks_indexed: 75,
  namespace: TEST_NAMESPACE,
  articles: [
    indexedIngestion,
    skippedIngestion,
    failedIngestion,
  ],
};