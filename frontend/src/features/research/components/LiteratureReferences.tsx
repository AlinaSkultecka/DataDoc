import {
  Library,
  ExternalLink,
  FileText,
} from "lucide-react";

import type {
  LiteratureSource,
} from "@/api/research";

import {
  SupportingPassage,
} from "@/features/research/components/SupportingPassage";

interface LiteratureReferencesProps {
  sources: LiteratureSource[];
  expandedIds: string[];
  activeCitation: string | null;
  onTogglePassage: (citationId: string) => void;
}

const sourceTypeLabels = {
  local_full_text: "Local full text",
  pmc_abstract: "PMC abstract",
};

const discoveryMethodLabels = {
  local_retrieval: "Local retrieval",
  pmc_search: "PMC search",
  serpapi: "Web discovery",
};

function safeExternalUrl(
  value: string,
): string | undefined {
  try {
    const url = new URL(value);

    if (url.protocol === "https:") {
      return url.href;
    }
  } catch {
    return undefined;
  }

  return undefined;
}

export function LiteratureReferences({
  sources,
  expandedIds,
  activeCitation,
  onTogglePassage,
}: LiteratureReferencesProps) {
  const passageCount = sources.reduce(
    (total, source) =>
      total + (source.supporting_passages?.length ?? 0),
    0,
  );

  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <Library className="size-6 text-citation" />

          <h2 className="text-xl font-semibold">
            Scientific references
          </h2>
        </div>

        <p className="text-xs text-muted-foreground">
          {sources.length} publications ·{" "}
          {passageCount} passages
        </p>
      </div>

      {sources.length === 0 && (
        <div className="rounded-xl border bg-card p-6">
          <p className="text-sm text-muted-foreground">
            No supporting publications were returned
            for this research response.
          </p>
        </div>
      )}

      {sources.map((source) => {
        const passages =
          source.supporting_passages ?? [];

        const publicationUrl =
          safeExternalUrl(source.url);

        const doi = source.doi
          ?.trim()
          .replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, "");

        const doiUrl = doi
          ? safeExternalUrl(
              `https://doi.org/${doi}`,
            )
          : undefined;

        return (
          <article
            key={source.pmcid}
            className="space-y-5 rounded-xl border bg-card p-6"
          >
            {/* Publication identifiers */}
            <div className="flex flex-wrap items-center gap-2">
              {(source.source_types ?? []).map(
                (sourceType) => (
                  <span
                    key={sourceType}
                    className="rounded-md border border-primary/30 bg-primary/10 px-2 py-1 text-xs font-medium text-citation"
                  >
                    {sourceTypeLabels[sourceType]}
                  </span>
                ),
              )}

              <span className="rounded-md border bg-background px-2 py-1 font-mono text-xs text-muted-foreground">
                {source.pmcid}
              </span>
            </div>

            {/* Publication metadata */}
            <div className="space-y-2">
              <h3 className="text-lg font-semibold leading-relaxed">
                {source.title ||
                  `Publication ${source.pmcid}`}
              </h3>

              {!!source.authors?.length && (
                <p className="text-sm leading-relaxed text-muted-foreground">
                  {source.authors.join(", ")}
                </p>
              )}

              <p className="text-sm text-muted-foreground">
                {[
                  source.journal,
                  source.publication_date ||
                    source.publication_year,
                ]
                  .filter(Boolean)
                  .join(" · ")}
              </p>

              {doi && (
                <p className="break-all text-xs text-muted-foreground">
                  DOI: {doi}
                </p>
              )}
            </div>

            {/* Publication links */}
            <div className="flex flex-wrap gap-3">
              {publicationUrl && (
                <a
                  href={publicationUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 rounded-md border bg-background px-3 py-2 text-xs font-medium transition-colors hover:border-primary"
                >
                  Original publication

                  <ExternalLink className="size-3.5" />
                </a>
              )}

              {doiUrl && (
                <a
                  href={doiUrl}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-2 rounded-md border bg-background px-3 py-2 text-xs font-medium transition-colors hover:border-primary"
                >
                  Open DOI

                  <ExternalLink className="size-3.5" />
                </a>
              )}
            </div>

            {/* Discovery methods */}
            {!!source.discovery_methods?.length && (
              <div className="flex flex-wrap gap-2">
                {source.discovery_methods.map(
                  (method) => (
                    <span
                      key={method}
                      className="rounded-md bg-secondary px-2 py-1 text-xs text-muted-foreground"
                    >
                      {discoveryMethodLabels[method]}
                    </span>
                  ),
                )}
              </div>
            )}

            {/* Supporting passages */}
            <div className="space-y-3 border-t pt-5">
              <div className="flex items-center gap-2">
                <FileText className="size-4 text-citation" />

                <h4 className="text-sm font-semibold">
                  Supporting passages ({passages.length})
                </h4>
              </div>

              {passages.map((passage) => (
                <SupportingPassage
                  key={passage.source_id}
                  passage={passage}
                  isExpanded={expandedIds.includes(
                    passage.source_id,
                  )}
                  isHighlighted={
                    activeCitation === passage.source_id
                  }
                  onToggle={() =>
                    onTogglePassage(passage.source_id)
                  }
                />
              ))}
            </div>
          </article>
        );
      })}
    </section>
  );
}