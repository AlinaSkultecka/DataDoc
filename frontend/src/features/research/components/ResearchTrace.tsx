import {
  Activity,
  ChevronDown,
} from "lucide-react";

import type {
  ResearchTrace as ResearchTraceData,
} from "@/api/research";


interface ResearchTraceProps {
  trace: ResearchTraceData;
}


// Format the retrieval strategy.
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


// Reusable execution trace information panel.
function TraceInformation({
  title,
  value,
  isQuery = false,
}: {
  title: string;
  value: string;
  isQuery?: boolean;
}) {
  return (
    <div className="panel-inset space-y-1">

      <h3 className="trace-information-title">
        {title}
      </h3>

      <p
        className={
          isQuery
            ? "trace-query"
            : "muted-text"
        }
      >
        {value}
      </p>

    </div>
  );
}


export function ResearchTrace({
  trace,
}: ResearchTraceProps) {

  // Research execution metrics.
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
    <details className="research-trace group">

      {/* Clickable section header */}
      <summary className="trace-summary">

        <div className="icon-box">
          <Activity className="section-icon" />
        </div>

        <div className="min-w-0 flex-1">

          <h2 className="section-title">
            Research execution trace
          </h2>

          <p className="section-description">
            Explore how DataDoc performed the research.
          </p>

        </div>

        <ChevronDown
          aria-hidden="true"
          className="trace-chevron"
        />

      </summary>


      {/* Expandable execution details */}
      <div className="trace-content">

        {/* Research metrics */}
        <dl className="trace-metrics">

          {metrics.map((metric) => (
            <div
              key={metric.label}
              className="panel-inset space-y-1"
            >
              <dt className="helper-text">
                {metric.label}
              </dt>

              <dd className="trace-metric-value">
                {metric.value}
              </dd>
            </div>
          ))}

        </dl>


        {/* Retrieval strategy explanation */}
        {trace.routing_reason && (
          <TraceInformation
            title="Retrieval strategy rationale"
            value={trace.routing_reason}
          />
        )}


        {/* Evidence assessment explanation */}
        {trace.evidence_reason && (
          <TraceInformation
            title="Evidence assessment rationale"
            value={trace.evidence_reason}
          />
        )}


        {/* External PMC search query */}
        {trace.external_query && (
          <TraceInformation
            title="PMC search query"
            value={trace.external_query}
            isQuery
          />
        )}


        {/* External web search query */}
        {trace.web_query && (
          <TraceInformation
            title="Web search query"
            value={trace.web_query}
            isQuery
          />
        )}

      </div>

    </details>
  );
}