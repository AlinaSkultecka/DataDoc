import {
  X,
  ExternalLink,
  FileText,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import { useArticle } from "@/hooks/useArticles";

import { getErrorMessage } from "@/api/errors";

import { ArticleStatusBadge } from "./ArticleStatusBadge";


interface ArticleDetailsProps {
  pmcid: string;
  onClose: () => void;
}


// Format publication timestamps in UTC.
function formatDateTime(
  value: string | null | undefined,
) {
  if (!value) {
    return "Not recorded";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Not recorded";
  }

  return new Intl.DateTimeFormat("en-GB", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "UTC",
  }).format(date) + " UTC";
}


// Reusable publication metadata field.
function DetailField({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {
  return (
    <div className="detail-field">
      <dt className="helper-text">
        {label}
      </dt>

      <dd className="detail-value">
        {value}
      </dd>
    </div>
  );
}


export function ArticleDetails({
  pmcid,
  onClose,
}: ArticleDetailsProps) {
  const article = useArticle(pmcid);

  const data = article.data;


  // Normalize the DOI before creating its external link.
  const doi = data?.doi
    ?.trim()
    .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, "");

  const doiUrl = doi
    ? `https://doi.org/${doi
        .split("/")
        .map(encodeURIComponent)
        .join("/")}`
    : null;


  return (
    <section
      id="article-details"
      className="article-details"
    >

      {/* Section header */}
      <header className="page-header">
        <div className="section-header">

          <div className="icon-box">
            <FileText className="section-icon" />
          </div>

          <h2 className="section-title">
            Publication details
          </h2>
        </div>

        <Button
          type="button"
          variant="ghost"
          size="icon"
          aria-label="Close publication details"
          onClick={onClose}
        >
          <X className="size-4" />
        </Button>
      </header>


      {/* Loading state */}
      {article.isPending && (
        <div
          role="status"
          className="loading-state"
        >
          <LoaderCircle className="section-icon animate-spin" />

          Loading publication details...
        </div>
      )}


      {/* Error state */}
      {article.isError && (
        <div
          role="alert"
          className="alert-error space-y-3"
        >
          <div className="section-header">
            <AlertCircle className="size-4" />

            <h3 className="font-medium">
              Unable to load publication
            </h3>
          </div>

          <p className="muted-text">
            {getErrorMessage(article.error)}
          </p>

          <Button
            type="button"
            variant="outline"
            className="btn-compact"
            onClick={() => void article.refetch()}
          >
            Retry
          </Button>
        </div>
      )}


      {/* Publication information */}
      {data && (
        <>

          <div className="space-y-2">

            {/* Publication identifier and status */}
            <div className="section-header">
              <span className="citation-text font-mono">
                {data.pmcid}
              </span>

              <ArticleStatusBadge status={data.status} />
            </div>

            {/* Scientific publication title */}
            <h3 className="article-detail-title">
              {data.title ||
                `Publication ${data.pmcid}`}
            </h3>

            {doi && (
              <p className="helper-text break-all">
                DOI: {doi}
              </p>
            )}
          </div>


          {/* External publication links */}
          <div className="flex flex-wrap gap-2">
            <a
              href={`https://pmc.ncbi.nlm.nih.gov/articles/${encodeURIComponent(data.pmcid)}/`}
              target="_blank"
              rel="noopener noreferrer"
              className="publication-link"
            >
              Original publication
              <ExternalLink className="size-3.5" />
            </a>

            {doiUrl && (
              <a
                href={doiUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="publication-link"
              >
                Open DOI
                <ExternalLink className="size-3.5" />
              </a>
            )}
          </div>


          <div className="section-divider" />


          {/* Publication registry metadata */}
          <dl className="article-detail-grid">

            <DetailField
              label="Indexed chunks"
              value={data.chunk_count}
            />

            <DetailField
              label="Indexed namespace"
              value={
                data.indexed_namespace || "Not indexed"
              }
            />

            <DetailField
              label="PDF registration"
              value={
                data.pdf_available
                  ? "Registered"
                  : "Not registered"
              }
            />

            <DetailField
              label="Created"
              value={formatDateTime(data.created_at)}
            />

            <DetailField
              label="Last updated"
              value={formatDateTime(data.updated_at)}
            />

            <DetailField
              label="Indexed at"
              value={formatDateTime(data.indexed_at)}
            />

          </dl>


          {/* Failed publication warning */}
          {data.status === "failed" && (
            <div className="alert-warning">
              <div className="flex items-start gap-2">
                <AlertCircle className="size-4 shrink-0" />

                <p>
                  Publication indexing failed.
                  Consult backend logs for diagnostic
                  information.
                </p>
              </div>
            </div>
          )}


          <p className="helper-text">
            Publication metadata and indexing information
            are retrieved from the DataDoc article registry.
          </p>

        </>
      )}

    </section>
  );
}