import {
  Database,
  Globe,
  ShieldCheck,
  BookOpen,
  AlertCircle,
} from "lucide-react";

import { Button } from "@/components/ui/button";

import {
  ApiError,
  getErrorMessage,
} from "@/api/errors";

import { useResearch } from "@/hooks/useResearch";

import {
  ResearchForm,
} from "@/features/research/ResearchForm";

import {
  ResearchLoading,
} from "@/features/research/ResearchLoading";

import {
  ResearchAnswer,
} from "@/features/research/ResearchAnswer";

import {
  ResearchTrace,
} from "@/features/research/ResearchTrace";

import {
  ResearchWarnings,
} from "@/features/research/ResearchWarnings";

const capabilities = [
  {
    icon: Database,
    label: "Scientific knowledge retrieval",
    description:
      "Search indexed scientific publications.",
  },
  {
    icon: Globe,
    label: "External literature discovery",
    description:
      "Discover additional scientific evidence.",
  },
  {
    icon: ShieldCheck,
    label: "Evidence assessment",
    description:
      "Evaluate whether the evidence is sufficient.",
  },
  {
    icon: BookOpen,
    label: "Scientific citations",
    description:
      "Connect answers to supporting publications.",
  },
];

export function ResearchPage() {
  const research = useResearch();

  function handleResearch(question: string) {
    if (research.isPending) {
      return;
    }

    research.mutate({
      question,
    });
  }

  const showCapabilities =
    !research.isPending &&
    !research.data &&
    !research.isError;

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      {/* Page heading */}
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">
          Scientific research
        </h1>

        <p className="mt-2 text-muted-foreground">
          Explore scientific literature and generate
          evidence-based answers.
        </p>
      </header>

      {/* Research input */}
      <ResearchForm
        onSubmit={handleResearch}
        isPending={research.isPending}
      />

      {/* Loading state */}
      {research.isPending && (
        <ResearchLoading />
      )}

      {/* Error state */}
      {research.isError && (
        <section
          role="alert"
          className="space-y-4 rounded-xl border border-destructive/30 bg-destructive/5 p-6"
        >
          <div className="flex items-center gap-3">
            <AlertCircle className="size-6 shrink-0 text-destructive" />

            <h2 className="font-semibold text-destructive">
              Research request failed
            </h2>
          </div>

          <p className="text-sm text-muted-foreground">
            {getErrorMessage(research.error)}
          </p>

          {research.error instanceof ApiError &&
            research.error.requestId && (
              <p className="break-all font-mono text-xs text-muted-foreground">
                Request ID:{" "}
                {research.error.requestId}
              </p>
            )}

          <Button
            variant="outline"
            type="button"
            onClick={() => research.reset()}
          >
            Dismiss error
          </Button>
        </section>
      )}

      {/* Completed research */}
      {research.data && !research.isPending && (
        <div className="space-y-6">
          <ResearchWarnings
            warnings={research.data.warnings ?? []}
          />

          <ResearchAnswer
            result={research.data}
          />

          <ResearchTrace
            trace={research.data.research}
          />

          <div className="flex justify-end">
            <Button
              variant="outline"
              type="button"
              onClick={() => research.reset()}
            >
              Clear research result
            </Button>
          </div>
        </div>
      )}

      {/* Initial empty state */}
      {showCapabilities && (
        <section>
          <h2 className="mb-4 text-xs font-medium uppercase tracking-wider text-muted-foreground">
            Research capabilities
          </h2>

          <div className="grid gap-3 sm:grid-cols-2">
            {capabilities.map((item) => {
              const Icon = item.icon;

              return (
                <div
                  key={item.label}
                  className="flex items-start gap-3 rounded-lg border bg-card p-4"
                >
                  <Icon className="mt-1 size-5 shrink-0 text-citation" />

                  <div>
                    <h3 className="text-sm font-medium">
                      {item.label}
                    </h3>

                    <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                      {item.description}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}