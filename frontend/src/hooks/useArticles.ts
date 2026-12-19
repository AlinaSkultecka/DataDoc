import {
  useQuery,
  keepPreviousData,
} from "@tanstack/react-query";

import {
  getArticles,
  getArticle,
  type ArticleListParams,
} from "@/api/articles";


// Retrieve a paginated list of scientific publications.
export function useArticles(params: ArticleListParams) {
  return useQuery({
    queryKey: ["articles", params],

    queryFn: () => getArticles(params),

    placeholderData: keepPreviousData,

    staleTime: 30_000,
  });
}


// Retrieve details for a single scientific publication.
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