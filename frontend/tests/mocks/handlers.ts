import { http, HttpResponse } from "msw";

import type {
  ArticleListResponse,
} from "@/features/articles/api/articles";

import type {
  StatisticsResponse,
} from "@/api/statistics";

import {
  exampleArticles,
} from "@tests/fixtures/articles";

import {
  exampleResearch,
} from "@tests/fixtures/research";

export const API_URL = (
  import.meta.env.VITE_API_BASE_URL?.trim() ||
  "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export const exampleStatistics: StatisticsResponse = {
  total_articles: 2,

  articles_by_status: {
    discovered: 0,
    downloaded: 0,
    processed: 0,
    indexed: 1,
    failed: 1,
  },

  namespace: "test-namespace",

  registered_chunks: 75,

  pinecone_vectors: 75,

  vector_count_matches: true,
};

export const handlers = [
  // Research endpoint
  http.post(
    `${API_URL}/api/v1/research`,
    async ({ request }) => {
      const body = await request.json() as {
        question?: string;
      };

      if (!body.question?.trim()) {
        return HttpResponse.json(
          {
            detail: "Question is required.",
          },
          { status: 422 },
        );
      }

      return HttpResponse.json({
        ...exampleResearch,
        question: body.question,
      });
    },
  ),

  // Article list endpoint
  http.get(
    `${API_URL}/api/v1/articles`,
    ({ request }) => {
      const url = new URL(request.url);

      const search = (
        url.searchParams.get("search") ?? ""
      ).toLowerCase();

      const status = url.searchParams.get("status");

      const namespace =
        url.searchParams.get("namespace");

      const page = Number(
        url.searchParams.get("page") ?? 1,
      );

      const pageSize = Number(
        url.searchParams.get("page_size") ?? 20,
      );

      const filtered = exampleArticles.filter(
        (article) => {
          const matchesSearch =
            !search ||
            article.pmcid.toLowerCase().includes(search) ||
            (article.title ?? "")
              .toLowerCase()
              .includes(search);

          const matchesStatus =
            !status || article.status === status;

          const matchesNamespace =
            !namespace ||
            article.indexed_namespace === namespace;

          return (
            matchesSearch &&
            matchesStatus &&
            matchesNamespace
          );
        },
      );

      const start = (page - 1) * pageSize;

      const response: ArticleListResponse = {
        items: filtered.slice(
          start,
          start + pageSize,
        ),

        total: filtered.length,

        page,

        page_size: pageSize,

        total_pages: Math.ceil(
          filtered.length / pageSize,
        ),
      };

      return HttpResponse.json(response);
    },
  ),

  // Individual publication endpoint
  http.get(
    `${API_URL}/api/v1/articles/:pmcid`,
    ({ params }) => {
      const article = exampleArticles.find(
        (item) => item.pmcid === params.pmcid,
      );

      if (!article) {
        return HttpResponse.json(
          {
            detail: "Article not found.",
          },
          { status: 404 },
        );
      }

      return HttpResponse.json(article);
    },
  ),

  // Statistics endpoint
  http.get(
    `${API_URL}/api/v1/statistics`,
    () => {
      return HttpResponse.json(exampleStatistics);
    },
  ),

  // Liveness endpoint
  http.get(
    `${API_URL}/health/live`,
    () => {
      return HttpResponse.json({
        status: "alive",
      });
    },
  ),

  // Readiness endpoint
  http.get(
    `${API_URL}/health/ready`,
    () => {
      return HttpResponse.json({
        status: "ready",

        checks: {
          configuration: "ready",
          database: "ready",
          pinecone: "ready",
        },
      });
    },
  ),
];