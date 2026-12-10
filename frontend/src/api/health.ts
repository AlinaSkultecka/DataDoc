import { apiClient } from "@/api/client";
import { createApiError } from "@/api/errors";

import type { components } from "@/types/api.generated";

export type LivenessResponse =
  components["schemas"]["LivenessResponse"];

export type ReadinessResponse =
  components["schemas"]["ReadinessResponse"];

export async function getLiveness():
  Promise<LivenessResponse> {
  const { data, error, response } =
    await apiClient.GET("/health/live");

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function getReadiness():
  Promise<ReadinessResponse> {
  const { data, error, response } =
    await apiClient.GET("/health/ready");

  if (response.status === 503 && error) {
    return error;
  }

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}