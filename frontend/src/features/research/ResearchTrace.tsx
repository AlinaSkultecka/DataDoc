import { Activity } from "lucide-react";

import type {
  ResearchTrace as ResearchTraceData,
} from "@/api/research";

interface ResearchTraceProps {
  trace: ResearchTraceData;
}

function formatStrategy(
  strategy: ResearchTraceData["strategy"],
): string {
  switch (strategy) {
    case "semantic":
      return "Semantic";

    case "diversified":
      return "Diversified";

    default:
      return "Not reported";
  }
}

export function ResearchTrace({
  trace,
}: ResearchTraceProps) {
  const metrics = [
    {
      label: "Retrieval strategy",
      value: formatStrategy(trace.strategy),
    },
    {
      label: "Retrieved chunks",
      value:
        trace.retrieved_chunk_count?.toLocaleString() ??
        "Not reported",
    },
    {
      label: "PMC external search",
      value: trace.external_search_performed
        ? "Performed"
        : "Not performed",
    },
    {
      label: "External chunks",
      value:
        trace.external_chunk_count?.toLocaleString() ??
        "Not reported",
    },
    {
      label: "Web search",
      value: trace.web_search_performed
        ? "Performed"
        : "Not performed",
    },
    {
      label: "Web-discovered chunks",
      value:
        trace.web_chunk_count?.toLocaleString() ??
        "Not reported",
    },
  ];

  return (
    <section className="space-y-5 rounded-xl border bg-card p-6">
      <div className="flex items-center gap-3">
        <Activity className="size-5 text-citation" />

        <h2 className="text-lg font-semibold">
          Research execution trace
        </h2>
      </div>

      <p className="text-sm text-muted-foreground">
        Execution details reported by the research
        agent after completing the request.
      </p>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {metrics.map((metric) => (
          <div
            key={metric.label}
            className="rounded-lg border bg-background p-4"
          >
            <p className="text-xs text-muted-foreground">
              {metric.label}
            </p>

            <p className="mt-2 text-sm font-semibold">
              {metric.value}
            </p>
          </div>
        ))}
      </div>

      {trace.routing_reason && (
        <div className="rounded-lg border bg-background p-4">
          <h3 className="mb-2 text-sm font-medium">
            Retrieval strategy rationale
          </h3>

          <p className="text-sm leading-relaxed text-muted-foreground">
            {trace.routing_reason}
          </p>
        </div>
      )}

      {trace.evidence_reason && (
        <div className="rounded-lg border bg-background p-4">
          <h3 className="mb-2 text-sm font-medium">
            Evidence assessment rationale
          </h3>

          <p className="text-sm leading-relaxed text-muted-foreground">
            {trace.evidence_reason}
          </p>
        </div>
      )}

      {trace.external_query && (
        <div className="rounded-lg border bg-background p-4">
          <h3 className="mb-2 text-sm font-medium">
            PMC search query
          </h3>

          <p className="break-words font-mono text-xs text-muted-foreground">
            {trace.external_query}
          </p>
        </div>
      )}

      {trace.web_query && (
        <div className="rounded-lg border bg-background p-4">
          <h3 className="mb-2 text-sm font-medium">
            Web search query
          </h3>

          <p className="break-words font-mono text-xs text-muted-foreground">
            {trace.web_query}
          </p>
        </div>
      )}
    </section>
  );
}