import {
  ChevronLeft,
  ChevronRight,
  ChevronsLeft,
  ChevronsRight,
} from "lucide-react";

import { Button } from "@/components/ui/button";

interface ArticlePaginationProps {
  page: number;
  pageSize: number;
  total: number;
  totalPages: number;
  isFetching: boolean;
  onPageChange: (page: number) => void;
  onPageSizeChange: (pageSize: number) => void;
}

export function ArticlePagination({
  page,
  pageSize,
  total,
  totalPages,
  isFetching,
  onPageChange,
  onPageSizeChange,
}: ArticlePaginationProps) {
  const start =
    total === 0 ? 0 : (page - 1) * pageSize + 1;

  const end = Math.min(page * pageSize, total);

  const canGoBack = page > 1 && !isFetching;

  const canGoForward =
    page < totalPages && !isFetching;

  return (
    <div className="flex flex-col gap-4 rounded-xl border bg-card p-4 lg:flex-row lg:items-center lg:justify-between">
      <p className="text-xs text-muted-foreground">
        Showing {start}–{end} of {total} publications
      </p>

      <div className="flex flex-wrap items-center gap-3">
        <label
          htmlFor="article-page-size"
          className="text-xs text-muted-foreground"
        >
          Rows per page
        </label>

        <select
          id="article-page-size"
          value={pageSize}
          disabled={isFetching}
          onChange={(event) =>
            onPageSizeChange(Number(event.target.value))
          }
          className="h-8 rounded-md border border-input bg-background px-2 text-xs"
        >
          <option value={5}>5</option>
          <option value={10}>10</option>
          <option value={20}>20</option>
          <option value={50}>50</option>
          <option value={100}>100</option>
        </select>

        <span className="text-xs text-muted-foreground">
          Page {page} of {Math.max(totalPages, 1)}
        </span>

        <div className="flex items-center gap-1">
          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="First page"
            disabled={!canGoBack}
            onClick={() => onPageChange(1)}
          >
            <ChevronsLeft className="size-4" />
          </Button>

          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Previous page"
            disabled={!canGoBack}
            onClick={() => onPageChange(page - 1)}
          >
            <ChevronLeft className="size-4" />
          </Button>

          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Next page"
            disabled={!canGoForward}
            onClick={() => onPageChange(page + 1)}
          >
            <ChevronRight className="size-4" />
          </Button>

          <Button
            type="button"
            variant="outline"
            size="icon"
            aria-label="Last page"
            disabled={!canGoForward}
            onClick={() => onPageChange(totalPages)}
          >
            <ChevronsRight className="size-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}