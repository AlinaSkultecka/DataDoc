import {
  ChevronDown,
  ChevronUp,
  FileText,
} from "lucide-react";

import type {
  SupportingPassage as PassageData,
} from "@/api/research";

interface SupportingPassageProps {
  passage: PassageData;
  isExpanded: boolean;
  isHighlighted: boolean;
  onToggle: () => void;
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

export function SupportingPassage({
  passage,
  isExpanded,
  isHighlighted,
  onToggle,
}: SupportingPassageProps) {
  const pageLabel =
    passage.page_label ||
    (passage.page != null
      ? String(passage.page + 1)
      : null);

  const contentId =
    `citation-content-${passage.source_id}`;

  return (
    <div
      id={`citation-${passage.source_id}`}
      className={[
        "scroll-mt-24 rounded-lg border bg-background",
        "transition-colors",
        isHighlighted
          ? "border-primary ring-1 ring-primary/40"
          : "border-border",
      ].join(" ")}
    >
      <button
        type="button"
        aria-expanded={isExpanded}
        aria-controls={contentId}
        onClick={onToggle}
        className="flex w-full items-center gap-3 p-4 text-left"
      >
        <span className="font-semibold text-citation">
          [{passage.source_id}]
        </span>

        <div className="min-w-0 flex-1">
          <p className="text-sm font-medium">
            Supporting evidence
          </p>

          <p className="mt-1 text-xs text-muted-foreground">
            {sourceTypeLabels[passage.source_type]}

            {pageLabel && ` · Page ${pageLabel}`}
          </p>
        </div>

        {isExpanded ? (
          <ChevronUp className="size-4 shrink-0" />
        ) : (
          <ChevronDown className="size-4 shrink-0" />
        )}
      </button>

      {isExpanded && (
        <div
          id={contentId}
          className="space-y-4 border-t p-4"
        >
          <div className="flex items-center gap-2 text-xs text-muted-foreground">
            <FileText className="size-4" />

            Original supporting passage
          </div>

          <blockquote className="whitespace-pre-wrap break-words border-l-2 border-primary pl-4 text-sm leading-relaxed text-foreground">
            {passage.text}
          </blockquote>

          <div className="space-y-1 border-t pt-3 text-xs text-muted-foreground">
            <p>
              Discovery method:{" "}
              {
                discoveryMethodLabels[
                  passage.discovery_method
                ]
              }
            </p>

            <p className="break-all font-mono">
              Chunk: {passage.chunk_id}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}