import {
  useEffect,
  useState,
} from "react";

import {
  RefreshCw,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";

import {
  useQueryClient,
} from "@tanstack/react-query";

import { Button } from "@/components/ui/button";

import type {
  Article,
  ArticleListParams,
} from "@/features/articles/api/articles";

import { getErrorMessage } from "@/api/errors";

import { useArticles } from "@/features/articles/hooks/useArticles";

import {
  ArticleStatistics,
} from "@/features/articles/components/ArticleStatistics";

import {
  ArticleFilters,
} from "@/features/articles/components/ArticleFilters";

import {
  ArticleTable,
} from "@/features/articles/components/ArticleTable";

import {
  ArticlePagination,
} from "@/features/articles/components/ArticlePagination";

import {
  ArticleDetails,
} from "@/features/articles/components/ArticleDetails";

export function ArticlesPage() {
  const queryClient = useQueryClient();

  const [search, setSearch] = useState("");

  const [debouncedSearch, setDebouncedSearch] =
    useState("");

  const [status, setStatus] =
    useState<Article["status"] | "">("");

  const [page, setPage] = useState(1);

  const [pageSize, setPageSize] = useState(20);

  const [selectedPmcid, setSelectedPmcid] =
    useState<string | null>(null);

  // Delay search requests until the user stops typing.
  useEffect(() => {
    const timeout = window.setTimeout(() => {
      setDebouncedSearch(search.trim());
      setPage(1);
    }, 350);

    return () => window.clearTimeout(timeout);
  }, [search]);

  const params: ArticleListParams = {
    page,
    page_size: pageSize,
    ...(debouncedSearch
      ? { search: debouncedSearch }
      : {}),
    ...(status ? { status } : {}),
  };

  const articles = useArticles(params);

  const data = articles.data;

  const isSearchPending =
    search.trim() !== debouncedSearch;

  const isUpdating =
    articles.isFetching || isSearchPending;

  // Correct the page if the registry has changed.
  useEffect(() => {
    if (!data || articles.isPlaceholderData) {
      return;
    }

    const lastPage = Math.max(data.total_pages, 1);

    if (page > lastPage) {
      setPage(lastPage);
    }
  }, [data, page, articles.isPlaceholderData]);

  // Scroll to the selected publication details.
  useEffect(() => {
    if (!selectedPmcid) {
      return;
    }

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    document
      .getElementById("article-details")
      ?.scrollIntoView({
        behavior: reducedMotion ? "auto" : "smooth",
        block: "start",
      });
  }, [selectedPmcid]);

  function handleSearchChange(value: string) {
    setSearch(value);
    setSelectedPmcid(null);
  }

  function handleStatusChange(
    value: Article["status"] | "",
  ) {
    setStatus(value);
    setPage(1);
    setSelectedPmcid(null);
  }

  function handleResetFilters() {
    setSearch("");
    setDebouncedSearch("");
    setStatus("");
    setPage(1);
    setSelectedPmcid(null);
  }

  function handlePageChange(value: number) {
    setPage(value);
    setSelectedPmcid(null);
  }

  function handlePageSizeChange(value: number) {
    setPageSize(value);
    setPage(1);
    setSelectedPmcid(null);
  }

  function handleRefresh() {
    void queryClient.invalidateQueries({
      queryKey: ["articles"],
    });

    void queryClient.invalidateQueries({
      queryKey: ["article"],
    });

    void queryClient.invalidateQueries({
      queryKey: ["statistics"],
    });
  }

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-3xl font-semibold tracking-tight">
            Article library
          </h1>

          <p className="mt-2 text-muted-foreground">
            Browse and inspect the scientific publications
            registered in DataDoc.
          </p>
        </div>

        <Button
          type="button"
          variant="outline"
          disabled={isUpdating}
          onClick={handleRefresh}
        >
          <RefreshCw
            className={`size-4 ${
              articles.isFetching ? "animate-spin" : ""
            }`}
          />

          Refresh
        </Button>
      </header>

      <ArticleStatistics />

      <ArticleFilters
        search={search}
        status={status}
        onSearchChange={handleSearchChange}
        onStatusChange={handleStatusChange}
        onReset={handleResetFilters}
      />

      {articles.isPending && (
        <div
          role="status"
          className="flex items-center justify-center gap-3 rounded-xl border bg-card p-12"
        >
          <LoaderCircle className="size-6 animate-spin text-citation" />

          <span className="text-sm text-muted-foreground">
            Loading scientific publications...
          </span>
        </div>
      )}

      {articles.isError && (
        <section
          role="alert"
          className="space-y-4 rounded-xl border border-destructive/30 bg-destructive/5 p-6"
        >
          <div className="flex items-center gap-3">
            <AlertCircle className="size-5 text-destructive" />

            <h2 className="font-semibold text-destructive">
              Unable to load article library
            </h2>
          </div>

          <p className="text-sm text-muted-foreground">
            {getErrorMessage(articles.error)}
          </p>

          <Button
            type="button"
            variant="outline"
            onClick={() => void articles.refetch()}
          >
            Retry
          </Button>
        </section>
      )}

      {data && (
        <section
          aria-busy={isUpdating}
          className="space-y-4"
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-lg font-semibold">
              Scientific publications
            </h2>

            {isUpdating ? (
              <div
                role="status"
                className="flex items-center gap-2 text-xs text-muted-foreground"
              >
                <LoaderCircle className="size-3.5 animate-spin" />

                Updating results...
              </div>
            ) : (
              <span className="text-xs text-muted-foreground">
                {data.total} matching publications
              </span>
            )}
          </div>

          <ArticleTable
            articles={data.items ?? []}
            selectedPmcid={selectedPmcid}
            onSelectArticle={setSelectedPmcid}
          />

          <ArticlePagination
            page={data.page}
            pageSize={data.page_size}
            total={data.total}
            totalPages={data.total_pages}
            isFetching={isUpdating}
            onPageChange={handlePageChange}
            onPageSizeChange={handlePageSizeChange}
          />
        </section>
      )}

      {selectedPmcid && (
        <ArticleDetails
          pmcid={selectedPmcid}
          onClose={() => setSelectedPmcid(null)}
        />
      )}
    </div>
  );
}