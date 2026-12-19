import { Search, RotateCcw } from "lucide-react";

import { Button } from "@/components/ui/button";

import type { Article } from "@/api/articles";


interface ArticleFiltersProps {
  search: string;
  status: Article["status"] | "";
  onSearchChange: (value: string) => void;
  onStatusChange: (value: Article["status"] | "") => void;
  onReset: () => void;
}


export function ArticleFilters({
  search,
  status,
  onSearchChange,
  onStatusChange,
  onReset,
}: ArticleFiltersProps) {
  return (
    <div className="panel flex flex-col gap-3 sm:flex-row sm:items-end">

      {/* Publication search */}
      <div className="form-field flex-1">
        <label
          htmlFor="article-search"
          className="form-label"
        >
          Search publications
        </label>

        <div className="search-field">
          <Search className="search-icon" />

          <input
            id="article-search"
            type="search"
            value={search}
            maxLength={200}
            placeholder="Search by title or PMCID..."
            onChange={(event) =>
              onSearchChange(event.target.value)
            }
            className="form-input pl-10"
          />
        </div>
      </div>


      {/* Publication status filter */}
      <div className="form-field">
        <label
          htmlFor="article-status"
          className="form-label"
        >
          Indexing status
        </label>

        <select
          id="article-status"
          value={status}
          onChange={(event) =>
            onStatusChange(
              event.target.value as Article["status"] | "",
            )
          }
          className="form-input sm:w-44"
        >
          <option value="">All statuses</option>
          <option value="indexed">Indexed</option>
          <option value="failed">Failed</option>
        </select>
      </div>


      {/* Reset filters */}
      <Button
        type="button"
        variant="outline"
        className="btn-compact"
        onClick={onReset}
        disabled={!search && !status}
      >
        <RotateCcw className="size-4" />
        Reset
      </Button>

    </div>
  );
}