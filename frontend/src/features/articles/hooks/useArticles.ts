import { useQuery, keepPreviousData } from "@tanstack/react-query";

import {
  getArticles,
  getArticle,
} from "@/features/articles/api/articles";

import type {
  ArticleListParams,
} from "@/features/articles/api/articles";

export function useArticles(params: ArticleListParams) {
  return useQuery({
    queryKey: ["articles", params],
    queryFn: () => getArticles(params),
    placeholderData: keepPreviousData,
    staleTime: 30_000,
  });
}

export function useArticle(pmcid: string | null) {
  return useQuery({
    queryKey: ["article", pmcid],
    queryFn: () => {
      if (!pmcid) {
        throw new Error("Publication ID is required.");
      }

      return getArticle(pmcid);
    },
    enabled: Boolean(pmcid),
    staleTime: 30_000,
  });
}