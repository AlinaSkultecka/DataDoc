import {
  FileText,
  ExternalLink,
  ChevronRight,
  Library,
} from "lucide-react";

import type { Article } from "@/features/articles/api/articles";

import {
  ArticleStatusBadge,
} from "@/features/articles/components/ArticleStatusBadge";

interface ArticleTableProps {
  articles: Article[];
  selectedPmcid: string | null;
  onSelectArticle: (pmcid: string) => void;
}

function formatDate(value: string | null | undefined) {
  if (!value) {
    return "—";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return new Intl.DateTimeFormat("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(date);
}

export function ArticleTable({
  articles,
  selectedPmcid,
  onSelectArticle,
}: ArticleTableProps) {
  if (articles.length === 0) {
    return (
      <div className="flex flex-col items-center gap-3 rounded-xl border bg-card p-12 text-center">
        <Library className="size-10 text-muted-foreground" />

        <h3 className="font-semibold">
          No publications found
        </h3>

        <p className="max-w-sm text-sm text-muted-foreground">
          Try changing the search query or indexing status.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-hidden rounded-xl border bg-card">
      <div className="overflow-x-auto">
        <table className="w-full min-w-[800px] text-left text-sm">
          <thead className="border-b bg-secondary/40">
            <tr className="text-xs text-muted-foreground">
              <th scope="col" className="px-5 py-4 font-medium">
                Publication
              </th>

              <th scope="col" className="px-4 py-4 font-medium">
                Status
              </th>

              <th scope="col" className="px-4 py-4 text-right font-medium">
                Chunks
              </th>

              <th scope="col" className="px-4 py-4 font-medium">
                PDF
              </th>

              <th scope="col" className="px-4 py-4 font-medium">
                Indexed date
              </th>

              <th scope="col" className="px-4 py-4 font-medium">
                Actions
              </th>
            </tr>
          </thead>

          <tbody className="divide-y divide-border">
            {articles.map((article) => (
              <tr
                key={article.pmcid}
                className={[
                  "transition-colors hover:bg-secondary/30",
                  selectedPmcid === article.pmcid
                    ? "bg-primary/10"
                    : "",
                ].join(" ")}
              >
                <td className="max-w-md px-5 py-4">
                  <div className="space-y-2">
                    <button
                      type="button"
                      onClick={() =>
                        onSelectArticle(article.pmcid)
                      }
                      className="text-left font-medium leading-relaxed hover:text-citation"
                    >
                      {article.title ||
                        `Publication ${article.pmcid}`}
                    </button>

                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs text-citation">
                        {article.pmcid}
                      </span>

                      <a
                        href={`https://pmc.ncbi.nlm.nih.gov/articles/${encodeURIComponent(article.pmcid)}/`}
                        target="_blank"
                        rel="noopener noreferrer"
                        aria-label={`Open ${article.pmcid} in PubMed Central`}
                        className="text-muted-foreground hover:text-citation"
                      >
                        <ExternalLink className="size-3.5" />
                      </a>
                    </div>
                  </div>
                </td>

                <td className="px-4 py-4">
                  <ArticleStatusBadge
                    status={article.status}
                  />
                </td>

                <td className="px-4 py-4 text-right font-mono tabular-nums">
                  {article.chunk_count.toLocaleString()}
                </td>

                <td className="px-4 py-4">
                  <div className="flex items-center gap-2 text-xs">
                    <FileText
                      className={
                        article.pdf_available
                          ? "size-4 text-success"
                          : "size-4 text-muted-foreground"
                      }
                    />

                    <span className="text-muted-foreground">
                      {article.pdf_available
                        ? "Registered"
                        : "None"}
                    </span>
                  </div>
                </td>

                <td className="whitespace-nowrap px-4 py-4 text-xs text-muted-foreground">
                  {formatDate(article.indexed_at)}
                </td>

                <td className="px-4 py-4">
                  <button
                    type="button"
                    onClick={() =>
                      onSelectArticle(article.pmcid)
                    }
                    aria-label={`View details for ${article.pmcid}`}
                    className="inline-flex items-center gap-1 rounded-md border px-3 py-2 text-xs hover:border-primary"
                  >
                    Details
                    <ChevronRight className="size-3.5" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}