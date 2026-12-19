import {
  FileText,
  ExternalLink,
  ChevronRight,
  Library,
} from "lucide-react";

import type { Article } from "@/api/articles";

import { ArticleStatusBadge } from "./ArticleStatusBadge";


interface ArticleTableProps {
  articles: Article[];
  selectedPmcid: string | null;
  onSelectArticle: (pmcid: string) => void;
}


// Format the indexing date in UTC.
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

  // Empty search results.
  if (articles.length === 0) {
    return (
      <div className="article-empty-state">

        <Library className="size-8 text-muted-foreground" />

        <h3 className="section-title">
          No publications found
        </h3>

        <p className="muted-text">
          Try changing the search query or indexing status.
        </p>

      </div>
    );
  }


  return (
    <div className="table-container">

      <table className="data-table article-table">

        {/* Table headings */}
        <thead>
          <tr>
            <th scope="col">
              Publication
            </th>

            <th scope="col">
              Status
            </th>

            <th scope="col" className="text-right">
              Chunks
            </th>

            <th scope="col">
              PDF
            </th>

            <th scope="col">
              Indexed date
            </th>

            <th scope="col">
              Actions
            </th>
          </tr>
        </thead>


        {/* Publication rows */}
        <tbody>
          {articles.map((article) => (
            <tr
              key={article.pmcid}
              className={
                selectedPmcid === article.pmcid
                  ? "article-row-selected"
                  : ""
              }
            >

              {/* Publication title and identifier */}
              <td className="article-publication-cell">

                <div className="space-y-1">

                  <button
                    type="button"
                    onClick={() =>
                      onSelectArticle(article.pmcid)
                    }
                    className="article-title-button"
                  >
                    {article.title ||
                      `Publication ${article.pmcid}`}
                  </button>

                  <div className="article-identifier">

                    <span className="citation-text font-mono">
                      {article.pmcid}
                    </span>

                    <a
                      href={`https://pmc.ncbi.nlm.nih.gov/articles/${encodeURIComponent(article.pmcid)}/`}
                      target="_blank"
                      rel="noopener noreferrer"
                      aria-label={`Open ${article.pmcid} in PubMed Central`}
                      className="article-external-link"
                    >
                      <ExternalLink className="size-3.5" />
                    </a>

                  </div>

                </div>

              </td>


              {/* Indexing status */}
              <td>
                <ArticleStatusBadge
                  status={article.status}
                />
              </td>


              {/* Number of indexed chunks */}
              <td className="text-right font-mono tabular-nums">
                {article.chunk_count.toLocaleString()}
              </td>


              {/* PDF availability */}
              <td>
                <div className="article-pdf-status">

                  <FileText
                    className={`size-4 shrink-0 ${
                      article.pdf_available
                        ? "status-success"
                        : "status-pending"
                    }`}
                  />

                  <span>
                    {article.pdf_available
                      ? "Registered"
                      : "None"}
                  </span>

                </div>
              </td>


              {/* Indexing date */}
              <td className="helper-text whitespace-nowrap">
                {formatDate(article.indexed_at)}
              </td>


              {/* Publication details */}
              <td>
                <button
                  type="button"
                  onClick={() =>
                    onSelectArticle(article.pmcid)
                  }
                  aria-label={`View details for ${article.pmcid}`}
                  className="article-action-button"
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
  );
}