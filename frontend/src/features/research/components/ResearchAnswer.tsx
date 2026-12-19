import {
  BookOpen,
  CheckCircle,
  AlertTriangle,
  Library,
  FileText,
} from "lucide-react";

import type { ResearchResponse } from "@/api/research";

import { CitationMarkdown } from "./CitationMarkdown";


interface ResearchAnswerProps {
  result: ResearchResponse;
  onCitationClick: (citationId: string) => void;
}


export function ResearchAnswer({
  result,
  onCitationClick,
}: ResearchAnswerProps) {

  // Collect scientific publications.
  const sources = result.literature_sources ?? [];

  // Collect supporting passages from all publications.
  const passages = sources.flatMap(
    (source) => source.supporting_passages ?? [],
  );

  // Collect unique citation identifiers.
  const citationIds = [
    ...new Set(
      passages.map((passage) => passage.source_id),
    ),
  ];


  return (
    <section className="research-answer">

      {/* Section header */}
      <div className="section-header">
        <div className="icon-box">
          <BookOpen className="section-icon" />
        </div>

        <h2 className="section-title">
          Research answer
        </h2>
      </div>


      {/* Research question */}
      <div className="panel-inset space-y-1">
        <p className="helper-text">
          Research question
        </p>

        <p className="form-label">
          {result.question}
        </p>
      </div>


      {/* Evidence assessment */}
      <div
        className={`evidence-status ${
          result.evidence_sufficient
            ? "evidence-sufficient"
            : "evidence-insufficient"
        }`}
      >
        {result.evidence_sufficient ? (
          <>
            <CheckCircle className="size-4 shrink-0" />

            <span>Sufficient evidence</span>
          </>
        ) : (
          <>
            <AlertTriangle className="size-4 shrink-0" />

            <span>Insufficient evidence</span>
          </>
        )}
      </div>


      {/* Generated answer with interactive citations */}
      <CitationMarkdown
        answer={result.answer}
        citationIds={citationIds}
        onCitationClick={onCitationClick}
      />


      {/* Evidence summary */}
      <div className="answer-footer">

        <div className="answer-statistics">

          <span className="answer-statistic">
            <Library className="size-3.5" />

            {sources.length} scientific{" "}
            {sources.length === 1
              ? "publication"
              : "publications"}
          </span>

          <span className="answer-statistic">
            <FileText className="size-3.5" />

            {passages.length} supporting{" "}
            {passages.length === 1
              ? "passage"
              : "passages"}
          </span>

        </div>


        {/* Citation instructions */}
        {citationIds.length > 0 && (
          <p className="citation-text">
            Select a citation to inspect its supporting
            evidence.
          </p>
        )}


        {/* Scientific disclaimer */}
        <p className="muted-text">
          AI-generated interpretations should be verified
          against the original publications.
        </p>

      </div>

    </section>
  );
}