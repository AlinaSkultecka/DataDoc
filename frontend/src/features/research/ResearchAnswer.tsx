import {
  BookOpen,
  CheckCircle,
  AlertTriangle,
} from "lucide-react";

import type { ResearchResponse } from "@/api/research";

import {
  CitationMarkdown,
} from "@/features/research/CitationMarkdown";

interface ResearchAnswerProps {
  result: ResearchResponse;
  onCitationClick: (citationId: string) => void;
}

export function ResearchAnswer({
  result,
  onCitationClick,
}: ResearchAnswerProps) {
  const sources = result.literature_sources ?? [];

  const passages = sources.flatMap(
    (source) => source.supporting_passages ?? [],
  );

  const citationIds = [
    ...new Set(
      passages.map((passage) => passage.source_id),
    ),
  ];

  return (
    <section className="space-y-6 rounded-xl border bg-card p-6 md:p-8">
      <div className="flex items-center gap-3">
        <BookOpen className="size-6 text-citation" />

        <h2 className="text-xl font-semibold">
          Research answer
        </h2>
      </div>

      <div className="rounded-lg border bg-background p-4">
        <p className="mb-2 text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Research question
        </p>

        <p className="text-sm font-medium">
          {result.question}
        </p>
      </div>

      {result.evidence_sufficient ? (
        <div className="flex items-center gap-2 rounded-lg border border-success/20 bg-success/10 p-3 text-sm text-success">
          <CheckCircle className="size-4 shrink-0" />

          Sufficient evidence
        </div>
      ) : (
        <div className="flex items-center gap-2 rounded-lg border border-warning/20 bg-warning/10 p-3 text-sm text-warning">
          <AlertTriangle className="size-4 shrink-0" />

          Insufficient evidence
        </div>
      )}

      <CitationMarkdown
        answer={result.answer}
        citationIds={citationIds}
        onCitationClick={onCitationClick}
      />

      <div className="flex flex-wrap gap-x-4 gap-y-2 border-t pt-4 text-xs text-muted-foreground">
        <span>
          {sources.length} scientific{" "}
          {sources.length === 1
            ? "publication"
            : "publications"}
        </span>

        <span>
          {passages.length} supporting{" "}
          {passages.length === 1
            ? "passage"
            : "passages"}
        </span>
      </div>

      {citationIds.length > 0 && (
        <p className="text-xs text-muted-foreground">
          Select a citation in the answer to inspect
          its supporting scientific evidence.
        </p>
      )}

      <p className="text-xs leading-relaxed text-muted-foreground">
        DataDoc generates research summaries from
        retrieved scientific evidence. AI-generated
        interpretations should be verified against
        the original publications.
      </p>
    </section>
  );
}