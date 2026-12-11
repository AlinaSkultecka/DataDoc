import { apiClient } from "@/api/client";
import { createApiError } from "@/api/errors";

import type {
  components,
  paths,
} from "@/types/api.generated";

export type Article =
  components["schemas"]["ArticleResponse"];

export type ArticleListResponse =
  components["schemas"]["ArticleListResponse"];

export type ArticleListParams = NonNullable<
  paths["/api/v1/articles"]["get"]["parameters"]["query"]
>;

export async function getArticles(
  params: ArticleListParams = {},
): Promise<ArticleListResponse> {
  const { data, error, response } =
    await apiClient.GET("/api/v1/articles", {
      params: {
        query: params,
      },
    });

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}

export async function getArticle(
  pmcid: string,
): Promise<Article> {
  const { data, error, response } =
    await apiClient.GET(
      "/api/v1/articles/{pmcid}",
      {
        params: {
          path: {
            pmcid,
          },
        },
      },
    );

  if (!response.ok || data === undefined) {
    throw createApiError(response, error);
  }

  return data;
}