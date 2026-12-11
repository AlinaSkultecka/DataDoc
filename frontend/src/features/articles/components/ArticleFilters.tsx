import { Search, RotateCcw } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

import type { Article } from "@/features/articles/api/articles";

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
    <div className="flex flex-col gap-3 rounded-xl border bg-card p-4 sm:flex-row sm:items-end">
      <div className="flex-1 space-y-2">
        <label
          htmlFor="article-search"
          className="text-xs font-medium text-muted-foreground"
        >
          Search publications
        </label>

        <div className="relative">
          <Search className="absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground" />

          <Input
            id="article-search"
            value={search}
            maxLength={200}
            placeholder="Search by title or PMCID..."
            onChange={(event) =>
              onSearchChange(event.target.value)
            }
            className="pl-9"
          />
        </div>
      </div>

      <div className="space-y-2">
        <label
          htmlFor="article-status"
          className="text-xs font-medium text-muted-foreground"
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
          className="h-9 w-full rounded-md border border-input bg-background px-3 text-sm sm:w-44"
        >
          <option value="">All statuses</option>
          <option value="discovered">Discovered</option>
          <option value="downloaded">Downloaded</option>
          <option value="processed">Processed</option>
          <option value="indexed">Indexed</option>
          <option value="failed">Failed</option>
        </select>
      </div>

      <Button
        type="button"
        variant="outline"
        onClick={onReset}
        disabled={!search && !status}
      >
        <RotateCcw className="size-4" />
        Reset
      </Button>
    </div>
  );
}