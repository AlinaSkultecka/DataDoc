import {
  X,
  ExternalLink,
  FileText,
  LoaderCircle,
  AlertCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import { useArticle } from "@/features/articles/hooks/useArticles";

import { getErrorMessage } from "@/api/errors";

import {
  ArticleStatusBadge,
} from "@/features/articles/components/ArticleStatusBadge";

interface ArticleDetailsProps {
  pmcid: string;
  onClose: () => void;
}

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

function DetailField({
  label,
  value,
}: {
  label: string;
  value: string | number;
}) {
  return (
    <div className="space-y-1 rounded-lg border bg-background p-4">
      <dt className="text-xs text-muted-foreground">
        {label}
      </dt>

      <dd className="break-all text-sm font-medium">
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
      className="scroll-mt-24 space-y-5 rounded-xl border border-primary/40 bg-card p-6"
    >
      <div className="flex items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <FileText className="size-5 text-citation" />

          <h2 className="text-lg font-semibold">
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
          <X className="size-5" />
        </Button>
      </div>

      {article.isPending && (
        <div
          role="status"
          className="flex items-center gap-3 py-6 text-sm text-muted-foreground"
        >
          <LoaderCircle className="size-5 animate-spin" />

          Loading publication details...
        </div>
      )}

      {article.isError && (
        <div
          role="alert"
          className="space-y-3 rounded-lg border border-destructive/30 bg-destructive/5 p-4"
        >
          <div className="flex items-center gap-2 text-destructive">
            <AlertCircle className="size-4" />

            Unable to load publication
          </div>

          <p className="text-sm text-muted-foreground">
            {getErrorMessage(article.error)}
          </p>

          <Button
            type="button"
            variant="outline"
            onClick={() => void article.refetch()}
          >
            Retry
          </Button>
        </div>
      )}

      {data && (
        <>
          <div className="space-y-3">
            <div className="flex flex-wrap items-center gap-3">
              <span className="font-mono text-sm text-citation">
                {data.pmcid}
              </span>

              <ArticleStatusBadge status={data.status} />
            </div>

            <h3 className="text-xl font-semibold leading-relaxed">
              {data.title ||
                `Publication ${data.pmcid}`}
            </h3>

            {doi && (
              <p className="break-all text-xs text-muted-foreground">
                DOI: {doi}
              </p>
            )}
          </div>

          <div className="flex flex-wrap gap-3">
            <a
              href={`https://pmc.ncbi.nlm.nih.gov/articles/${encodeURIComponent(data.pmcid)}/`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 rounded-md border bg-background px-3 py-2 text-sm hover:border-primary"
            >
              Original publication
              <ExternalLink className="size-4" />
            </a>

            {doiUrl && (
              <a
                href={doiUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 rounded-md border bg-background px-3 py-2 text-sm hover:border-primary"
              >
                Open DOI
                <ExternalLink className="size-4" />
              </a>
            )}
          </div>

          <dl className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            <DetailField
              label="Indexed chunks"
              value={data.chunk_count}
            />

            <DetailField
              label="Indexed namespace"
              value={data.indexed_namespace || "Not indexed"}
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

          {data.status === "failed" && (
            <div className="rounded-lg border border-warning/30 bg-warning/5 p-4 text-sm text-warning">
              This publication has a failed registry status.
              Consult backend logs for diagnostic information.
            </div>
          )}

          <p className="text-xs text-muted-foreground">
            Publication metadata and indexing information
            are retrieved from the DataDoc article registry.
          </p>
        </>
      )}
    </section>
  );
}