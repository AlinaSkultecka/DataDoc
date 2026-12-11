import type { Article } from "@/features/articles/api/articles";

export const indexedArticle: Article = {
  pmcid: "PMC123456",

  title: "Example scientific publication",

  url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC123456/",

  doi: "10.0000/example",

  status: "indexed",

  chunk_count: 75,

  indexed_namespace: "test-namespace",

  pdf_available: true,

  created_at: "2025-01-01T10:00:00Z",

  updated_at: "2025-01-02T10:00:00Z",

  indexed_at: "2025-01-02T10:00:00Z",
};

export const failedArticle: Article = {
  ...indexedArticle,

  pmcid: "PMC654321",

  title: null,

  url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC654321/",

  doi: null,

  status: "failed",

  chunk_count: 0,

  indexed_namespace: null,

  pdf_available: false,

  indexed_at: null,
};

export const exampleArticles: Article[] = [
  indexedArticle,
  failedArticle,
];