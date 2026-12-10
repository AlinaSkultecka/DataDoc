import { apiClient } from "@/api/client";
import { createApiError } from "@/api/errors";

import type { components } from "@/types/api.generated";

export type ResearchRequest =
  components["schemas"]["ResearchRequest"];

export type ResearchResponse =
  components["schemas"]["ResearchResponse"];

export type LiteratureSource =
  components["schemas"]["LiteratureSource"];

export type SupportingPassage =
  components["schemas"]["SupportingPassage"];

export type ResearchTrace =
  components["schemas"]["ResearchTrace"];

export async function runResearch(
  request: ResearchRequest,
): Promise<ResearchResponse> {
  const { data, error, response } =
    await apiClient.POST("/api/v1/research", {
      body: request,
    });

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}