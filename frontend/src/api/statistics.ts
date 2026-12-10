import { apiClient } from "@/api/client";
import { createApiError } from "@/api/errors";

import type { components } from "@/types/api.generated";

export type StatisticsResponse =
  components["schemas"]["StatisticsResponse"];

export async function getStatistics():
  Promise<StatisticsResponse> {
  const { data, error, response } =
    await apiClient.GET("/api/v1/statistics");

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}