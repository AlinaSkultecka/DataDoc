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
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/article",
      {
        body: request,
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function ingestBatch(
  request: BatchIngestionRequest,
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/batch",
      {
        body: request,
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function ingestTopic(
  request: TopicIngestionRequest,
) {
  const { data, error, response } =
    await apiClient.POST(
      "/api/v1/ingestion/topic",
      {
        body: request,
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}
