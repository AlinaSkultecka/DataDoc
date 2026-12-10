import { apiClient } from "@/api/client";
import { createApiError } from "@/api/errors";

import type { components } from "@/types/api.generated";

export type ArticleIngestionRequest =
  components["schemas"]["ArticleIngestionRequest"];

export type BatchIngestionRequest =
  components["schemas"]["BatchIngestionRequest"];

export type TopicIngestionRequest =
  components["schemas"]["TopicIngestionRequest"];

export type ArticleIngestionResponse =
  components["schemas"]["ArticleIngestionResponse"];

export type BatchIngestionResponse =
  components["schemas"]["BatchIngestionResponse"];

export async function ingestArticle(
  request: ArticleIngestionRequest,
  apiKey: string,
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/article",
      {
        body: request,
        headers: {
          "X-API-Key": apiKey,
        },
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function ingestBatch(
  request: BatchIngestionRequest,
  apiKey: string,
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/batch",
      {
        body: request,
        headers: {
          "X-API-Key": apiKey,
        },
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function ingestTopic(
  request: TopicIngestionRequest,
  apiKey: string,
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/topic",
      {
        body: request,
        headers: {
          "X-API-Key": apiKey,
        },
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}