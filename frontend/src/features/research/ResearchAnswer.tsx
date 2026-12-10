import {
  BookOpen,
  CheckCircle,
  AlertTriangle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import type { ResearchResponse } from "@/api/research";

interface ResearchAnswerProps {
  result: ResearchResponse;
}

export function ResearchAnswer({
  result,
}: ResearchAnswerProps) {
  const sources = result.literature_sources ?? [];

  const passageCount = sources.reduce(
    (total, source) =>
      total + (source.supporting_passages?.length ?? 0),
    0,
  );

  return (
    <section className="space-y-6 rounded-xl border bg-card p-6 md:p-8">
      {/* Answer heading */}
      <div className="flex items-center gap-3">
        <BookOpen className="size-6 text-citation" />

        <h2 className="text-xl font-semibold">
          Research answer
        </h2>
      </div>

      {/* Original question */}
      <div className="rounded-lg border bg-background p-4">
        <p className="mb-2 text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Research question
        </p>

        <p className="text-sm font-medium">
          {result.question}
        </p>
      </div>

      {/* Evidence assessment */}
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

      {/* Scientific answer */}
      <div className="research-markdown">
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {result.answer}
        </ReactMarkdown>
      </div>

      {/* Literature summary */}
      <div className="flex flex-wrap gap-x-4 gap-y-2 border-t pt-4 text-xs text-muted-foreground">
        <span>
          {sources.length} scientific{" "}
          {sources.length === 1
            ? "publication"
            : "publications"}
        </span>

        <span>
          {passageCount} supporting{" "}
          {passageCount === 1
            ? "passage"
            : "passages"}
        </span>
      </div>

      <p className="text-xs leading-relaxed text-muted-foreground">
        DataDoc generates research summaries from
        retrieved scientific evidence. AI-generated
        interpretations should be verified against
        the original publications.
      </p>
    </section>
  );
}