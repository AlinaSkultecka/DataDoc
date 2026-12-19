import { useEffect, useState } from "react";

import {
  AlertCircle,
  Plus,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import {
  ApiError,
  getErrorMessage,
} from "@/api/errors";

import { useResearch } from "@/hooks/useResearch";

import { ResearchForm } from "@/features/research/components/ResearchForm";
import { ResearchLoading } from "@/features/research/components/ResearchLoading";
import { ResearchAnswer } from "@/features/research/components/ResearchAnswer";
import { ResearchTrace } from "@/features/research/components/ResearchTrace";
import { ResearchWarnings } from "@/features/research/components/ResearchWarnings";
import { LiteratureReferences } from "@/features/research/components/LiteratureReferences";


export function ResearchPage() {
  const research = useResearch();

  const [expandedIds, setExpandedIds] =
    useState<string[]>([]);

  const [activeCitation, setActiveCitation] =
    useState<string | null>(null);

  const [scrollRequest, setScrollRequest] =
    useState(0);


  // Scroll to the selected scientific citation.
  useEffect(() => {
    if (!activeCitation) {
      return;
    }

    const element = document.getElementById(
      `citation-${activeCitation}`,
    );

    const reducedMotion = window.matchMedia(
      "(prefers-reduced-motion: reduce)",
    ).matches;

    element?.scrollIntoView({
      behavior: reducedMotion ? "auto" : "smooth",
      block: "nearest",
    });
  }, [activeCitation, scrollRequest]);


  // Clear selected and expanded citations.
  function resetCitations() {
    setExpandedIds([]);
    setActiveCitation(null);
  }


  // Submit a scientific research question.
  function handleResearch(question: string) {
    if (research.isPending) {
      return;
    }

    resetCitations();

    research.mutate({
      question,
    });
  }


  // Open the supporting passage for a citation.
  function handleCitationClick(citationId: string) {
    setExpandedIds((current) =>
      current.includes(citationId)
        ? current
        : [...current, citationId],
    );

    setActiveCitation(citationId);

    setScrollRequest((current) => current + 1);
  }


  // Expand or collapse a supporting passage.
  function handleTogglePassage(citationId: string) {
    setExpandedIds((current) =>
      current.includes(citationId)
        ? current.filter((id) => id !== citationId)
        : [...current, citationId],
    );

    setActiveCitation(null);
  }


  // Clear the previous answer and return to the form.
  function handleClearResult() {
    resetCitations();
    setScrollRequest(0);
    research.reset();
  }


  // Determine whether a completed result is available.
  const hasResult =
    Boolean(research.data) && !research.isPending;


  return (
    <div
      className={
        hasResult
          ? "page-container-wide"
          : "page-container-narrow"
      }
    >

      {/* Page header */}
      <header className="page-header">
        <div>
          <h1 className="page-title">
            Scientific research
          </h1>

          {!hasResult && (
            <p className="page-description">
              Explore scientific literature and generate
              evidence-based answers.
            </p>
          )}
        </div>

        {/* Start another research question */}
        {hasResult && (
          <Button
            variant="outline"
            type="button"
            onClick={handleClearResult}
            className="btn-compact"
          >
            <Plus className="size-4" />
            Ask new question
          </Button>
        )}
      </header>


      {/* Question form */}
      {!research.data && (
        <ResearchForm
          onSubmit={handleResearch}
          isPending={research.isPending}
        />
      )}


      {/* Loading state */}
      {research.isPending && (
        <ResearchLoading />
      )}


      {/* Error state */}
      {research.isError && (
        <section
          role="alert"
          className="alert-error space-y-3"
        >
          <div className="section-header">
            <AlertCircle className="size-5 shrink-0" />

            <h2 className="font-semibold">
              Research request failed
            </h2>
          </div>

          <p className="muted-text">
            {getErrorMessage(research.error)}
          </p>

          {research.error instanceof ApiError &&
            research.error.requestId && (
              <p className="helper-text break-all font-mono">
                Request ID:{" "}
                {research.error.requestId}
              </p>
            )}

          <Button
            variant="outline"
            type="button"
            className="btn-compact"
            onClick={handleClearResult}
          >
            Dismiss error
          </Button>
        </section>
      )}


      {/* Completed research results */}
      {research.data && !research.isPending && (
        <div className="space-y-4">

          {/* Warnings across the full page */}
          <ResearchWarnings
            warnings={research.data.warnings ?? []}
          />


          {/* Two-column research layout */}
          <div className="research-results-grid">

            {/* Left column: scientific answer */}
            <div className="min-w-0">
              <ResearchAnswer
                result={research.data}
                onCitationClick={handleCitationClick}
              />
            </div>


            {/* Right column: scientific literature */}
            <aside className="literature-panel">
              <LiteratureReferences
                sources={
                  research.data.literature_sources ?? []
                }
                expandedIds={expandedIds}
                activeCitation={activeCitation}
                onTogglePassage={handleTogglePassage}
              />
            </aside>

          </div>


          {/* Execution trace */}
          <ResearchTrace
            trace={research.data.research}
          />

        </div>
      )}

    </div>
  );
}